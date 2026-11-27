"""Install locked helper dependencies under an explicitly chosen project directory."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import urllib.request
import venv
import zipfile


def main():
    p=argparse.ArgumentParser();p.add_argument('--project',required=True)
    p.add_argument('--with-gltf-tools',action='store_true',help='Install locked project-local static glTF preparation libraries')
    args=p.parse_args()
    root=Path(args.project).resolve();root.mkdir(parents=True,exist_ok=True)
    lock=json.loads((Path(__file__).parent.parent/'references/spatial-tools-lock.json').read_text())
    toolroot=root/'tools';download=toolroot/'downloads';download.mkdir(parents=True,exist_ok=True)
    for item in lock['addons']:
        archive=download/(item['id']+'-'+item['version']+'.zip')
        if not archive.exists():
            request=urllib.request.Request(item['url'],headers={'User-Agent':'spatial-skill-tools/1'})
            with urllib.request.urlopen(request,timeout=60) as response:payload=response.read()
            if hashlib.sha256(payload).hexdigest()!=item['sha256']:raise RuntimeError('Archive checksum mismatch: '+item['id'])
            archive.write_bytes(payload)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=item['sha256']:raise RuntimeError('Existing archive checksum mismatch')
        dest=toolroot/'addons'/item['extract_subdir'];dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if not (dest/info.filename).resolve().is_relative_to(dest.resolve()) or stat.S_ISLNK(info.external_attr>>16):
                    raise RuntimeError('Unsafe archive member')
            z.extractall(dest)
    env=toolroot/'venv'
    # Standalone/uv macOS Python relies on its runtime prefix; copying the binary
    # can break stdlib discovery. Match the platform CLI's symlink behavior.
    if not env.exists():venv.EnvBuilder(with_pip=True,symlinks=sys.platform!='win32').create(env)
    python=env/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    probe=subprocess.run([str(python),'-c','import encodings, sys; print(sys.version)'],capture_output=True,text=True)
    if probe.returncode:
        raise RuntimeError('Existing project venv is invalid; preserve/rename it and recreate with a working Python. '+probe.stderr)
    subprocess.run([str(python),'-m','pip','install','--only-binary=:all:',*[k+'=='+v for k,v in lock['python'].items()]],check=True)
    if args.with_gltf_tools:
        import shutil
        npm=shutil.which('npm')
        if not npm:raise RuntimeError('Node.js >=20 and npm required for optional glTF tools')
        node_root=toolroot/'node';node_root.mkdir(exist_ok=True)
        subprocess.run([npm,'install','--prefix',str(node_root),'--save-exact','--ignore-scripts',
                        '--no-audit','--no-fund',*[k+'@'+v for k,v in lock['node']['packages'].items()]],check=True)
    (toolroot/'installed-lock.json').write_text(json.dumps(lock,indent=2))
    print(json.dumps({'python':str(python),'addons':str(toolroot/'addons'),'status':'INSTALLED_NOT_YET_VERIFIED'}))


if __name__=='__main__':main()
