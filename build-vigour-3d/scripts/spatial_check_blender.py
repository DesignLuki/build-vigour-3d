"""Read-only world-space audit. Run in Blender; see spatial-contract.md.

Does not repair or hide geometry. Surface tests are conservative; open solids
and ambiguous containment fail closed. This is not an engineering certification.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def geometry(obj, depsgraph):
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    try:
        mesh.calc_loop_triangles()
        verts = [ev.matrix_world @ v.co for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        if not verts or not faces:
            raise ValueError('empty evaluated mesh: ' + obj.name)
        edges = {}
        parent = list(range(len(verts)))
        def root(v):
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            return v
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]):
                e = tuple(sorted((a, b)))
                edges[e] = edges.get(e, 0) + 1
                parent[root(a)] = root(b)
        samples = {}
        for i in range(len(verts)):
            samples.setdefault(root(i), verts[i])
        return {
            'verts': verts, 'faces': faces,
            'tree': BVHTree.FromPolygons(verts, faces, all_triangles=True),
            'closed': all(n == 2 for n in edges.values()),
            'components': list(samples.values()),
            'min': [min(v[i] for v in verts) for i in range(3)],
            'max': [max(v[i] for v in verts) for i in range(3)],
        }
    finally:
        ev.to_mesh_clear()


def contained(point, geo, eps):
    """Three parity rays; disagreement is UNKNOWN, not outside."""
    nearest = geo['tree'].find_nearest(point)
    if nearest[0] is not None and nearest[3] <= eps:
        return False  # Boundary is handled by surface intersection/contact rules.
    votes = []
    limit = (Vector(geo['max']) - Vector(geo['min'])).length * 4 + 1
    for raw in [(1, .317, .191), (.227, 1, .419), (.379, .173, 1)]:
        direction = Vector(raw).normalized()
        origin = point.copy()
        count = 0
        for _ in range(2048):
            hit, _, _, _ = geo['tree'].ray_cast(origin, direction, limit)
            if hit is None:
                break
            count += 1
            origin = hit + direction * eps * 4
        else:
            return None
        votes.append(bool(count % 2))
    return votes[0] if len(set(votes)) == 1 else None


def audit(contract):
    findings, supports, collisions = [], [], []
    def issue(code, ids, detail):
        findings.append({'code': code, 'objects': ids, 'detail': detail})
    if contract.get('up_axis') != 'Z' or contract.get('units') != 'm':
        issue('SCHEMA', [], 'Explicit Z-up metre coordinates required; convert at import.')
    eps = float(contract.get('epsilon', .001))
    if not math.isfinite(eps) or eps <= 0:
        raise ValueError('epsilon must be positive and finite')
    collection = bpy.data.collections.get(contract.get('scope_collection', ''))
    if collection is None:
        raise ValueError('scope_collection missing')
    objects = contract.get('objects', [])
    if not objects:
        issue('EMPTY_SCOPE', [], 'No semantic objects declared.')
    ids = [o['id'] for o in objects]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate semantic IDs')
    specs = {o['id']: o for o in objects}
    inventory = {o.name: o for o in collection.all_objects if o.type in {'MESH', 'CURVE', 'FONT', 'SURFACE', 'META', 'VOLUME', 'POINTCLOUD'}}
    members, owner, data = {}, {}, {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for instance in depsgraph.object_instances:
        if instance.is_instance and instance.parent and instance.parent.original.name in {o.name for o in collection.all_objects}:
            issue('UNREALIZED_INSTANCE', [instance.parent.original.name], 'Realize/export evaluated instances before auditing.')
    for spec in objects:
        sid = spec['id']
        members[sid] = []
        if not spec.get('members'):
            issue('EMPTY_ASSET', [sid], 'No mesh members.')
        if spec.get('role') not in {'solid', 'surface', 'airborne'}:
            issue('ROLE', [sid], 'Use solid, surface or airborne; surface needs an explicit justification.')
        if spec.get('role') != 'solid' and not spec.get('justification'):
            issue('ROLE_JUSTIFICATION', [sid], 'Non-solid/airborne exemption needs an explanation.')
        for name in spec.get('members', []):
            if name in owner:
                issue('DUPLICATE_MEMBER', [sid, owner[name]], name)
                continue
            owner[name] = sid
            obj = inventory.get(name)
            if obj is None or obj.type != 'MESH':
                issue('MISSING_OR_UNSUPPORTED_MEMBER', [sid], name)
                continue
            try:
                data[name] = geometry(obj, depsgraph)
                members[sid].append(name)
            except Exception as e:
                issue('GEOMETRY_ERROR', [sid], str(e))
    for name in sorted(set(inventory) - set(owner)):
        issue('UNDECLARED_GEOMETRY', [name], 'Inventory is broader than contract coverage.')
    # Hash actual evaluated geometry, not just object names or timestamps.
    digest = hashlib.sha256(json.dumps(contract, sort_keys=True).encode())
    for name in sorted(data):
        g = data[name]
        digest.update(json.dumps([name, [list(v) for v in g['verts']], g['faces']], separators=(',', ':')).encode())
    revision = digest.hexdigest()
    # Support graphs cannot form a floating cycle (A stands on B, B on A).
    for sid in specs:
        trail = set(); current = sid
        while current in specs and specs[current].get('support'):
            if current in trail:
                issue('SUPPORT_CYCLE', [sid], sorted(trail)); break
            trail.add(current); current = specs[current]['support'].get('surface')
    # A single solid asset must be connected; do not hide floating children in a group.
    for sid, names in members.items():
        if specs[sid].get('role') != 'solid' or len(names) < 2:
            continue
        links = {n: set() for n in names}
        for a, b in itertools.combinations(names, 2):
            ga, gb = data[a], data[b]
            if any(min(ga['max'][i],gb['max'][i])-max(ga['min'][i],gb['min'][i]) < -eps for i in range(3)):
                continue
            contact = bool(ga['tree'].overlap(gb['tree']))
            if not contact:
                contact = any(gb['tree'].find_nearest(p)[3] <= eps for p in ga['verts'])
                contact = contact or any(ga['tree'].find_nearest(p)[3] <= eps for p in gb['verts'])
            if not contact:
                contact = any(contained(p, gb, eps) is True for p in ga['components']) if gb['closed'] else False
                contact = contact or (any(contained(p, ga, eps) is True for p in gb['components']) if ga['closed'] else False)
            if contact:
                links[a].add(b); links[b].add(a)
        seen = set(); todo = [names[0]]
        while todo:
            n = todo.pop()
            if n not in seen:
                seen.add(n); todo.extend(links[n]-seen)
        if len(seen) != len(names):
            issue('DISCONNECTED_ASSET', [sid], sorted(set(names)-seen))
    for spec in objects:
        sid = spec['id']
        support = spec.get('support')
        if spec.get('role') == 'solid' and not support:
            issue('MISSING_SUPPORT', [sid], 'Declare an actual support surface and contact samples.')
            continue
        if not support:
            continue
        target_id = support.get('surface')
        target = [data[n] for n in members.get(target_id, [])]
        anchors = support.get('anchors', [])
        if not target or target_id == sid or not anchors:
            issue('SUPPORT_TARGET', [sid], 'Missing/self support target or empty anchors.')
            continue
        if len(anchors) < spec.get('required_anchor_count', 1):
            issue('SUPPORT_COVERAGE', [sid], 'Not all designed feet/foundations sampled.')
        max_gap, max_embed = support.get('max_gap', .03), support.get('max_embed', .03)
        if any(not math.isfinite(float(v)) or v < 0 for v in [max_gap, max_embed]):
            raise ValueError('Invalid support tolerances')
        top = max(g['max'][2] for g in target) + 1
        bottom = min(g['min'][2] for g in target) - 1
        for anchor in anchors:
            name = anchor['member']
            if name not in members[sid]:
                issue('ANCHOR_MEMBER', [sid], name)
                continue
            point = inventory[name].evaluated_get(depsgraph).matrix_world @ Vector(anchor['local'])
            own_near = data[name]['tree'].find_nearest(point)
            if own_near[0] is None or own_near[3] > eps * 8:
                issue('ANCHOR_OFF_GEOMETRY', [sid], name)
            hits = []
            for g in target:
                hit = g['tree'].ray_cast(Vector((point.x, point.y, top)), Vector((0, 0, -1)), top - bottom)
                if hit[0] is not None:
                    hits.append(hit)
            if not hits:
                issue('SUPPORT_MISS', [sid, target_id], name)
                continue
            hit, normal, _, _ = max(hits, key=lambda h: h[0].z)
            gap = point.z - hit.z
            slope = math.degrees(math.acos(max(-1, min(1, normal.z))))
            result = {'id': sid, 'member': name, 'surface': target_id, 'point': list(point), 'gap': gap, 'slope_deg': slope}
            supports.append(result)
            if gap > max_gap + eps:
                issue('FLOATING', [sid, target_id], result)
            elif gap < -max_embed - eps:
                issue('BURIED', [sid, target_id], result)
            if slope > support.get('max_slope_deg', 45):
                issue('SUPPORT_SLOPE', [sid, target_id], result)
    # Each semantic solid is one physical asset, never a whole city/school block.
    # Cross-asset tests operate on member meshes, avoiding one gigantic empty box.
    allowed = {}
    for rule in contract.get('allowed_contacts', []):
        a, b = rule['members']
        if a == b or a not in data or b not in data or not rule.get('reason') or rule.get('max_aabb_overlap_volume', -1) < 0:
            issue('CONTACT_RULE', [a, b], 'A bounded, justified exact-member rule is required.')
        allowed[frozenset((a, b))] = rule
    pair_count = 0
    for a, b in itertools.combinations(data, 2):
        sa, sb = owner[a], owner[b]
        if sa == sb:
            continue
        ga, gb = data[a], data[b]
        spans = [min(ga['max'][i], gb['max'][i]) - max(ga['min'][i], gb['min'][i]) for i in range(3)]
        if min(spans) < -eps:
            continue
        pair_count += 1
        pairs = ga['tree'].overlap(gb['tree'])
        intersects = bool(pairs)
        # Check full containment, including each disconnected component.
        uncertain = False
        for g1, g2 in [(ga, gb), (gb, ga)]:
            if g2['closed']:
                for p in g1['components']:
                    state = contained(p, g2, eps)
                    intersects = intersects or state is True
                    uncertain = uncertain or state is None
        rule = allowed.get(frozenset((a, b)))
        volume = math.prod(max(0, s) for s in spans)
        if rule and volume <= rule['max_aabb_overlap_volume'] + eps ** 3:
            continue
        # Exact flat support contact can share faces without penetrating. Inspect
        # the intersecting support triangles, not the terrain's whole-scene AABB.
        flat_contact = False
        for solid_id, support_id, solid_name, solid_geo, target_geo, target_index in [
            (sa,sb,a,ga,gb,1),(sb,sa,b,gb,ga,0)]:
            sup = specs[solid_id].get('support', {})
            samples = [s for s in supports if s['id']==solid_id and s['member']==solid_name]
            if sup.get('surface')!=support_id or not samples or not pairs:
                continue
            base = samples[0]['point'][2]
            tolerance = max(sup.get('max_gap',.03),sup.get('max_embed',.03)) + eps
            if any(abs(s['point'][2]-base)>eps*4 or not -sup.get('max_embed',.03)-eps<=s['gap']<=sup.get('max_gap',.03)+eps for s in samples):
                continue
            if solid_geo['min'][2]<base-eps*4:
                continue
            flat_contact = all(abs(target_geo['verts'][v].z-base)<=tolerance
                for pair in pairs for v in target_geo['faces'][pair[target_index]])
            if flat_contact:
                break
        if flat_contact:
            continue
        # Only exact-member bounded contact rules may waive a surface collision.
        if intersects:
            hit = {'members': [a, b], 'assets': [sa, sb], 'surface_pairs': len(pairs), 'aabb_overlap_volume': volume}
            collisions.append(hit)
            issue('INTERSECTION_OR_CONTAINMENT', [sa, sb], hit)
        elif uncertain:
            issue('CONTAINMENT_UNVERIFIED', [sa, sb], [a, b])
        elif not ga['closed'] and specs[sa].get('role') == 'solid' or not gb['closed'] and specs[sb].get('role') == 'solid':
            issue('OPEN_SOLID_UNVERIFIED', [sa, sb], [a, b])
    for name, g in data.items():
        if specs[owner[name]].get('role') == 'solid' and not g['closed']:
            issue('OPEN_SOLID', [owner[name]], name)
    return {
        'schema_version': 1, 'status': 'FAIL' if findings else 'PASS',
        'blender_version': bpy.app.version_string, 'scene_file': bpy.data.filepath,
        'geometry_revision': revision, 'contract': contract,
        'coverage': {'inventory': len(inventory), 'evaluated': len(data), 'assets': len(objects), 'candidate_pairs': pair_count},
        'findings': findings, 'support_samples': supports, 'collisions': collisions,
        'geometry': {n: {'min': g['min'], 'max': g['max'], 'closed': g['closed'],
                         'triangles': [[list(g['verts'][v]) for v in f] for f in g['faces']]} for n, g in data.items()},
        'limitations': ['Internal construction within one semantic asset needs separate review.',
                       'Support uses the topmost hit on the explicitly named surface.',
                       'Conservative surface contact and open solids may need manual inspection.',
                       'No structural load or regulatory safety certification.'],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contract', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    try:
        result = audit(json.loads(Path(args.contract).read_text()))
    except Exception as e:
        result = {'status': 'ERROR', 'findings': [{'code': 'AUDIT_EXCEPTION', 'detail': str(e)}]}
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps({'status': result['status'], 'report': str(out), 'findings': len(result['findings'])}))
    if result['status'] != 'PASS':
        raise RuntimeError('Spatial gate did not pass; inspect report')


if __name__ == '__main__':
    main()
