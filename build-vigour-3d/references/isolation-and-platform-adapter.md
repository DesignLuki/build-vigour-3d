# Isolation and platform adapter

## Safety default

- Work in a new directory by default.
- Preserve original archives and model masters. Modify an existing host repository when that integration is in scope.
- Record source paths, Git state, hashes and backups before integration.
- Use an isolated output for exploration; edit the designated host directly for an authorized integration.
- Carry forward the scope and authorization already given for the host.
- Do not use production credentials or data.

## Artifact ownership

Set one project root and output destinations before producing assets or captures. A suitable project-local layout is `source/`, `work/`, `assets/`, `web/`, `evidence/<iteration>/`, and `deliverables/`; adapt to the existing repository instead of forcing a new tree.

Place diagnostic PNG/JSON, browser downloads, Blender intermediates, logs, backups, and release packages in that project. Do not silently accumulate them in the user's Downloads/Desktop root. If a browser can only download to a default folder, move only positively identified files from this task into project evidence and update their references. Do not sweep unrelated files.

Keep the editable master separate from runtime exports. Record what changed in each deliverable: a web lighting change does not imply the `.blend` or GLB was regenerated. Keep a source-to-output manifest with asset revision, texture paths/packing, export settings, and reproducible entry instructions. Correct extensions are `.blend` for Blender and `.glb` for binary glTF.

## Boundaries

Prefer three layers:

1. reusable 3D core: loader, renderer lifecycle, semantic picking, asset helpers, disposal and neutral primitives;
2. scene module: topology, visual rules, behavior, camera and current domain contracts;
3. host adapter: router/tab, data source, platform state and emitted event mapping.

The canonical Snapshot is stable and validated at the boundary. Mocks and future API adapters use the same shape. UI and Three.js consume the same derived state; the renderer must not invent a hidden business status. Provide contracts and fixtures before backend data is connected, but leave production transport and API implementation to the backend unless explicitly in scope.
