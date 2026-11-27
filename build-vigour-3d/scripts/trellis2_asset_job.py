"""Optional local Linux/NVIDIA single-asset adapter; actual GPU run unverified.

Requires separately installed official TRELLIS.2 and local weights. No uploads,
weight downloads, package installs, GPU rental or silent CPU fallback.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform


def main():
    p=argparse.ArgumentParser();p.add_argument('--job',required=True);args=p.parse_args()
    job=json.loads(Path(args.job).read_text());out=Path(job['output_dir']).resolve();out.mkdir(parents=True,exist_ok=True)
    try:
        if platform.system()!='Linux':raise RuntimeError('Official tested backend is Linux/NVIDIA; use the Mac procedural route on this host.')
        os.environ['HF_HUB_OFFLINE']='1'
        os.environ['TRANSFORMERS_OFFLINE']='1'
        import torch
        def offline_download(*args,**kwargs):
            raise RuntimeError('Provision all auxiliary checkpoints in the model environment before running this offline job')
        torch.hub.download_url_to_file=offline_download
        if not torch.cuda.is_available():raise RuntimeError('CUDA GPU unavailable')
        if torch.cuda.get_device_properties(0).total_memory<23.5*1024**3:raise RuntimeError('Official minimum is a 24GB-class NVIDIA GPU')
        image=Path(job['image_path']).resolve();weights=Path(job['weights_path']).resolve()
        if not image.is_file() or not weights.is_dir():raise RuntimeError('Provide a local image and locally provisioned official weights')
        from PIL import Image
        from trellis2.pipelines import Trellis2ImageTo3DPipeline
        import o_voxel
        pipeline=Trellis2ImageTo3DPipeline.from_pretrained(str(weights));pipeline.cuda()
        mesh=pipeline.run(Image.open(image),seed=int(job.get('seed',0)))[0]
        mesh.simplify(16777216)
        glb=o_voxel.postprocess.to_glb(vertices=mesh.vertices,faces=mesh.faces,attr_volume=mesh.attrs,coords=mesh.coords,
            attr_layout=mesh.layout,voxel_size=mesh.voxel_size,aabb=[[-.5,-.5,-.5],[.5,.5,.5]],
            decimation_target=int(job.get('max_triangles',100000)),texture_size=int(job.get('texture_size',2048)),
            remesh=True,remesh_band=1,remesh_project=0,verbose=True)
        path=out/'generated-asset.glb';glb.export(str(path))
        report={'status':'GENERATED_PENDING_SPATIAL_AND_VISUAL_REVIEW','asset':str(path),'asset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'input_sha256':hashlib.sha256(image.read_bytes()).hexdigest(),'gpu':torch.cuda.get_device_name(0),
                'normalization':'Generator normalized bounds; explicit world-scale assignment required before placement.',
                'source':'https://github.com/microsoft/TRELLIS.2','job':job}
    except Exception as e:
        report={'status':'UNAVAILABLE_OR_FAILED','error':str(e),'job':job}
    (out/'generation-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
    raise SystemExit(0 if report['status'].startswith('GENERATED_') else 2)


if __name__=='__main__':main()
