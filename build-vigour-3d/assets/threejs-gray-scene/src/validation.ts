import type { SceneObjectPlan, ScenePlan, ValidationFinding } from './types.ts';

function isFiniteTuple(values: unknown): values is [number, number, number] {
  return Array.isArray(values) && values.length === 3 && values.every(Number.isFinite);
}

function approximateHalfExtents(object: SceneObjectPlan): [number, number] {
  const angle = (Math.abs(object.yawDeg) * Math.PI) / 180;
  const cos = Math.abs(Math.cos(angle));
  const sin = Math.abs(Math.sin(angle));
  return [
    (object.dimensions[0] * cos + object.dimensions[1] * sin) / 2,
    (object.dimensions[0] * sin + object.dimensions[1] * cos) / 2,
  ];
}

export function validatePlan(plan: ScenePlan): ValidationFinding[] {
  const findings: ValidationFinding[] = [];
  const ids = new Set<string>();

  if (plan.units !== 'm' || plan.upAxis !== 'Z') {
    findings.push({ severity: 'error', code: 'COORDINATE_CONTRACT', objectIds: [], message: 'scene-plan must use metres and Z-up.' });
  }
  if (!/^[A-Za-z0-9._-]+$/.test(plan.projectId) || !Number.isInteger(plan.revision) || plan.revision < 0) {
    findings.push({ severity: 'error', code: 'PLAN_IDENTITY', objectIds: [], message: 'Project id or revision is invalid.' });
  }
  if (!(plan.site.width > 0 && plan.site.depth > 0) || !Number.isFinite(plan.site.groundElevation)) {
    findings.push({ severity: 'error', code: 'SITE_SIZE', objectIds: [], message: 'Site width and depth must be positive.' });
  }
  if (
    !isFiniteTuple(plan.camera.position) ||
    !isFiniteTuple(plan.camera.target) ||
    !Number.isFinite(plan.camera.fov) ||
    plan.camera.fov <= 0 ||
    plan.camera.fov >= 180 ||
    !(plan.camera.near > 0 && plan.camera.far > plan.camera.near)
  ) {
    findings.push({ severity: 'error', code: 'CAMERA_CONTRACT', objectIds: [], message: 'Camera transform, FOV, or clipping range is invalid.' });
  }
  const presetIds = new Set<string>();
  if (plan.camera.presets.length === 0) {
    findings.push({ severity: 'error', code: 'CAMERA_PRESET', objectIds: [], message: 'At least one fixed camera preset is required.' });
  }
  for (const preset of plan.camera.presets) {
    if (!preset.id || presetIds.has(preset.id) || !isFiniteTuple(preset.position) || !isFiniteTuple(preset.target)) {
      findings.push({ severity: 'error', code: 'CAMERA_PRESET', objectIds: [], message: `Camera preset ${preset.id || '(missing id)'} is invalid or duplicated.` });
    }
    presetIds.add(preset.id);
  }
  if (
    !plan.lighting ||
    !isFiniteTuple(plan.lighting.sunDirection) ||
    Math.hypot(...plan.lighting.sunDirection) === 0 ||
    !Number.isFinite(plan.lighting.sunIntensity) ||
    plan.lighting.sunIntensity < 0 ||
    !Number.isFinite(plan.lighting.ambientIntensity) ||
    plan.lighting.ambientIntensity < 0 ||
    !/^#[0-9A-Fa-f]{6}$/.test(plan.lighting.skyColor) ||
    !/^#[0-9A-Fa-f]{6}$/.test(plan.lighting.groundColor)
  ) {
    findings.push({ severity: 'error', code: 'LIGHTING_CONTRACT', objectIds: [], message: 'Rough lighting direction or intensity is invalid.' });
  }

  for (const object of plan.objects) {
    if (!object.id || !object.label || !object.category) {
      findings.push({ severity: 'error', code: 'OBJECT_IDENTITY', objectIds: [object.id || '(missing id)'], message: 'Every proxy requires an id, label, and category.' });
    }
    if (ids.has(object.id)) {
      findings.push({ severity: 'error', code: 'DUPLICATE_ID', objectIds: [object.id], message: `Duplicate semantic id: ${object.id}` });
    }
    ids.add(object.id);

    if (
      !['box', 'cylinder'].includes(object.shape) ||
      object.anchor !== 'ground-center' ||
      !['confirmed', 'inferred', 'unverified'].includes(object.sourceStatus) ||
      (object.color !== undefined && !/^#[0-9A-Fa-f]{6}$/.test(object.color))
    ) {
      findings.push({ severity: 'error', code: 'OBJECT_CONTRACT', objectIds: [object.id], message: `${object.id} has an unsupported shape, anchor, source status, or color.` });
    }

    if (!isFiniteTuple(object.position) || !isFiniteTuple(object.dimensions) || !Number.isFinite(object.yawDeg)) {
      findings.push({ severity: 'error', code: 'NON_FINITE_TRANSFORM', objectIds: [object.id], message: `${object.id} contains a non-finite transform.` });
      continue;
    }
    if (object.dimensions.some((value) => value <= 0)) {
      findings.push({ severity: 'error', code: 'NON_POSITIVE_SIZE', objectIds: [object.id], message: `${object.id} dimensions must be positive.` });
      continue;
    }

    const [halfX, halfY] = approximateHalfExtents(object);
    if (
      Math.abs(object.position[0]) + halfX > plan.site.width / 2 ||
      Math.abs(object.position[1]) + halfY > plan.site.depth / 2
    ) {
      findings.push({ severity: 'warning', code: 'OUTSIDE_SITE', objectIds: [object.id], message: `${object.id} extends outside the declared site boundary.` });
    }
    if (object.sourceStatus !== 'confirmed') {
      findings.push({ severity: 'warning', code: 'SOURCE_UNCONFIRMED', objectIds: [object.id], message: `${object.id} is ${object.sourceStatus}.` });
    }
  }

  return findings;
}

export function hasBlockingFindings(findings: ValidationFinding[]): boolean {
  return findings.some((finding) => finding.severity === 'error');
}
