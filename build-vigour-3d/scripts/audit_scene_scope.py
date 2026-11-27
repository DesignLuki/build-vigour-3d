"""Audit reference inventory bindings and explicitly flat circulation from measured geometry.

Run after audit_spatial_scene. This is a presence/plan gate, never a likeness score.
Requirements must be authored from the reference BEFORE deriving a model inventory.
"""
import argparse
import hashlib
import json
from pathlib import Path
from shapely import Polygon, union_all


def audit(geometry_report, requirements):
    findings=[]; rows=[]; footprints={}; z_ranges={}; networks=[]
    def issue(code, objects, detail): findings.append({'code':code,'objects':objects,'detail':detail})
    if geometry_report.get('status') not in {'PASS','FAIL'} or not geometry_report.get('geometry_revision'):
        return {'status':'ERROR','findings':[{'code':'INVALID_GEOMETRY_REPORT'}]}
    if not requirements.get('requirements') or not requirements.get('reference_sha256'):
        return {'status':'ERROR','findings':[{'code':'EMPTY_REFERENCE_REQUIREMENTS'}]}
    specs={s['id']:s for s in geometry_report['contract']['objects']}
    measured=geometry_report['geometry']; eps=geometry_report['contract'].get('epsilon',.001)
    if len({r['id'] for r in requirements['requirements']})!=len(requirements['requirements']):
        issue('DUPLICATE_REQUIREMENT_ID',[],'Reference IDs must be unique.')
    for req in requirements['requirements']:
        ids=req.get('assets',[]); missing=[]
        if len(ids)!=len(set(ids)): issue('DUPLICATE_ASSET_BINDING',[req['id']],ids)
        for sid in ids:
            spec=specs.get(sid)
            if not spec or not spec.get('members') or any(not measured.get(n,{}).get('triangles') for n in spec['members']): missing.append(sid)
        present=len(set(ids)-set(missing)); minimum=req.get('min_count',1)
        if not isinstance(minimum,int) or isinstance(minimum,bool) or minimum<1:
            issue('INVALID_REQUIREMENT_COUNT',[req['id']],minimum)
        elif present<minimum or missing:
            issue('REFERENCE_ASSET_MISSING',[req['id']],{'present':present,'minimum':minimum,'missing':missing})
        if not req.get('observed_feature'): issue('MISSING_REFERENCE_OBSERVATION',[req['id']],'Document visible evidence independently of model names.')
        rows.append({'id':req['id'],'present_assets':present,'required_assets':minimum,'observed_feature':req.get('observed_feature')})

    def footprint(sid):
        if sid in footprints:return footprints[sid]
        if sid not in specs:return None
        parts=[]; zs=[]
        for name in specs[sid]['members']:
            g=measured.get(name)
            if not g:return None
            zs.extend([g['min'][2],g['max'][2]])
            for tri in g['triangles']:
                p=Polygon([(v[0],v[1]) for v in tri])
                if p.area>eps*eps:parts.append(p)
        if not parts:return None
        p=union_all(parts)
        if not p.is_valid:return None
        footprints[sid]=p;z_ranges[sid]=(min(zs),max(zs));return p

    for network in requirements.get('flat_circulation',[]):
        ids=network['assets']; tolerance=network.get('join_tolerance',.01); max_step=network.get('max_step',.1)
        if not ids or tolerance<0 or max_step<0:
            issue('INVALID_ROAD_NETWORK',[network['id']],'Empty or invalid tolerances.');continue
        valid=[]
        for sid in ids:
            p=footprint(sid)
            if p is None:issue('ROAD_UNVERIFIED',[sid],'No measured road footprint.');continue
            lo,hi=z_ranges[sid]
            if hi-lo>max_step:
                issue('NONPLANAR_ROAD_UNVERIFIED',[sid],'Use a 3D port/grade audit for ramps/bridges; plan overlap cannot certify a connection.');continue
            # Disconnected pieces within one semantic road cannot masquerade as a connected network.
            if p.buffer(eps).geom_type!='Polygon':
                issue('ROAD_INTERNAL_DISCONNECTION',[sid],'Actual pavement has separated components.');continue
            valid.append(sid)
        adjacency={sid:set() for sid in valid}; pairs=[]
        for i,a in enumerate(valid):
            for b in valid[i+1:]:
                distance=footprints[a].distance(footprints[b])
                # Conservative only: global level gap is meaningful for flat road finishes.
                level_gap=max(abs(z_ranges[a][0]-z_ranges[b][1]),abs(z_ranges[b][0]-z_ranges[a][1]))
                pairs.append({'assets':[a,b],'gap_xy':distance,'level_gap':level_gap})
                if distance<=tolerance and level_gap<=max_step:adjacency[a].add(b);adjacency[b].add(a)
        components=[];remaining=set(valid)
        while remaining:
            reached=set();queue=[next(iter(remaining))]
            while queue:
                sid=queue.pop()
                if sid in reached:continue
                reached.add(sid);queue.extend(adjacency[sid]-reached)
            remaining-=reached;components.append(sorted(reached))
        if len(valid)!=len(ids) or len(components)!=1:
            issue('ROAD_NETWORK_DISCONNECTED',[network['id']],{'components':components,'unverified':sorted(set(ids)-set(valid))})
        networks.append({'id':network['id'],'components':components,'pairs':pairs})
    return {'status':'FAIL' if findings else 'PASS','geometry_revision':geometry_report['geometry_revision'],
            'reference_sha256':requirements['reference_sha256'],'findings':findings,'coverage':rows,'flat_circulation':networks,
            'scope':'Presence bindings and explicitly flat road topology only. Does not validate shape identity, road width/turning/access, high bridges, material/light, or reference fidelity.'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--geometry',required=True);p.add_argument('--requirements',required=True);p.add_argument('--reference',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    paths={k:Path(getattr(args,k)) for k in ['geometry','requirements','reference']}
    hashes={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
    req=json.loads(paths['requirements'].read_text())
    if req.get('reference_sha256')!=hashes['reference']:
        result={'status':'ERROR','findings':[{'code':'REFERENCE_HASH_MISMATCH'}]}
    else:result=audit(json.loads(paths['geometry'].read_text()),req)
    result['input_hashes']=hashes
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print(json.dumps({'status':result['status'],'findings':len(result['findings']),'report':str(out)}));raise SystemExit(0 if result['status']=='PASS' else 2)

if __name__=='__main__':main()
