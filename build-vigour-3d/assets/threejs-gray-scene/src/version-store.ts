import type { SavedPlanVersion } from './types';

function key(projectId: string): string {
  return `threejs-gray-scene:${projectId}:versions`;
}

export function loadVersions(projectId: string): SavedPlanVersion[] {
  try {
    return JSON.parse(localStorage.getItem(key(projectId)) ?? '[]') as SavedPlanVersion[];
  } catch {
    return [];
  }
}

export function saveVersion(projectId: string, version: SavedPlanVersion): SavedPlanVersion[] {
  const versions = loadVersions(projectId);
  if (!versions.some((item) => item.hash === version.hash)) versions.unshift(version);
  localStorage.setItem(key(projectId), JSON.stringify(versions));
  return versions;
}
