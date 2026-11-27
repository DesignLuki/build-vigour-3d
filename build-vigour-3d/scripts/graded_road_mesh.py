"""Blender swept road/deck and explicit supports. Metres, Z-up.
Decks preserve sampled grade. Footing corners use explicit terrain samples; sloped pier caps follow the deck.
Caller supplies no-pier exclusions for crossing roads. Case coordinates never live in this module.
"""
import math
from mathutils import Vector

def build_roads(k,roads,ground_height,exclude_pier=None,pier_spacing=24.,first_station=30.):
 if not all(not isinstance(v,bool) and isinstance(v,(int,float)) and math.isfinite(v) and v>0 for v in [pier_spacing,first_station]):raise ValueError("INVALID_PIER_SPACING")
 for road in roads:
  if road['spec'].get('elevated',False) and road['spec']['width']<4:raise ValueError('ELEVATED_WIDTH_BELOW_VERIFIED_RANGE')
 result={'roads':[],'support_contract':[]}
 def ground(x,y):
  z=ground_height(x,y)
  if z is None or not math.isfinite(z):raise ValueError('SUPPORT_SURFACE_MISSING')
  return z
 def solid(tag,bottom,top):
  k.mesh(tag,'stone',bottom+top,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def deck_z(st,x,y):
  best=None
  for a,b in zip(st,st[1:]):
   A,B=a['p'],b['p'];dx,dy=B[0]-A[0],B[1]-A[1];t=max(0,min(1,((x-A[0])*dx+(y-A[1])*dy)/(dx*dx+dy*dy)))
   d=(x-A[0]-t*dx)**2+(y-A[1]-t*dy)**2
   if best is None or d<best[0]:best=(d,A[2]+t*(B[2]-A[2]))
  return best[1]
 for road in roads:
  st=road['stations'];th=road['spec']['thickness'];vv=[];ff=[]
  for r in st:
   L,R=r['left'],r['right'];vv.extend([L,R,[R[0],R[1],R[2]-th],[L[0],L[1],L[2]-th]])
  ff=[(3,2,1,0),(4*(len(st)-1),4*(len(st)-1)+1,4*(len(st)-1)+2,4*(len(st)-1)+3)]
  for i in range(len(st)-1):
   for q in range(4):ff.append((4*i+q,4*i+(q+1)%4,4*(i+1)+(q+1)%4,4*(i+1)+q))
  k.mesh(road['id']+'_deck','road',vv,ff)
  if road['spec'].get('elevated',False):
   # Abutment/ramp retaining solids touch terrain where deck bottom is below 1.6 m.
   # Elevated portions have discrete piers; no impossible thin floating ramp.
   for i in range(len(st)-1):
    A,B=st[i],st[i+1]
    if min(A['p'][2]-ground(*A['p'][:2]),B['p'][2]-ground(*B['p'][:2]))-th<1.6:
     top=[[*A['left'][:2],A['left'][2]-th],[*A['right'][:2],A['right'][2]-th],[*B['right'][:2],B['right'][2]-th],[*B['left'][:2],B['left'][2]-th]]
     bases=[ground(v[0],v[1]) for v in top]
     if all(v[2]<=z for v,z in zip(top,bases)):continue
     top=[[v[0],v[1],max(z+.001,v[2])] for v,z in zip(top,bases)]
     bot=[[v[0],v[1],z-.02] for v,z in zip(top,bases)];solid('ramp_retaining_fill',bot,top)
   stations=[];next_s=first_station
   for r in st:
    if r['s']<next_s:continue
    next_s=r['s']+pier_spacing
    x,y,z=r['p'];bottom=z-th
    datum=ground(x,y)
    if bottom-datum<1.6:continue
    if exclude_pier and exclude_pier(x,y):continue
    footprint=[[x+a,y+b,ground(x+a,y+b)] for a,b in [(-1.8,-1.8),(1.8,-1.8),(1.8,1.8),(-1.8,1.8)]]
    footing_top=max(v[2] for v in footprint)+.45
    nx,ny,_=r['normal'];tx,ty=ny,-nx
    half_cap=min(3.9,road['spec']['width']/2-.1)
    corners=[[x+u*tx+v*nx,y+u*ty+v*ny] for u,v in [(-1.2,-half_cap),(1.2,-half_cap),(1.2,half_cap),(-1.2,half_cap)]]
    cap_top=[[xx,yy,deck_z(st,xx,yy)-th] for xx,yy in corners];head_bottom=min(v[2] for v in cap_top)-.45
    if head_bottom<=footing_top:raise ValueError('PIER_HEIGHT_INVALID')
    solid('pier_footings',footprint,[[v[0],v[1],footing_top] for v in footprint])
    k.box('pier_stems','stone',(x,y,(footing_top+head_bottom)/2),(1.25,1.6,head_bottom-footing_top))
    solid('pier_caps',[[v[0],v[1],head_bottom] for v in cap_top],cap_top)
    stations.append({'road_id':road['id'],'xyz':[x,y,z],'base_z':datum,'top_z':bottom,'samples':footprint,'cap_samples':cap_top})
   result['support_contract'].extend(stations)
  # Edge kerbs and rails follow the same slope/curvature; markings are offset real geometry.
  for i in range(len(st)-1):
   a,b=st[i],st[i+1]
   for edge in ['left','right']:
    v1,v2=Vector(a[edge]),Vector(b[edge]);v1.z+=.19;v2.z+=.19;k.beam(road['id']+'_kerbs','white',v1,v2,.20,.30)
    if road['spec'].get('elevated',False):
     v1.z+=.75;v2.z+=.75;k.beam('bridge_handrails','metal',v1,v2,.085)
   if int(a['s'])%8<3:
    A,B=Vector(a['p']),Vector(b['p']);A.z+=.024;B.z+=.024;k.beam(road['id']+'_markings','white',A,B,.075,.025)
   if road['spec'].get('elevated',False) and i%3==0:
    for edge in ['left','right']:
     A=Vector(a[edge]);A.z+=.28;B=A.copy();B.z+=.74;k.beam('bridge_rail_posts','metal',A,B,.07)
  result['roads'].append({'id':road['id'],'max_grade':road['max_grade'],'min_radius':road['min_radius'],'length':road['length']})
 return result
