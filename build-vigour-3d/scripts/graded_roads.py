"""Designed cubic 3D alignments, metres/Z-up. No projection-to-plan inference.
CPU-only. Returns explicit stations, transverse deck sections and endpoint ports.
Limits are caller-owned visualization constraints, not civil-engineering certification.
"""
import math,json,hashlib
from pathlib import Path

def bezier(c,t):
 u=1-t
 p=[u**3*c[0][j]+3*u*u*t*c[1][j]+3*u*t*t*c[2][j]+t**3*c[3][j] for j in range(3)]
 d=[3*u*u*(c[1][j]-c[0][j])+6*u*t*(c[2][j]-c[1][j])+3*t*t*(c[3][j]-c[2][j]) for j in range(3)]
 dd=[6*u*(c[2][j]-2*c[1][j]+c[0][j])+6*t*(c[3][j]-2*c[2][j]+c[1][j]) for j in range(3)]
 return p,d,dd

def distance(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def design(spec):
 required={'id','segments','width','thickness','max_grade','min_radius','station_step'}
 if not required<=spec.keys():raise ValueError('ROAD_SCHEMA')
 for k in required-{'id','segments'}:
  if not isinstance(spec[k],(int,float)) or isinstance(spec[k],bool) or not math.isfinite(spec[k]) or spec[k]<=0:raise ValueError('ROAD_PARAMETER '+k)
 if not spec['id'] or not spec['segments']:raise ValueError('EMPTY_ROAD')
 if spec['station_step']>2:raise ValueError('STATION_STEP_TOO_LARGE: at most 2 m')
 stations=[];last=None;last_tangent=None;length=0
 for seg in spec['segments']:
  if len(seg)!=4 or any(len(v)!=3 or not all(math.isfinite(x) for x in v) for v in seg):raise ValueError('BAD_BEZIER')
  p0,d0,_=bezier(seg,0)
  if last is not None:
   if distance(last,p0)>.001:raise ValueError('DECK_JOIN_GAP')
   norm=math.sqrt(sum(q*q for q in d0))
   if norm<1e-8:raise ValueError('VERTICAL_OR_STALLED_ROAD')
   unit=[v/norm for v in d0]
   if sum(a*b for a,b in zip(unit,last_tangent))<.999:raise ValueError('DECK_JOIN_TANGENT')
  steps=max(16,math.ceil(sum(distance(seg[i],seg[i+1]) for i in range(3))/spec['station_step']))
  for i in range(steps+1):
   t=i/steps;p,d,dd=bezier(seg,t);xy=math.hypot(d[0],d[1])
   if xy<1e-8:raise ValueError('VERTICAL_OR_STALLED_ROAD')
   grade=abs(d[2])/xy;k=abs(d[0]*dd[1]-d[1]*dd[0])/xy**3;r=1/k if k>1e-10 else 1e12
   if grade>spec['max_grade']+1e-7:raise ValueError('GRADE_EXCEEDED')
   if r<max(spec['min_radius'],spec['width']*.6):raise ValueError('RADIUS_EXCEEDED')
   if i==0 and stations:continue
   if stations:length+=distance(stations[-1]['p'],p)
   n=[-d[1]/xy,d[0]/xy,0];half=spec['width']/2
   stations.append({'s':length,'p':p,'normal':n,'left':[p[j]+n[j]*half for j in range(3)],'right':[p[j]-n[j]*half for j in range(3)],'grade':grade,'radius':r})
  last=stations[-1]['p'];last_tangent=[v/math.sqrt(sum(q*q for q in d)) for v in d]
 # Self crossing in plan is unsupported within a single swept deck, even if elevated.
 # Deliberate interchanges must use distinct roads with declared 3D ports.
 from shapely.geometry import LineString
 line=LineString([s['p'][:2] for s in stations])
 if not line.is_simple:raise ValueError('SELF_INTERSECTING_ALIGNMENT')
 pavement=line.buffer(spec['width']/2,cap_style=2,join_style=2)
 if not pavement.is_valid:raise ValueError('INVALID_PAVEMENT')
 return {'id':spec['id'],'spec':spec,'spec_sha256':hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest(),'stations':stations,'length':length,'max_grade':max(s['grade'] for s in stations),'min_radius':min(s['radius'] for s in stations),'ports':{'start':stations[0]['p'],'end':stations[-1]['p']},'scope':'sampled designed 3D alignment, zero bank; engineering approval not implied'}

def junction(a,port_a,b,port_b,tolerance=.02):
 if not isinstance(tolerance,(int,float)) or not math.isfinite(tolerance) or tolerance<=0:raise ValueError('INVALID_JUNCTION_TOLERANCE')
 if port_a not in ('start','end') or port_b not in ('start','end'):raise ValueError('ENDPOINT_PORT_REQUIRED')
 if distance(a['ports'][port_a],b['ports'][port_b])>tolerance:raise ValueError('DISCONNECTED_3D_PORTS')
 if abs(a['spec']['width']-b['spec']['width'])>tolerance:raise ValueError('WIDTH_TRANSITION_REQUIRED')
 sa=a['stations'];sb=b['stations']
 va=[sa[-1]['p'][j]-sa[-2]['p'][j] for j in range(3)] if port_a=='end' else [sa[0]['p'][j]-sa[1]['p'][j] for j in range(3)]
 vb=[sb[1]['p'][j]-sb[0]['p'][j] for j in range(3)] if port_b=='start' else [sb[-2]['p'][j]-sb[-1]['p'][j] for j in range(3)]
 if sum(x*y for x,y in zip(va,vb))/(distance(va,[0,0,0])*distance(vb,[0,0,0]))<.995:raise ValueError('JUNCTION_TANGENT_MISMATCH')
 return {'a':[a['id'],port_a],'b':[b['id'],port_b],'gap':distance(a['ports'][port_a],b['ports'][port_b])}

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');args=ap.parse_args()
 raw=json.loads(Path(args.input).read_text());out=[design(r) for r in raw['roads']]
 ids=[r['id'] for r in out]
 if len(ids)!=len(set(ids)):raise ValueError('DUPLICATE_ROAD_ID')
 Path(args.output).write_text(json.dumps({'roads':out},indent=2))
