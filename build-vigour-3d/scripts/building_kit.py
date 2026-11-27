"""Bounded exterior building kit. Metres, Z-up, front=-Y. No scene reset.
Archimesh 1.2.5 supplies a tested three-pane window; other components are explicit geometry.
"""
import bpy,bmesh,math,json
from mathutils import Vector,Matrix
from collections import Counter,defaultdict

DEFAULTS={
 'office':dict(width=25.,depth=18.,floors=8,floor_height=3.6,bays=8),
 'school':dict(width=36.,depth=13.,floors=3,floor_height=3.6,bays=11),
 'factory':dict(width=30.,depth=25.,floors=1,floor_height=7.,bays=6),
 'residential':dict(width=24.,depth=15.,floors=6,floor_height=3.1,bays=7)}

def validated(kind,config=None):
 if kind not in DEFAULTS:raise ValueError('Unknown archetype')
 c=DEFAULTS[kind]|(config or {})
 if set(c)!=set(DEFAULTS[kind]):raise ValueError('Unsupported parameter')
 if type(c['floors'])!=int or type(c['bays'])!=int:raise ValueError('floors/bays must be integers')
 if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in c.values()):raise ValueError('Non-finite parameter')
 w,d,f,h,n=[c[k] for k in ['width','depth','floors','floor_height','bays']]
 if not 16<=w<=60 or not 10<=d<=36 or not 3<=n<=16 or not 2.7<=w/n<=6:raise ValueError('Footprint / bay size outside verified range')
 if kind=='factory':
  if f!=1 or not 6<=h<=10:raise ValueError('Factory is a single-storey exterior')
 elif not 2<=f<=12 or not 3<=h<=4.2:raise ValueError('Floor range exceeded')
 return c

