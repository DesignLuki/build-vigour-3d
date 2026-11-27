# Large-scene clarity, motion stability and runtime cost

Read for large environments, browser blur/aliasing, distant dragging flicker, or performance tuning. Use the approved viewing and device contract; there is no universal polygon, FPS, DPR, shadow-map, or distance limit.

## Diagnose the image before optimizing

Capture the failing camera, range, viewport, device pixel ratio, renderer revision and movement. Reproduce the same route after each change. Change one suspected cause at a time.

| Symptom | Distinguishing test | Appropriate direction |
| --- | --- | --- |
| Alternating faces/triangles during distant drag | persists with shadows disabled; depth/overlap inspection | remove proven duplicates, correct actual separation, improve depth precision |
| Dark speckles or strips that track light | disappears when shadow contribution is disabled | shadow coverage, normal/bias convention, receiving surfaces |
| Fine edges or repeated panel grids sparkle | outer geometry is stable; varies with pixel density/filtering | adequate sampling, AA, mipmaps, roughness/normal filtering, approved LOD |
| Broad transparent regions change order | opaque substitute is stable | transparency grouping/sorting/depth strategy |
| Objects change shape at specific ranges | reproducible threshold or visibility boundary | LOD hysteresis, transition and culling bounds |
| Entire image is soft with jagged fine edges | drawing buffer smaller than intended physical output | repair pixel ratio and post-processing resolution before sharpening |

Several causes can coexist. A still screenshot cannot distinguish all of them. AO/bloom can be disabled for diagnosis but should not be blamed without an A/B test.

## Coordinate and depth discipline

Audit actual bounds and outliers before choosing near/far. Keep the near plane as far from zero and the far plane as close as the required camera domain permits. Do not clip required content to obtain precision. Refit safely when the allowed domain changes.

Large vertex magnitudes can lose precision independently of the depth buffer. Recenter local geometry or use spatial origins while preserving world transforms, normals, instance transforms, animation and picking. Test invariants before/after, including mirrored transforms.

Remove only proven duplicate surfaces. For intentional close layers such as paint, field markings or decals, establish a consistent physical/decal strategy. Blanket shader displacement or polygon offsets can break silhouettes, reverse sign under another depth convention, and hide deeper errors.

