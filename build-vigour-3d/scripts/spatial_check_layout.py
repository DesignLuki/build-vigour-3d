"""Shapely plan/height audit using geometry measured by spatial_check_blender.py."""
import argparse
import json
import math
from pathlib import Path

from shapely import Polygon, union_all


def audit(report):
    findings = list(report.get('findings', []))
    def issue(code, ids, detail):
        findings.append({'code': code, 'objects': ids, 'detail': detail})
    if report.get('status') not in {'PASS', 'FAIL'} or not report.get('geometry_revision'):
        return {'status': 'ERROR', 'findings': [{'code': 'INVALID_GEOMETRY_REPORT'}]}
    contract = report['contract']
    eps = contract.get('epsilon', .001)
    measured = report['geometry']
    polygons, heights, summaries = {}, {}, {}
    specs = {s['id']: s for s in contract['objects']}
    for sid, spec in specs.items():
        parts, zmins, zmaxs = [], [], []
        for name in spec['members']:
            g = measured.get(name)
            if not g:
                issue('LAYOUT_MEMBER_MISSING', [sid], name)
                continue
            zmins.append(g['min'][2]); zmaxs.append(g['max'][2])
            for tri in g['triangles']:
                p = Polygon([(v[0], v[1]) for v in tri])
                if p.area > eps * eps:
                    parts.append(p)
        if not parts:
            issue('FOOTPRINT_UNVERIFIED', [sid], 'No projected area; use a reviewed conservative proxy for wire-only geometry.')
            continue
        footprint = union_all(parts)
        if not footprint.is_valid:
            issue('INVALID_FOOTPRINT', [sid], 'No silent make_valid repair.')
            continue
        polygons[sid] = footprint
        heights[sid] = (min(zmins), max(zmaxs))
        summaries[sid] = {'area': footprint.area, 'bounds_xy': list(footprint.bounds), 'z_range': heights[sid]}
        if spec.get('parcel'):
            parcel = Polygon(spec['parcel'])
            if not parcel.is_valid or parcel.is_empty:
                issue('INVALID_PARCEL', [sid], 'Invalid parcel geometry.')
            elif footprint.difference(parcel.buffer(eps)).area > eps * eps:
                issue('PARCEL_OVERFLOW', [sid], 'Actual roof/envelope projection exceeds assigned parcel.')
        for zone in contract.get('keepouts', []):
            if sid in zone.get('owners', []):
                continue
            zonep = Polygon(zone['polygon'])
            lo, hi = zone['z_range']
            if min(heights[sid][1], hi) - max(heights[sid][0], lo) <= eps:
                continue
            if spec.get('role') != 'surface' and footprint.intersection(zonep).area > eps * eps:
                issue('KEEPOUT_OCCUPIED', [sid, zone['id']], 'Reserved road/access/airspace volume is occupied.')
    ids = sorted(polygons)
    exceptions = {frozenset(r['assets']): r for r in contract.get('layout_contacts', [])}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if specs[a]['role'] == 'surface' or specs[b]['role'] == 'surface':
                continue
            za, zb = heights[a], heights[b]
            vertical_overlap = min(za[1], zb[1]) - max(za[0], zb[0])
            if vertical_overlap <= eps:
                continue
            distance = polygons[a].distance(polygons[b])
            overlap = polygons[a].intersection(polygons[b]).area
            rule = exceptions.get(frozenset((a, b)))
            if rule and rule.get('reason') and 0 <= overlap <= rule.get('max_area', -1) + eps * eps:
                continue
            clearance = max(specs[a].get('min_clearance', 0), specs[b].get('min_clearance', 0))
            if overlap > eps * eps:
                issue('ENVELOPE_OVERLAP', [a, b], {'area': overlap, 'z_overlap': vertical_overlap})
            elif distance < clearance - eps:
                issue('CLEARANCE', [a, b], {'distance': distance, 'required': clearance})
    # Explicit world-space layout relationships keep image placement from becoming a plan.
    for relation in contract.get('relations', []):
        a, b = relation['assets']
        if a not in polygons or b not in polygons:
            issue('RELATION_UNVERIFIED', [a, b], 'Missing measured footprint.')
            continue
        axis = relation.get('axis', [0, 1])
        length = math.hypot(*axis)
        if length <= eps:
            issue('RELATION_AXIS', [a, b], 'World-space axis must be nonzero.')
            continue
        ca, cb = polygons[a].centroid, polygons[b].centroid
        separation = ((cb.x-ca.x)*axis[0]+(cb.y-ca.y)*axis[1])/length
        if not relation['min']-eps <= separation <= relation['max']+eps:
            issue('WORLD_LAYOUT_RELATION', [a, b], {'measured': separation, 'expected': [relation['min'], relation['max']]})
    result = {k: v for k, v in report.items() if k not in {'geometry', 'findings', 'contract'}}
    result.update({'status': 'FAIL' if findings else 'PASS', 'findings': findings, 'plan': summaries,
                   'layout_method': 'Union of evaluated projected triangles plus conservative per-asset height bands.'})
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--geometry-report', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    try:
        result = audit(json.loads(Path(args.geometry_report).read_text()))
    except Exception as e:
        result = {'status': 'ERROR', 'findings': [{'code': 'LAYOUT_EXCEPTION', 'detail': str(e)}]}
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps({'status': result['status'], 'findings': len(result['findings']), 'report': args.output}))
    raise SystemExit(0 if result['status'] == 'PASS' else 2)
