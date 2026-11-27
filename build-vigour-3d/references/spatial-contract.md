# World-space contract and executable spatial gates

Use for environments, architecture, multi-object scenes or any view-independent placement problem. Single-image evidence is insufficient to uniquely recover real geometry. State inferred scale, depth and hidden surfaces; retain plausible construction while optimizing the reference view.

## Plan before generating

Create a world-space plan in metres, Z-up. Fix a coherent site boundary, height field/terrain, parcels, road volumes, near/middle/far districts and access routes. Image pixel coordinates constrain camera projection only. Do not unproject arbitrary object heights to create the site plan.

Each building/tower/turbine is a separate semantic asset. A school is several buildings with explicit courtyard gaps and designed corridors, not three intersecting boxes under one ID. A far city is a district with ground elevation, footprints, streets and credible depth, not a row of screen-positioned silhouettes. A pylon needs individual foundations/support anchors; terrain edits invalidate every dependent placement.

Solve hard spatial constraints first; camera matching and facade refinement follow. For uncertain depths, compare several plausible top/side layouts. Use the same plan and asset ID in Blender, export and the browser. Exporting/merging render geometry must retain a separate authoring/validation scene with full identity.

## Contract JSON

The executable format is illustrated below. Anchor coordinates are local to the named member; the checker transforms them using evaluated world matrices and verifies that they actually lie on the member geometry.

```json
{
  "schema_version": 1,
  "units": "m", "up_axis": "Z", "epsilon": 0.001,
  "scope_collection": "SceneToAudit",
  "objects": [
    {"id":"terrain","role":"surface","justification":"Ground support height field", "members":["TerrainMesh"]},
    {"id":"school_a","role":"solid","members":["SchoolWalls","SchoolRoof"],
     "required_anchor_count":4, "min_clearance":3,
     "parcel":[[-12,-8],[12,-8],[12,8],[-12,8]],
     "support":{"surface":"terrain","max_gap":0.03,"max_embed":0.03,"max_slope_deg":8,
       "anchors":[
         {"member":"SchoolWalls","local":[-8,-4,-5]},
         {"member":"SchoolWalls","local":[8,-4,-5]},
         {"member":"SchoolWalls","local":[8,4,-5]},
         {"member":"SchoolWalls","local":[-8,4,-5]}]}}
  ],
  "allowed_contacts":[], "layout_contacts":[], "keepouts":[], "relations":[]
}
```

Example values are illustrative, not universal building regulations. Derive tolerances and clearance from the project scale/viewing contract. `required_anchor_count` must reflect actual independent feet/foundations, never be lowered to make a failure pass. Terraces and multi-level supports should be split into named surfaces so the topmost ray hit is the intended one.

- `allowed_contacts`: exact `members` pair, `reason`, finite nonnegative `max_aabb_overlap_volume`. Use only bounded designed joins or foundations; never whitelist whole districts, whole categories or arbitrary large volumes.
- `layout_contacts`: exact `assets` pair, `reason`, finite nonnegative `max_area`; only for designed envelope connections.
- `keepouts`: `id`, world XY `polygon`, `z_range`, and explicit `owners` (e.g. piers belonging to that bridge). Buildings cannot occupy road/access clearance.
- `relations`: `assets:[a,b]`, world XY `axis`, `min`, `max` constrain signed centroid separation from A to B. Declare actual district ordering and depth; these numbers remain inferred unless supported by measurements.
- `role`: `solid` for closed architectural masses; `surface` for explicitly explained terrain/water/decal geometry; `airborne` for legitimately flying objects. Never label buildings as surfaces to bypass checks.

## Run both checks

Use `scripts/setup_spatial_tools.py --project PROJECT` after route authorization. Then the isolated Python in `PROJECT/tools/venv` runs:

```text
audit_spatial_scene.py --blender BLENDER_EXECUTABLE --blend SCENE.blend --contract spatial-contract.json --output PROJECT/evidence/spatial
```

