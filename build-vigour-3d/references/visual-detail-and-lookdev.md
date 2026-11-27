# Fine detail and representative-region workflow

Read for model refinement, reference reconstruction, or presentation-led scene creation. Use only the relevant rows for a small object or bounded repair.

## Start from what the viewer must resolve

Visual detail is readable evidence of form, construction, material, and scale at the delivery resolution. Model complexity is only one input. Set the nearest allowed camera distance, FOV, output pixels, and required close-ups before distributing effort. A part that occupies less than a pixel will usually contribute shimmer rather than readable construction.

Create a detail contract:

| Layer | Typical evidence | Choose the representation by |
| --- | --- | --- |
| Silhouette and mass | roof outline, curved terrain, bridge shape | actual geometry at every required view |
| Construction | mullion depth, frames, slab thickness, joints, supports | geometry when it affects parallax, contact, silhouette, or interaction |
| Surface | panel seams, paving, window treatment, material variation | UV layout, normal/roughness/albedo maps when parallax is negligible |
| Micro-detail | grain, small imperfections, fine panel lines | filtered texture detail only where sampling can resolve it |

Record subject, authoritative source, nearest view, required feature, representation, and acceptance crop. Prefer a small number of convincing details over uniform noisy detail. Do not globally bevel, subdivide, sharpen, or increase texture resolution.

## Inspect an existing model before rebuilding

Produce a concise asset audit, not an exhaustive dump:

- units and plausible real dimensions; transforms, axes, origin, world bounds and outliers;
- geometry reuse, mesh/primitive counts, total versus unique triangles;
- normals, negative scale, thin shells, overlapping coplanar layers and exact duplicates;
- material slots, UV sets and intended use, missing texture paths, texture density;
- semantic parts, brand/text geometry, animation and interaction roots;
- visibility from the front, roof, ground level, rear and scene edge.

Do not infer metres from arbitrary scene units without evidence. Do not remove objects merely because their bounds match; prove exact geometry, transform, material and behavioral redundancy. Do not delete a UV channel because one sampled material does not use it.

One image establishes visible evidence, not hidden construction or exact dimensions. Label side/rear reconstruction as inferred. Seek additional views or brand originals only when missing evidence changes a critical result; otherwise use plausible, reversible construction under the confirmed fidelity contract.

## Prove one representative region end to end

For a campus, select the hero façade and logo, roof edge, entrance/ground contact, and nearby landscape or water needed to test the look. For a product, select the full subject or its hardest material junction. Avoid a sample containing only easy surfaces.

1. Match the main camera and pass the semantic gray-model gate.
2. Establish correct section thickness, connections, corner treatment and material boundaries.
3. Build a small material library in neutral test lighting, then in the reference lighting.
4. Render in the authoring tool and in the actual delivery renderer at matching camera and physical output size.
5. Inspect close-up, oblique and moving views; fix export/renderer differences before repeating the treatment scene-wide.
6. Record the accepted geometry/material/light recipe and unresolved deviations. Reuse this quality target, not the sample's arbitrary coordinates or numeric settings.

Do not require a new sample when an existing region already proves the current change. A lighting-only repair can reuse a validated model.

## Scene coverage without indiscriminate detail

Assign regions by their required visibility, not merely distance from the initial camera. A background object becomes a hero if free flight lets the user approach it.

| Region | Detail that commonly changes credibility | Required inspection |
| --- | --- | --- |
| Hero architecture | frame depth, corner transitions, entrance support, roof completion | front close-up, oblique and roof |
| Brand and signage | exact wording, letterform, proportions, mounting and legibility | frontal crop plus angled view |
| Roads and infrastructure | deck thickness, piers, curbs, connections and slope | high overview and low oblique |
| Vegetation and ground | planting logic, canopy variation, ground contact, paving edges | medium view and near ground |
| Water and terrain | shoreline, correct wave scale, believable horizons | grazing angle and outer boundary |
| Repeated equipment | category silhouette, panel/frame thickness and attachment | representative close-up and array view |

Preserve authorized brand vectors or existing correct source geometry. Never use generated lettering or an invented logo as an exact reconstruction. If the supplied pixels cannot establish a critical word or symbol, record that uncertainty before representing it as verified.

A roaming scene needs a designed viewing domain. Complete exposed backs, rooftops and base edges, or obtain agreement on camera limits. Do not hide unfinished geometry by changing the user's required camera freedom.

## Gate output

Store the asset audit, detail contract, sample views, material identities, and remaining deviations in the project. Pass only when the agreed features read at native presentation size and in the required motion. A very large model with flat materials or unresolved subpixel patterns still fails this gate.
