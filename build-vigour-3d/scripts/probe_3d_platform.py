"""Capability probe; never installs software or claims unexecuted GPU validation."""
import argparse
import importlib.metadata
import json
import platform
from pathlib import Path
import shutil
import subprocess


def command(args):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=20)
        return {'exit': r.returncode, 'stdout': r.stdout[:5000], 'stderr': r.stderr[:1500]}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'error': str(e)}


def probe(blender=None):
    result = {'system': platform.system(), 'machine': platform.machine(), 'python': platform.python_version(),
              'nvidia_runtime_test': 'NOT_RUN', 'metal_render_test': 'NOT_RUN', 'packages': {}}
    for name in ['shapely', 'numpy', 'torch']:
        try:
            result['packages'][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            result['packages'][name] = None
    nvidia = shutil.which('nvidia-smi')
    result['nvidia_smi'] = command([nvidia, '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader']) if nvidia else {'status': 'UNAVAILABLE'}
    result['blender'] = command([blender, '--version']) if blender else {'status': 'NOT_PROVIDED'}
    result['core_route'] = 'Blender evaluated mesh/BVH + isolated Shapely; GPU-independent.'
    result['trellis2'] = {'status': 'REQUIRES_SEPARATE_SMOKE_TEST', 'official_tested_os': 'Linux',
                         'official_minimum_vram_gb': 24, 'recommended_cuda': '12.4',
                         'source': 'https://github.com/microsoft/TRELLIS.2'}
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--blender')
    p.add_argument('--output', required=True)
    args = p.parse_args()
    path = Path(args.output); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(probe(args.blender), ensure_ascii=False, indent=2))
    print(path)
