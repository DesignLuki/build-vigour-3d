"""Reproducible positive/negative regressions. Run with isolated Shapely Python."""
import argparse
import json
from pathlib import Path
import subprocess

from spatial_check_layout import audit


def main():
    p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--output',required=True);p.add_argument('--addons')
    args=p.parse_args();out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True);scripts=Path(__file__).parent
    with (out/'blender.log').open('w') as log:
        subprocess.run([args.blender,'--background','--factory-startup','--python-exit-code','2','--python',str(scripts/'spatial_regression_blender.py'),'--','--output',str(out/'fixtures'),'--render'],stdout=log,stderr=subprocess.STDOUT,check=True)
    results=[];root=out/'fixtures'
    for case in json.loads((root/'index.json').read_text()):
        report=audit(json.loads((root/case['name']/'geometry.json').read_text()))
        (root/case['name']/'report.json').write_text(json.dumps(report,indent=2))
        codes={f['code'] for f in report['findings']}
        passed=report['status']=='PASS' if not case['expected'] else set(case['expected'])<=codes and report['status']=='FAIL'
        results.append({'name':case['name'],'passed':passed,'status':report['status'],'expected':case['expected'],'actual':sorted(codes)})
    idx={c['name']:c for c in json.loads((root/'index.json').read_text())}
    results.append({'name':'terrain_change_invalidates_revision','passed':idx['tower_valid']['revision']!=idx['tower_terrain_changed']['revision']})
    if args.addons:
        with (out/'addons.log').open('w') as log:
            proc=subprocess.run([args.blender,'--background','--factory-startup','--python-exit-code','2','--python',str(scripts/'blender_addon_smoke.py'),'--','--addons',str(Path(args.addons).resolve()),'--output',str(out/'addons')],stdout=log,stderr=subprocess.STDOUT)
        results.append({'name':'addon_generate_save_export_reopen','passed':proc.returncode==0})
    final={'status':'PASS' if all(r['passed'] for r in results) else 'FAIL','tests':results,
           'not_proven':['full scene spatial correctness','reference fidelity','NVIDIA execution']}
    (out/'summary.json').write_text(json.dumps(final,indent=2));print(json.dumps(final,indent=2))
    raise SystemExit(0 if final['status']=='PASS' else 2)


if __name__=='__main__':main()
