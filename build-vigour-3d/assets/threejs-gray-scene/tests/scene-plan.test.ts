import { describe, expect, it } from 'vitest';
import * as THREE from 'three';

import { dimensionsToThree, threeToZUp, zUpToThree } from '../src/coordinates';
import { beginDraft, createVersion, parseScenePlan } from '../src/plan';
import { computeResponsiveRenderSize } from '../src/responsive';
import type { ScenePlan } from '../src/types';
import { validatePlan } from '../src/validation';

const basePlan = (): ScenePlan => ({
  schemaVersion: 1,
  projectId: 'test-plan',
  title: 'Test plan',
  revision: 3,
  status: 'saved',
  units: 'm',
  upAxis: 'Z',
  site: { width: 100, depth: 80, groundElevation: 0 },
  camera: {
    position: [60, -70, 55],
    target: [0, 0, 0],
    fov: 42,
    near: 0.1,
    far: 1000,
    presets: [
      {
        id: 'overview',
        label: 'Overview',
        position: [60, -70, 55],
        target: [0, 0, 0],
      },
    ],
  },
  lighting: {
    sunDirection: [0.7, -0.8, 1.2],
    sunIntensity: 2.4,
    skyColor: '#cfe6ff',
    groundColor: '#27303c',
    ambientIntensity: 1.35,
  },
  objects: [
    {
      id: 'building-a',
      label: 'Building A',
      category: 'building',
      shape: 'box',
      position: [0, 0, 0],
      dimensions: [20, 12, 10],
      yawDeg: 20,
      anchor: 'ground-center',
      sourceStatus: 'confirmed',
    },
  ],
});

describe('coordinate contract', () => {
  it('round-trips Z-up positions through Three.js Y-up coordinates', () => {
    const plan = [12, -8, 4] as [number, number, number];
    expect(threeToZUp(zUpToThree(plan))).toEqual(plan);
  });

  it('maps plan width, depth, height to Three.js X, Z, Y', () => {
    expect(dimensionsToThree([20, 12, 10])).toEqual(new THREE.Vector3(20, 10, 12));
  });
});

describe('responsive renderer sizing', () => {
  it('separates CSS display size from the physical drawing buffer', () => {
    expect(computeResponsiveRenderSize(800, 450, 2, 3840 * 2160)).toEqual({
      displayWidth: 800,
      displayHeight: 450,
      drawingWidth: 1600,
      drawingHeight: 900,
      effectivePixelRatio: 2,
    });
  });

  it('preserves aspect while capping excessive drawing-buffer pixels', () => {
    const size = computeResponsiveRenderSize(2560, 1440, 3, 3840 * 2160);
    expect(size.drawingWidth * size.drawingHeight).toBeLessThanOrEqual(3840 * 2160);
    expect(size.drawingWidth / size.drawingHeight).toBeCloseTo(16 / 9, 2);
    expect(size.effectivePixelRatio).toBeLessThan(3);
  });
});

describe('version lifecycle', () => {
  it('opens a frozen plan as a new draft without mutating the source', () => {
    const frozen = { ...basePlan(), status: 'frozen' as const, revision: 7 };
    const draft = beginDraft(frozen);
    expect(draft.status).toBe('draft');
    expect(draft.revision).toBe(8);
    expect(frozen.status).toBe('frozen');
    expect(frozen.revision).toBe(7);
  });

  it('creates a new immutable revision for every explicit save', async () => {
    const source = basePlan();
    const version = await createVersion(source, 'under-review');
    expect(version.revision).toBe(4);
    expect(version.plan.status).toBe('under-review');
    expect(version.hash).toMatch(/^[a-f0-9]{64}$/);
    expect(source.revision).toBe(3);
    expect(source.status).toBe('saved');
  });

  it('links a new status version to the exact version it came from', async () => {
    const source = { ...basePlan(), hash: 'a'.repeat(64) };
    const version = await createVersion(source, 'under-review');
    expect(version.plan.parentHash).toBe(source.hash);
  });
});

describe('scene-plan validation', () => {
  it('rejects duplicate IDs and non-positive dimensions', () => {
    const plan = basePlan();
    plan.objects.push({
      ...plan.objects[0],
      dimensions: [0, 12, 10],
    });
    const findings = validatePlan(plan);
    expect(findings.some((finding) => finding.code === 'DUPLICATE_ID')).toBe(true);
    expect(findings.some((finding) => finding.code === 'NON_POSITIVE_SIZE')).toBe(true);
  });

  it('parses a minimally valid scene plan', () => {
    expect(parseScenePlan(basePlan()).projectId).toBe('test-plan');
  });
});
