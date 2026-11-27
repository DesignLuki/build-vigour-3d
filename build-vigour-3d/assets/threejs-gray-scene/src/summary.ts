import type { ScenePlan, ValidationFinding } from './types';

export function createLayoutSummary(plan: ScenePlan, findings: ValidationFinding[]) {
  const categories: Record<string, number> = {};
  const sources: Record<string, number> = { confirmed: 0, inferred: 0, unverified: 0 };
  for (const object of plan.objects) {
    categories[object.category] = (categories[object.category] ?? 0) + 1;
    sources[object.sourceStatus] += 1;
  }
  return {
    projectId: plan.projectId,
    title: plan.title,
    status: plan.status,
    revision: plan.revision,
    hash: plan.hash ?? null,
    coordinateContract: { units: plan.units, upAxis: plan.upAxis },
    site: plan.site,
    camera: plan.camera,
    lighting: plan.lighting,
    objectCount: plan.objects.length,
    categories,
    sourceStatus: sources,
    objects: plan.objects.map(({ id, label, category, position, dimensions, yawDeg, sourceStatus, source }) => ({
      id,
      label,
      category,
      position,
      dimensions,
      yawDeg,
      sourceStatus,
      source: source ?? null,
    })),
    findings,
    notes: plan.notes ?? [],
  };
}
