"""Actual evaluated mesh surface checks inside Blender, including curved decks.
Each result declares sampled coverage and input geometry hashes, never full safety certification.
"""
import bpy,hashlib,json,math
from mathutils import Vector
from spatial_check_blender import geometry

def surface(objects):
 if not objects:raise ValueError('EMPTY_SURFACE_SCOPE')
 dg=bpy.context.evaluated_depsgraph_get();out=[geometry(o,dg) for o in objects]
 h=hashlib.sha256()
 for g in out:h.update(json.dumps([[list(v) for v in g['verts']],g['faces']],separators=(',',':')).encode())
 return {'parts':out,'sha256':h.hexdigest(),'min':min(g['min'][2] for g in out),'max':max(g['max'][2] for g in out)}

def height(s,x,y,side='top'):
 if side not in ['top','bottom'] or not all(math.isfinite(v) for v in [x,y]):raise ValueError('INVALID_SURFACE_RAY')
 up=side=='bottom';z=s['min']-1 if up else s['max']+1;direc=Vector((0,0,1 if up else -1));hits=[]
 for g in s['parts']:
  hit,normal,index,dist=g['tree'].ray_cast(Vector((x,y,z)),direc,s['max']-s['min']+2)
  if hit is not None:hits.append(hit.z)
 if not hits:return None
 return min(hits) if up else max(hits)

def deck_check(s,road,tol=.025):
 if not math.isfinite(tol) or tol<=0:raise ValueError('INVALID_DECK_TOLERANCE')
 findings=[];samples=0;worst=0
 for index,st in enumerate(road['stations']):
  for q in [-.94,0,.94]:
   n=st['normal'];p=st['p'];xy=[p[i]+q*road['spec']['width']/2*n[i] for i in range(2)]
   # Offset 0.1 mm into the terminal triangle, never to an unrelated fallback.
   if index in [0,len(road['stations'])-1]:
    neighbor=road['stations'][1 if index==0 else -2]['p'];delta=[neighbor[j]-p[j] for j in range(2)];ln=math.hypot(*delta);xy=[xy[j]+delta[j]/ln*.0001 for j in range(2)]
   top=height(s,*xy);bottom=height(s,*xy,side='bottom');samples+=1
   # Exact terminal edge may be a ray triangle boundary; retry a tiny step inward.
   if top is None or bottom is None:
    findings.append({'code':'DECK_SURFACE_MISSING','xyz':[*xy,p[2]]});continue
   err=max(abs(top-p[2]),abs(top-bottom-road['spec']['thickness']));worst=max(worst,err)
   if err>tol:findings.append({'code':'DECK_GEOMETRY_DEVIATION','xyz':[*xy,top],'error':err})
 return {'status':'FAIL' if findings else 'PASS','samples':samples,'max_error':worst,'geometry_sha256':s['sha256'],'findings':findings}

def clearance(upper,lower,samples,minimum):
 if not samples or not math.isfinite(minimum) or minimum<=0:raise ValueError('CLEARANCE_SCHEMA')
 findings=[];values=[]
 for x,y in samples:
  lo=height(lower,x,y);hi=height(upper,x,y,side='bottom')
  if lo is None or hi is None:findings.append({'code':'CLEARANCE_UNVERIFIED','xy':[x,y]});continue
  gap=hi-lo;values.append(gap)
  if gap<minimum:findings.append({'code':'CLEARANCE_TOO_LOW','xy':[x,y],'gap':gap})
 return {'status':'FAIL' if findings else 'PASS','sample_count':len(samples),'minimum':min(values) if values else None,'required':minimum,'findings':findings,'hashes':[upper['sha256'],lower['sha256']]}

def contacts(upper,lower,xy_samples,tolerance=.025):
 if not xy_samples:raise ValueError('EMPTY_CONTACTS')
 if not math.isfinite(tolerance) or tolerance<=0:raise ValueError('INVALID_CONTACT_TOLERANCE')
 bad=[];gaps=[]
 for x,y in xy_samples:
  a=height(upper,x,y,'bottom');b=height(lower,x,y)
  if a is None or b is None:bad.append({'code':'CONTACT_UNVERIFIED','xy':[x,y]});continue
  gap=a-b;gaps.append(gap)
  if abs(gap)>tolerance:bad.append({'code':'CONTACT_GAP_OR_EMBED','xy':[x,y],'gap':gap})
 return {'status':'FAIL' if bad else 'PASS','samples':len(xy_samples),'max_abs_gap':max(map(abs,gaps)) if gaps else None,'findings':bad,'hashes':[upper['sha256'],lower['sha256']]}
