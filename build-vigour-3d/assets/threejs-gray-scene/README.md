# Three.js Gray-Model Review

Default gray-model adjustment scaffold for `build-vigour-3d`.

```bash
npm ci
npm run dev
```

Set `public/scene-plan.example.json` to the metres/Z-up source plan. Click and drag buildings, parking areas and vegetation groups directly; drag blank space to orbit. The **宽窄** slider scales X/Y together and **高矮** scales Z independently, keeping the root base fixed. Parking vehicles move and resize with their parent area. Use arrow keys for movement and Cmd/Ctrl+Z (Shift for redo) for undo.

`public/editor-config.json` is `null` by default: editable IDs and uniquely contained parking vehicles are inferred from the current plan. Before delivery, verify this mapping and supply explicit `editableIds`, `unlockedIds`, `groups` and `connections` when needed; see the skill's `references/gray-editor-configuration.md`.

Drafts autosave to browser storage and, with the Vite development server, `review-state/latest.json`. **完成调整** saves an immutable hashed **under-review** version and current camera, not approval. The agent freezes the reviewed version only after explicit user confirmation. Static hosting requires a storage adapter or the JSON download fallback.

For fixed-view evidence, call `await window.__grayReview.captureEvidence()` after completion; archive the returned plan, summary and decoded preset PNGs. It verifies the content hash and restores the current camera. Canvas PNGs exclude DOM labels; browser screenshots are required when labels matter.

Run `npm test` and `npm run build`. CSS controls display size, the camera uses its aspect, and the drawing buffer follows effective pixel ratio with an aspect-preserving 4K-pixel default budget. Adapt that budget to the approved target device. Quick planar overlap warnings do not replace full spatial acceptance.
