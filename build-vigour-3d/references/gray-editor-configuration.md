# Direct gray-editor configuration

The bundled template is `assets/threejs-gray-scene`. Configure semantic edit ownership in `public/editor-config.json`; do not embed project IDs, coordinates or parking membership in reusable TypeScript. Existing reliable Three.js projects should implement the same interaction contract using their own coordinate/lifecycle adapters.

## Configuration

A `null` config derives editable IDs from the current plan: unlocked objects except roads/paths, plus parking areas explicitly unlocked by the derived config. Vehicles whose centers are inside exactly one parking proxy are grouped with it; this is a bootstrap inference, not spatial evidence. Ambiguous or unmatched vehicles remain independent. Verify membership and replace with an explicit config when relationships matter. Existing explicit locks are otherwise respected.

```json
{
  "editableIds": ["office", "parking", "trees"],
  "unlockedIds": ["parking"],
  "groups": [{ "objectId": "parking", "memberIds": ["parked-car"] }],
  "connections": [{ "objectId": "office", "pathId": "entry-path", "side": "south", "roadY": 5 }]
}
```

IDs and the road edge in this example are placeholders. Derive actual IDs/edges from the scene plan. `unlockedIds` is an explicit override for selected roots without changing the source plan or its hash. Group members remain world-space scene objects, are not editable roots themselves, and may have only one owner. Groups are one level deep. The runtime validates IDs, duplicate ownership and connection inputs instead of silently using stale example mappings.

The bundled path binding updates an axis-aligned root's north/south entrance to a horizontal road edge in plan Y. It does not route roads or validate general circulation. For a rotated building, another road direction, curved routes or support relationships, provide a scene-specific connection adapter and run the spatial gate; do not invent a binding that appears attached in one view.

The quick editor warning uses conservative planar bounds. It catches obvious overlaps and site boundaries, excludes a group's own members, and must not be presented as the full geometry/layout acceptance gate. Complex allowable overlaps and non-ground scenes need their own spatial rules.

## Persistence and evidence

`npm run dev` provides `/__gray/layout` using a fixed local `review-state/` directory; sources stay in `public/`. Source hash and project/object identity isolate drafts from changed plans. The browser additionally retains its draft by project and source hash. Preserve existing source plans, local keys and committed versions when upgrading an already-used project.

**完成调整** commits an `under-review` revision and current camera; later edits become a draft. This is separate from explicit human approval. Freeze only the exact reviewed content after that approval, using `createVersion` from `src/plan.ts`, and archive the frozen JSON with its reviewed parent hash.

For evidence automation, read `window.__grayReview.getState()` and call `await window.__grayReview.captureEvidence()` after completion. Save returned `plan`, `summary`, `display`, `warnings` and each capture's decoded PNG under the project evidence directory. Capture objects include the preset ID and exact camera; all are bound to the returned plan hash. The operation rejects unsaved/stale plans and restores the interactive camera. Canvas PNGs exclude DOM labels; use browser-level captures when labels are acceptance evidence. Keep capture/freeze controls out of the user's simple adjustment panel.

A production static build has no Vite development write endpoint. Use the JSON download fallback or supply a durable storage adapter; do not promise project-file autosave on static hosting.

## Regression checks

After development, perform adversarial review before running tests. Validate fresh initialization with both the bundled example and a differently named multi-object plan, then check:

- no edit-mode toggle; direct pick/drag for buildings, parking and vegetation;
- picking a vehicle selects its parking root, all members and entry paths follow, and cancel/undo restore the whole group;
- footprint and height changes preserve one another, the root base and member offsets; repeated resizing does not accumulate meaningful drift;
- blank-space orbit, wheel zoom, Escape, pointer cancellation/release outside the canvas, blur and multitouch recover controls;
- old drafts restore, the first edit after review/freeze applies, saving/reloading preserves layout and camera, and storage failures are disclosed;
- both sliders fit narrow layouts; the normal viewport and picking obey the responsive render contract;
- reviewed evidence hashes match current content, all declared camera presets are captured, and capture restores the live camera;
- invalid IDs, duplicate group ownership and unsupported path bindings fail clearly. Run full spatial/coverage checks on the actual scene separately.
