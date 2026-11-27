"""Parametric hero envelopes and arc annexes, Blender Z-up metres.
Caller owns plan, reference proportions, brand source and export. No live reset.
"""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from building_kit import Kit,material

def hero(config=None):
 c={'width':34.,'depth':23.,'floors':15,'floor_height':3.4,'bays':23,'crown_height':5.2}|(config or {})
 if set(c)!={'width','depth','floors','floor_height','bays','crown_height'}:raise ValueError('UNKNOWN_HERO_PARAMETER')
 if any(isinstance(x,bool) or not isinstance(x,(float,int)) or not math.isfinite(x) for x in c.values()):raise ValueError('FINITE_DIMENSIONS_REQUIRED')
 w,d,f,h,n,ch=[c[x] for x in ['width','depth','floors','floor_height','bays','crown_height']]
 if not isinstance(f,int) or not isinstance(n,int) or not 8<=f<=30 or not 16<=n<=40 or not 24<=w<=60 or not 16<=d<=38 or not 3<=h<=4.2 or not 3<=ch<=8 or not .85<=w/n<=2:raise ValueError('HERO_PARAMETER_RANGE')
 k=Kit('hero',c.copy());H=f*h
 k.mats['glass']=material('hero blue grey glazing',(.115,.185,.25),.18,.24)
 k.mats['glass2']=material('hero softly reflected glass',(.16,.245,.30),.12,.30)
 k.mats['white']=material('hero silver ceramic',(.74,.79,.82),.22,.32)
 # Four elevations share a coherent floor grid, with genuine corner closure.
 for side in ['front','rear','left','right']:
  L=w if side in ['front','rear'] else d;N=n if L==w else round(n*d/w);bay=L/N;T=k.face_transform(side)
  for i in range(N):
   x=-L/2+(i+.5)*bay
   for level in range(f):
    z=level*h
    # The entrance opening is explicit, not an opaque panel behind a portal.
    if side=='front' and abs(x)<4.0 and level<2:continue
    k.box('glazing','glass' if (i+level)%7 else 'glass2',(x,.17,z+h*.55),(bay-.10,.07,h-.56),T)
    k.box('spandrels','spandrel',(x,.13,z+.23),(bay-.10,.11,.43),T)
    k.box('transoms','frame',(x,.04,z+h-.04),(bay,.13,.075),T)
  for i in range(N+1):
   x=-L/2+i*bay
   if side=='front' and abs(x)<4.:z0=2*h
   else:z0=0
   k.box('mullions','white',(x,-.16,(H+z0)/2),(.115,.45,H-z0),T)
  for x in [-L/2+.20,L/2-.20]:k.box('corner_columns','white',(x,.12,H/2),(.40,.62,H),T)
 for z in range(f+1):k.box('floor_slabs','stone',(0,0,z*h+.06),(w-.6,d-.6,.12))
 k.box('service_core','dark',(0,1,H/2),(w*.26,d*.35,H))
 # Recessed entry with correct front orientation, returns, transoms, and canopy supports.
 ew=8.;ez=2*h;y=-d/2
 for x in [-4.3,4.3]:k.box('portal_columns','white',(x,y-.72,ez/2),(.6,1.6,ez))
 k.box('portal_lintel','white',(0,y-.72,ez-.2),(9.2,1.6,.65))
 k.box('portal_recess','glass',(0,y+.24,ez/2),(8,.07,ez-.65))
 k.window('front',0,.02,4,3.25,True)
 for x in [-2.12,2.12]:k.box('entry_jambs','white',(x,y-.05,1.7),(.16,.32,3.4))
 k.canopy(0,y-.15,3.55,8.9,3.1)
 # Roof beams supported at column line, full perimeter and transverse trusses.
 roof_z=H+.12;k.box('roof_slab','roof',(0,0,roof_z),(w-.35,d-.35,.16));k.parapet(w,d,roof_z+.08)
 cz=H+ch
 for x in [-w/2+.2,w/2-.2]:
  for yy in [-d/2+.2,d/2-.2]:k.box('crown_posts','white',(x,yy,H+ch/2),(.4,.4,ch))
 for yy in [-d/2+.2,d/2-.2]:k.box('crown_girders','white',(0,yy,cz),(w,.40,.42))
 for x in [-w/2+.2,w/2-.2]:k.box('crown_girders','white',(x,0,cz),(.40,d,.42))
 for i in range(1,9):
  x=-w/2+i*w/9
  # Triangulated transverse frame attached to both perimeter girders.
  k.beam('roof_truss_chords','white',(x,-d/2+.2,cz),(x,d/2-.2,cz),.16)
  k.beam('roof_truss_lower_chords','white',(x,-d/2+.2,cz-.85),(x,d/2-.2,cz-.85),.12)
  for j in range(6):
   y0=-d/2+.2+j*(d-.4)/6;y1=y0+(d-.4)/6
   k.beam('roof_truss_webs','white',(x,y0,cz if j%2==0 else cz-.85),(x,y1,cz-.85 if j%2==0 else cz),.09)
  for yy in [-d/2+.2,d/2-.2]:k.beam('roof_truss_end_posts','white',(x,yy,cz-.85),(x,yy,cz),.12)
  k.beam('roof_braces','white',(x,-d/2+.2,H+.8),(x,-d/2+2.7,cz),.13)
 for x in [-w*.26,0,w*.26]:k.equipment(x,1,roof_z+.08,1.2)
 root,objs,report=k.finish();root['reference_authority']='visible rhythm inferred from supplied image; unseen elevations designed coherently'
 report['bounds']=[w,d,H+ch+.25];return root,objs,report

