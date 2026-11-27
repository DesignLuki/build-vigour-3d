# Building component library — V3.1.0

Use when generic campus context buildings lack construction depth or category identity. This is a bounded exterior asset recipe, not a universal architectural style or a Runjian hero replacement.

## Why another city generator is insufficient

A massing generator or repeated window texture will not supply readable entrances, real openings, roof construction or supported balconies. Preserve the design hierarchy: footprint and massing → storeys/bays → openings and envelope → attached parts → material profiles. Four archetypes must remain recognisable in side, rear and roof views without relying on colour.

## Tested helper

[Archimesh 1.2.5](https://extensions.blender.org/add-ons/archimesh/), GPL-2.0-or-later; SHA and download in `spatial-tools-lock.json`. Its three-pane flat `mesh.archimesh_winpanel`, preset `prs='4'`, produces 144 vertices / 108 polygons with frame, sash, glass and sill face groups on macOS arm64 / Blender 5.2.0. Preserve those groups and replace legacy shaders with Principled materials for glTF. This proves that operation, not full add-on compatibility.

The operator can report success after an internal exception. Check actual geometry. Add-on import can create properties before operators register; check the operator RNA, not just `Object.WindowPanelGenerator`. Updating window parameters recreates helper objects: finish parameter changes before extracting/parenting the mesh. Remove only helper objects created by this invocation. Never wipe the live user scene.

Other research: [BuildingNodes](https://github.com/Durman/BuildingNodes) explicitly excludes macOS; do not route the shared Mac/NVIDIA pipeline through it. [Bonsai](https://extensions.blender.org/add-ons/bonsai/) is a separate IFC workflow when semantic BIM editing is actually required. Installing it is not a shortcut to presentation quality.

## Reusable generator

`scripts/building_kit.py` runs inside Blender. Put the locked project-local add-ons directory on `sys.path`, then:

```python
from building_kit import build
root, objects, report = build('school', {
    'width': 36.0, 'depth': 13.0, 'floors': 3,
    'floor_height': 3.6, 'bays': 11,
})
```

All dimensions are metres; Z-up; front is -Y. The caller owns scenes, placement, cameras, lights and export. The module creates only the requested building and temporary window helpers. It does not clear the scene or install dependencies. Static meshes are grouped by component/material beneath one building root. For repeated buildings, reuse the exported asset and give each instance its own semantic ID.

| Type | Geometry signatures |
| --- | --- |
| office | Two-storey podium and setback; layered curtain wall; framed portal and supported canopy; rooftop louvres, HVAC feet and fan grilles |
| school | Three-part recessed windows with real wall apertures on all four elevations; lintels, sills and floor courses; pitched standing-seam roof, gutters/downpipes; entry steps |
| factory | Single-storey hall; inset roll-up loading shutters, guides and bollards; supported loading canopy; clerestories; pitched metal roof and ridge vents |
| residential | Alternating projecting balconies; supported slabs, front and return railings; full-height balcony doors; privacy fins; rooftop access and equipment |

Configuration guardrails: width 16–60m, depth 10–36m, 3–16 front bays, bay width 2.7–6m; office/school/residential 2–12 floors and floor height 3–4.2m; factory exactly one floor with eave height 6–10m. These are validity limits, not a claim of exhaustive quality proof over every combination. Default four prototypes plus one smaller non-default variant of each were tested. Revalidate new combinations before deployment.

Opaque reflective exterior glass avoids transparency sorting; it does not imply a modeled or enterable interior. Generic labels are not an exact brand. School circulation glazing is an exterior accent, not a completed internal stair. Assemblies contain intentional contacting/interpenetrating connections and some sheet closures; do not claim a single watertight BIM solid.

## Evidence gates that caught real faults

- Odd/even office bay counts: opening width must equal the bays actually cleared behind the entrance.
- Roof equipment positions and sizes depend on its support footprint; shrinking a building must not leave HVAC feet outside the plant enclosure roof.
- Balcony cells require doors as well as rails. A window with a slab outside is not an accessible balcony.
- Factory jambs extend above, not below, the ground datum. High-window height constrains minimum eave height.
- Save/reopen the `.blend`; verify metres, ground contact, meaningful component counts, finite geometry and exactly one semantic root per exported building.
- Blender files with multiple scenes need both `use_selection=True` and `use_active_scene=True` for per-building GLB export. Inspect the resulting glTF scene/root count; selection alone can accidentally include other scenes.
- Do not spend shadow passes every frame on static architecture. Refresh static shadow maps after asset/light changes. Keep native-resolution antialiasing; inspect fine rails at distance while moving.
- Inspect actual delivery-renderer front/rear/roof/detail views. A Cycles preview is supporting evidence, not web acceptance. Keep capture PNG/JSON in the project root.

Mac geometry/rendering is tested. Geometry has no CUDA dependency and can use the same Blender CPU path on NVIDIA hosts; NVIDIA hardware performance/render backend remains untested. Four building samples do not establish whole-campus spatial correctness, reference similarity or a 95% visual score.

For image-specific curtain-wall rhythm, roof trusses, authoritative artwork and curved annexes, route to [campus-capabilities.md](campus-capabilities.md). Do not force those buildings into the four generic archetypes or preserve only the frontal projection.
