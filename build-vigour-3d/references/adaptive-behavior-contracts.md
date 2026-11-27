# Adaptive behavior contracts

## Model-change invariants

When replacing, regrouping, or rebuilding a model, capture the before-state and map every required invariant to the after-state:

- semantic and interaction root IDs;
- pick targets and hit areas;
- world-space origin, floor heights, and interior registration;
- camera targets, approach path, and reset pose;
- transparency groups, occlusion order, and fade semantics;
- labels, alarms, data anchors, and emitted events;
- state transitions, concurrency, interruption, latest-request behavior, and reset.

An interaction is not preserved merely because a similarly named button still works. The observable outcome and spatial continuity must remain the same unless the approved SPEC changes them.

For building interiors, validate camera approach to the original shell, progressive envelope transparency, interior visibility in the same world coordinates, interruption, rapid switching, exit, reset, reload, and transparency sorting. A detached substitute stage is a different behavior and requires explicit approval.

Generate behavior rules from the current object graph and request. A contract includes:

- semantic object and trigger;
- expected visible and domain outcome;
- allowed starting states and preconditions;
- dependent actions and order;
- concurrency and conflict policy;
- interruption/cancellation behavior;
- reset and recovery behavior;
- emitted semantic events;
- evidence and negative paths.

Choose validation profiles conditionally:

- semantic: correct object, label, event, state, focus;
- spatial-motion: trajectory, clearance, occlusion, collision, passthrough, final transform;
- camera: target, framing, interruption by manual control, reset;
- data: normal/missing/stale/invalid/update ordering;
- timeline: duration, sequencing, overlap, cancellation.

Never impose a door-first, retract-first, click-to-focus, hover-card, alarm, or SSE rule unless the project needs it. For repeated objects, use one semantic ID registry for model roots, hit proxies, labels, connectors, state and events.
