"""Fit only a camera to frozen 3D anchors. Does not recover hidden geometry.

Input: world_points Nx3, image_points Nx2 in pixels (top-left origin), image_size
[width,height]. Require >= 8 spatially distributed, noncoplanar measured anchors.
Fit orthographic and perspective separately; report residuals/ambiguity, not likeness.
Camera basis: yaw from +X, elevation above XY, fixed target = anchor centroid.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares


def project(points, target, parameters, kind):
    p = np.asarray(parameters, dtype=float)
    yaw, el = np.radians(p[:2])
    direction = np.array([np.cos(el)*np.cos(yaw), np.cos(el)*np.sin(yaw), np.sin(el)])
    right = np.array([-np.sin(yaw), np.cos(yaw), 0.0])
    up = np.cross(direction, right)
    q = np.asarray(points) - target
    x, y = q @ right, q @ up
    if kind == 'orthographic':
        scale, cx, cy = np.exp(p[2]), p[3], p[4]
        return np.column_stack([cx + scale*x, cy - scale*y])
    distance, focal, cx, cy = np.exp(p[2]), np.exp(p[3]), p[4], p[5]
    depth = distance - q @ direction
    if np.any(depth <= 0):
        raise ValueError('Camera intersects anchor volume')
    return np.column_stack([cx + focal*x/depth, cy - focal*y/depth])


def fit(data, kind):
    world, observed = np.asarray(data['world_points'], float), np.asarray(data['image_points'], float)
    if world.ndim != 2 or world.shape[1] != 3 or observed.shape != (len(world), 2) or len(world) < 8:
        raise ValueError('Need >=8 matched XYZ/pixel anchors')
    if not np.isfinite(world).all() or not np.isfinite(observed).all():
        raise ValueError('Nonfinite anchors')
    target = world.mean(axis=0)
    if np.linalg.matrix_rank(world-target, tol=1e-6) < 3:
        raise ValueError('DEGENERATE: ground-only/collinear anchors do not establish this camera')
    w, h = map(float, data['image_size'])
    if min(w, h) <= 0: raise ValueError('Invalid image dimensions')
    radius = np.linalg.norm(world-target, axis=1).max()
    best = None
    for yaw in [-135, -45, 45, 135]:
        if kind == 'orthographic':
            x0 = [yaw, 35, np.log(w/(radius*3)), w/2, h/2]
            lo, hi = [-180, 3, np.log(w/(radius*100)), -w, -h], [180, 88, np.log(w/radius*10), 2*w, 2*h]
        elif kind == 'perspective':
            x0 = [yaw, 35, np.log(radius*4), np.log(w), w/2, h/2]
            lo, hi = [-180, 3, np.log(radius*1.1), np.log(w*.3), -w, -h], [180, 88, np.log(radius*1000), np.log(w*8), 2*w, 2*h]
        else: raise ValueError('Unknown camera kind')
        r = least_squares(lambda x: (project(world, target, x, kind)-observed).ravel(),
                          x0, bounds=(lo, hi), loss='soft_l1', f_scale=2, max_nfev=3000)
        if best is None or r.cost < best.cost: best = r
    delta = np.linalg.norm(project(world, target, best.x, kind)-observed, axis=1)
    rank = int(np.linalg.matrix_rank(best.jac))
    return {'kind': kind, 'parameters': best.x.tolist(), 'target': target.tolist(),
            'rms_px': float(np.sqrt(np.mean(delta**2))), 'max_px': float(delta.max()),
            'anchor_errors_px': delta.tolist(), 'jacobian_rank': rank,
            'solved': bool(best.success and rank == len(best.x)),
            'world_layout_modified': False, 'acceptance': 'diagnostic_only; review held-out anchors and multiview geometry'}


if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('anchors'); ap.add_argument('output'); a=ap.parse_args()
    data=json.loads(Path(a.anchors).read_text())
    out={'models':[fit(data, k) for k in ['orthographic','perspective']],
         'warning':'Single-view fits do not prove real dimensions, unseen structure or visual acceptance.'}
    Path(a.output).write_text(json.dumps(out,indent=2))
