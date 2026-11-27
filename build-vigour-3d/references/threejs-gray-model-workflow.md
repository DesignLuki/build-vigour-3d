# Three.js Gray-Model Approval Workflow

Use this workflow when creating or materially revising a spatial layout. Reuse an approved layout for model integration and bounded visual or interaction repairs.

## Outcome of the gate

The gate freezes a reviewable spatial and visual-composition contract:

- site size, object scale, relative position, orientation, and primary clearances;
- primary camera and required fixed camera presets;
- foreground, middle-ground, background, silhouette, occlusion, and rough light direction;
- stable semantic object IDs that later assets and scene-bound data can reuse.

It does not approve final geometry, materials, textures, equipment detail, production lighting, performance, data correctness, alarms, or interaction completeness.

## Default participation: direct manipulation

Use the bundled direct editor by default, including when adding gray mode to an existing Three.js runtime. Do not ask users to choose an editing mode when this default meets the approved task.

- Click a semantic object and drag it along the ground plane. Dragging an object must not orbit the camera; dragging blank space orbits, and the wheel zooms.
- Buildings, parking areas and vegetation groups are editable when present. Each tree group is a unit unless individual-tree editing is requested. Clicking a parked vehicle selects its parking group; moving, resizing, cancelling and undoing the group include every member.
- Show exactly two size sliders for the selection: **宽窄** changes footprint X/Y together; **高矮** changes Z independently. Each starts at 100% of the source-plan dimensions, with the bundled 50–200% range as a reversible default. Preserve the other axis and root ground elevation; supported group members follow their root's transform.
- Keep the default UI to selection feedback, two sliders, camera reset, save status and **完成调整**. No edit-mode toggle, axis gizmos, numeric XYZ, rotation, measurement, category tree or version panels are required in the user flow.
- Autosave drafts, support keyboard movement and undo/redo, cancel interrupted drags, and recover camera controls. Do not claim a successful save when both browser and project storage fail.

Use view-only confirmation when explicitly requested. Rotation, independent X/Y proportions, individual-tree editing or a full scene editor require a bounded extension of the SPEC; do not add them to the default flow.

Read [gray-editor-configuration.md](gray-editor-configuration.md) when authoring or adapting editable roots, member groups, path connections, persistence or evidence capture.

## Choose the integration route

- If the destination already has a reliable Three.js runtime, add a temporary gray-model mode inside it. Reuse its camera convention, renderer, coordinate adapter, and scene lifecycle, but isolate review UI and proxy materials from production assets.
- Otherwise create an isolated workspace from the bundled template:

```bash
python3 scripts/init_threejs_gray_scene.py /absolute/output/path
cd /absolute/output/path
npm install
npm run dev
```

To start from an existing plan:

```bash
python3 scripts/init_threejs_gray_scene.py /absolute/output/path --plan /absolute/scene-plan.json \
  --editor-config /absolute/editor-config.json
```

The initializer refuses to overwrite an existing path. `--editor-config` is optional; without it, the runtime derives IDs from the supplied plan rather than retaining example IDs. Review inferred parking membership and author explicit groups/connections for delivery.

## Scene-plan contract

The source of truth is a versioned JSON scene plan validated by `assets/threejs-gray-scene/scene-plan.schema.json`.

- World units are metres.
- The external contract is right-handed Z-up: X is east/right, Y is north/forward, Z is elevation.
- Three.js conversion is `[x, y, z] -> [x, z, -y]`; never scatter axis swaps through scene code.
- Every object has a stable ID, category, primitive proxy, transform, and evidence status.
- `confirmed` means controlled by an authoritative dimension or spatial source. `inferred` and `unverified` must stay visible as uncertainty, not silently become facts.

Plan lifecycle:

`draft -> saved -> under-review -> frozen`

- Browser edits change only the current draft.
- Every explicit save creates a new immutable revision with a content hash; it does not overwrite an earlier version.
- Only an explicit user confirmation may create a frozen version.
- Editing a frozen version begins a new draft revision; the prior frozen version remains available.
- In local development, drafts persist to `review-state/latest.json`; explicit completion writes an immutable `review.rREV.HASH.json` with status `under-review` and the current camera. Local browser storage also keeps a recovery draft.
- Static deployments need a project storage adapter or the download fallback; Vite preview/build does not provide the development save endpoint. Preserve downloaded committed versions under the project root.
- **完成调整** saves a review version; it never means user approval or freezing. After explicit user confirmation, the agent creates and archives a frozen successor using `createVersion(reviewedPlan, 'frozen')` in `src/plan.ts`, preserving `parentHash`.

## Build and review loop

1. Derive a semantic object table and spatial plan from authoritative evidence.
2. Add only enough proxy geometry to judge spatial relationships and visual composition.
3. Run schema and spatial checks before presenting the result. Invalid dimensions, duplicate IDs, broken coordinate rules, or critical boundary violations block review.
4. Provide all three forms of evidence:
   - interactive browser preview;
   - fixed screenshots from declared camera presets;
   - generated layout summary covering site, cameras, objects, dimensions, position, rotation, evidence status, and validation findings.
5. Ask for explicit confirmation of scale, layout, camera/composition, and rough lighting.
6. Revise until confirmed, then save a `frozen` plan and retain its revision and hash in the decision ledger.

After completion, use `window.__grayReview.captureEvidence()` for hashed fixed-preset WebGL captures and the layout summary; archive its output in the project evidence directory. It rejects drafts or stale hashes and restores the interactive camera after capture. The bundled canvas export captures WebGL content, not DOM-based labels. If labels are acceptance evidence, take browser-level screenshots from the same frozen plan and camera presets.

## Replace proxies with detailed assets

Detailed assets inherit the frozen object's semantic ID, world transform, interaction/data root, and required anchors. Record asset-local origin, orientation, native units, pivot, and bounding dimensions before replacement.

Do not reshape a detailed asset merely to hide a layout error. If replacement reveals a material mismatch in footprint, height, clearance, sightline, camera composition, or support relationship, reopen the plan as a new draft and repeat gray-model approval for the affected scope. Cosmetic differences that preserve the frozen spatial contract do not invalidate it.

The frozen plan proves only the reviewed spatial/composition state. It is not evidence of final visual fidelity, process correctness, engineering accuracy, performance, or interaction quality.
