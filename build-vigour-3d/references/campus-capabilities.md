# Campus construction capabilities — V3.1.0

Use for reference-sensitive envelopes, curved annexes, sloped/elevated roads, repeated landscape/city assets and moving-view acceptance. These are construction/checking capabilities, not fixed scene assets. Supply reference-specific parameters, parcel positions, source artwork and a viewing contract for each project. These helpers implement bounded operations; a passing proof does not certify a different scene.

## Architecture, not one-view projection

`scripts/architectural_components.py` runs inside Blender alongside `building_kit.py`:

```python
from architectural_components import hero, arc_annex, branded_sign
root, meshes, report = hero({'width': 34, 'depth': 23, 'floors': 15, 'bays': 23})
annex, meshes, report = arc_annex({'radius': 26, 'depth': 9, 'start_deg': -65, 'end_deg': 65})
```

Parameters use metres/Z-up, front=-Y. Hero has four elevations, separate mullions/transoms/glazing/spandrels, entrance, perimeter frame and roof trusses. Annex uses a true annular sector, radial mullions, curved slabs and closed ends. Caller positions each semantic root in the approved world plan. These defaults are a tested construction recipe; reference-specific proportions/identity still require observation. They do not recover hidden measured geometry or define usable interiors.

`branded_sign(root, image_path, source_manifest, ...)` checks `artwork_sha256` and retains original image proportions. Manifest also requires `source_url`. It imports supplied/authoritative artwork on an explicit mounted plaque; it does not redraw trademarks or substitute guessed fonts. The test used original image bytes embedded in a Runjian public report. Its logo and case coordinates are excluded from the generic Skill package. Exact free-standing channel letters need supplied vector outlines and separate geometry, not a claim that this plaque recreates them.

## Three-dimensional alignment and supports

`graded_roads.py` runs in the isolated spatial Python environment (Shapely). Input road: `id`, `segments` (four XYZ Bézier controls per segment), positive `width`, `thickness`, `max_grade`, `min_radius`, `station_step <= 2`; optional `elevated: true`. `design(spec)` returns dense stations, local transverse directions, left/right deck edges, grade/radius and endpoint ports. Rejects vertical/stalled curves, broken tangents/endpoints, excess grade/curvature and self-crossing plan alignments. Units and limits are caller-owned presentation constraints, not engineering standards.

`junction(a, 'end', b, 'start')` validates actual XYZ, width and direction. Intersections in XY do not imply connectivity. This simple join is for continuation; T-junctions, lane merges, banking and variable-width transitions need explicit additional designs. One failed sample must not be silently snapped or flattened.

Inside Blender:

```python
from graded_road_mesh import build_roads
from building_kit import Kit
kit = Kit('transport', {'width': 500, 'depth': 120})
kit.mats['road'] = kit.mats['roof']  # replace with project asphalt material
result = build_roads(kit, designed_roads, ground_height, exclude_pier)
root, meshes, report = kit.finish()
```

`ground_height(x,y)` must return the actual approved support height; a missed terrain ray must raise/return None, never silently use zero. Foundations sample all four corners. Piers and sloped cap tops connect to the underside of the designed deck. `exclude_pier(x,y)` reserves crossing-road/other clearance envelopes; caller must then revalidate span placement and clearances. The helper supports elevated widths of at least 4m and fits cap width inside the road deck. It defaults to a 24m demonstration pier spacing; use `pier_spacing` and `first_station` for project-specific spacing/start station after approving the alignment. These are visual construction parameters, not safe engineering spans. Solid ramp fill connects the elevated deck to subgrade. Evaluate real deck/wall geometry after sweeping; sample station points and transverse width, not a global min/max box.

`surface_contracts.py` provides Blender evaluated-BVH helpers:

- `surface(objects)` → triangles and actual geometry hash;
- `deck_check(surface, road)` → sampled upper/lower deck and thickness;
- `contacts(upper, lower, xy_samples)` → actual bottom-to-top signed gaps;
- `clearance(upper, lower, xy_samples, minimum)` → actual surface gaps, missing hits fail.

