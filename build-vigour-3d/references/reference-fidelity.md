# Reference fidelity

## User-controlled reference tiers

If the user supplies a reference and does not say “style only” or permit simplification, use tier 100.

| Tier | Permitted interpretation |
|---:|---|
| 30 | retain only broad theme and a few identity cues |
| 50 | retain composition family and primary silhouettes; simplify secondary systems |
| 70 | retain major structure and signature elements; simplify micro-detail |
| 90 | retain nearly all visible systems; allow disclosed minor substitutions |
| 100 | no intentional omission or simplification of visible reference information |

The tier is selected by the user. If a lower tier would materially reduce cost or improve performance, propose it and explain the visible loss; do not apply it until confirmed.

Tier 100 is an execution constraint, not a pixel-perfect warranty. Infer hidden views with plausible construction, explicitly distinguish observation from inference, and protect the authoritative view's visible contour.

## Project-specific comparison model

Define weighted dimensions from the actual reference. Common candidates are camera/composition, bounds, silhouette, proportion, depth hierarchy, environment, edge language, facade rhythm, materials, lighting/clarity, contact shadow, signature elements, typography, and interaction states.

The weights must sum to 100. Critical dimensions and hard blockers are declared before implementation. A confirmed 90% acceptance target means the structured human score must reach at least 90 while every critical dimension passes; it does not authorize 10% deliberate simplification.

## Internal loop

1. Freeze target viewport, crop, camera, exposure, data, and animation time.
2. Freeze composition and semantic gray model before tuning materials or effects.
3. Compare composition → silhouette/proportion → construction → environment → material → lighting/clarity → signature features → micro-detail.
4. Use primary, close-up, secondary, and required interaction views.
5. Record mismatch, root cause, change, new evidence, and regression risk.
6. Re-run critical views and behavior invariants after each material asset or state change.
7. Ask for user confirmation only after internal blockers are gone.

## Hard blockers

- wrong primary identity, count, position, scale, silhouette, or visible contour;
- unauthorized simplification or missing signature system;
- box-like placeholder, toy-like softness, globally rounded edge language, or milky low-contrast treatment when contradicted by the reference;
- floating, unsupported, intersecting, hollow, road-overlapping, or single-view-only geometry;
- incorrect required text/data mapping;
- broken required behavior or model-replacement regression;
- missing authoritative evidence or failed critical dimension;
- console, shader, load, or runtime error affecting the scene.

Numeric scores and automated image analysis are summaries and diagnostic aids, never substitutes for review.
