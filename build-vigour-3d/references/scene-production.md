# Scene production

Select the stages needed by the active route in [the skill entry](../SKILL.md). Examples of specific fidelity scores apply only when contracted for the project.

## 2. Establish reference authority and fidelity

Classify inputs as reference-image, text-only, existing-scene, or hybrid, and record which source controls composition, identity, style, behavior, and technical constraints.

For a supplied reference image, default to **100% reference execution** unless the user explicitly says only to borrow style or selects a lower fidelity tier. This means:

- do not intentionally simplify or omit visible structure, proportions, edge language, facade rhythm, environment, signature effects, or confirmed interactions;
- disclose any unavoidable deviation before implementing it;
- infer invisible portions using plausible construction without altering the authoritative view's visible silhouette;
- do not describe a deliberate simplification as optimization.

The optional 30/50/70/90/100 tiers express user-controlled simplification, not an automatic quality ceiling. A 100% execution contract is not a promise of pixel identity. If the project target is 90% resemblance, prove at least 90% through declared fixed-view human review while still obeying the 100% no-unauthorized-simplification contract. Read [reference-fidelity.md](reference-fidelity.md).

Extract observable controls, not only mood words: composition, camera, proportion, silhouette, edge sharpness, curvature class, part connections, facade rhythm, material separation, local contrast, contact shadow, atmospheric depth, detail density, category identity, signature elements, and anti-goals such as “not boxy,” “not toy-like,” “not milky,” or “not uniformly rounded.”

## 3. Design semantic structure before detail

Do not begin detailed modeling from an unreviewed pile of primitives.

For architecture or environment-heavy scenes, first create:

1. a semantic object table with identity, purpose, scale evidence, visible features, interaction ownership, and LOD signature;
2. a connection graph describing support, attachment, access, enclosure, circulation, and finish;
3. an environment plan that establishes roads, parcels, setbacks, entrances, circulation, and exclusion zones before placing buildings, vehicles, or landscape;
4. a layered detail budget for hero objects, interactive interiors, context buildings, transport, and decoration.

Every visible projection must explain its support, connection, finish, or function. Use sharp edges, micro-bevels, true radii, thin plates, and curved surfaces by component class; never apply one global rounding language. Low detail may reduce subdivisions or micro-parts, but must preserve category silhouette, scale, entrance/orientation, floor rhythm, roof type, wheels or equivalent identity signatures. Mesh count is not evidence of completeness.

For new or materially revised layouts, pass the Three.js gray-model approval gate before investing in detailed production. For accepted assets and bounded visual repairs, reuse existing spatial evidence. Default to the bundled direct-manipulation gray editor: click/drag semantic objects on the ground, with independent footprint (XY) and height (Z) sliders. Include buildings, parking areas with grouped vehicles, and vegetation groups when present; do not restrict editing to buildings. Blank-space drag orbits the camera. Keep numeric transforms, rotation tools, measurement, category trees and version panels out of the default user flow. Use view-only review only when explicitly requested; a full scene editor requires its own SPEC. Use a gray mode inside an existing reliable Three.js project, otherwise initialize the isolated Vite + TypeScript + Three.js template. Freeze site scale, object relationships, primary camera/composition, rough light direction, and stable semantic IDs in a versioned scene-plan. Present an interactive preview, declared fixed-view screenshots, and a layout summary; proceed only after explicit user confirmation creates a frozen revision and hash. Browser edits remain drafts, every explicit save creates a new version, and old versions remain recoverable. If detailed replacement later changes footprint, height, clearance, support, sightline, or camera composition materially, reopen the affected scope and repeat approval. Read [threejs-gray-model-workflow.md](threejs-gray-model-workflow.md).

The gray-model approval is spatial and compositional, not final acceptance. It does not prove finished geometry, materials, data, alarms, interactions, performance, process correctness, or engineering accuracy. Continue to inspect the authoritative view, a construction close-up, and at least one secondary side/rear view before materials and lighting. Read [semantic-architecture-and-lod.md](semantic-architecture-and-lod.md).

