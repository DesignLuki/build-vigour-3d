"""Bounded tree/solar/context-city prototypes with three real LODs.
Caller registers Sapling Tree Gen 0.3.7. Independent local origin, Z-up/metres.
Do not use context towers in place of reference-sensitive hero buildings.
"""
import bpy,math,random
from mathutils import Vector,Matrix
from building_kit import Kit,material
from detail_asset_adapters import static_tree
TREE_PROTOTYPES={}

def build_prototype(kind,variant=0,lod=0):
 if kind not in ['tree','solar','city'] or type(lod)!=int or lod not in [0,1,2] or type(variant)!=int or variant not in ([0] if kind=='solar' else [0,1,2]):raise ValueError('UNSUPPORTED_PROTOTYPE')
 kk=Kit(f'{kind}{variant}_lod{lod}',{'width':12,'depth':12});kk.mats['bark']=material('tree bark',(.16,.09,.05),0,.95);kk.mats['leaf']=material('foliage',(.12,.24,.06),0,.88)
 if kind=='tree':
  H=7+variant*.6
  if variant not in TREE_PROTOTYPES:
   tr,trees=static_tree('native_tree_'+str(variant),(0,0,0),H,11+variant*10,kk.mats['bark'],kk.mats['leaf'])
   stored={}
   for ob in trees:
    role='branches' if ob.name.endswith('_branches') else 'leaves'
    stored[role]=ob.data.copy()
    bpy.data.objects.remove(ob,do_unlink=True)
   bpy.data.objects.remove(tr,do_unlink=True);TREE_PROTOTYPES[variant]=stored
  source=TREE_PROTOTYPES[variant]
  for role,mesh in source.items():
   if role=='leaves' and lod==2:continue
   use=mesh
   if role=='branches' and lod>0:
    temp=bpy.data.objects.new('decimation_proxy',mesh.copy());bpy.context.scene.collection.objects.link(temp)
    mod=temp.modifiers.new('branch interior simplification','DECIMATE');mod.ratio=.32 if lod==1 else .16
    dg=bpy.context.evaluated_depsgraph_get();ev=temp.evaluated_get(dg);use=bpy.data.meshes.new_from_object(ev)
    bpy.data.objects.remove(temp,do_unlink=True)
   kk.mesh(role,'bark' if role=='branches' else 'leaf',[tuple(v.co) for v in use.vertices],[tuple(f.vertices) for f in use.polygons])
  if lod==2:
   # Approximate far canopy from the actual leaf distribution, not unrelated spheres.
   leaves=source['leaves'];groups={}
   zmin=min(v.co.z for v in leaves.vertices);zmax=max(v.co.z for v in leaves.vertices)
   for v in leaves.vertices:
    layer=min(2,int((v.co.z-zmin)/(zmax-zmin)*3));sector=int((math.atan2(v.co.y,v.co.x)+math.pi)/(2*math.pi)*6)%6
    groups.setdefault((layer,sector),[]).append(v.co.copy())
   for group in groups.values():
    lo=Vector([min(v[j] for v in group) for j in range(3)]);hi=Vector([max(v[j] for v in group) for j in range(3)]);center=(lo+hi)/2;extent=(hi-lo)/2
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);ob=bpy.context.object
    kk.mesh('far_canopy','leaf',[tuple(center+Vector([v.co[j]*extent[j] for j in range(3)])) for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons]);bpy.data.objects.remove(ob,do_unlink=True)
 elif kind=='solar':
  angle=math.radians(16);T=Matrix.Translation(Vector((0,0,1.25)))@Matrix.Rotation(angle,4,'X')
  kk.box('panel_frame','metal',(0,0,0),(4.8,2.8,.10),T);kk.box('cell_surface','blue',(0,0,.058),(4.65,2.65,.014),T)
  for x in [-1.7,1.7]:
   for y in [-.85,.85]:
    top=1.25+y*math.tan(angle)-.05/math.cos(angle)-.12;kk.box('support_posts','metal',(x,y,top/2),(.10,.10,top));kk.box('footings','stone',(x,y,.05),(.42,.42,.10))
  for y in [-.85,.85]:
   top=1.25+y*math.tan(angle)-.05/math.cos(angle);kk.box('support_rails','metal',(0,y,top-.06),(3.8,.10,.12))
  if lod<2:
   for i in range(1,8 if lod==0 else 4):
    x=-2.325+i*4.65/(8 if lod==0 else 4);kk.box('cell_divisions','white',(x,0,.067),(.012,2.65,.008),T)
  if lod==0:
   for j in [-.65,0,.65]:kk.box('cell_divisions','white',(0,j,.067),(4.65,.012,.008),T)
 else:
  w,d,H=11,10,20+variant*9
  kk.box('tower_mass','stone',(0,0,H/2),(w,d,H));kk.box('setback_crown','white',(0,0,H+1),(w-2,d-2,2))
  # Signature facade panels and vertical corner piers kept in every LOD.
  for sign in [-1,1]:
   kk.box('glazing_bands','glass',(0,sign*(d/2+.03),H/2),(w-1,.05,H-1))
   kk.box('side_glazing','glass',(sign*(w/2+.03),0,H/2),(.05,d-1,H-1))
   for x in [-w/2+.25,w/2-.25]:kk.box('corner_fins','white',(x,sign*(d/2+.16),H/2),(.25,.35,H))
  if lod<2:
   for level in range(1,math.ceil(H/3)):
    for sign in [-1,1]:kk.box('floor_bands','white',(0,sign*(d/2+.10),level*3),(w,.14,.12))
  if lod==0:
   for x in [-3,-1,1,3]:
    for sign in [-1,1]:kk.box('fine_mullions','metal',(x,sign*(d/2+.09),H/2),(.07,.12,H))
  kk.box('entry_identity','frame',(0,-d/2-.10,1.5),(2.4,.10,3))
 rr,oo,inf=kk.finish()
 for ob in oo:
  if kind=='tree':
   for poly in ob.data.polygons:poly.use_smooth=ob.get('component')!='leaves'
   ob.data.materials[0].use_backface_culling=False
  for mod in list(ob.modifiers):ob.modifiers.remove(mod)
 return rr,oo,inf