def material(name,c,metal=0,rough=.55):
 m=bpy.data.materials.get('BK_'+name)
 if m:return m
 m=bpy.data.materials.new('BK_'+name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=next(v for v in m.node_tree.nodes if v.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
 return m

def palette():
 return {'stone':material('porcelain limestone',(.65,.66,.63),0,.62),
 'white':material('offwhite powder coating',(.79,.82,.81),.15,.38),
 'frame':material('anodised graphite',(.075,.105,.12),.65,.29),
 'glass':material('blue solar glazing',(.046,.135,.19),.65,.17),
 'glass2':material('soft reflective glazing',(.095,.21,.25),.48,.22),
 'spandrel':material('opaque blue spandrel',(.045,.071,.088),.3,.38),
 'dark':material('shadow recess',(.027,.037,.042),.1,.8),
 'roof':material('roof membrane',(.13,.17,.18),.15,.65),
 'metal':material('zinc flashings',(.34,.41,.44),.72,.32),
 'terracotta':material('muted clay panels',(.38,.20,.15),0,.75),
 'brick':material('warm brick',(.43,.32,.23),0,.77),
 'blue':material('standing seam blue steel',(.085,.20,.28),.52,.35),
 'wood':material('bronze privacy fins',(.32,.20,.105),.2,.5),
 'green':material('roof planting',(.13,.22,.075),0,.95)}

class Kit:
 def __init__(self,kind,c):
  self.kind=kind;self.c=c;self.mats=palette();self.batches={};self.counts=Counter();self.openings=[];self.details=[]
  self.root=bpy.data.objects.new(kind,None);bpy.context.scene.collection.objects.link(self.root)
  self.root['archetype']=kind;self.root['config']=json.dumps(c);self.root['front']='-Y';self.root['units']='metres';self.root['exterior_only']=True
 def mesh(self,tag,mat,vs,fs,transform=None):
  if transform:vs=[tuple(transform@Vector(v)) for v in vs]
  a=self.batches.setdefault((tag,mat),[[],[]]);i=len(a[0]);a[0].extend(vs);a[1].extend([tuple(i+x for x in f) for f in fs]);self.counts[tag]+=1
 def box(self,tag,mat,pos,size,T=None):
  if min(size)<=0:raise ValueError((tag,'nonpositive geometry',size))
  x,y,z=pos;a,b,c=[v/2 for v in size]
  vs=[(x+u*a,y+v*b,z+t*c) for u,v,t in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
  self.mesh(tag,mat,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],T)
 def beam(self,tag,mat,a,b,width,depth=None):
  a,b=Vector(a),Vector(b);delta=b-a
  T=Matrix.Translation((a+b)/2)@delta.to_track_quat('Z','Y').to_matrix().to_4x4()
  self.box(tag,mat,(0,0,0),(width,depth or width,delta.length),T)
 def tube(self,tag,mat,pos,r,h,segments=16):
  vs=[(pos[0]+r*math.cos(t*math.tau/segments),pos[1]+r*math.sin(t*math.tau/segments),pos[2]+z*h/2) for z in [-1,1] for t in range(segments)]
  fs=[tuple(reversed(range(segments))),tuple(range(segments,2*segments))]+[(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
  self.mesh(tag,mat,vs,fs)
 def face_transform(self,side):
  w,d=self.c['width'],self.c['depth']
  x,y,a={'front':(0,-d/2,0),'right':(w/2,0,math.pi/2),'rear':(0,d/2,math.pi),'left':(-w/2,0,-math.pi/2)}[side]
  return Matrix.Translation(Vector((x,y,0)))@Matrix.Rotation(a,4,'Z')
 def window(self,side,u,z,width,height,door=False):
  T=self.face_transform(side)
  # Finishes are recessed 12 cm behind the external face of a 30 cm wall.
  if door:
   for x in [-width/2,width/2]:self.box('entry_frames','frame',(u+x,.14,z+height/2),(.065,.11,height),T)
   for v in [0,height,height*.78]:self.box('entry_frames','frame',(u,.14,z+v),(width,.11,.065),T)
   self.box('entry_frames','frame',(u,.14,z+height/2),(.05,.11,height),T)
   self.box('entry_glass','glass',(u,.17,z+height/2),(width-.07,.035,height-.06),T)
   for x in [-.12,.12]:self.box('door_handles','metal',(u+x,.045,z+1.05),(.025,.07,.35),T)
  else:
   proto=window_proto()
   M=T@Matrix.Translation(Vector((u,.14,z)))@Matrix.Diagonal((width/1.8,1,height/1.6,1))
   vm=[tuple(M@v.co) for v in proto.vertices]
   for idx,mat in enumerate(['white','frame','glass','stone']):
    self.mesh('window_'+['frames','sashes','glazing','sills'][idx],mat,vm,[tuple(f.vertices) for f in proto.polygons if f.material_index==idx])
  self.openings.append(dict(side=side,u=u,z=z,width=width,height=height,door=door))
 def walls(self,window_width=2.2,window_height=1.65):
  w,d=self.c['width'],self.c['depth'];fh=self.c['floor_height'];nf=self.c['floors'];wallmat='stone' if self.kind!='residential' else 'white'
  for side in ['front','right','rear','left']:
   length=w if side in ('front','rear') else d-.6
   bays=self.c['bays'] if side in ('front','rear') else max(2,round(length/3.5))
   bw=length/bays;ww=min(window_width,bw-.7);T=self.face_transform(side)
   for f in range(nf):
    base=f*fh
    for b in range(bays):
     u=-length/2+(b+.5)*bw;door=(side=='front' and b==bays//2 and f==0) or (self.kind=='residential' and side in ('front','rear') and f>0 and b%2==0)
     sill=.04 if door else .88;wh=fh-.42 if door else window_height
     if sill:self.box('pier_spandrel',wallmat,(u,.15,base+sill/2),(bw,.3,sill),T)
     top=fh-sill-wh
     self.box('pier_spandrel',wallmat,(u,.15,base+sill+wh+top/2),(bw,.3,top),T)
     for s in [-1,1]:self.box('pier_spandrel',wallmat,(u+s*(ww/2+(bw-ww)/4),.15,base+sill+wh/2),((bw-ww)/2,.3,wh),T)
     self.window(side,u,base+sill,ww,wh,door)
     # Deep reveal edge at lintel; no opaque wall behind the opening.
     if not door:self.box('lintels', 'stone',(u,-.018,base+sill+wh+.055),(ww+.14,.37,.11),T)
    self.box('floor_courses','stone',(0,.13,base+.13),(length+.06,.37,.18),T)
  # Slabs, interior dark core and ceilings provide coherent depth, not empty see-through cubes.
  for f in range(nf+1):self.box('floor_slabs','stone',(0,0,f*fh+.07),(w-.6,d-.6,.14))
  self.box('interior_core','dark',(0,0,nf*fh/2),(w*.42,d*.4,nf*fh-.14))
 def parapet(self,w,d,z):
  for s in [-1,1]:
   self.box('parapets','stone',(0,s*(d/2-.12),z+.4),(w,.24,.8))
   self.box('copings','metal',(0,s*(d/2-.12),z+.82),(w+.05,.34,.06))
   self.box('parapets','stone',(s*(w/2-.12),0,z+.4),(.24,d-.48,.8))
   self.box('copings','metal',(s*(w/2-.12),0,z+.82),(.34,d-.3,.06))
 def equipment(self,x,y,z,s=1):
  # All legs bear on the specified roof surface; unit case bears on legs.
  for a in [-.8,.8]:
   for b in [-.4,.4]:self.box('plant_feet','metal',(x+a*s,y+b*s,z+.12*s),(.12*s,.12*s,.24*s))
  self.box('hvac_cases','metal',(x,y,z+.67*s),(2*s,1.2*s,.86*s))
  for a in [-.48,.48]:
   self.tube('fan_housings','frame',(x+a*s,y,z+1.14*s),.36*s,.12*s)
   for i in range(7):
    xx=(i-3)*.085*s;ln=2*math.sqrt(max(0,(.30*s)**2-xx**2))
    self.box('fan_grilles','metal',(x+a*s+xx,y,z+1.21*s),(.014*s,max(.02,ln),.017*s))
  for i in range(6):self.box('hvac_louvres','frame',(x,y-.607*s,z+(.38+i*.09)*s),(1.7*s,.026*s,.024*s))
 def canopy(self,x,y,z,width,depth=2.4):
  self.box('entrance_canopy','white',(x,y-depth/2,z),(width,depth,.18))
  for a in [-1,1]:self.box('canopy_posts','frame',(x+a*(width/2-.3),y-depth+.25,z/2),(.11,.11,z))
  self.box('entrance_paving','stone',(x,y-depth/2,.04),(width+.7,depth+.5,.08))
 def finish(self):
  objs=[]
  for (tag,mat),(vs,fs) in self.batches.items():
   if not fs:continue
   used=sorted({i for face in fs for i in face});remap={old:i for i,old in enumerate(used)}
   me=bpy.data.meshes.new(self.kind+'_'+tag);me.from_pydata([vs[i] for i in used],[],[tuple(remap[i] for i in face) for face in fs]);me.update()
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
   o=bpy.data.objects.new(self.kind+'_'+tag+'_'+mat,me);bpy.context.scene.collection.objects.link(o);o.parent=self.root;o.data.materials.append(self.mats[mat]);o['component']=tag;o['material_role']=mat;o['building_id']=self.kind
   # Small edge breaks, not a global rounded silhouette. Windows retain native mouldings.
   if not tag.startswith('window') and mat not in ['glass','glass2','dark'] and tag not in {'balcony_pickets','fan_grilles','hvac_louvres','roof_seams','standing_seams','shutter_ribs','wall_corrugation','vent_slats'}:
    bevel=o.modifiers.new('manufactured edge 10mm','BEVEL');bevel.width=.01;bevel.segments=2;bevel.limit_method='ANGLE'
   objs.append(o)
  self.root['feature_counts']=json.dumps(dict(self.counts));self.root['window_openings']=len(self.openings)
  return self.root,objs,dict(config=self.c,features=dict(self.counts),openings=self.openings)

_PROTO=None
def window_proto():
 global _PROTO
 if _PROTO is not None:return _PROTO
 import archimesh
 try:bpy.ops.mesh.archimesh_winpanel.get_rna_type()
 except (KeyError,RuntimeError,AttributeError):archimesh.register()
 before=set(bpy.data.objects);bpy.ops.mesh.archimesh_winpanel()
 candidates=[o for o in set(bpy.data.objects)-before if hasattr(o,'WindowPanelGenerator') and len(o.WindowPanelGenerator)]
 if len(candidates)!=1:raise RuntimeError('Archimesh did not produce one window')
 o=candidates[0];o.WindowPanelGenerator[0].prs='4'
 if len(o.data.vertices)!=144 or len(o.data.polygons)!=108:raise RuntimeError('Unverified Archimesh topology')
 _PROTO=o.data.copy()
 for x in set(bpy.data.objects)-before:bpy.data.objects.remove(x,do_unlink=True)
 return _PROTO

def office(k):
 w,d,f,fh=k.c['width'],k.c['depth'],k.c['floors'],k.c['floor_height'];h=f*fh
 # The lower two floors form a podium; upper floors step back 1.2 m on all sides.
 podium=min(2,f);inset=1.2 if f>2 else 0;tw,td=w-2*inset,d-2*inset
 for start,end,sw,sd in [(0,podium,w,d),(podium,f,tw,td)]:
  if start==end:continue
  k.c['width'],k.c['depth']=sw,sd
  for side in ['front','right','rear','left']:
   L=sw if side in ['front','rear'] else sd;n=k.c['bays'] if side in ['front','rear'] else max(3,round(L/3));bw=L/n;T=k.face_transform(side)
   for level in range(start,end):
    z=level*fh
    for j in range(n):
     x=-L/2+(j+.5)*bw
     if side=='front' and level==0 and abs(x)<bw*.75:continue
     k.box('curtain_glass','glass' if (j+level)%4 else 'glass2',(x,.13,z+fh*.53),(bw-.085,.055,fh-.72),T)
     k.box('spandrel_panels','spandrel',(x,.10,z+.29),(bw-.08,.11,.58),T)
     k.box('transoms','frame',(x,.035,z+fh-.06),(bw,.13,.075),T)
    k.box('floor_edge_covers','white',(0,-.07,z+.06),(L,.26,.12),T)
   for j in range(n+1):k.box('vertical_fins','white',(-L/2+j*bw,-.11,(start+end)*fh/2),(.095,.39,(end-start)*fh),T)
   for j in range(n):k.box('secondary_mullions','frame',(-L/2+(j+.5)*bw,.025,(start+end)*fh/2),(.052,.16,(end-start)*fh),T)
  for level in range(start,end+1):
   if start and level==start:continue
   k.box('floor_slabs','stone',(0,0,level*fh+.10),(sw-.3,sd-.3,.20))
 k.c['width'],k.c['depth']=w,d
 if inset:
  for side in [-1,1]:
   k.box('podium_terrace_planters','stone',(side*(w/2-.6),0,podium*fh+.37),(.72,d-.6,.54))
   k.box('podium_planting','green',(side*(w/2-.6),0,podium*fh+.65),(.57,d-.8,.07))
  k.box('podium_terrace','stone',(0,0,podium*fh+.13),(w+.2,d+.2,.2))
 k.box('interior_core','dark',(0,0,h/2),(tw*.40,td*.38,h))
 k.window('front',0,.04,w/k.c['bays']*(2 if k.c['bays']%2==0 else 1)-.1,fh-.12,True)
 # A stone-framed double-height portal gives a readable entrance.
 ew=min(8,w*.35);ez=fh*1.7
 for s in [-1,1]:k.box('portal_piers','stone',(s*(ew/2+.3),-d/2-.7,ez/2),(.6,1.7,ez))
 k.box('portal_lintel','stone',(0,-d/2-.7,ez),(ew+1.2,1.7,.52))
 # Front curtain retained above ground; central exterior vestibule attaches to it.
 k.box('vestibule_roof','metal',(0,-d/2-1.15,3.25),(ew-.1,2.3,.14))
 for s in [-1,1]:k.box('vestibule_returns','glass',(s*(ew/2-.08),-d/2-1.1,1.6),(.05,2.2,3.2))
 oldd=k.c['depth'];k.c['depth']=d+4.4;k.window('front',0,.04,ew-.2,3.08,True);k.c['depth']=oldd
 k.canopy(0,-d/2-2.2,3.4,ew+1,2.2)
 w,d=tw,td
 k.box('roof_membrane','roof',(0,0,h+.20),(w-.48,d-.48,.2));k.parapet(w,d,h+.3)
 k.box('plant_screen','spandrel',(0,1,h+1.5),(w*.46,d*.4,2.4))
 for side in [-1,1]:
  for i in range(11):k.box('screen_louvres','metal',(0,1+side*d*.202,h+.48+i*.19),(w*.46+.1,.05,.065))
 pw=w*.46
 for x in [-pw*.3,0,pw*.3]:k.equipment(x,1,h+2.7,min(1,pw/9))
 # Perimeter roof maintenance rail / fins remain supported by roof.
 for x in [-w/2+.35,w/2-.35]:
  k.box('roof_crown','white',(x,0,h+1.9),(.18,d, .18))
  for y in [-d/2+.3,0,d/2-.3]:k.box('roof_crown_posts','white',(x,y,h+1.0),(.18,.18,1.8))

def school(k):
 w,d,f,fh=k.c['width'],k.c['depth'],k.c['floors'],k.c['floor_height'];h=f*fh
 k.walls(2.4,1.85)
 # Attached end stair core, split landings visible through glazed front strips.
 x=w/2-2.0
 for level in range(f):
  z=level*fh
  k.box('circulation_glass','glass',(x,-d/2-.5,z+fh/2),(3.3,.06,fh-.1))
  for s in [-1,1]:k.box('circulation_piers','brick',(x+s*1.72,-d/2-.24,z+fh/2),(.22,.64,fh))
  k.box('circulation_bands','stone',(x,-d/2-.22,z+.12),(3.45,.70,.2))
  for i in range(12):k.box('external_shading','white',(-w/2+(i+.5)*w/12,-d/2-.4,z+2.96),(.12,.8,.1))
 k.canopy(0,-d/2,3.08,5.8,2.8)
 for j in range(3):
  k.box('entry_steps','stone',(0,-d/2-2.4-j*.28,.05*(3-j)),(6.0+j*.4,.32,.10*(3-j)))
 # Low-slope gable, real sloped surfaces and standing seams, roof width increases with footprint.
 rise=1.45;ridge=h+rise;ex=w/2+.4;ey=d/2+.5
 for side in [-1,1]:
  a=(0,0,ridge);b=(0,side*ey,h+.2)
  T=Matrix.Translation(Vector((0,side*ey/2,(ridge+h+.2)/2)))@Matrix.Rotation(-side*math.atan2(rise-.2,ey),4,'X')
  k.box('pitched_roof','terracotta',(0,0,0),(w+.8,math.hypot(ey,rise-.2),.14),T)
  for i in range(round(w/.65)+1):
   x=-ex+i*(2*ex/round(w/.65));k.beam('roof_seams','terracotta',(x,0,ridge+.07),(x,side*ey,h+.27),.035)
  k.box('gutters','metal',(0,side*ey,h+.14),(w+.95,.16,.17))
 for side in [-1,1]:
  xx=side*(w/2+.02)
  k.mesh('gable_ends','stone',[(xx,-d/2,h),(xx,d/2,h),(xx,0,ridge-.08)],[(0,1,2)])
  for yy in [-d/2,d/2]:k.box('downpipes','metal',(xx,yy+.1,h/2),(.09,.1,h))
 k.box('ridge_cap','terracotta',(0,0,ridge+.11),(w+.9,.24,.13))

def factory(k):
 w,d,h=k.c['width'],k.c['depth'],k.c['floor_height'];n=k.c['bays'];bw=w/n
 # Front loading bays: open apertures bounded by piers and lintels, closed by inset roll-up shutters.
 for side in ['front','rear']:
  T=k.face_transform(side)
  for j in range(n):
   x=-w/2+(j+.5)*bw;doorh=4.2 if side=='front' else 2.6;dw=min(3.6,bw-.65)
   k.box('warehouse_headers','blue',(x,.15,(h+doorh)/2),(bw,.3,h-doorh),T)
   for s in [-1,1]:k.box('warehouse_piers','stone',(x+s*(dw/2+(bw-dw)/4),.15,doorh/2),((bw-dw)/2,.30,doorh),T)
   k.box('loading_shutters','metal',(x,.15,doorh/2),(dw,.1,doorh),T)
   for iz in range(round(doorh/.22)):k.box('shutter_ribs','white',(x,.084,iz*.22+.12),(dw-.08,.045,.035),T)
   for s in [-1,1]:k.box('loading_jambs','frame',(x+s*(dw/2+.07),-.03,(doorh+.12)/2),(.13,.23,doorh+.12),T)
   k.box('loading_headers','frame',(x,-.03,doorh+.09),(dw+.26,.23,.18),T)
   if side=='front':
    for s in [-1,1]:k.box('door_bollards','terracotta',(x+s*(dw/2+.25),-.5,.6),(.12,.12,1.2),T)
    k.box('thresholds','stone',(x,-.6,.05),(dw+.3,1.25,.1),T)
  for j in range(round(w/.45)+1):k.box('wall_corrugation','metal',(-w/2+j*w/round(w/.45),-.022,(h+4.5)/2),(.035,.05,h-4.5),T)
 # Long side walls have clerestory apertures and a low concrete plinth.
 for side in ['left','right']:
  T=k.face_transform(side);L=d-.6;nside=max(4,round(L/4));bay=L/nside
  k.box('factory_plinth','stone',(0,.15,1),(L,.3,2),T)
  k.box('factory_wall_panels','blue',(0,.15,3.0),(L,.3,2),T)
  k.box('factory_wall_panels','blue',(0,.15,(h+5.4)/2),(L,.3,h-5.4),T)
  for j in range(nside):
   x=-L/2+(j+.5)*bay;ww=bay-.45
   for s in [-1,1]:k.box('clerestory_piers','blue',(x+s*(ww/2+.1125),.15,4.7),(.225,.3,1.4),T)
   k.window(side,x,4.0,ww,1.4)
  for j in range(round(L/.45)+1):k.box('wall_corrugation','metal',(-L/2+j*L/round(L/.45),-.026,3),(.035,.05,2),T)
  k.box('base_flashings','metal',(0,-.04,2.02),(L,.14,.1),T)
 rise=3.0;ridge=h+rise;ex=w/2+.5;ey=d/2+.5
 # Ridge runs along depth; roof panels cover the volume and close both gables.
 for side in [-1,1]:
  T=Matrix.Translation(Vector((side*ex/2,0,(ridge+h)/2)))@Matrix.Rotation(side*math.atan2(rise,ex),4,'Y')
  k.box('steel_pitched_roof','blue',(0,0,0),(math.hypot(ex,rise),d+1,.16),T)
  for i in range(round(d/.6)+1):
   y=-ey+i*2*ey/round(d/.6);k.beam('standing_seams','metal',(0,y,ridge+.09),(side*ex,y,h+.09),.045)
  k.box('roof_gutters','metal',(side*ex,0,h-.01),(.19,d+1,.19))
 for side in [-1,1]:
  yy=side*d/2;k.mesh('gable_infill','blue',[(-w/2,yy,h),(w/2,yy,h),(0,yy,ridge)],[(0,1,2)])
  for xx in [-w/2,w/2]:k.box('downpipes','metal',(xx,yy,h/2),(.13,.14,h))
 k.box('ridge_cap','metal',(0,0,ridge+.14),(.3,d+1,.16))
 for yy in [-d*.25,0,d*.25]:
  k.box('ridge_vents','frame',(0,yy,ridge+.42),(1.4,2.5,.55));k.box('vent_hats','metal',(0,yy,ridge+.76),(1.8,2.9,.12))
  for i in range(6):k.box('vent_slats','metal',(0,yy-1.27,ridge+.18+i*.09),(1.3,.06,.028))
 # Supported loading canopy runs the front without obstructing shutter apertures.
 k.box('loading_canopy','white',(0,-d/2-1.6,4.8),(w+.4,3.2,.2))
 for j in range(n+1):k.box('canopy_posts','frame',(-w/2+j*bw,-d/2-2.85,2.4),(.15,.15,4.8))
 k.box('floor_slabs','stone',(0,0,.08),(w,d,.16))

def residential(k):
 w,d,f,fh=k.c['width'],k.c['depth'],k.c['floors'],k.c['floor_height'];h=f*fh
 k.walls(2.15,1.85)
 # Repeated projecting balconies with solid slab, vertical railings and side privacy screens.
 bw=w/k.c['bays']
 for side in ['front','rear']:
  T=k.face_transform(side)
  for lev in range(1,f):
   z=lev*fh
   for j in range(k.c['bays']):
    if j%2==1:continue
    x=-w/2+(j+.5)*bw;ww=bw-.28;dep=1.4
    k.box('balcony_slabs','stone',(x,-dep/2,z+.05),(ww,dep+.15,.20),T)
    k.box('balcony_soffits','white',(x,-dep/2,z-.07),(ww-.04,dep,.06),T)
    k.box('balcony_toprails','frame',(x,-dep,z+1.13),(ww,.055,.055),T)
    k.box('balcony_bottomrails','frame',(x,-dep,z+.25),(ww,.045,.045),T)
    for b in range(round(ww/.14)+1):k.box('balcony_pickets','frame',(x-ww/2+b*ww/round(ww/.14),-dep,z+.69),(.022,.035,.9),T)
    for s in [-1,1]:
     k.box('balcony_returns','frame',(x+s*ww/2,-dep/2,z+1.13),(.055,dep,.055),T)
     for b in range(9):k.box('balcony_pickets','frame',(x+s*ww/2,-dep+b*dep/8,z+.69),(.025,.025,.9),T)
    # Vertical privacy panels run between consecutive slabs and align through every floor.
    if lev<f-1:k.box('privacy_fins','wood',(x-ww/2,-dep*.65,z+fh/2),(.08,dep*.7,fh),T)
  for j in range(k.c['bays']+1):
   x=-w/2+j*bw;k.box('facade_pilasters','stone',(x,-.07,h/2),(.16,.20,h),T)
 # Warm masonry ground band, chosen geometry is interrupted at the main entrance.
 k.canopy(0,-d/2,2.95,4.6,2.3)
 k.box('roof_membrane','roof',(0,0,h+.10),(w-.5,d-.5,.10));k.parapet(w,d,h+.15)
 k.box('roof_access','stone',(0,1,h+1.5),(5,4,3));k.box('roof_access_cap','metal',(0,1,h+3.04),(5.25,4.25,.12))
 k.box('roof_access_door','frame',(0,-1.016,h+1.16),(1,.035,2.1))
 for x in [-w*.3,w*.3]:k.equipment(x,1,h+.15)
 for x in [-w*.3,w*.3]:
  k.box('rooftop_planter','stone',(x,-d*.27,h+.35),(4,1.3,.4));k.box('roof_planting','green',(x,-d*.27,h+.57),(3.75,1.05,.1))

def build(kind,config=None):
 k=Kit(kind,validated(kind,config));{'office':office,'school':school,'factory':factory,'residential':residential}[kind](k)
 return k.finish()
