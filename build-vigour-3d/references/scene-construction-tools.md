# Construction helpers — verified scope, not a scene-quality promise

Use these when the bottleneck is planning/generation, not merely detecting errors. Read the exact adapter before calling it. Keep the version at V3.1.0. All tools are project-local; no global Blender preference changes. Honor existing acquisition authorization.

## Selection by failure

| Failure | Tool and adapter | Verified capability | Boundary |
|---|---|---|---|
| Roads are disconnected or run through houses | NetworkX 3.6.1 + Shapely, `route_site_roads.py` | Route between declared world-space ports around buffered building footprints; produce one unioned pavement | **Flat parcels only**. Refuses different elevations. No automatic turning-radius, highway junction, slope, ramp or bridge design |
| Buildings are moved to match a screenshot | SciPy 1.18.1, `fit_reference_camera.py` | Fit orthographic/perspective cameras to fixed 3D anchors using bounded robust least squares | Synthetic known-camera and held-out-anchor tests only. Cannot infer true scale/depth/hidden geometry from one image; residual is not a fidelity score |
| School/context buildings are only boxes or front-facing decals | Building Tools 1.0.13, `modeling_adapters.py` + `detail_asset_adapters.py` | Rectangular floors, roof, recessed upper windows on four sides, one closed front door; closed mesh after save/reopen | The current opening adapter uses 5 windows per wall and is tested on 16×10m, three 3.2m floors. Adapt/test for other proportions. Does not generate hero curtain walls or usable interiors |
| Trees are low-detail blobs | Sapling Tree Gen 0.3.7, `static_tree` | Seeded small-maple preset, real branches/leaves, mesh conversion and GLB export | Static only; no verified wind/rig. Species must suit reference. Close-view prototype is too expensive to scatter blindly over a city |
| Flat colors, absent material response/environment reflection | Poly Haven, `fetch_polyhaven_asset.py` + `pbr_material` | Explicit small CC0 PBR/HDRI downloads with hash/size checks; UV/color/normal channels survive GLB | Sample material choice/resolution is not final art direction. PBR maps and HDRI do not replace tuned light/shadow, UV scale and material matching |
| Repeated geometry data bloats delivery | glTF Transform 4.5.0, `dedup_gltf_lossless.mjs` | Byte/numeric-identical accessor sharing; preserves nodes, extras, transforms, material/texture values after reopening | Static assets only; no FPS/draw-call claim. No blanket optimize, simplify, quantize, texture resize, node pruning or material merging |

## Installation and operation

Use an explicit project path, Python >=3.12, and Node >=20 for optional glTF tools:

```sh
python scripts/setup_spatial_tools.py --project /absolute/project --with-gltf-tools
```

The installer places Python under `project/tools/venv`, add-ons under `project/tools/addons`, and optional npm packages under `project/tools/node`. Keep the generated npm lockfile with project evidence; it pins transitive dependencies. Versions/archive hashes are in `spatial-tools-lock.json`. Run the actual operation and save/reopen/export a sample before claiming a new host compatible.

### Road plan → actual pavement

```sh
project/tools/venv/bin/python scripts/route_site_roads.py plan.json roads.json
```

`plan.json`: `boundary` XY polygon; `obstacles` objects with unique `id` and `polygon`; `ports` mapping stable IDs to XYZ; `pairs` of endpoint IDs; positive `width` and nonnegative `clearance`, in metres. Z must be identical for this adapter. Keep entrances on valid clear landings, not inside an inflated building footprint.

The result supplies routes and a GeoJSON pavement polygon/multipolygon. Triangulate the **unioned polygon with holes**, not each intersecting strip separately. Extrude actual pavement thickness to its designed support; recalculate normals/check manifold edges. Trim adjacent paving against road geometry to avoid same-height overlaps. A graph path does not prove vehicle turning radii, intersection safety, supporting terrain, or an entrance's final built connection. Run the existing geometry/layout/access gates on generated meshes.

For slopes/elevated roads, use the designed 3D alignment and support helpers in [campus-capabilities.md](campus-capabilities.md): `graded_roads.py`, `graded_road_mesh.py` and `surface_contracts.py`. They preserve a 3D centreline, grade profile, explicit deck continuation ports, piers/abutments and measured clearance. Two lines crossing in XY do not create a junction. The flat adapter must fail rather than flatten or silently bypass this work.

### Camera fitting after world layout

```sh
project/tools/venv/bin/python scripts/fit_reference_camera.py anchors.json camera-fit.json
```

Input includes `world_points` Nx3, matching `image_points` Nx2 in original-image pixels from the top-left, and `image_size` [width,height]. Require at least eight noncoplanar, spatially distributed anchors, including roof and ground points. Hold out additional observations for independent verification. World anchors describe the approved hypothesis, not measurements recovered from the old model.

