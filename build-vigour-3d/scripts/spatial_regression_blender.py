"""Create deterministic adversarial geometry in a disposable Blender process only."""
import argparse
import copy
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from spatial_check_blender import audit


def box(name, loc, size):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    return o


def start(slope=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.data.collections.new('QA'); bpy.context.scene.collection.children.link(c)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children['QA']
    mesh = bpy.data.meshes.new('terrain_mesh')
    mesh.from_pydata([(-60,-40,-60*slope),(60,-40,60*slope),(60,60,60*slope),(-60,60,-60*slope)], [], [(0,1,2,3)])
    o=bpy.data.objects.new('terrain',mesh); c.objects.link(o)
    return {'schema_version':1, 'units':'m','up_axis':'Z','epsilon':.001,'scope_collection':'QA',
            'objects':[{'id':'ground','role':'surface','justification':'Authored topographic support surface.', 'members':['terrain']}],
            'allowed_contacts':[], 'relations':[]}


def solid(doc, sid, objs, anchors, gap=.03):
    doc['objects'].append({'id':sid,'role':'solid','members':[o.name for o in objs],
      'required_anchor_count':len(anchors),'min_clearance':0,
      'support':{'surface':'ground','anchors':anchors,'max_gap':gap,'max_embed':.03,'max_slope_deg':30}})
    for name in {a['member'] for a in anchors}:
        doc['allowed_contacts'].append({'members':[name,'terrain'],'reason':'Foundation touches declared terrain; support samples independently checked.','max_aabb_overlap_volume':1})


def tower():
    d=start(.12); parts=[]; anchors=[]
    for i,(x,y) in enumerate([(-3,-3),(3,-3),(3,3),(-3,3)]):
        foot=box(f'foot_{i}',(x,y,x*.12+.4),(1,1,.8))
        for v in foot.data.vertices:
            if v.co.z<0:v.co.z+=v.co.x*.12
        parts.append(foot); anchors.append({'member':foot.name,'local':[0,0,-.4]})
        lower=x*.12+.8
        parts.append(box(f'leg_{i}',(x,y,(lower+11.5)/2),(.22,.22,11.5-lower)))
    for i,y in enumerate([-3,3]):parts.append(box('beam_x_'+str(i),(0,y,11.5),(6.22,.25,.3)))
    for i,x in enumerate([-3,3]):parts.append(box('beam_y_'+str(i),(x,0,11.5),(.25,6.22,.3)))
    solid(d,'pylon',parts,anchors)
    return d


def schools():
    d=start()
    for i,x in enumerate([-20,0,20]):
        body=box(f'school_{i}',(x,0,5),(14,8,10))
        roof=box(f'roof_{i}',(x,0,10.5),(15,9,1))
        solid(d,f'block_{i}',[body,roof],[{'member':body.name,'local':[a,b,-5]} for a,b in [(-7,-4),(7,-4),(7,4),(-7,4)]])
    return d


def city():
    d=start()
    for name,x,y,h in [('near',-14,0,10),('far',14,36,14)]:
        o=box(name,(x,y,h/2),(8,8,h))
        solid(d,name,[o],[{'member':name,'local':[a,b,-h/2]} for a,b in [(-4,-4),(4,-4),(4,4),(-4,4)]])
    beam=box('bridge_deck',(0,17,9.5),(60,4,1))
    posts=[box('pier_'+str(i),(x,17,4.5),(1,1,9)) for i,x in enumerate([-25,25])]
    solid(d,'bridge',[beam]+posts,[{'member':p.name,'local':[0,0,-4.5]} for p in posts])
    d['relations']=[{'assets':['near','far'],'axis':[0,1],'min':25,'max':50}]
    d['keepouts']=[{'id':'road_clearance','polygon':[[-30,15],[30,15],[30,19],[-30,19]],'z_range':[0,8],'owners':['bridge']}]
    return d

def add_hill_to_ground(location):
    hill=box('hill',location,(4,4,10))
    bpy.ops.object.select_all(action='DESELECT')
    hill.select_set(True);bpy.data.objects['terrain'].select_set(True)
    bpy.context.view_layer.objects.active=bpy.data.objects['terrain']
    bpy.ops.object.join()


def render_views(folder):
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO'; scene.display.shading.color_type='MATERIAL'
    scene.display.shading.background_type='VIEWPORT';scene.display.shading.background_color=(.14,.17,.20)
    scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True
    scene.render.resolution_x=800;scene.render.resolution_y=650;scene.render.resolution_percentage=100
    cam=bpy.data.objects.new('AuditCamera',bpy.data.cameras.new('AuditCamera'));scene.collection.objects.link(cam);scene.camera=cam
    pts=[o.matrix_world@Vector(v) for o in scene.objects if o.type=='MESH' and o.name!='terrain' for v in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));target=(lo+hi)/2
    cam.data.type='ORTHO';cam.data.ortho_scale=max(hi-lo)*1.65;cam.data.clip_end=1000
    views=[('front',(0,-150,50)),('side',(150,0,50)),('back',(0,150,50)),('left',(-150,0,50)),('top',(0,0,200))]
    views += [('orbit_'+str(i),(150*math.cos(i*math.pi/4),150*math.sin(i*math.pi/4),90)) for i in range(8)]
    for name,offset in views:
        cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--render',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    cases=[]
    def record(name, doc, expected, valid_asset=False):
        bpy.context.view_layer.update()
        report=audit(doc);folder=out/name;folder.mkdir(exist_ok=True)
        (folder/'geometry.json').write_text(json.dumps(report))
        (folder/'contract.json').write_text(json.dumps(doc,indent=2))
        cases.append({'name':name,'expected':expected,'geometry_status':report['status'],'geometry_codes':sorted({f['code'] for f in report['findings']}),'revision':report['geometry_revision']})
        if valid_asset:
            if args.render:render_views(folder)
            bpy.ops.wm.save_as_mainfile(filepath=str(folder/'fixture.blend'))
    d=tower();record('tower_valid',d,[],True)
    bpy.data.objects['foot_0'].location.z+=1
    record('tower_one_foot_floating',d,['FLOATING'])
    bpy.data.objects['foot_0'].location.z-=1
    for v in bpy.data.objects['terrain'].data.vertices:v.co.z-=.5
    record('tower_terrain_changed',d,['FLOATING'])
    d=tower();bpy.data.objects['foot_0'].location.x+=200
    record('tower_support_miss',d,['SUPPORT_MISS'])
    d=tower();d['objects'][1]['support']['anchors'][0]['local'][2]+=1
    record('forged_anchor',d,['ANCHOR_OFF_GEOMETRY'])
    d=tower();bpy.data.objects['beam_x_0'].location.z+=4
    record('floating_group_member',d,['DISCONNECTED_ASSET'])
    d=schools();record('schools_valid',d,[],True)
    bpy.data.objects['school_1'].location.x=-10;bpy.data.objects['roof_1'].location.x=-10
    record('schools_glued',d,['INTERSECTION_OR_CONTAINMENT','ENVELOPE_OVERLAP'])
    d=schools();d['allowed_contacts']=[];add_hill_to_ground((45,45,5))
    record('flat_base_on_nonflat_terrain_bounds',d,[])
    d=schools();d['allowed_contacts']=[];add_hill_to_ground((-20,0,5))
    record('terrain_intrudes_inside_building',d,['INTERSECTION_OR_CONTAINMENT'])
    d=schools();bpy.data.objects['roof_1'].scale.x=2
    record('roof_overhang_collision',d,['INTERSECTION_OR_CONTAINMENT','ENVELOPE_OVERLAP'])
    d=schools();o=box('hidden_solid',(-20,0,2),(2,2,4));solid(d,'hidden',[o],[{'member':o.name,'local':[0,0,-2]}])
    record('solid_fully_inside',d,['INTERSECTION_OR_CONTAINMENT'])
    d=schools();box('forgotten',(40,0,3),(2,2,6));record('uncovered_object',d,['UNDECLARED_GEOMETRY'])
    d=schools();d['objects'][1]['support']['surface']='block_1';d['objects'][2]['support']['surface']='block_0'
    record('support_cycle',d,['SUPPORT_CYCLE'])
    d=schools();bpy.data.objects['school_1'].data.polygons[0].select=True
    # Remove one face without relying on edit selection context.
    import bmesh
    bm=bmesh.new();bm.from_mesh(bpy.data.objects['school_1'].data);bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[0]],context='FACES');bm.to_mesh(bpy.data.objects['school_1'].data);bm.free()
    record('open_solid',d,['OPEN_SOLID'])
    d=city();record('city_valid',d,[],True)
    bpy.data.objects['far'].location.y=10;record('city_wrong_depth',d,['WORLD_LAYOUT_RELATION'])
    d=city();bpy.data.objects['near'].location.y=17;record('road_blocked',d,['KEEPOUT_OCCUPIED'])
    d=city();d['objects'][1]['parcel']=[[-15,-2],[-13,-2],[-13,2],[-15,2]]
    record('parcel_overflow',d,['PARCEL_OVERFLOW'])
    d=start();d['objects']=[];record('empty_contract',d,['EMPTY_SCOPE'])
    (out/'index.json').write_text(json.dumps(cases,indent=2))
    print('SPATIAL_REGRESSION_WRITTEN',out)


if __name__=='__main__':main()
