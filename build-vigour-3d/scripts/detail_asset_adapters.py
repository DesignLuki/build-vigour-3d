"""Blender-only bounded adapters; imports require registered pinned add-ons.
Static exteriors, static trees and glTF-exportable texture nodes only.
"""
from pathlib import Path
import ast
import bpy
import bmesh


def add_school_openings(obj):
    """Building Tools rectangular walls; windows on upper floors, front ground door.
    Detect wall faces by geometry, not selection leftovers or camera projection.
    """
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='EDIT');bm=bmesh.from_edit_mesh(obj.data);bm.normal_update()
    def tall(f):return max(v.co.z for v in f.verts)-min(v.co.z for v in f.verts)>2.5
    for f in bm.faces:f.select_set(abs(f.normal.z)<.05 and tall(f) and min(v.co.z for v in f.verts)>2)
    selected=sum(f.select for f in bm.faces)
    if not selected:raise RuntimeError('No upper rectangular walls; unsupported building topology')
    bmesh.update_edit_mesh(obj.data)
    result=bpy.ops.btools.add_window(props={'type':'RECTANGULAR','array':{'count':5},
        'size_offset':{'size_width':1.7,'size_height':1.6},'frame_thickness':.10,
        'frame_depth':.08,'window_depth':.18,'fill_type':'NONE'})
    if result!={'FINISHED'}:raise RuntimeError('Window operator failed')
    bm=bmesh.from_edit_mesh(obj.data);bm.normal_update()
    for f in bm.faces:f.select_set(f.normal.y<-.95 and tall(f) and min(v.co.z for v in f.verts)<1)
    if sum(f.select for f in bm.faces)!=1:raise RuntimeError('Expected exactly one front ground-floor wall')
    bmesh.update_edit_mesh(obj.data)
    if bpy.ops.btools.add_door(props={'size_offset':{'size_width':2.4,'size_height':2.7},
        'frame_thickness':.12,'frame_depth':.08,'door_depth':.16,'fill_type':'NONE'})!={'FINISHED'}:
        raise RuntimeError('Door operator failed')
    bpy.ops.object.mode_set(mode='OBJECT')
    bm=bmesh.new();bm.from_mesh(obj.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
    if bad:raise RuntimeError(f'Openings broke building topology: {bad} edges')
    return {'upper_wall_faces':selected,'nonmanifold_edges':bad,'scope':'closed exterior; doors are modeled closed'}


def static_tree(name, xyz, height=7, seed=11, bark=None, leaf=None):
    import sapling_tree_gen
    before=set(bpy.data.objects);bpy.context.scene.cursor.location=(0,0,0)
    preset=Path(sapling_tree_gen.__file__).parent/'presets/small_maple.py'
    props=ast.literal_eval(preset.read_text())
    props.update(seed=seed,scale=height,scaleV=0,branches=(0,60,12,0),
                 bevelRes=1,resU=3,leaves=28,leafScale=.24,useArm=False,armAnim=False,leafAnim=False)
    result=bpy.ops.curve.tree_add(**props)
    if result!={'FINISHED'}:raise RuntimeError('Sapling generation failed')
    created=list(set(bpy.data.objects)-before)
    root=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(root)
    root['semantic_id']=name;root['generator']='Sapling Tree Gen 0.3.7';root['seed']=seed
    # Convert evaluated branches, retain generated leaf geometry; no animated armatures.
    for o in created:
        is_branch=o.type=='CURVE'
        if o.type not in {'CURVE','MESH'}:raise RuntimeError('Unexpected static Sapling output')
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        if is_branch:bpy.ops.object.convert(target='MESH')
        world=o.matrix_world.copy();o.parent=root;o.matrix_world=world
        o.name=name+('_branches' if is_branch else '_leaves')
        o.data.materials.clear()
        mat=bark if is_branch else leaf
        if mat:o.data.materials.append(mat)
        if is_branch:
            for f in o.data.polygons:f.use_smooth=True
    if len(created)!=2:raise RuntimeError('Expected branches and leaves')
    root.location=xyz
    return root,created


def pbr_material(name, directory, files):
    """UV texture node graph supported by glTF. Rough/normal are non-color data."""
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    for channel,socket in [('Diffuse','Base Color'),('Rough','Roughness'),('nor_gl','Normal')]:
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(Path(directory)/files[channel]['path']),check_existing=True)
        t.image.colorspace_settings.name='sRGB' if channel=='Diffuse' else 'Non-Color'
        if channel=='nor_gl':
            normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.35
            l.new(t.outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],p.inputs[socket])
        else:l.new(t.outputs['Color'],p.inputs[socket])
    return m
