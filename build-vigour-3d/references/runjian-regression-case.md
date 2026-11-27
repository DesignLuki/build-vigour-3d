# Runjian campus regression case

Case evidence from a September 2026 FBX-to-Blender/GLB/browser project. These observations motivate checks; they are not universal settings or a finished reference-quality benchmark.

## What the case actually contained

The user supplied the campus FBX and one authoritative render. The work restored material identities, preserved existing brand geometry, produced an editable `.blend` and a browser GLB, and added orbit/free-flight presentation. The entire campus was not modeled from scratch.

The exported scene contained about 42.9 million triangles including repeated instances, and a roughly 93.9 MB GLB. Blender export visibility counted 9,540 meshes; browser primitive splitting produced 10,858 meshes. These counts describe different stages and are not interchangeable measures of visual detail.

Six 512-pixel procedural base-color textures helped establish material classes. They were not a complete high-quality normal/roughness/indirect-light texture set. Later browser lighting/depth/clarity fixes did not regenerate the Blender master or GLB.

## Failure → evidence → reusable lesson

| Failure or limitation | Observed evidence | Lesson |
| --- | --- | --- |
| Large model still looked flat | uniform ground response, limited material/light separation relative to reference | approve a material/light sample in the delivery renderer before scene-wide repetition |
| Roof and sports-field faces flashed during distant drag | disabling shadows did not remove the failure; improved depth handling fixed the reported broad interference on the tested path | distinguish depth conflict from shadow artifacts and texture aliasing using motion |
| Preferred depth path worked better than fallback | tested browser supported reverse depth; fallback retained some fine interference | record actual capability and test fallback separately |
| Native-resolution output looked soft | CSS 1725×879 on a DPR-2 display was rendered at DPR 1; correction produced 3450×1758 canvas and compositing buffers | inspect physical output, not only CSS size or FPS |
| Spatial batching increased memory on first attempt | sparse groups cloned large repeated meshes | preserve sharing even when a spatial cell contains one instance |
| After repair, geometry memory fell | measured unique geometry ArrayBuffers changed from 583,977,032 to 416,164,710 bytes | scope the metric; this is not total CPU/GPU memory or a universal speedup |
| Diagnostic files appeared in Downloads | browser-save behavior bypassed the project directory | set the evidence destination before capture and archive only this task's files |
| Side/outer views exposed a finite scene base | initial camera concealed unfinished context | define the viewing domain and inspect boundaries, rooftops and rear views |

One same-tab 12-second local motion sample recorded 115 FPS / P95 10 ms at DPR 1 and 77 FPS / P95 18 ms at DPR 2, with capture overhead. This demonstrates a local quality/cost trade-off, not a cross-device performance guarantee. Idle zero FPS belonged to on-demand rendering and was not a failed motion benchmark.

## Do not promote case values into defaults

- Do not force DPR 2, reverse depth, particular shadow offsets, probe blends, scene coordinates, or 42.9 million triangles on another project.
- Do not call quantized geometry export lossless. Check the visible error and preserve source assets.
- Do not call technical repairs proof that reference lighting, fine PBR detail and secondary-view geometry are finished.
- Do not mistake the correct brand geometry already present in the FBX for a newly verified reconstruction from a blurry screenshot.

## Reusable regression prompts

1. “The model has many polygons but looks flat.” Require a material/light/close-up diagnosis before adding geometry.
2. “It flashes only when pulled back and dragged.” Require the original moving reproduction; a still image cannot close it.
3. “High FPS but the façade is blurry.” Inspect native/effective DPR and full-resolution buffers before sharpening.
4. “Reduce draw calls.” Check culling, sharing, memory and picking, not only draw-call count.
5. “Match the logo exactly.” Trace source identity; do not invent lettering.
6. “Keep free flight.” Inspect roofs, backs and scene edges; do not narrow controls silently.

See [visual-detail-and-lookdev.md](visual-detail-and-lookdev.md), [material-lighting-transfer.md](material-lighting-transfer.md), and [large-scene-clarity-and-runtime.md](large-scene-clarity-and-runtime.md) for the conditional recipes.