def arc_annex(config=None):
 c={'radius':26.,'depth':9.,'start_deg':-65.,'end_deg':65.,'floors':3,'floor_height':3.5,'bays':22}|(config or {})
 if set(c)!={'radius','depth','start_deg','end_deg','floors','floor_height','bays'}:raise ValueError('UNKNOWN_ANNEX_PARAMETER')
 if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in c.values()):raise ValueError('FINITE_DIMENSIONS_REQUIRED')
 r,d,a,b,f,h,n=[c[x] for x in ['radius','depth','start_deg','end_deg','floors','floor_height','bays']]
 if not isinstance(f,int) or not isinstance(n,int) or not 16<=r<=60 or not 6<=d<=14 or r<d*1.5 or not 30<=b-a<=180 or not 1<=f<=5 or not 3<=h<=4.2 or not 8<=n<=50:raise ValueError('ANNEX_PARAMETER_RANGE')
 k=Kit('annex',{'width':r*2,'depth':d,'floors':f,'floor_height':h,'bays':n});H=f*h;aa,bb=math.radians(a),math.radians(b)
 def band(tag,mat,rin,rout,z,thick,segments=96):
  vs=[]
  for j in range(segments+1):
   t=aa+(bb-aa)*j/segments
   vs.extend([(rr*math.cos(t),rr*math.sin(t),zz) for rr,zz in [(rin,z),(rout,z),(rout,z+thick),(rin,z+thick)]])
  fs=[(3,2,1,0),(4*segments,4*segments+1,4*segments+2,4*segments+3)]
  for j in range(segments):
   for q in range(4):fs.append((4*j+q,4*j+(q+1)%4,4*(j+1)+(q+1)%4,4*(j+1)+q))
  k.mesh(tag,mat,vs,fs)
 for l in range(f+1):band('curved_slabs','stone',r-d/2,r+d/2,l*h,.24)
 for l in range(f):
  for rr in [r-d/2+.15,r+d/2-.15]:
   band('curved_spandrels','white',rr-.15,rr+.15,l*h+.24,.65)
   band('curved_glazing','glass',rr-.025,rr+.025,l*h+.89,h-1.0)
  for i in range(n+1):
   t=aa+(bb-aa)*i/n
   for rr in [r-d/2,r+d/2]:
    T=Matrix.Translation(Vector((rr*math.cos(t),rr*math.sin(t),l*h+h/2)))@Matrix.Rotation(t,4,'Z')
    k.box('radial_mullions','white',(0,0,0),(.40,.12,h),T)
 # End walls close the curved building; separate supported doors at each end.
 for t,outward in [(aa,-1),(bb,1)]:
  T=Matrix.Translation(Vector((r*math.cos(t),r*math.sin(t),0)))@Matrix.Rotation(t,4,'Z')
  k.box('end_closures','stone',(0,0,H/2),(d,.32,H),T)
  k.box('end_entry_glass','glass',(0,outward*.18,1.5),(2.8,.06,3),T)
  for x in [-1.45,0,1.45]:k.box('end_door_frames','frame',(x,outward*.22,1.5),(.06,.1,3),T)
  k.box('entry_landing','stone',(0,outward*1.2,.12),(4,2.4,.24),T)
 band('roof_fascia','white',r-d/2-.2,r+d/2+.2,H+.24,.30)
 for rr in [r-d/2,r+d/2]:band('roof_parapets','white',rr-.14,rr+.14,H+.54,.66)
 for i in range(1,6):
  t=aa+(bb-aa)*i/6;k.equipment(r*math.cos(t),r*math.sin(t),H+.54,.75)
 root,objs,report=k.finish();report['arc_config']=c;return root,objs,report

def branded_sign(root,image_path,source_manifest,width=10,z=41,facade_y=-11.5):
 """Embed source artwork without retyping lettering or generative redrawing.
 Matte sign substrate is explicit. Branding excluded from universal asset bundles.
 """
 if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in [width,z,facade_y]) or width<=0:raise ValueError('INVALID_SIGN_DIMENSIONS')
 p=Path(image_path);meta=json.loads(Path(source_manifest).read_text())
 if not isinstance(meta.get('source_url'),str) or not meta['source_url']:raise ValueError('BRAND_SOURCE_URL_REQUIRED')
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=meta['artwork_sha256']:raise ValueError('BRAND_SOURCE_HASH_MISMATCH')
 image=bpy.data.images.load(str(p),check_existing=True)
 aspect=image.size[0]/image.size[1];height=width/aspect
 # A shallow mounted sign face with real brackets; original image proportions preserved.
 m=bpy.data.materials.new('authoritative brand artwork');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 bs=next(v for v in n if v.type=='BSDF_PRINCIPLED');tex=n.new('ShaderNodeTexImage');tex.image=image;image.colorspace_settings.name='sRGB';l.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.58
 bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.name='hero_brand_artwork';o.rotation_euler=(math.pi/2,0,0);o.scale=(width,height,1);o.location=(0,facade_y-.61,z);o.parent=root;o.data.materials.append(m);o['semantic_id']='hero.brand';o['source_sha256']=meta['artwork_sha256'];o['reference_sensitive']=True
 k=Kit('brand_mount',{'width':width,'depth':.3});k.box('substrate','white',(0,facade_y-.52,z),(width+.16,.16,height+.16))
 for x in [-width*.4,width*.4]:k.box('mount_brackets','metal',(x,facade_y-.16,z),(.12,.56,height*.70))
 rr,parts,rep=k.finish();rr.parent=root
 return [o,*parts],{'artwork_sha256':meta['artwork_sha256'],'width':width,'aspect':aspect,'source_url':meta['source_url']}