For multi-object or roaming scenes, additionally follow [spatial-contract.md](spatial-contract.md). Build a world-space plan with parcels, elevations, support anchors, clearance and district depth before camera fitting. Image positions are projection constraints, never a substitute for a ground plan. Each independent building/tower remains an individual semantic asset. Run the executable geometry **and** layout gates, then inspect top/front/side/rear, eight orbit views and connection closeups. Floating feet, disconnected members, unintended intersections, unverified critical geometry or wrong world-space relationships block materials and bulk expansion. Terrain/geometry changes invalidate dependent placements and evidence. Physical consistency cannot be traded away to match one camera.

For fine-detail work, inspect the source asset and budget silhouette, construction, surface, and micro-detail by projected size at the agreed closest view. Preserve exact brand/text sources. Before expanding a large scene, prove one representative region through modeling, materials, lighting, export, and the delivery renderer. Read [visual-detail-and-lookdev.md](visual-detail-and-lookdev.md). An existing scene may supply this sample; a small scene can use its whole subject.

## 4. Route tools by required outcome

Compare existing GLB, procedural Three.js, img2threejs, Blender, shaders, external tools, and hybrid paths against:

- visible fidelity and form complexity;
- editability and iteration speed;
- semantic part separation and interaction roots;
- runtime transparency, picking, animation, and camera control;
- performance, provenance, license, and irreversible loss.

Choose the smallest route that can pass the approved visual and behavior contracts. Pure Three.js is not the default; Blender is not a quality guarantee. Complex architectural assets commonly use Blender/GLB for modeled form and Three.js for runtime state, but the capability evidence decides. Read [implementation-routing.md](implementation-routing.md).

Historical tool validation in the following references describes the source release. Verify the chosen tools against this installation and project. For spatial planning and external modeling helpers, read [spatial-toolchain.md](spatial-toolchain.md). Use the locked, isolated Shapely/Blender checks and only smoke-tested generator operations. Mac and NVIDIA share the same spatial contract; rendering/generation backends differ. Keep “documented support”, “adapter implemented” and “hardware tested” distinct. A CUDA-only asset generator is optional and cannot replace site planning, exact architecture or multi-view validation. For blocked circulation, camera fitting, repeated facade details, vegetation, PBR sourcing or conservative GLB preparation, use the tested adapters in [scene-construction-tools.md](scene-construction-tools.md). Apply each tool only within its verified scope; a successful library call is not a finished scene. For weak or repetitive building exteriors, use [building-component-library.md](building-component-library.md): differentiated archetypes, recessed openings, connected balconies, roof details, and active-scene-only GLB export. The kit is a starting asset family, not a substitute for matching a reference building. For reference-sensitive curtain walls/roof frames/curved annexes, elevated alignments and repeated landscape/city objects, read [campus-capabilities.md](campus-capabilities.md). It routes to parameterized construction, actual curved-surface support/clearance checks, semantic instancing and tested LOD policies. Prove each changed adapter independently before treating an older demonstration asset as current evidence.

Default to an isolated working directory and preserve original inputs. Separate reusable 3D core, scene module, and host adapter. Use the existing authorization for the requested host and asset work; ask only for a material expansion of scope. Read [isolation-and-platform-adapter.md](isolation-and-platform-adapter.md).

Honor authorization already provided. Keep generated assets, scripts, captures, runtime JSON, backups, and release packages under the designated project root. Configure capture destinations before collecting evidence.

When Blender MCP is requested, verify a successful read of the intended Blender scene and record tool/scene identity before dependent edits. An installed add-on, an open Blender window, and successful background Python are not proof of an MCP connection. Disclose an unavailable route; do not claim a fallback used MCP.

For PBR or DCC-to-web work, prove material channels, color management, lighting ownership, and export/runtime appearance on the representative region before bulk authoring. Read [material-lighting-transfer.md](material-lighting-transfer.md).

## 5. Preserve behavior across visual or model changes

Create only project-relevant behavior contracts. Each defines trigger, outcome, preconditions, dependencies, concurrency, interruption, reset, and evidence.

