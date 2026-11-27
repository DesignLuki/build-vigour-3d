# Material, light and delivery-renderer agreement

Read for PBR refinement, look development, Blender/glTF export, or a scene that looks flat despite sufficient geometry. Verify implementation APIs against the installed renderer/exporter version.

## Separate the causes before tuning

Use a neutral material and simple test light to inspect geometry and normals. Then test materials under a controlled environment. Finally match the reference lighting and composition. This separates shape, material response, illumination, and post-processing errors.

Do not use fog to conceal incorrect scale, ambient intensity to replace indirect lighting, or sharpening to recover missing detail. AO provides local occlusion cues; it is not a complete global-illumination solution.

## Material contract

For each visually distinct class, record material intent, surface scale, base color, roughness, metalness, normal/displacement role, opacity/transmission, UV set and texture color space.

- Separate painted metal, bare metal, glass, concrete, vegetation, solar panels and water by their actual response. Do not turn every blue surface metallic to obtain reflections.
- Dielectric glass usually has nonmetal behavior. Decide whether opaque reflective glass, transmission, or an interior is needed from the approved view; campus glazing does not automatically require expensive transparency.
- Use enough geometry for silhouette and joints. A normal map cannot create a missing roof edge or a frame's visible thickness.
- Match texel density to visible surface size and nearest inspection. Allocate higher resolution selectively; a blanket 4K requirement wastes memory and does not fix incorrect UV scale.
- Use broad material variation and coherent construction before micro-noise. Avoid a second window grid painted over already modeled mullions.
- Filter fine lines and normal/specular detail for distance. Preserve mipmaps and check oblique surfaces; a sharp close-up texture can shimmer in motion.

In Three.js, distinguish color textures from data textures, and verify UV/channel binding for AO or light maps. `MeshStandardMaterial` supports a metallic/roughness workflow; environment lighting and normal maps have distinct roles. See the [official material reference](https://threejs.org/docs/pages/MeshStandardMaterial.html). Match the actual version; do not copy property names from a newer engine without checking.

## Lighting contract

Identify the reference's main light direction and softness, fill level, shadow density, ground contact, reflection character, and atmospheric depth. Establish large light/dark shapes before bloom or detail effects.

Choose a lighting strategy deliberately:

| Scene need | Useful strategy | Failure to check |
| --- | --- | --- |
| Static architecture and fixed daylight | baked indirect light/AO with runtime direct light and reflections | wrong UVs, seams, double-counted direct illumination |
| Moving sun or day/night | runtime lighting, or separately validated lighting states | daylight baked shadows remaining at night |
| Dynamic equipment in static setting | baked surroundings plus runtime dynamic objects/shadows | moving object retaining static shadow or mismatched light |
| Small stylized scene | simple coherent lights, possibly no bake | unnecessary pipeline complexity |

Use environment illumination for plausible material response and directional/area lighting for form as supported by the runtime. Reflection probes should represent their region; one probe of an entire campus can distort a hero façade. Schedule costly probe/shadow updates only when their dependencies change.

Shadow resolution is distributed over its coverage: tighten the relevant bounds before increasing map size. Use cascades or other strategies only when the required view range justifies them. Check near and far views, shadow acne, detached shadows and bias sign under the actual depth convention. Never make a numeric bias universal.

Keep contact shading restrained and tied to real intersections. Halos around roofs, overly dark creases and shadow layers that ignore transparent surfaces are failures. Use fog for depth consistent with the reference; keep hero contrast and brand legibility.

## Blender to GLB to browser is a separate gate

A `.blend` preserves editable authoring work. A `.glb` is a runtime asset, not a packaged Cycles render. Do not assume arbitrary Blender shader nodes, compositor effects, procedural textures, world lighting, probes, or baked lighting will survive export.

For each important feature, declare **exported**, **baked**, **recreated in runtime**, or **unsupported**. Inspect the exported material/channel data and load it in the target viewer. Check:

1. units, transforms, normals, triangulation and semantic node identities;
2. texture inclusion, UV selection, normal orientation, channel packing and color spaces;
3. material parameters and supported extensions;
4. light ownership, exposure, tone mapping, output color and environment;
5. texture/geometry compression error at close-up and oblique views.

glTF core does not provide a universal full-scene lightmap transfer workflow. For custom runtime light maps, specify the UV set, texture linear/color interpretation, material binding and shader/light contribution explicitly. AO export is not evidence that indirect light was exported: the [glTF material specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#materials) defines occlusion separately from base color, normals and emission.

If baking indirect-only lighting, retain runtime direct light without counting it twice. If baking full illumination into a displayed color/emissive result, do not then apply the same lighting again; document reduced relighting capability. Test a movable object or changed sun if either behavior is required. Rebake when dependencies change.

Compare DCC and browser on the same representative region. Their tone mappers may differ: match observable appearance deliberately rather than assuming identical exposure numbers. A successful export or a good Blender screenshot cannot certify browser quality.

## Minimum proof

Keep neutral-light material samples, matched main and close-up views in the delivery renderer, a material/export manifest, and the chosen static/dynamic light ownership. Explicitly disclose approximations and unsupported appearance. Technical transfer checks do not replace visual acceptance.
