import './style.css';
import { GraySceneApp } from './app';
import { hashPlan, parseScenePlan } from './plan';
import { hasBlockingFindings, validatePlan } from './validation';
import { localDraftKey, resolveEditorConfig } from './direct-layout';
import type { EditorConfig } from './direct-layout';
import type { ScenePlan } from './types';
let app: GraySceneApp | undefined;
async function bootstrap(): Promise<void> {
  const response = await fetch(import.meta.env.BASE_URL + 'scene-plan.example.json');
  if (!response.ok) throw new Error('场景暂时无法加载，请刷新重试。');
  const initial = parseScenePlan(await response.json());
  if (hasBlockingFindings(validatePlan(initial))) throw new Error('场景数据未通过检查。');
  const sourceHash = await hashPlan(initial);
  const configResponse = await fetch(import.meta.env.BASE_URL + 'editor-config.json');
  const config: EditorConfig = resolveEditorConfig(initial, configResponse.ok ? await configResponse.json() : null);
  let restored = initial;
  const accept = async (raw: unknown): Promise<ScenePlan | undefined> => {
    try {
      const plan = parseScenePlan(raw);
      if (plan.projectId !== initial.projectId || hasBlockingFindings(validatePlan(plan)) || plan.objects.map(o => o.id).join('|') !== initial.objects.map(o => o.id).join('|')) return;
      if (plan.status !== 'draft' && (!plan.hash || plan.hash !== await hashPlan(plan))) return;
      return plan;
    } catch { return; }
  };
  if (import.meta.env.DEV) try { const r = await fetch('/__gray/layout');if (r.ok) { const record = await r.json();if (record.sourceHash === sourceHash) restored = await accept(record.plan) ?? initial; } } catch { /* Browser draft still available offline. */ }
  try { const local = localStorage.getItem(localDraftKey(initial.projectId, sourceHash));if (local) restored = await accept(JSON.parse(local)) ?? restored; } catch { /* A corrupt draft must not hide the original scene. */ }
  const root = document.querySelector<HTMLElement>('#app');if (!root) throw new Error('Missing scene container');
  app = new GraySceneApp(root, initial, restored, config, sourceHash);
  // Agent evidence API; advanced controls stay outside the user interface.
  Object.assign(window, { __grayReview: { getState: () => app?.getState(), captureEvidence: () => app?.captureEvidence() } });
}
bootstrap().catch(error => { const root = document.querySelector<HTMLElement>('#app');if (root) root.textContent = String(error);console.error(error); });
if (import.meta.hot) import.meta.hot.dispose(() => app?.dispose());
