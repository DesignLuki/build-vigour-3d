"""Download explicitly selected CC0 texture channels/HDRI into a project directory.
Powered by Poly Haven — https://polyhaven.com / live API terms apply.
No model/reference uploads. Never chooses a bulk asset collection.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.request
from urllib.parse import urlparse

USER_AGENT = 'build-vigour-3d/1.0.0 (Poly-Haven asset adapter)'


def get(url, limit):
    if urlparse(url).scheme != 'https' or urlparse(url).hostname not in {'api.polyhaven.com', 'dl.polyhaven.org'}:
        raise ValueError('Unexpected asset provider URL')
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': USER_AGENT}), timeout=60) as r:
        if urlparse(r.url).hostname not in {'api.polyhaven.com', 'dl.polyhaven.org'}:
            raise ValueError('Unexpected asset redirect')
        b = r.read(limit+1)
    if len(b) > limit: raise ValueError('Explicit download size limit exceeded')
    return b


def fetch(asset, channels, resolution, output):
    if not re.fullmatch(r'[a-z0-9_]+', asset): raise ValueError('Invalid asset ID')
    root=Path(output).resolve(); root.mkdir(parents=True,exist_ok=True)
    meta=json.loads(get('https://api.polyhaven.com/files/'+asset, 2_000_000))
    manifest={'asset':asset,'source':'https://polyhaven.com/a/'+asset,'license':'CC0-1.0',
              'credit':'Powered by Poly Haven','resolution':resolution,'files':{}}
    for channel in channels:
        ext='hdr' if channel=='hdri' else 'jpg'
        info=meta[channel][resolution][ext]
        if info['size'] > 30_000_000: raise ValueError('Asset too large for bounded fetch')
        payload=get(info['url'],30_000_000)
        if len(payload)!=info['size'] or hashlib.md5(payload).hexdigest()!=info['md5']:
            raise ValueError('Provider asset checksum mismatch')
        filename=f'{asset}_{channel}_{resolution}.{ext}'
        (root/filename).write_bytes(payload)
        manifest['files'][channel]={'path':filename,'url':info['url'],'bytes':len(payload),
                                  'sha256':hashlib.sha256(payload).hexdigest()}
    (root/(asset+'-manifest.json')).write_text(json.dumps(manifest,indent=2))
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('asset');p.add_argument('--channels',nargs='+',required=True)
    p.add_argument('--resolution',choices=['1k','2k','4k'],default='1k');p.add_argument('--output',required=True)
    a=p.parse_args();print(json.dumps(fetch(a.asset,a.channels,a.resolution,a.output),indent=2))
