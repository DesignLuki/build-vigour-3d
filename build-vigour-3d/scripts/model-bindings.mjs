// Shared by the asset audit and the Three.js host. Use GLTFLoader's active scene.
function requireId(value, label) {
  if (typeof value !== 'string' || !value.trim() || value !== value.trim()) {
    throw new Error(`Expected a stable nonempty ID for ${label}`);
  }
  return value;
}

export async function verifyAsset(manifest, bytes) {
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  const hex = Array.from(new Uint8Array(digest), n => n.toString(16).padStart(2, '0')).join('');
  if (hex !== manifest.assetSha256) throw new Error('Asset SHA-256 differs from the binding manifest');
}

export function createBindings(scene, manifest) {
  if (manifest?.schemaVersion !== 1 || !/^[a-f0-9]{64}$/.test(manifest.assetSha256) ||
      !Array.isArray(manifest.bindings) || !manifest.bindings.length) {
    throw new Error('Expected a version 1 binding manifest with assetSha256 and bindings');
  }
  if (manifest.layoutHash !== undefined && !/^[a-f0-9]{64}$/.test(manifest.layoutHash)) {
    throw new Error('Invalid frozen layout hash');
  }
  const roots = new Map();
  scene.traverse(node => {
    const tag = node.userData?.interactionId;
    if (tag === undefined) return;
    requireId(tag, 'interactionId');
    if (roots.has(tag)) throw new Error(`Duplicate interactionId in active scene: ${tag}`);
    roots.set(tag, node);
  });
  const sceneIds = new Set();
  const usedRoots = new Set();
  const byRoot = new Map();
  const byDevice = new Map();
  const pending = [];
  for (const row of manifest.bindings) {
    const id = requireId(row?.sceneId, 'sceneId');
    const rootId = requireId(row.rootId, id + '.rootId');
    if (sceneIds.has(id) || usedRoots.has(rootId)) throw new Error(`Conflicting scene or root: ${id}, ${rootId}`);
    const root = roots.get(rootId);
    if (!root) throw new Error(`Missing root ${rootId} for ${id}`);
    sceneIds.add(id);
    usedRoots.add(rootId);
    if (row.deviceId === null) {
      requireId(row.pendingReason, id + '.pendingReason');
      pending.push(id);
      byRoot.set(root, null); // An unresolved nested device must not select its parent.
      continue;
    }
    const device = requireId(row.deviceId, id + '.deviceId');
    if (byDevice.has(device)) throw new Error(`Duplicate device ${device} at ${id}`);
    byRoot.set(root, row);
    byDevice.set(device, root);
  }
  return {
    pending,
    rootForDevice: device => byDevice.get(device) ?? null,
    fromHit(node) {
      for (let current = node; current; current = current.parent) {
        if (byRoot.has(current)) return byRoot.get(current);
        if (current === scene || current.userData?.environmentOnly || current.userData?.interactionId !== undefined) break;
      }
      return null;
    }
  };
}