Both projections are reported. `parameters` are yaw degrees from +X, elevation degrees above XY, then orthographic log pixels-per-metre/cx/cy or perspective log camera-distance/log focal-pixels/cx/cy. The target is the centroid of the fixed input anchors. The projection function is the coordinate authority; apply the same axes/units when converting to Blender/Three.js. Do not silently change layout to reduce residuals. Review competing projection fits, uncertainty, and secondary views before selecting a camera; the current script does not auto-certify the correct projection.

### Building and vegetation operations

In a factory-startup Blender process, add `project/tools/addons` and this skill's `scripts` to `sys.path`; import/register `building_tools` and `sapling_tree_gen`. Create rectangular buildings with `building(...)`, then `add_school_openings(obj)`. The latter selects walls by orientation/height and rejects unexpected topology. Door surfaces are closed exterior geometry, not an indoor access simulation.

`static_tree(name, xyz, height, seed, bark, leaf)` returns semantic root plus branch/leaf meshes. `xyz` must come from a valid measured support, not an image coordinate or unverified Z=0 fallback. Three tested seeds do not validate all presets. Preserve separate semantic trees; share repeated prototypes at runtime, prepare silhouette-preserving LOD and inspect distant motion before mass scatter. Leaves are intentionally two-sided surfaces and require foliage-specific geometry checks rather than the building-solid rule.

### Material sourcing and transfer

```sh
python scripts/fetch_polyhaven_asset.py concrete_floor_02 --channels Diffuse Rough nor_gl --resolution 1k --output project/assets
python scripts/fetch_polyhaven_asset.py kloofendal_48d_partly_cloudy_puresky --channels hdri --resolution 1k --output project/assets
```

These are tested samples, not required visual choices. The downloader uses an identifying User-Agent, verifies provider MD5/size, and records SHA-256, channel, source and CC0 license. Live API use requires visible Poly Haven credit; downloaded CC0 assets themselves do not. No reference/model uploads.

`pbr_material` creates glTF-friendly image nodes: diffuse sRGB, roughness and OpenGL normal Non-Color, with explicit UV scale on geometry. Do not assume procedural DCC nodes export. Pack images when saving `.blend`; separately supply renderer-owned HDRI, sun, shadows and color management in the web scene. Check actual exported slots, not only Blender nodes. The prototype's 1K maps demonstrate wiring; choose delivery texel density from closest-view requirements.

### Conservative GLB preparation

```sh
node scripts/dedup_gltf_lossless.mjs project/tools/node input.glb output.glb evidence.json
```

Different input/output paths are required. The adapter writes a pending file, reloads it, and compares per-node primitive attribute values/indices, matrices, semantic extras, hierarchy, materials, cameras and image bytes. Any mismatch rejects output. It rejects animated/skinned models because those invariants are not covered. Run glTF Validator and actual browser views afterward. This stage never replaces instancing, sensible foliage budgets, LOD, loading strategy or measured performance work.

## Host evidence and next priorities

2026-09-17: Mac arm64 / Blender 5.2.0 / Python 3.12 actual tests cover routing failure cases, known-camera recovery, closed building openings, three static tree seeds, texture channels, saved `.blend` reopening, and static GLB dedup invariants. See the project's `tool-strengthening/evidence` and report for actual run hashes/browser results. These tools do not depend on CUDA; Linux/NVIDIA installation and runtime remain **not hardware-tested**. TRELLIS.2 keeps its separate optional Linux/NVIDIA route.

The previously missing construction operations now have bounded adapters in [campus-capabilities.md](campus-capabilities.md). Project work still includes reference-specific facade/roof/brand matching, approved elevated-road topology/grades, scene-wide LOD tuning, reference annotations, camera conversion and full-scene visual acceptance. Installing an adapter does not complete those project decisions.

Research exclusions: MRoadGen's inspected public repository contained README/LICENSE but no usable generator asset at inspection time; it was not installed. fSpy is a conditional perspective-calibration alternative, not required for the orthographic sample. Infinigen/BlenderProc remain optional isolated candidates because their larger dependency/version costs have not yet demonstrated benefit for this case.

Primary sources: [NetworkX](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html), [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html), [Building Tools](https://github.com/ranjian0/building_tools), [Sapling](https://extensions.blender.org/add-ons/sapling-tree-gen/), [glTF Transform](https://gltf-transform.dev/), [Poly Haven asset license](https://polyhaven.com/license), [API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md), [MRoadGen](https://github.com/MaartenNauta-Pathtrace/MRoadGen).
