// Audit declared bindings in the active scene of a GLB 2.0 without installing a DCC.
import { readFile } from 'node:fs/promises';
import { createBindings, verifyAsset } from './model-bindings.mjs';

function activeScene(bytes) {
  if (bytes.length < 20 || bytes.toString('ascii', 0, 4) !== 'glTF' ||
      bytes.readUInt32LE(4) !== 2 || bytes.readUInt32LE(8) !== bytes.length ||
      bytes.toString('ascii', 16, 20) !== 'JSON') throw new Error('Expected GLB 2.0 with a JSON chunk');
  const end = 20 + bytes.readUInt32LE(12);
  if (end > bytes.length) throw new Error('Truncated GLB JSON');
  const model = JSON.parse(bytes.toString('utf8', 20, end));
  const scene = model.scenes?.[model.scene ?? 0];
  if (!scene || !Array.isArray(scene.nodes)) throw new Error('Missing active GLB scene');
  const root = { userData: {} };
  const flat = [root];
  const seen = new Set();
  function visit(index, parent) {
    const source = model.nodes?.[index];
    if (!Number.isInteger(index) || !source || seen.has(index)) throw new Error(`Invalid or reused node ${index}`);
    seen.add(index);
    const node = { userData: source.extras ?? {}, parent };
    flat.push(node);
    for (const child of source.children ?? []) visit(child, node);
  }
  for (const index of scene.nodes) visit(index, root);
  root.traverse = callback => flat.forEach(callback);
  return root;
}

try {
  const [glb, map] = process.argv.slice(2);
  if (!glb || !map) throw new Error('Usage: node scripts/check-bindings.mjs model.glb manifest.json');
  const bytes = await readFile(glb);
  const manifest = JSON.parse(await readFile(map, 'utf8'));
  await verifyAsset(manifest, bytes);
  const result = createBindings(activeScene(bytes), manifest);
  console.log(JSON.stringify({ status: result.pending.length ? 'PENDING' : 'PASS', bindings: manifest.bindings.length, pending: result.pending }));
  if (result.pending.length) process.exitCode = 2;
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
