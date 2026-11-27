# Spatial and modeling tools: Mac / NVIDIA routes

## Default route and evidence

Use Blender evaluated meshes/BVH for world-space support and geometry checks, and [Shapely](https://github.com/shapely/shapely) for planar layouts. Shapely ignores Z in geometric analysis, so combine it with explicit height bands and the mesh checks. Neither is a scene-understanding model: the agent must author a physically plausible semantic plan, disclose inferred depths, and review multi-view evidence.

The tested 2026-09-17 configuration is macOS arm64, Blender 5.2.0 LTS, isolated CPython 3.12, Shapely 2.1.2 and NumPy 2.5.3. The library route is GPU-independent. NVIDIA execution has not been hardware-tested in this case. Do not carry local capability claims to another machine without running the suite there.

Pinned sources, versions and SHA-256 values are in [spatial-tools-lock.json](spatial-tools-lock.json). Source packages remain under the chosen project's `tools` directory, with their original licenses. Do not install packages into Blender's embedded Python or overwrite the user's default add-ons merely to make a probe pass.

## Setup and validate

Use an existing explicitly authorized tool-install route. After confirmation, run with CPython 3.12:

```text
python scripts/setup_spatial_tools.py --project ABSOLUTE_PROJECT_DIRECTORY
```

Then use that project's `tools/venv/bin/python` (Windows: `tools/venv/Scripts/python.exe`) to run:

```text
scripts/probe_3d_platform.py --blender BLENDER_EXECUTABLE --output PROJECT/evidence/platform.json
scripts/run_spatial_suite.py --blender BLENDER_EXECUTABLE --output PROJECT/evidence/spatial-suite --addons PROJECT/tools/addons
```

An installed package is not verified. Missing wheels/ABI incompatibility must produce an unavailable route, followed by a reviewed alternative environment/version and a new lock entry; do not silently unpin or downgrade quality. Tests run in disposable factory-startup Blender processes. The live GUI/MCP scene stays intact. When editing the live scene through MCP, independently verify the intended scene identity and save a recoverable copy first.

## Modeling operations verified on the local Mac

### Building Tools 1.0.13 — MIT

[Official repository](https://github.com/ranjian0/building_tools), [release](https://github.com/ranjian0/building_tools/releases/tag/v1.0.13).

The upstream README explicitly states Blender 4.0 compatibility. A local Blender 5.2 smoke test successfully generated a rectangular footprint, three storeys with slabs and a boxed gable roof, exported GLB, saved .blend and reopened it. Enable those operations only; windows, doors, balconies and other floorplan/roof variants need their own representative test before production.

Actual topology inspection found an open four-edge base in that generated building. `scripts/modeling_adapters.py` caps only this verified planar bottom ring, recalculates normals and rejects any remaining non-manifold edges. Other openings trigger inspection rather than automatic hole filling. Use this adapter and preserve its repair record; successful generation/export alone did not prove a closed solid.

Use it to generate construction from approved footprints, not to invent the whole site. An architectural kit still needs real facade depth, openings, thickness, foundations, junctions and material assignment. Generated boundaries/normals/closure must enter spatial checks. Do not imply the small smoke building matches the reference's visual detail.

### A.N.T. Landscape 0.2.0 — GPL-2.0-or-later

[Official Blender extension](https://extensions.blender.org/add-ons/antlandscape/), [source](https://projects.blender.org/extensions/ant_landscape).

Official extension minimum version is Blender 4.2.0. Local Blender 5.2 testing verified the `hetero_terrain` mesh operator and save/export/reopen. Terrain parameters must serve the approved geographical layout. Ground dependent assets from evaluated terrain after every terrain change; do not use image-position height guesses or a Z=0 fallback. Close terrain edges/bottom when visible from the allowed camera domain, while retaining an explicit top support surface.

### Conditional camera calibration

[fSpy](https://github.com/stuffmatic/fSpy) and its [Blender importer](https://github.com/stuffmatic/fSpy-Blender) are GPL-3.0. They calibrate a perspective camera from suitable image evidence; they do not reconstruct object depth, ground elevation, hidden geometry or absolute scale. Not tested in the current environment. Use only after sufficient perspective evidence and an importer smoke test; keep an orthographic candidate for near-orthographic/stylized scenes.

## Heavier candidates: evaluate only when they solve a real remaining need

- [BlenderProc](https://github.com/DLR-RM/BlenderProc), GPL-3.0: camera sampling, multichannel rendering, physics and collision utilities. Its current [installation code](https://github.com/DLR-RM/BlenderProc/blob/main/blenderproc/python/utility/InstallUtility.py) defaults to Blender 4.2.1 and has Mac ARM support paths. Run in its own versioned environment if selected; never treat the 5.2 GUI as automatically compatible. The [collision code](https://github.com/DLR-RM/BlenderProc/blob/main/blenderproc/python/utility/CollisionUtility.py) documents closed/watertight mesh assumptions for inside checks. No source code was copied into the independent spatial helper.
- [Infinigen](https://github.com/princeton-vl/infinigen), BSD-3-Clause: procedural assets/materials and scene-generation/constraint methods. The main branch has moved to V2; the [nature-stable platform table](https://github.com/princeton-vl/infinigen/blob/nature-stable/docs/Installation.md) supports Mac ARM CPU terrain and Linux CUDA terrain. Pin the actual chosen branch/commit and its matching docs. Do not claim the old branch's support table proves V2 compatibility. Start with an individual asset or bounded layout, not a full random world. Not installed/tested in this case.

These are candidates, not mandatory dependencies or automatically selected generators. Prefer a smaller proven route when it meets the visual contract.

## Optional NVIDIA asset generation adapter

[TRELLIS.2](https://github.com/microsoft/TRELLIS.2) and its [official model card](https://huggingface.co/microsoft/TRELLIS.2-4B) use MIT licensing, with dependencies checked separately. Officially tested system: Linux; minimum 24GB NVIDIA VRAM; recommended CUDA toolkit 12.4; documented validation GPUs A100/H100. Windows/WSL2 and other GPUs need separate evidence. Mac does not run this CUDA backend natively.

`scripts/trellis2_asset_job.py` provides an **unverified-on-GPU** adapter for a separately provisioned official environment and local weights. It performs no upload, install, cloud rental or automatic weight download. The Mac route uses deterministic Blender tools or receives externally generated assets through the same import contract.

Job example (all paths refer to the execution machine):

```json
{
  "asset_id":"courtyard_sculpture",
  "image_path":"/project/input/object.png",
  "weights_path":"/models/TRELLIS.2-4B",
  "output_dir":"/project/generated/courtyard_sculpture",
  "seed":0,"max_triangles":100000,"texture_size":2048
}
```

Run `python scripts/trellis2_asset_job.py --job job.json` in that prepared environment. A successful inference is only `GENERATED_PENDING_SPATIAL_AND_VISUAL_REVIEW`, never scene acceptance. Record the actual source commit, weight revision, dependency versions, GPU, timings and peak memory when first tested. Inspect scale, all sides, material channels, manifold status, semantic separation and export behavior. Generated normalized coordinates need deliberate world-scale assignment. Small holes/topological artifacts are acknowledged in the model card.

Use image-to-3D for suitable isolated decorative/organic assets. Exact logos, repeated architectural facade rhythms, bridge connectivity, support relationships and site layout stay under deterministic construction and explicit constraints. The generator cannot serve as proof of an inferred hidden city layout.

## Additional construction adapters

See [scene-construction-tools.md](scene-construction-tools.md) for the tested NetworkX/SciPy/Sapling/Building Tools facade/Poly Haven/glTF Transform routes, commands, limits and evidence. These generate or prepare assets; the existing spatial and visual gates still apply.
