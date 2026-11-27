# Fixed-view evidence and human scoring

## Evidence set

Reference-based acceptance normally includes:

1. authoritative primary view at a frozen viewport, camera, crop, exposure, time, and data state;
2. close-up view exposing edge language, facade rhythm, connections, contact shadows, and scale;
3. secondary side/rear view exposing unsupported or single-view geometry;
4. each required interaction state, including transition evidence when continuity matters.

Record the exact capture state and artifact path. A screenshot without reproducible camera and state metadata is supporting evidence, not an authoritative comparison.

## Resolution, motion and provenance

For runtime presentation, record CSS viewport, native/effective pixel ratio, actual drawing buffer, full-resolution compositing buffer (or explicit absence), AA/quality mode, benchmark flags, renderer/build revision and asset revision. Keep camera position/target, projection/FOV, near/far, exposure, time and data state reproducible. Store evidence under the designated project root.

Compare material or lighting iterations at matched camera and physical output resolution. For a resolution repair, compare at the same display size and explicitly state the changed render dimensions. Inspect full-size images and matched close-up crops; rescaled chat previews can conceal fine differences.

For roaming, include required roof, ground, rear and boundary views. Pair moving defects with a reproducible path or timed input sequence from the failing distance. Record movement, duration, reversals/stops and quality/LOD transitions. A set of still screenshots alone cannot close a moving-flicker defect.

Keep technical verification, internal visual review and user acceptance distinct. A pixel-consistency script can prove neither actual GPU state nor likeness. An unavailable target device or fallback remains untested.

## Scoring model

Create project-specific observable dimensions. Common dimensions include composition, subject bounds, silhouette, proportion, spatial hierarchy, material separation, lighting/clarity, environment, signature effects, typography, and interaction continuity.

- weights must total 100;
- every critical dimension must pass;
- every required evidence item must exist;
- aggregate score must meet the confirmed threshold;
- a hard blocker overrides the aggregate.

Human structured review issues the final score. Automated overlays, edge maps, bounding boxes, anchor distances, masks, histograms, render statistics, and AI vision can expose differences but cannot independently approve delivery.

## Compare-adjust-prove log

For every meaningful iteration record:

- mismatched dimension and evidence;
- likely root cause;
- change made;
- new evidence;
- regression risk;
- rechecked views and behaviors.

Do not ask the user to discover issues visible in this evidence set. Escalate for judgment only after internal blockers are cleared.
