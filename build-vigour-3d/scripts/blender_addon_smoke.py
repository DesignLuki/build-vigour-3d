"""Capability test of pinned, previously reviewed Building Tools + ANT packages.

Run in a disposable --factory-startup Blender process; does not install globally.
"""
import argparse
import importlib
import json
from pathlib import Path
import sys
import traceback

import bpy
import bmesh
sys.path.insert(0,str(Path(__file__).parent))
from modeling_adapters import close_rectangular_building_base


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--addons',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(Path(args.addons).resolve()))
    results={'blender':bpy.app.version_string,'tests':{},'scope':'Only tested operations are enabled; not a blanket compatibility claim.'}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        ant=importlib.import_module('antlandscape');ant.register()
        op=bpy.ops.mesh.landscape_add(refresh=True,subdivision_x=40,subdivision_y=40,mesh_size_x=60,mesh_size_y=60,height=5,noise_type='hetero_terrain')
        obj=bpy.context.object
        if op!={'FINISHED'} or obj is None or len(obj.data.polygons)<100:raise RuntimeError('No usable landscape')
        obj.name='ANT_Terrain';obj.location.x=-45
        results['tests']['ant']={'status':'PASS','vertices':len(obj.data.vertices),'polygons':len(obj.data.polygons),'operation':'landscape_add hetero_terrain'}
    except Exception:
        results['tests']['ant']={'status':'FAIL','error':traceback.format_exc()}
    try:
        bt=importlib.import_module('building_tools');bt.register()
        op=bpy.ops.btools.add_floorplan(props={'type':'RECTANGULAR','width':18.,'length':10.})
        if op!={'FINISHED'}:raise RuntimeError('Floorplan failed')
        obj=bpy.context.object;obj.name='BuildingTools_Building'
        if obj.mode!='EDIT':bpy.ops.object.mode_set(mode='EDIT')
        op=bpy.ops.btools.add_floors(props={'floor_count':3,'floor_height':3.,'add_slab':True})
        if op!={'FINISHED'}:raise RuntimeError('Floors failed')
        bm=bmesh.from_edit_mesh(obj.data);bm.normal_update()
        zmax=max(v.co.z for v in bm.verts)
        for f in bm.faces:f.select_set(f.normal.z>.9 and all(abs(v.co.z-zmax)<.001 for v in f.verts))
        bmesh.update_edit_mesh(obj.data)
        op=bpy.ops.btools.add_roof(props={'type':'GABLE','gable_type':'BOX','height':2.,'outset':.35})
        if op!={'FINISHED'}:raise RuntimeError('Roof failed')
        bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
        if len(obj.data.polygons)<20 or obj.dimensions.z<8:raise RuntimeError('Building geometry incomplete')
        repair=close_rectangular_building_base(obj)
        results['tests']['building_tools']={'status':'PASS','polygons':len(obj.data.polygons),'dimensions':list(obj.dimensions),'operations':['rectangular floorplan','three floors with slabs','box gable roof'], 'topology':repair}
    except Exception:
        results['tests']['building_tools']={'status':'FAIL','error':traceback.format_exc()}
        if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    try:
        blend=out/'tool-sample.blend';glb=out/'tool-sample.glb'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        result=bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB')
        if result!={'FINISHED'} or glb.stat().st_size<1000:raise RuntimeError('Export failed')
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        count=sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH')
        if count<100:raise RuntimeError('Reopened asset incomplete')
        results['tests']['save_export_reopen']={'status':'PASS','reopened_polygons':count,'glb_bytes':glb.stat().st_size}
    except Exception:results['tests']['save_export_reopen']={'status':'FAIL','error':traceback.format_exc()}
    results['status']='PASS' if all(t['status']=='PASS' for t in results['tests'].values()) else 'FAIL'
    (out/'report.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print(json.dumps(results))
    if results['status']!='PASS':raise RuntimeError('Addon capability probe failed')


if __name__=='__main__':main()
