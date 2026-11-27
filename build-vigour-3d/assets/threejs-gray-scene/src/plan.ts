import type { PlanStatus, SavedPlanVersion, ScenePlan } from './types.ts';

export function parseScenePlan(value: unknown): ScenePlan {
  if (!value || typeof value !== 'object') throw new Error('scene-plan must be an object.');
  const candidate = value as Partial<ScenePlan>;
  if (candidate.schemaVersion !== 1 || candidate.units !== 'm' || candidate.upAxis !== 'Z') {
    throw new Error('Unsupported scene-plan coordinate contract. Expected schemaVersion 1, metres, Z-up.');
  }
  if (!candidate.site || !candidate.camera || !candidate.lighting || !Array.isArray(candidate.objects)) {
    throw new Error('scene-plan is missing site, camera, lighting, or objects.');
  }
  if (!Array.isArray(candidate.camera.presets) || !candidate.camera.presets.every((preset) => preset && typeof preset === 'object')) {
    throw new Error('scene-plan camera presets must be an array of objects.');
  }
  if (!candidate.objects.every((object) => object && typeof object === 'object')) {
    throw new Error('scene-plan objects must be an array of objects.');
  }
  return candidate as ScenePlan;
}

export function clonePlan(plan: ScenePlan): ScenePlan {
  return structuredClone(plan);
}

function sortValue(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(sortValue);
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.entries(value as Record<string, unknown>)
        .filter(([key]) => key !== 'hash')
        .sort(([a], [b]) => a.localeCompare(b))
        .map(([key, child]) => [key, sortValue(child)]),
    );
  }
  return value;
}

export function stablePlanJson(plan: ScenePlan): string {
  return JSON.stringify(sortValue(plan));
}

export async function hashPlan(plan: ScenePlan): Promise<string> {
  const data = new TextEncoder().encode(stablePlanJson(plan));
  const digest = await crypto.subtle.digest('SHA-256', data);
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, '0')).join('');
}

export function beginDraft(plan: ScenePlan): ScenePlan {
  if (plan.status !== 'frozen') {
    return {
      ...clonePlan(plan),
      status: 'draft',
      parentHash: plan.hash ?? plan.parentHash,
      hash: undefined,
      savedAt: undefined,
    };
  }
  return {
    ...clonePlan(plan),
    status: 'draft',
    revision: plan.revision + 1,
    parentHash: plan.hash,
    hash: undefined,
    savedAt: undefined,
  };
}

export async function createVersion(plan: ScenePlan, status: Exclude<PlanStatus, 'draft'>): Promise<SavedPlanVersion> {
  const savedAt = new Date().toISOString();
  const versionPlan: ScenePlan = {
    ...clonePlan(plan),
    status,
    // Every explicit save creates a new immutable revision. A status change
    // must never overwrite an earlier saved or reviewed version.
    revision: Math.max(1, plan.revision + 1),
    parentHash: plan.hash ?? plan.parentHash,
    savedAt,
    hash: undefined,
  };
  const hash = await hashPlan(versionPlan);
  versionPlan.hash = hash;
  return { hash, revision: versionPlan.revision, status, savedAt, plan: versionPlan };
}

export function downloadJson(filename: string, value: unknown): void {
  const blob = new Blob([JSON.stringify(value, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}
