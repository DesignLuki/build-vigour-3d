import { beginDraft, clonePlan } from './plan.ts';
import type { ScenePlan, SceneObjectPlan, Vector3Tuple } from './types.ts';
export interface EditorConfig {
  editableIds: string[];
  unlockedIds?: string[];
  groups?: { objectId: string; memberIds: string[] }[];
  connections: { objectId: string; pathId: string; side: 'south' | 'north'; roadY: number }[];
}
// Bootstrap a new plan without retaining IDs from the bundled example.
// Only unique parking containment is inferred; ambiguous membership remains independent.
export function defaultEditorConfig(plan: ScenePlan): EditorConfig {
  const parking = plan.objects.filter(o => o.category === 'parking');
  const groups = parking.map(o => ({ objectId: o.id, memberIds: [] as string[] }));
  for (const vehicle of plan.objects.filter(o => o.category === 'vehicle' && !o.locked)) {
    const owners = parking.filter(o => {
      const a = o.yawDeg * Math.PI / 180, dx = vehicle.position[0] - o.position[0], dy = vehicle.position[1] - o.position[1];
      return Math.abs(Math.cos(a) * dx + Math.sin(a) * dy) < o.dimensions[0] / 2 && Math.abs(-Math.sin(a) * dx + Math.cos(a) * dy) < o.dimensions[1] / 2;
    });
    if (owners.length === 1) groups.find(g => g.objectId === owners[0].id)!.memberIds.push(vehicle.id);
  }
  const members = new Set(groups.flatMap(g => g.memberIds));
  return { editableIds: plan.objects.filter(o => !['road', 'path'].includes(o.category) && (!o.locked || o.category === 'parking') && !members.has(o.id)).map(o => o.id), unlockedIds: parking.filter(o => o.locked).map(o => o.id), groups: groups.filter(g => g.memberIds.length), connections: [] };
}
export function resolveEditorConfig(plan: ScenePlan, raw: unknown): EditorConfig {
  const config = (raw ?? defaultEditorConfig(plan)) as EditorConfig;
  const known = new Set(plan.objects.map(o => o.id));
  if (!Array.isArray(config.editableIds) || !Array.isArray(config.connections) || new Set(config.editableIds).size !== config.editableIds.length || config.editableIds.some(id => !known.has(id))) throw new Error('Invalid editor editableIds');
  if (config.unlockedIds && (!Array.isArray(config.unlockedIds) || config.unlockedIds.some(id => !config.editableIds.includes(id)))) throw new Error('Invalid editor unlockedIds');
  if (config.groups && !Array.isArray(config.groups)) throw new Error('Invalid editor groups');
  const roots = new Set<string>(), members = new Set<string>();
  for (const group of config.groups ?? []) {
    if (!config.editableIds.includes(group.objectId) || roots.has(group.objectId) || !Array.isArray(group.memberIds)) throw new Error('Invalid editor group root');
    roots.add(group.objectId);
    for (const id of group.memberIds) {
      if (!known.has(id) || config.editableIds.includes(id) || members.has(id)) throw new Error('Invalid or duplicate editor group member');
      members.add(id);
    }
  }
  const pathOwners = new Set<string>();
  for (const binding of config.connections) {
    if (!config.editableIds.includes(binding.objectId) || !known.has(binding.pathId) || !['north', 'south'].includes(binding.side) || !Number.isFinite(binding.roadY)) throw new Error('Invalid editor connection');
    const path = plan.objects.find(o => o.id === binding.pathId)!;
    if (path.category !== 'path' || config.editableIds.includes(path.id) || members.has(path.id) || pathOwners.has(path.id)) throw new Error('Editor connection target must be an exclusively owned path');
    pathOwners.add(path.id);
    const object = plan.objects.find(o => o.id === binding.objectId)!;
    if (Math.abs(object.yawDeg % 180) > 1e-6 || Math.abs(path.yawDeg % 180) > 1e-6) throw new Error('North/south connection requires an axis-aligned root; author a scene-specific adapter for rotated connections');
  }
  return config;
}
export function isEditableObject(object: SceneObjectPlan, config: EditorConfig): boolean {
  return config.editableIds.includes(object.id) && (!object.locked || Boolean(config.unlockedIds?.includes(object.id)));
}
export function editOwnerId(id: string, config: EditorConfig): string {
  return config.groups?.find(g => g.memberIds.includes(id))?.objectId ?? id;
}
export function groupIds(id: string, config: EditorConfig): string[] {
  return [id, ...(config.groups?.find(g => g.objectId === id)?.memberIds ?? [])];
}
export function transformObject(source: ScenePlan, config: EditorConfig, id: string, change: { position?: Vector3Tuple; dimensions?: Vector3Tuple }): ScenePlan {
  if (!config.editableIds.includes(id)) return clonePlan(source);
  const plan = source.status === 'draft' ? clonePlan(source) : beginDraft(source);
  const object = plan.objects.find(item => item.id === id);
  if (!object || !isEditableObject(object, config)) return clonePlan(source);
  const previous = source.objects.find(item => item.id === id)!;
  if (change.position) object.position = [change.position[0], change.position[1], object.position[2]];
  if (change.dimensions) object.dimensions = [...change.dimensions];
  const ratios = object.dimensions.map((v, i) => v / previous.dimensions[i]);
  // Members use world positions; preserve relative layout around the root base.
  const angle = previous.yawDeg * Math.PI / 180, cos = Math.cos(angle), sin = Math.sin(angle);
  for (const memberId of groupIds(id, config).slice(1)) {
    const member = plan.objects.find(o => o.id === memberId);
    const old = source.objects.find(o => o.id === memberId);
    if (!member || !old) continue;
    const dx = old.position[0] - previous.position[0], dy = old.position[1] - previous.position[1];
    const x = (cos * dx + sin * dy) * ratios[0], y = (-sin * dx + cos * dy) * ratios[1];
    member.position = [object.position[0] + cos * x - sin * y, object.position[1] + sin * x + cos * y, object.position[2] + (old.position[2] - previous.position[2]) * ratios[2]];
    member.dimensions = old.dimensions.map((v, i) => v * ratios[i]) as Vector3Tuple;
  }
  for (const binding of config.connections.filter(item => item.objectId === id)) {
    const path = plan.objects.find(item => item.id === binding.pathId);
    if (!path) continue;
    const edge = object.position[1] + (binding.side === 'south' ? -1 : 1) * object.dimensions[1] / 2;
    path.position = [object.position[0], (edge + binding.roadY) / 2, path.position[2]];
    path.dimensions = [path.dimensions[0], Math.max(0.01, Math.abs(edge - binding.roadY)), path.dimensions[2]];
  }
  return plan;
}
function bounds(o: SceneObjectPlan): [number, number, number, number] {
  const a = o.yawDeg * Math.PI / 180;
  const x = (Math.abs(Math.cos(a)) * o.dimensions[0] + Math.abs(Math.sin(a)) * o.dimensions[1]) / 2;
  const y = (Math.abs(Math.sin(a)) * o.dimensions[0] + Math.abs(Math.cos(a)) * o.dimensions[1]) / 2;
  return [o.position[0] - x, o.position[1] - y, o.position[0] + x, o.position[1] + y];
}
// Quick planar editing feedback, not a replacement for full spatial acceptance.
export function layoutWarnings(plan: ScenePlan, config: EditorConfig): string[] {
  const messages = new Set<string>();
  for (const a of plan.objects.filter(o => config.editableIds.includes(o.id))) {
    const ab = bounds(a);
    if (ab[0] < -plan.site.width / 2 || ab[2] > plan.site.width / 2 || ab[1] < -plan.site.depth / 2 || ab[3] > plan.site.depth / 2) messages.add(`${a.label}超出了场地边界`);
    for (const b of plan.objects) {
      if (groupIds(a.id, config).includes(b.id) || b.category === 'vehicle') continue;
      const bb = bounds(b);
      if (Math.min(ab[2], bb[2]) - Math.max(ab[0], bb[0]) > 0.01 && Math.min(ab[3], bb[3]) - Math.max(ab[1], bb[1]) > 0.01) messages.add(`${a.label}与${b.label}重叠，请移开一些`);
    }
  }
  return [...messages];
}
export function localDraftKey(projectId: string, sourceHash: string): string { return `direct-gray-editor:${projectId}:${sourceHash}:draft`; }
