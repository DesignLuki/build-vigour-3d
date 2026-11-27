import { defineConfig, type Plugin } from 'vite';
import { readFile, writeFile, mkdir, rename } from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { parseScenePlan, stablePlanJson } from './src/plan.ts';
import { hasBlockingFindings, validatePlan } from './src/validation.ts';
import { layoutWarnings, resolveEditorConfig } from './src/direct-layout.ts';

function reviewStore(): Plugin {
  return { name: 'local-gray-review-store', configureServer(server) {
    const root = server.config.root;const dir = path.join(root, 'review-state');
    server.watcher.unwatch(dir);
    let queue: Promise<unknown> = Promise.resolve();
    server.middlewares.use('/__gray/layout', (req, res) => {
      const run = async () => {
        res.setHeader('Content-Type', 'application/json; charset=utf-8');res.setHeader('Cache-Control', 'no-store');
        const initial = parseScenePlan(JSON.parse(await readFile(path.join(root, 'public/scene-plan.example.json'), 'utf8')));
        const sha = (p: typeof initial) => createHash('sha256').update(stablePlanJson(p)).digest('hex');const sourceHash = sha(initial);
        if (req.method === 'GET') {
          try { const saved = JSON.parse(await readFile(path.join(dir, 'latest.json'), 'utf8'));res.end(JSON.stringify(saved.sourceHash === sourceHash ? saved : { sourceHash, plan: initial })); }
          catch { res.end(JSON.stringify({ sourceHash, plan: initial })); }return;
        }
        if (req.method !== 'POST') { res.statusCode = 405;res.end('{}');return; }
        if (req.headers.origin && new URL(req.headers.origin).host !== req.headers.host) { res.statusCode = 403;res.end('{}');return; }
        let text = '';for await (const chunk of req) { text += String(chunk);if (text.length > 1_000_000) throw new Error('Layout too large'); }
        const body = JSON.parse(text);
        if (body.sourceHash !== sourceHash || !['draft', 'review'].includes(body.mode)) throw new Error('Source changed or invalid operation');
        const plan = parseScenePlan(body.plan);
        if (plan.projectId !== initial.projectId || plan.objects.map(o => o.id).join('|') !== initial.objects.map(o => o.id).join('|') || hasBlockingFindings(validatePlan(plan))) throw new Error('Invalid project layout');
        if (body.mode === 'review') {
          const raw = await readFile(path.join(root, 'public/editor-config.json'), 'utf8').catch(() => 'null');
          const config = resolveEditorConfig(initial, JSON.parse(raw));
          if (plan.status !== 'under-review' || !plan.hash || sha(plan) !== plan.hash || layoutWarnings(plan, config).length) throw new Error('Review content or hash is invalid');
        } else if (plan.status !== 'draft') { if (!plan.hash || sha(plan) !== plan.hash) throw new Error('Saved state hash is invalid'); }
        const record = { sourceHash, savedAt: new Date().toISOString(), plan };
        await mkdir(dir, { recursive: true });
        if (body.mode === 'review') await writeFile(path.join(dir, `review.r${plan.revision}.${plan.hash}.json`), JSON.stringify(record, null, 2), { flag: 'wx' });
        await writeFile(path.join(dir, 'latest.pending.json'), JSON.stringify(record, null, 2));await rename(path.join(dir, 'latest.pending.json'), path.join(dir, 'latest.json'));
        res.end(JSON.stringify({ saved: true, status: plan.status, hash: plan.hash ?? null }));
      };
      queue = queue.then(run).catch(error => { if (!res.headersSent) res.statusCode = 400;res.end(JSON.stringify({ error: String(error) })); });
    });
  } };
}
export default defineConfig({ base: './', plugins: [reviewStore()], server: { host: '127.0.0.1', port: 5173, watch: { ignored: ['**/review-state/**'] } }, preview: { host: '127.0.0.1', port: 4173 }, build: { sourcemap: true, chunkSizeWarningLimit: 700 } });
