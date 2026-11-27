"""Visibility-graph routing on an approved FLAT parcel; never infers terrain/bridges.

Input: boundary XY polygon, obstacles [{id, polygon}], ports {id:[x,y,z]},
pairs [[start,end]], width, clearance. All dimensions are world metres.
Output includes one unioned pavement (no coplanar overlapping road strips).
"""
import argparse
import json
import math
from pathlib import Path

import networkx as nx
from shapely.geometry import LineString, Point, Polygon, mapping
from shapely.ops import unary_union


def route(plan):
    width, clearance = float(plan['width']), float(plan['clearance'])
    if not math.isfinite(width + clearance) or width <= 0 or clearance < 0:
        raise ValueError('Invalid road width/clearance')
    ports = plan['ports']
    if any(not isinstance(k,str) or k.startswith('_corner_') for k in ports):
        raise ValueError('Port IDs must be strings outside the reserved _corner_ namespace')
    if len(ports) < 2 or not plan['pairs']:
        raise ValueError('At least two ports and one requested route required')
    if any(len(p) != 3 or not all(math.isfinite(v) for v in p) for p in ports.values()):
        raise ValueError('Ports must be finite XYZ positions')
    zs = [p[2] for p in ports.values()]
    if max(zs) - min(zs) > 1e-6:
        raise ValueError('NONPLANAR_UNSUPPORTED: supply designed grades/bridge ports, never flatten')
    site = Polygon(plan['boundary'])
    if not site.is_valid or site.area <= 0:
        raise ValueError('Invalid site polygon')
    raw = [Polygon(o['polygon']) for o in plan['obstacles']]
    if any(not p.is_valid or p.area <= 0 for p in raw):
        raise ValueError('Invalid obstacle polygon')
    # A small explicit numerical margin avoids routing exactly on expanded corners.
    margin = 1e-4
    inflated = unary_union([p.buffer(width / 2 + clearance + margin, join_style=2) for p in raw])
    domain = site.buffer(-width / 2 - margin, join_style=2).difference(inflated)
    if domain.is_empty:
        raise ValueError('No traversable parcel')
    points = {k: tuple(v[:2]) for k, v in ports.items()}
    if any(not domain.covers(Point(p)) for p in points.values()):
        raise ValueError('PORT_BLOCKED: entrance/exit must have a clear pavement landing')
    pieces = [domain] if domain.geom_type == 'Polygon' else list(domain.geoms)
    for poly in pieces:
        for ring in [poly.exterior, *poly.interiors]:
            for xy in list(ring.coords)[:-1]:
                points[f'_corner_{len(points)}'] = xy
    graph = nx.Graph()
    graph.add_nodes_from(points)
    keys = list(points)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            line = LineString([points[a], points[b]])
            if line.length > 1e-8 and domain.covers(line):
                graph.add_edge(a, b, weight=line.length)
    paths = []
    for a, b in plan['pairs']:
        if a not in ports or b not in ports or a == b:
            raise ValueError('Route endpoints must be different declared ports')
        try:
            ids = nx.shortest_path(graph, a, b, weight='weight')
        except nx.NetworkXNoPath as e:
            raise ValueError(f'NO_ROUTE: {a} -> {b}; revise world plan') from e
        coords = [points[k] for k in ids]
        paths.append({'from': a, 'to': b, 'points': [[*p, zs[0]] for p in coords],
                      'length': LineString(coords).length})
    pavement = unary_union([LineString([p[:2] for p in r['points']]).buffer(width / 2, join_style=2)
                            for r in paths])
    # Validate actual pavement envelope, not just the centreline.
    if not site.covers(pavement) or any(pavement.intersects(p) for p in raw):
        raise ValueError('Generated pavement violates parcel or building footprint')
    distances = [pavement.distance(p) for p in raw]
    if distances and min(distances) < clearance - 1e-6:
        raise ValueError('Generated pavement violates required clearance')
    return {'schema_version': 1, 'generator': 'NetworkX visibility graph + Shapely',
            'scope': 'flat parcel only; turning radii/grades/bridges require separate design',
            'width': width, 'z': zs[0], 'paths': paths, 'pavement': mapping(pavement),
            'min_building_clearance': min(distances) if distances else None,
            'all_requested_routes_found': True}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('output')
    args = ap.parse_args()
    result = route(json.loads(Path(args.plan).read_text()))
    Path(args.output).write_text(json.dumps(result, indent=2))
