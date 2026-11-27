import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CSS2DObject, CSS2DRenderer } from 'three/examples/jsm/renderers/CSS2DRenderer.js';
import { applyPlanTransform, zUpToThree, threeToZUp } from './coordinates';
import { clonePlan, createVersion, downloadJson, hashPlan } from './plan';
import { createLayoutSummary } from './summary';
import { validatePlan } from './validation';
import { computeResponsiveRenderSize } from './responsive';
import { editOwnerId, groupIds, isEditableObject, layoutWarnings, localDraftKey, transformObject } from './direct-layout';
import type { EditorConfig } from './direct-layout';
import type { ScenePlan, Vector3Tuple } from './types';
interface Gesture { id: string; pointerId: number; startX: number; startY: number; plane: THREE.Plane; point: THREE.Vector3; before: ScenePlan; moved: boolean }

export class GraySceneApp {
  private plan: ScenePlan;
  private readonly scene = new THREE.Scene();
  private readonly camera: THREE.PerspectiveCamera;
  private readonly renderer: THREE.WebGLRenderer;
  private readonly labels = new CSS2DRenderer();
  private readonly orbit: OrbitControls;
  private readonly raycaster = new THREE.Raycaster();
  private readonly proxies = new Map<string, THREE.Mesh>();
  private readonly tags = new Map<string, HTMLElement>();
  private readonly outline = new THREE.Box3Helper(new THREE.Box3(), 0x86d4ff);
  private readonly viewport = document.createElement('section');
  private readonly panel = document.createElement('section');
  private readonly selectionName = document.createElement('strong');
  private readonly slider = document.createElement('input');
  private readonly scaleText = document.createElement('output');
  private readonly heightSlider = document.createElement('input');
  private readonly heightText = document.createElement('output');
  private readonly status = document.createElement('span');
  private readonly warning = document.createElement('div');
  private readonly done = document.createElement('button');
  private readonly abort = new AbortController();
  private readonly history: ScenePlan[] = [];
  private readonly future: ScenePlan[] = [];
  private readonly baseSizes = new Map<string, Vector3Tuple>();
  private selectedId?: string;
  private gesture?: Gesture;
  private scalingBefore?: ScenePlan;
  private saving = false;
  private frame = 0;
  private disposed = false;
  private writeQueue: Promise<void> = Promise.resolve();
  private saveSerial = 0;

