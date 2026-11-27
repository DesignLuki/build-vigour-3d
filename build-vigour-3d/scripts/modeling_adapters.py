"""Narrow, tested Blender operator adapters. Call only in an authorized Blender session."""
import bpy
import bmesh


def close_rectangular_building_base(obj):
    """Building Tools 1.0.13 leaves its four-edge ground footprint open.

    Cap exactly that planar bottom ring. Any other opening is an error rather
    than a request to fill arbitrary doors, windows or modeling defects.
    """
    bm=bmesh.new();bm.from_mesh(obj.data)
    try:
        bottom=min(v.co.z for v in bm.verts)
        edges=[e for e in bm.edges if e.is_boundary]
        before=len(edges)
        if edges:
            if len(edges)!=4 or any(abs(v.co.z-bottom)>.0001 for e in edges for v in e.verts):
                raise RuntimeError('Unexpected building opening; inspect instead of blanket hole filling')
            bmesh.ops.holes_fill(bm,edges=edges,sides=4)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if any(not e.is_manifold for e in bm.edges):raise RuntimeError('Building remains non-manifold')
        bm.to_mesh(obj.data)
        return {'base_boundary_edges_before':before,'non_manifold_edges_after':0,'repair':'One verified planar four-edge ground cap only'}
    finally:bm.free()


def building(name, xy, width, depth, floors=3, floor_height=3, base_z=0, roof_height=2, collection=None):
    """Requires registered pinned Building Tools; dimensions describe approved world plan."""
    target_collection=collection or bpy.context.collection
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    result=bpy.ops.btools.add_floorplan(props={'type':'RECTANGULAR','width':float(width),'length':float(depth)})
    if result!={'FINISHED'}:raise RuntimeError('Floorplan generation failed')
    obj=bpy.context.object;obj.name=name
    if obj.mode!='EDIT':bpy.ops.object.mode_set(mode='EDIT')
    if bpy.ops.btools.add_floors(props={'floor_count':floors,'floor_height':float(floor_height),'add_slab':True})!={'FINISHED'}:
        raise RuntimeError('Floor generation failed')
    bm=bmesh.from_edit_mesh(obj.data);bm.normal_update();top=max(v.co.z for v in bm.verts)
    for f in bm.faces:f.select_set(f.normal.z>.9 and all(abs(v.co.z-top)<.001 for v in f.verts))
    bmesh.update_edit_mesh(obj.data)
    if bpy.ops.btools.add_roof(props={'type':'GABLE','gable_type':'BOX','height':float(roof_height),'outset':.35})!={'FINISHED'}:
        raise RuntimeError('Roof generation failed')
    bpy.ops.object.mode_set(mode='OBJECT')
    repair=close_rectangular_building_base(obj)
    obj.location=(xy[0],xy[1],base_z);obj['generator']='Building Tools 1.0.13 / verified rectangular adapter'
    if obj.name not in target_collection.objects:target_collection.objects.link(obj)
    for current in list(obj.users_collection):
        if current!=target_collection:current.objects.unlink(obj)
    return obj,repair