Choose conventional, reverse or logarithmic depth from actual renderer support and precision needs. Three.js reversed depth requires the relevant capability/extension; verify it in the runtime. Test fallback paths separately, including custom shaders, shadow comparison, post-processing depth reconstruction and offsets. A successful preferred path does not certify a fallback. See [WebGLRenderer capabilities](https://threejs.org/docs/pages/WebGLRenderer.html).

## Clarity is an end-to-end pixel contract

Treat responsive sizing as renderer correctness, not only page layout:

- let CSS own the canvas display size; make the canvas fill its container and render it as a block so inline whitespace cannot alter the layout;
- distinguish CSS display pixels from the canvas drawing buffer. On container resize, browser zoom, display change, or each render pass, compare the actual buffer with `floor(clientWidth × effectiveRatio)` and `floor(clientHeight × effectiveRatio)`;
- resize only when those physical dimensions changed, and call `renderer.setSize(physicalWidth, physicalHeight, false)` so Three.js does not overwrite the CSS layout;
- compute a perspective camera's aspect from the CSS display width/height, then update its projection matrix. Recompute an orthographic camera's frustum from the same display contract;
- prefer an explicit drawing-buffer calculation over a hidden global pixel-ratio multiplier when screenshots, post-processing, `gl_FragCoord`, GPU picking, pixel reads, or 2D compositing need exact physical dimensions. Do not multiply by device pixel ratio manually and also configure a renderer pixel ratio;
- cap excessive total buffer pixels with a proportional scale such as `sqrt(maxPixels / requestedPixels)`, preserving aspect. The cap and minimum effective ratio belong to the project quality/performance contract, not a universal constant;
- propagate the actual physical buffer size to composers, full-resolution render targets, resolution uniforms, picking buffers, FXAA/SMAA inputs, and screenshot evidence. Resizing only the visible canvas leaves these paths blurry or misregistered.

Test resize behavior inside the real host layout, including resizable sidebars, split panes, embedded cards, fullscreen transitions, browser zoom, and display changes. A `window.resize` listener alone is insufficient when the canvas container can change without the window changing.

Measure independently:

1. CSS viewport size;
2. device/native pixel ratio, including browser zoom/display changes;
3. effective renderer pixel ratio and any approved cap;
4. actual canvas drawing buffer;
5. full-resolution final compositing buffer;
6. deliberately reduced intermediate passes, if any;
7. actual MSAA/post-AA configuration and output resizing.

The expected full-resolution dimensions are approximately CSS dimensions multiplied by effective pixel ratio, subject to integer rounding. Do not compare different physical output sizes as if only lighting changed. An intentionally half-resolution AO pass is different from accidentally half-resolution final color.

With post-processing, canvas antialiasing alone does not prove the offscreen render target is multisampled. Inspect the actual target and supported sample count. MSAA helps geometric edges but does not solve every specular or fine-texture shimmer. Temporal accumulation needs motion/reset tests; FXAA or excessive temporal blending can soften fine façades. Choose AA from the observed failure and the quality budget.

Retina output can require substantially more pixels. Set an explicit quality floor, measure the cost, and optimize the expensive work. Do not silently cap DPR to one for a cleaner FPS readout. Conversely, do not force DPR two on every device. Label any adaptive-quality floor and validate its minimum state.

Benchmark flags, forced DPR and debug overlays must not leak into the normal entry. Recheck resizing, reload, switching displays where available, and clean-URL defaults.

## Optimize where the measured cost lives

Measure frame-time distribution in motion on the target device, load/decode time, draw calls, submitted triangles and separately scoped memory estimates. Do not call an ArrayBuffer sum total GPU memory. Download compression, decoded CPU geometry, GPU geometry, texture allocation and render targets are different budgets.

Prioritize as justified by measurements:

- retain shared geometry/materials and instance repeated objects;
- group spatially so culling can exclude invisible regions, while preserving semantic ownership;
- verify sparse cells still share source geometry: a one-instance batch can otherwise accidentally clone a large mesh;
- use visibility/LOD decisions based on projected error and approved views, retaining identity and silhouette;
- add hysteresis or a validated transition to avoid range-boundary popping;
- use mipmaps and supported texture compression when their visual cost passes; geometry quantization is not mathematically lossless;
- stream sectors only when loading/memory limits justify the lifecycle and transition complexity;
- reuse depth and static calculations where safe; avoid unnecessary full-scene shadow/probe passes.

A single giant merged mesh may reduce draw calls and worsen culling. More batches may improve frame time, but increase overhead or duplicate buffers. Measure both costs and verify world coordinates, picking, UVs and material bindings. Keep the editable master independent of runtime optimizations.

For static scenes, on-demand rendering can reduce idle load. Invalidate on camera/control damping, resize, data, material/light changes, asset completion and required animation. Idle zero FPS is not failure when nothing changes; a frozen required animation is. Restore render-loop state after hide/show or remount.

## Evidence record and optional deterministic check

Use project-local evidence. Record at least:

```json
{
  "ready": true,
  "viewport": [1600, 900],
  "nativePixelRatio": 2,
  "pixelRatio": 2,
  "drawingBuffer": [3200, 1800],
  "postProcessingBuffer": [3200, 1800],
  "benchmark": false,
  "errors": []
}
```

Values are illustrative, not defaults. `postProcessingBuffer: null` means explicitly no full-resolution post-processing stage; omission means unknown. Also retain camera/FOV/near/far, movement and duration, asset/build revision, browser/device, active depth/AA/quality mode, frame-time distribution and capture paths. Report hardware or fallback tests that were unavailable.

Run the bundled checker when using this record shape:

```sh
python3 <skill-dir>/scripts/audit_display_record.py <project>/evidence/runtime.json
```

Optionally add `--min-pixel-ratio` with the SPEC's agreed floor. The checker verifies reported pixel consistency, readiness and reported errors; it does not interrogate the GPU, prove screenshot provenance, judge beauty or issue visual approval. Missing required evidence stays incomplete. Pair its result with full-size visual inspection and moving-view evidence.
