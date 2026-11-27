"""Run both geometry and plan gates against a saved .blend, with file fingerprints."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from spatial_check_layout import audit


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--blend',required=True)
    p.add_argument('--contract',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    blend=Path(args.blend).resolve();contract=Path(args.contract).resolve();report=out/'geometry.json'
    before={'blend_sha256':sha(blend),'contract_sha256':sha(contract)}
    if report.exists():report.unlink()  # Never accept a report left by an earlier failed launch.
    script=Path(__file__).parent/'spatial_check_blender.py'
    with (out/'blender.log').open('w') as log:
        process=subprocess.run([args.blender,'--background','--factory-startup',str(blend),'--python-exit-code','2','--python',str(script),'--','--contract',str(contract),'--output',str(report)],stdout=log,stderr=subprocess.STDOUT)
    if report.exists():
        try:result=audit(json.loads(report.read_text()))
        except Exception as e:result={'status':'ERROR','findings':[{'code':'LAYOUT_EXCEPTION','detail':str(e)}]}
    else:result={'status':'ERROR','findings':[{'code':'NO_FRESH_GEOMETRY_REPORT','detail':process.returncode}]}
    if process.returncode!=0 and result['status']=='PASS':
        result['status']='ERROR';result['findings'].append({'code':'BLENDER_PROCESS_FAILED','detail':process.returncode})
    after={'blend_sha256':sha(blend),'contract_sha256':sha(contract)}
    if before!=after:
        result['status']='ERROR';result['findings'].append({'code':'INPUT_CHANGED_DURING_AUDIT'})
    result['input_files']={'blend':str(blend),'contract':str(contract),**after}
    (out/'report.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print(json.dumps({'status':result['status'],'findings':len(result['findings']),'report':str(out/'report.json')}))
    raise SystemExit(0 if result['status']=='PASS' else 2)


if __name__=='__main__':main()