Before replacing or restructuring a model, capture invariants for semantic roots, picking targets, world coordinates, camera targets, transparency groups, alert/data anchors, state transitions, interruption, and reset. Map each invariant to the replacement and run before/after regression checks.

When entering a building interior is required, preserve world-space continuity: move the camera toward the original building and transition the relevant envelope surfaces while the interior stays spatially registered. Do not silently replace this with a detached interior stage. Read [adaptive-behavior-contracts.md](adaptive-behavior-contracts.md).

## 6. Advance through graded quality gates

Use project-specific gates:

1. intake and decision lock;
2. reference observation and anti-goals;
3. route and semantic asset plan;
4. Three.js semantic gray model, executable spatial/coverage checks, multi-view layout evidence, explicit user confirmation, and a frozen scene-plan revision/hash;
5. representative region: detail, material, lighting, and delivery-renderer appearance;
6. scene-wide visual consistency, image clarity, motion stability, and LOD;
7. behavior and model-replacement regression;
8. fixed-view and moving-view evidence, performance, and delivery.

Critical failures block progression. Medium/low findings may warn only when they do not contradict confirmed success criteria; record owner, rationale, and regression risk. Do not waive a critical criterion.

Do not certify a whole scene from a passing sample or from generated screenshot filenames. Bind evidence to current asset/contract hashes, inspect the images and preserve coverage. The adversarial spatial suite demonstrates checker behavior; actual scene acceptance requires running the same gates on the complete delivery scope.

Keep reference completeness separate from coverage of generated geometry. A scene with every existing mesh checked can still omit half the required site. Freeze a reference-derived category/feature inventory, bind it to measured assets, and report missing features at their required stage. For campus/urban scenes, check circulation connectivity as well as road/building separation; nonintersecting disconnected strips do not establish an accessible site. See the scope and circulation gate in [spatial-contract.md](spatial-contract.md).

Large-scene, browser-clarity, and moving-flicker work must follow [large-scene-clarity-and-runtime.md](large-scene-clarity-and-runtime.md). Separate depth conflicts, shadow artifacts, undersampling, transparency sorting, and LOD transitions before choosing a fix. Preserve the visible quality floor during performance tuning; validate any lower-quality mode explicitly.

For every Three.js browser delivery, treat responsive rendering as a correctness gate: CSS controls the visible canvas size; the camera projection follows that CSS aspect; the physical drawing buffer follows display size and the approved effective pixel ratio; and post-processing, picking, screenshots, and resolution uniforms follow the actual buffer. Resize only when dimensions change, do not apply device pixel ratio twice, and preserve aspect when enforcing a GPU-budget cap. The detailed implementation and evidence rules are in [large-scene-clarity-and-runtime.md](large-scene-clarity-and-runtime.md).

## 7. Compare, adjust, and prove

For reference work, freeze viewport, camera, crop, exposure, animation time, and data state. Review:

- authoritative primary view;
- close-up view for edge, connection, facade, and scale credibility;
- secondary side/rear view for hidden illogical geometry;
- each required interaction state.

For roaming scenes, add the roof/ground problem views, distant orbit or drag, near-to-far movement, and scene boundary views required by the viewing contract. Static images cannot prove a moving-flicker fix. Record CSS viewport, native and effective pixel ratio, actual drawing buffer, final post-processing buffer, quality/debug flags, renderer/asset revision, and camera state. Compare at matched physical resolution; benchmark overrides must not leak into normal entry.

Score only declared, observable dimensions with weights totaling 100. Structured human review is authoritative; edge overlays, masks, anchor distances, histograms, geometry checks, and AI vision may assist but cannot issue the final acceptance. An aggregate target such as 90% passes only if every critical dimension and required evidence item passes.

Run the internal compare-adjust-prove loop until internal blockers are gone before asking the user to judge the result. Read [fixed-view-evidence.md](fixed-view-evidence.md) and [project-acceptance-and-review.md](project-acceptance-and-review.md).


Read [the smart-building case](smart-building-regression-case.md), [campus repair case](runjian-regression-case.md), [rack case](server-rack-case-study.md) or [visual direction](visual-direction-and-search.md) only for matching tasks.