  constructor(private readonly root: HTMLElement, private readonly initial: ScenePlan, restored: ScenePlan, private readonly config: EditorConfig, private readonly sourceHash: string) {
    this.plan = clonePlan(restored);initial.objects.forEach(o => this.baseSizes.set(o.id, [...o.dimensions]));
    this.viewport.className = 'viewport';this.viewport.setAttribute('aria-label', '三维场景，点击物体后可拖动，方向键也可移动');this.viewport.tabIndex = 0;
    this.renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });this.renderer.setPixelRatio(1);this.renderer.setClearColor(0x151d28);
    this.renderer.shadowMap.enabled = true;this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.camera = new THREE.PerspectiveCamera(initial.camera.fov, 1, initial.camera.near, initial.camera.far);
    this.orbit = new OrbitControls(this.camera, this.renderer.domElement);
    this.orbit.enableDamping = false;this.orbit.maxPolarAngle = Math.PI / 2 - 0.08;this.orbit.minDistance = 8;this.orbit.maxDistance = 1000;
    this.buildShell();this.buildScene();this.camera.position.copy(zUpToThree(this.plan.camera.position));this.orbit.target.copy(zUpToThree(this.plan.camera.target));this.orbit.update();this.bindEvents();this.updateScene();this.status.textContent = '拖动物体即可调整';this.animate();
  }
  private buildShell(): void {
    this.root.replaceChildren();const header = document.createElement('header');header.className = 'toolbar';
    const title = document.createElement('div');title.className = 'brand';const heading = document.createElement('h1');heading.textContent = this.initial.title || '调整场景布局';
    this.status.className = 'save-status';this.status.setAttribute('aria-live', 'polite');title.append(heading, this.status);
    const actions = document.createElement('div');actions.className = 'actions';const reset = document.createElement('button');reset.textContent = '复位视角';reset.className = 'quiet';reset.addEventListener('click', () => this.resetCamera());
    this.done.textContent = '完成调整';this.done.className = 'primary';this.done.addEventListener('click', () => void this.complete());actions.append(reset, this.done);header.append(title, actions);
    const hint = document.createElement('p');hint.className = 'hint';hint.textContent = '拖动楼宇、停车场或树群调整位置 · 拖动空白转动视角 · 滚轮拉近拉远';
    this.labels.domElement.className = 'labels';this.viewport.append(this.renderer.domElement, this.labels.domElement, hint);
    this.panel.className = 'scale-panel';this.panel.hidden = true;const row = document.createElement('div');row.className = 'selection-row';this.selectionName.id = 'selected-building';row.append(this.selectionName);
    this.panel.append(row);
    for (const [axis, text, input, output] of [['footprint', '宽窄', this.slider, this.scaleText], ['height', '高矮', this.heightSlider, this.heightText]] as const) {
      const label = document.createElement('label');label.htmlFor = `object-${axis}`;label.textContent = text;
      const controls = document.createElement('div');controls.className = 'scale-controls';
      input.id = label.htmlFor;input.type = 'range';input.min = '50';input.max = '200';input.step = '1';input.value = '100';input.setAttribute('aria-label', `选中物体${text}`);output.setAttribute('for', input.id);
      controls.append(label, input, output);this.panel.append(controls);
      input.addEventListener('input', () => this.scaleSelected(axis));input.addEventListener('change', () => this.finishScale());input.addEventListener('blur', () => this.finishScale());
    }
    this.warning.className = 'layout-warning';this.warning.setAttribute('role', 'status');this.warning.hidden = true;
    this.viewport.append(this.panel, this.warning);this.root.append(header, this.viewport);
  }
  private buildScene(): void {
    const hemisphere = new THREE.HemisphereLight(this.plan.lighting.skyColor, this.plan.lighting.groundColor, this.plan.lighting.ambientIntensity);
    const sun = new THREE.DirectionalLight(0xffffff, this.plan.lighting.sunIntensity);sun.position.copy(zUpToThree(this.plan.lighting.sunDirection).normalize().multiplyScalar(250));sun.castShadow = true;sun.shadow.mapSize.set(2048, 2048);
    const span = Math.max(this.plan.site.width, this.plan.site.depth) * .75;Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span, near: .1, far: 700 });sun.shadow.normalBias = .05;this.scene.add(hemisphere, sun);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(this.plan.site.width, this.plan.site.depth), new THREE.MeshStandardMaterial({ color: 0x354250, roughness: .95 }));ground.rotation.x = -Math.PI / 2;ground.position.y = this.plan.site.groundElevation;ground.receiveShadow = true;this.scene.add(ground);
    const grid = new THREE.GridHelper(Math.max(this.plan.site.width, this.plan.site.depth), Math.round(Math.max(this.plan.site.width, this.plan.site.depth) / 10), 0x607181, 0x435260);grid.position.y = this.plan.site.groundElevation + .012;this.scene.add(grid);
    for (const o of this.plan.objects) {
      const geometry = o.shape === 'cylinder' ? new THREE.CylinderGeometry(.5, .5, 1, 24) : new THREE.BoxGeometry(1, 1, 1);
      const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color: o.color ?? '#a6b1ba', roughness: .8 }));mesh.userData.planId = o.id;mesh.castShadow = !['road', 'path', 'parking'].includes(o.category);mesh.receiveShadow = true;
      mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geometry), new THREE.LineBasicMaterial({ color: 0xd0d9df, transparent: true, opacity: .25 })));
      if (isEditableObject(o, this.config)) { const tag = document.createElement('div');tag.className = 'object-label';tag.textContent = o.label;tag.hidden = true;const label = new CSS2DObject(tag);label.position.set(0, .6, 0);mesh.add(label);this.tags.set(o.id, tag); }
      this.proxies.set(o.id, mesh);this.scene.add(mesh);
    }
    this.outline.visible = false;this.scene.add(this.outline);
  }
  private bindEvents(): void {
    const canvas = this.renderer.domElement;const signal = this.abort.signal;
    canvas.addEventListener('pointerdown', e => this.pointerDown(e), { capture: true, signal });
    canvas.addEventListener('pointermove', e => this.pointerMove(e), { capture: true, signal });
    canvas.addEventListener('pointerup', e => this.pointerEnd(e), { capture: true, signal });
    canvas.addEventListener('pointercancel', e => this.pointerEnd(e, true), { capture: true, signal });
    canvas.addEventListener('lostpointercapture', e => this.pointerEnd(e, true), { signal });
    canvas.addEventListener('wheel', e => { if (this.gesture) { e.preventDefault();e.stopImmediatePropagation(); } }, { capture: true, passive: false, signal });
    window.addEventListener('blur', () => this.cancelGesture(), { signal });document.addEventListener('visibilitychange', () => { if (document.hidden) this.cancelGesture(); }, { signal });window.addEventListener('keydown', e => this.keyDown(e), { signal });
  }
  private setRay(x: number, y: number): void { const r = this.renderer.domElement.getBoundingClientRect();this.raycaster.setFromCamera(new THREE.Vector2((x - r.left) / r.width * 2 - 1, -(y - r.top) / r.height * 2 + 1), this.camera); }
  private hit(x: number, y: number): THREE.Intersection | undefined {
    this.setRay(x, y);this.scene.updateMatrixWorld(true);
    return this.raycaster.intersectObjects([...this.proxies.entries()].filter(([id, m]) => m.visible && isEditableObject(this.plan.objects.find(o => o.id === editOwnerId(id, this.config))!, this.config)).map(([, m]) => m), false)[0];
  }
  private pointerDown(e: PointerEvent): void {
    if (this.saving || this.gesture) { e.stopImmediatePropagation();return; }if (e.button !== 0 || !e.isPrimary) return;
    this.finishScale();const hit = this.hit(e.clientX, e.clientY);if (!hit) { this.select(undefined);return; }
    const id = editOwnerId(hit.object.userData.planId as string, this.config);this.select(id);e.preventDefault();e.stopImmediatePropagation();this.viewport.focus({ preventScroll: true });
    this.gesture = { id, pointerId: e.pointerId, startX: e.clientX, startY: e.clientY, plane: new THREE.Plane(new THREE.Vector3(0, 1, 0), -hit.point.y), point: hit.point.clone(), before: clonePlan(this.plan), moved: false };
    this.orbit.enabled = false;this.renderer.domElement.setPointerCapture(e.pointerId);this.renderer.domElement.style.cursor = 'grabbing';this.refreshPanel();
  }
  private pointerMove(e: PointerEvent): void {
    const g = this.gesture;if (!g) { this.renderer.domElement.style.cursor = this.hit(e.clientX, e.clientY) ? 'grab' : 'default';return; }
    e.stopImmediatePropagation();if (e.pointerId !== g.pointerId) return;e.preventDefault();
    if (Math.hypot(e.clientX - g.startX, e.clientY - g.startY) < 3 && !g.moved) return;
    this.setRay(e.clientX, e.clientY);const point = this.raycaster.ray.intersectPlane(g.plane, new THREE.Vector3());if (!point || Math.abs(this.raycaster.ray.direction.y) < .025) return;
    const source = g.before.objects.find(o => o.id === g.id)!;const delta = point.clone().sub(g.point);
    this.plan = transformObject(g.before, this.config, g.id, { position: [source.position[0] + delta.x, source.position[1] - delta.z, source.position[2]] });g.moved = true;this.status.textContent = '正在调整';this.updateScene();
  }
  private pointerEnd(e: PointerEvent, cancel = false): void {
    const g = this.gesture;if (!g || e.pointerId !== g.pointerId) return;e.stopImmediatePropagation();this.gesture = undefined;
    if (cancel) { this.plan = g.before;this.updateScene();this.status.textContent = '已取消本次移动'; }else if (g.moved) { this.remember(g.before);this.persist(); }
    this.orbit.enabled = !this.saving;this.renderer.domElement.style.cursor = 'grab';if (this.renderer.domElement.hasPointerCapture(g.pointerId)) this.renderer.domElement.releasePointerCapture(g.pointerId);this.refreshPanel();
  }
  private cancelGesture(): void { if (this.gesture) this.pointerEnd(new PointerEvent('pointercancel', { pointerId: this.gesture.pointerId }), true); }
  private select(id?: string): void { this.selectedId = id;this.updateScene();this.refreshPanel(); }
  private updateScene(): void {
    for (const o of this.plan.objects) { const m = this.proxies.get(o.id);if (!m) continue;applyPlanTransform(m, o);(m.material as THREE.MeshStandardMaterial).emissive.set(this.selectedId && groupIds(this.selectedId, this.config).includes(o.id) ? 0x15394b : 0);const tag = this.tags.get(o.id);if (tag) tag.hidden = o.id !== this.selectedId; }
    this.scene.updateMatrixWorld(true);const warnings = layoutWarnings(this.plan, this.config);this.warning.hidden = warnings.length === 0;this.warning.textContent = warnings[0] ?? '';this.done.disabled = this.saving || warnings.length > 0;
    const selected = this.selectedId ? this.proxies.get(this.selectedId) : undefined;this.outline.visible = Boolean(selected);if (selected) { this.outline.box.makeEmpty();for (const id of groupIds(this.selectedId!, this.config)) { const mesh = this.proxies.get(id);if (mesh?.visible) this.outline.box.union(new THREE.Box3().setFromObject(mesh)); }(this.outline.material as THREE.LineBasicMaterial).color.set(warnings.length ? 0xffb478 : 0x86d4ff); }
  }
  private refreshPanel(): void {
    const o = this.plan.objects.find(o => o.id === this.selectedId);this.panel.hidden = !o;if (!o) return;
    this.selectionName.textContent = o.label;
    for (const [index, slider, text] of [[0, this.slider, this.scaleText], [2, this.heightSlider, this.heightText]] as const) {
      const percent = Math.round(o.dimensions[index] / this.baseSizes.get(o.id)![index] * 100);
      slider.value = String(percent);text.value = `${percent}%`;slider.disabled = this.saving || Boolean(this.gesture);slider.setAttribute('aria-valuetext', `${percent}%`);
    }
  }
  private scaleSelected(axis: 'footprint' | 'height'): void {
    if (!this.selectedId || this.saving || this.gesture) return;this.scalingBefore ??= clonePlan(this.plan);
    const object = this.plan.objects.find(o => o.id === this.selectedId)!;
    const base = this.baseSizes.get(this.selectedId)!;const dimensions: Vector3Tuple = [...object.dimensions];
    if (axis === 'height') dimensions[2] = base[2] * Number(this.heightSlider.value) / 100;
    else { const factor = Number(this.slider.value) / 100;dimensions[0] = base[0] * factor;dimensions[1] = base[1] * factor; }
    this.plan = transformObject(this.plan, this.config, this.selectedId, { dimensions });
    this.status.textContent = '正在调整';this.updateScene();this.refreshPanel();
  }
  private finishScale(): void { if (!this.scalingBefore) return;this.remember(this.scalingBefore);this.scalingBefore = undefined;this.persist(); }
  private remember(p: ScenePlan): void { this.history.push(clonePlan(p));if (this.history.length > 50) this.history.shift();this.future.length = 0; }
  private keyDown(e: KeyboardEvent): void {
    if (this.saving) return;if (e.key === 'Escape') { this.cancelGesture();this.finishScale();this.select(undefined);return; }
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { e.preventDefault();this.cancelGesture();this.finishScale();const from = e.shiftKey ? this.future : this.history;const to = e.shiftKey ? this.history : this.future;const previous = from.pop();if (previous) { to.push(clonePlan(this.plan));this.plan = clonePlan(previous);this.updateScene();this.refreshPanel();this.persist(); }return; }
    if (e.target instanceof HTMLInputElement) return;
    if (!this.selectedId || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
    e.preventDefault();this.cancelGesture();const o = this.plan.objects.find(o => o.id === this.selectedId)!;this.remember(this.plan);const step = e.shiftKey ? 5 : 1;const p: Vector3Tuple = [...o.position];
    if (e.key === 'ArrowLeft') p[0] -= step;if (e.key === 'ArrowRight') p[0] += step;if (e.key === 'ArrowUp') p[1] += step;if (e.key === 'ArrowDown') p[1] -= step;
    this.plan = transformObject(this.plan, this.config, o.id, { position: p });this.updateScene();this.persist();
  }
  private persist(): void {
    const snapshot = clonePlan(this.plan);const serial = ++this.saveSerial;let localSaved = false;
    try { localStorage.setItem(localDraftKey(snapshot.projectId, this.sourceHash), JSON.stringify(snapshot));localSaved = true;this.status.textContent = '草稿已保存'; }catch { this.status.textContent = '正在保存草稿'; }
    if (!import.meta.env.DEV) {
      this.status.textContent = localSaved ? '草稿保留在当前浏览器' : '请点完成调整导出布局';
      return;
    }
    this.writeQueue = this.writeQueue.then(async () => {
      try { const r = await fetch('/__gray/layout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sourceHash: this.sourceHash, mode: 'draft', plan: snapshot }) });if (!r.ok) throw new Error('save failed');if (!this.disposed && serial === this.saveSerial) this.status.textContent = '草稿已保存'; }
      catch { if (!this.disposed && serial === this.saveSerial) this.status.textContent = localSaved ? '草稿保留在当前浏览器' : '保存失败，请点完成调整导出布局'; }
    });
  }
  private async complete(): Promise<void> {
    if (this.saving || this.gesture || layoutWarnings(this.plan, this.config).length) return;
    this.finishScale();this.saving = true;this.orbit.enabled = false;this.done.textContent = '保存中…';this.updateScene();this.refreshPanel();
    let version: Awaited<ReturnType<typeof createVersion>> | undefined;
    try { await this.writeQueue;const snapshot = clonePlan(this.plan);snapshot.camera.position = threeToZUp(this.camera.position);snapshot.camera.target = threeToZUp(this.orbit.target);
      const hero = snapshot.camera.presets.find(p => p.id === 'hero') ?? snapshot.camera.presets[0];if (hero) { hero.position = [...snapshot.camera.position];hero.target = [...snapshot.camera.target]; }
      version = await createVersion(snapshot, 'under-review');
      if (!import.meta.env.DEV) throw new Error('Static deployment uses a JSON download');
      const r = await fetch('/__gray/layout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sourceHash: this.sourceHash, mode: 'review', plan: version.plan }) });if (!r.ok) throw new Error('project save unavailable');
      this.plan = version.plan;try { localStorage.setItem(localDraftKey(this.plan.projectId, this.sourceHash), JSON.stringify(this.plan)); }catch { /* Project file was saved successfully. */ }this.status.textContent = '布局已保存，可以继续调整';
    }catch { if (version) { downloadJson(`${this.plan.projectId}.layout.json`, version.plan);this.plan = version.plan;try { localStorage.setItem(localDraftKey(this.plan.projectId, this.sourceHash), JSON.stringify(this.plan)); }catch { /* Download is the recoverable review archive. */ }this.status.textContent = '已导出布局，请保留下载文件'; }else this.status.textContent = '布局保存失败，请重试'; }
    finally { this.saving = false;this.orbit.enabled = true;this.done.textContent = '完成调整';this.updateScene();this.refreshPanel(); }
  }
  private resetCamera(): void { if (this.saving) return;this.cancelGesture();this.camera.position.copy(zUpToThree(this.initial.camera.position));this.orbit.target.copy(zUpToThree(this.initial.camera.target));this.orbit.update(); }
  // Agent evidence route: keeps capture controls out of the user's editing flow.
  async captureEvidence() {
    if (this.saving || this.gesture || this.scalingBefore) throw new Error('Finish the current edit before capturing evidence');
    if (!['under-review', 'frozen'].includes(this.plan.status)) throw new Error('Save a reviewed layout before capturing evidence');
    this.saving = true;this.orbit.enabled = false;this.updateScene();this.refreshPanel();
    const position = this.camera.position.clone(), target = this.orbit.target.clone();
    try {
      if (!this.plan.hash || await hashPlan(this.plan) !== this.plan.hash) throw new Error('Evidence requires a current valid plan hash');
      const captures = [];this.proxies.forEach(mesh => (mesh.material as THREE.MeshStandardMaterial).emissive.set(0));this.outline.visible = false;this.tags.forEach(tag => { tag.hidden = true; });
      for (const preset of this.plan.camera.presets) {
        this.camera.position.copy(zUpToThree(preset.position));this.orbit.target.copy(zUpToThree(preset.target));this.camera.lookAt(this.orbit.target);this.camera.updateMatrixWorld(true);
        this.renderer.render(this.scene, this.camera);
        captures.push({ presetId: preset.id, camera: structuredClone(preset), dataUrl: this.renderer.domElement.toDataURL('image/png') });
      }
      return { plan: clonePlan(this.plan), summary: createLayoutSummary(this.plan, validatePlan(this.plan)), warnings: layoutWarnings(this.plan, this.config), display: this.getState().display, captures };
    } finally {
      this.camera.position.copy(position);this.orbit.target.copy(target);this.orbit.update();this.saving = false;this.orbit.enabled = true;this.updateScene();this.refreshPanel();
    }
  }
  getState() { return { plan: clonePlan(this.plan), selectedId: this.selectedId ?? null, sourceHash: this.sourceHash, camera: { position: threeToZUp(this.camera.position), target: threeToZUp(this.orbit.target), fov: this.camera.fov }, dragging: Boolean(this.gesture), warnings: layoutWarnings(this.plan, this.config), display: { css: [this.viewport.clientWidth, this.viewport.clientHeight], buffer: [this.renderer.domElement.width, this.renderer.domElement.height], dpr: window.devicePixelRatio } }; }
  private animate = (): void => {
    if (this.disposed) return;const size = computeResponsiveRenderSize(this.viewport.clientWidth, this.viewport.clientHeight, window.devicePixelRatio, 3840 * 2160);
    if (this.renderer.domElement.width !== size.drawingWidth || this.renderer.domElement.height !== size.drawingHeight) this.renderer.setSize(size.drawingWidth, size.drawingHeight, false);
    this.camera.aspect = size.displayWidth / size.displayHeight;this.camera.updateProjectionMatrix();this.labels.setSize(size.displayWidth, size.displayHeight);this.orbit.update();this.renderer.render(this.scene, this.camera);this.labels.render(this.scene, this.camera);this.frame = requestAnimationFrame(this.animate);
  };
  dispose(): void { this.disposed = true;cancelAnimationFrame(this.frame);this.abort.abort();this.orbit.dispose();this.scene.traverse(o => { const m = o as THREE.Mesh;m.geometry?.dispose();(Array.isArray(m.material) ? m.material : m.material ? [m.material] : []).forEach(v => v.dispose()); });this.renderer.dispose();this.root.replaceChildren(); }
}