The runner reads the saved asset in a separate Blender process; it does not overwrite the scene. It fingerprints the blend and contract, checks for input changes during the run and rejects stale output from an earlier failed process. The Blender phase measures evaluated geometry, coverage, support, connectivity, surface intersections and closed-mesh containment. The Shapely phase derives actual projected envelopes from triangles and checks parcels, overhangs, planar clearance, height bands and district relationships. A Blender-only PASS is not the complete gate.

Any FAIL/ERROR, missing coverage, unsupported instance/curve, open solid or uncertain containment blocks progression for critical content. Convert instances and curves on a validation copy or supply a separately justified conservative collision representation, recording the correspondence and limitations; do not silently omit them.

## Coverage and limitations

Inventory is every renderable geometry object in the named collection and its child collections, including hidden objects. Scope must include the entire delivery scene; show its mapping in the manifest. A perfectly passing tiny collection is not evidence about the full site.

The implementation is conservative and intended for bounded, semantically split assets. It measures connections between member meshes and detects disconnected members, but it is not a general structural solver and does not prove internal construction quality, correct topology or intended identity. Current containment assumes closed components; non-manifold/ambiguous cases require inspection. The per-asset height-band plan test may over-report bridges/arches; split their semantic clearance geometry and document exact local joints instead of disabling the test. Broad scans of massive scenes need spatial partitioning; do not waive coverage for speed.

## Multi-view hard gate

Before materials or bulk generation, inspect a labelled world-space top plan, front, left, right and rear, eight orbit directions and closeups of foundations, school gaps and road/bridge crossings. Views must frame the subject large enough to judge, not just generate files. A sky/terrain silhouette camera can hide errors; add low angles and scene-edge views. Every critical failure blocks even if the reference camera looks convincing.

After implementation, perform adversarial review first. Run `run_spatial_suite.py --blender BLENDER_EXECUTABLE --output PROJECT/evidence/suite --addons PROJECT/tools/addons` with the isolated Python. Negative fixtures must fail for the intended reason; positive fixtures must pass. This proves checker behavior only, not the spatial or visual quality of a different scene.

Re-run after changing terrain, scale, world transforms, roofs, roads, parenting, modifiers, export merging or LOD. Never reuse evidence across different geometry hashes. Retain source files, contract, tool versions, failures and resolved reports under the project root.
# Reference scope and circulation gate

Maintain two denominators: existing generated geometry (spatial audit coverage) and required reference categories/features (scene completeness). Build the latter from the authoritative reference, not from objects that happened to generate successfully. At gray stage require the full spatial mass/network scope; at detail stage require facade, branding, fittings and material evidence. An existing ID only establishes presence, never shape identity or visual fidelity.

`scripts/audit_scene_scope.py` checks a reference manifest against the measured `geometry.json` from a fresh spatial audit. The manifest contains `reference_sha256` and nonempty `requirements` entries with `id`, `observed_feature`, explicit `assets` semantic IDs, and positive `min_count`. Bind stage-relevant requirements; do not require finished signage during massing, and do not omit it from the detail gate.

An optional `flat_circulation` list contains `id`, `assets`, `join_tolerance` and `max_step` in scene units. It checks actual projected pavement connectivity, internal disconnected pieces and conservative level differences for flat surfaces. A projected crossing of elevated roads is not a junction. Nonplanar ramps return unverified and need a separate 3D port/grade check; this helper does not certify bridge supports, useful road width, turn radius or building entrance access.

```sh
python scripts/audit_scene_scope.py --geometry <fresh-audit>/geometry.json \
  --requirements <stage-reference-requirements>.json --reference <image>.png \
  --output <project>/evidence/scope-report.json
```

Combine this limited result with the geometry/layout report and inspected multi-view evidence. Keep `FAIL`/`UNVERIFIED` on scene-level blockers even if checker regression tests pass. Real-scene fault injections are useful when a small fixture could miss integration errors: alter a disposable whole-scene copy, reopen it, and require the expected failure. Preserve the unmodified source and tie reports to hashes.