Declare sample spacing and coverage. Narrow obstacles between samples still require the broader existing mesh/layout audit. End-face rays use a 0.1mm inward tolerance in the same terminal section. This is not permission to search arbitrarily for a convenient support. Curved terrain changes invalidate dependent evidence.

## Real prototypes, semantic instancing, and LOD

`repeated_assets.build_prototype(kind, variant, lod)` builds tree/solar/context-city assets, lod 0/1/2; variants 0–2 for tree/city, 0 for solar. For trees, register pinned Sapling Tree Gen 0.3.7 first. Set up the isolated dependencies using `setup_spatial_tools.py` as described in [scene-construction-tools.md](scene-construction-tools.md), then add the Skill scripts and project add-on directory to Blender `sys.path`. Clear the prototype cache if mesh datablocks are purged; never reset the caller scene. High tree levels retain genuine branches and leaves; mid reduces branch interior subdivision; far canopy derives from that tree's actual leaf distribution. Solar retains frame, angle, posts/footings; context towers retain height, crown, facade panels, corners and entry identity. Context towers cannot replace hero architecture.

Export each local-origin prototype to GLB. `instanced_lod.mjs` + `lod_policy.mjs` work with Three.js r180 and its BufferGeometryUtils. `InstancedLodSet(scene, loadedScenesMap, placements)` expects keys `tree-0-0`, etc.; placements contain unique `id`, `kind`, `variant`, Z-up `position`, `yaw` degrees, positive XYZ `scale`. It converts to Three.js Y-up once, batches by spatial tile/material/level, updates bounds when matrices change, and retains instanceId→semantic ID picking. Call `update(camera, cssViewportHeight)` every rendered frame. `audit()` checks each logical instance occurs in one LOD with matching component IDs.

Pixel-based thresholds use 16% hysteresis. They prevent boundary chatter, not all visible LOD changes. Validate silhouettes and transition size at the actual viewing contract; close inspection remains high detail. `setUnbatched(true)` is a temporary fixed-camera diagnostic baseline, not an alternate production mode. Return it to false before interactive delivery. Dispose the set on scene teardown; shared source materials remain caller-owned.

## Evidence and actual limits

Installed-path tests on 2026-09-23 passed 26 Blender construction/support checks, 12 alignment cases and eight Three.js CPU LOD/identity cases. They include nondefault architecture, roof member attachment, outward arc-end landings, solar panel support in all LODs, a genuinely curved ground surface, sloped caps, missing-hit failures, malformed input, caller-scene preservation, stable IDs and disposal. The earlier integrated browser demonstration supplied additional visual/performance observations, but its assets precede the final adapter corrections. Do not use those earlier images as acceptance for revised output.

Use the existing geometry/layout/scope and display auditors to bind project evidence to current geometry and renderer hashes. The project-specific combined evidence auditor remains in its proof directory; it is not a generic acceptance certificate. Independent operation tests prove callable behavior; they do not certify the full reference scene, global collision freedom, or final appearance.
Maintain the reference-derived inventory independently of generated object counts. A capability test covering six categories still leaves the other original-reference categories unbuilt; report whole-scene completeness separately. Do not count this as the original image's 95% acceptance.

Mac Blender 5.2 / Three r180 tested. Modeling and checks do not require CUDA. NVIDIA hosts can use the same CPU geometry path; CUDA/OptiX availability and actual output must be verified on the target host via `probe_3d_platform.py` and a render test. No NVIDIA hardware claim follows from Mac tests. No model weights, paid services or global Blender preferences are needed for these helpers.

Community references: [Sverchok author discussion](https://blenderartists.org/t/wip-sverchok-parametric-nodes-for-architects/557250), [OSArch spatial topology](https://community.osarch.org/discussion/131/topologic-redefining-bim-through-spatial-topology-information-and-grammars/p19), [Three.js InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html), [LOD hysteresis](https://threejs.org/docs/pages/LOD.html). These informed tool selection; Sverchok/Topologic are not claimed installed or tested by this recipe.
