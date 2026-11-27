# Project acceptance and adversarial review

Generate criteria directly from the confirmed SPEC. Every criterion records requirement, category, criticality, evidence type, status and evidence. No criterion may exist only because a previous project used it.

## Minimum gates

- build/type checks that actually exist in the repository;
- direct runtime entry and required assets;
- console, shader, loading and context errors;
- each critical visual view and behavior from the SPEC;
- lifecycle and cleanup when the scene can remount or switch;
- requested target viewport/device/performance only;
- requested delivery channel only.

For reference-based architectural or environment work also require the authoritative primary view, a construction close-up, a secondary side/rear view, and every required interaction state. Validate semantic object identity, support/connection logic, road/parcel conflicts, entrance orientation, ground contact, and LOD identity where applicable.

Use graded results: critical failures block; major/minor findings may remain only as explicit warnings when they do not violate confirmed success criteria. A waived critical item never passes.

## Adversarial review

After implementation and before testing, review how the result could fail, then exercise the relevant cases during verification: click nearby or overlapping objects, rapid repeated triggers, reverse order, interrupt animation, change data mid-action, resize, hide/show, remount, missing/stale inputs, failed asset loads, unintended export nodes, occluding feedback, depth/z-fighting, collision/passthrough, and low-quality fallback. Select only cases relevant to the project, but include all obvious user actions that could invalidate credibility.

Fix the issue and preserve the failing case as a regression test when practical. Delivery is blocked by any failed critical criterion. A passing build cannot override a failed visual or behavior criterion.

Human structured review is authoritative for visual resemblance. Automated comparisons may locate differences but cannot independently produce the final project score.

## Presentation-led acceptance

Require a representative region in the actual delivery renderer before copying its look across the scene. Check hero identity and typography, construction close-ups, material separation, believable ground contact, reference light direction, and the agreed image-quality floor. A DCC render alone cannot pass browser appearance.

For roaming and flicker repairs, pair fixed views with reproducible camera movement at near, middle, and far ranges. Check reverse motion, stopping, and quality/LOD boundaries. Include the original failing view and distance. Evidence must distinguish a reproduced failure, a verified repair, and an untested fallback.

Evaluate performance in the normal product entry at the agreed image quality and device. Track motion frame-time distribution separately from idle rendering. A high FPS achieved by an undeclared low-resolution route cannot pass a clarity requirement. Measured geometry buffers are not total GPU memory.
