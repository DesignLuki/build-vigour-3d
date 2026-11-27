import * as THREE from 'three';
import type { SceneObjectPlan, Vector3Tuple } from './types';

const DEG = Math.PI / 180;

// Contract coordinates are metres, right-handed, Z-up. Three.js is Y-up.
// The mapping [x, y, z] -> [x, z, -y] preserves handedness.
export function zUpToThree(value: Vector3Tuple): THREE.Vector3 {
  return new THREE.Vector3(value[0], value[2], -value[1]);
}

export function threeToZUp(value: THREE.Vector3): Vector3Tuple {
  return [value.x, -value.z, value.y];
}

export function dimensionsToThree(value: Vector3Tuple): THREE.Vector3 {
  return new THREE.Vector3(value[0], value[2], value[1]);
}

export function applyPlanTransform(object: THREE.Object3D, plan: SceneObjectPlan): void {
  const size = dimensionsToThree(plan.dimensions);
  const base = zUpToThree(plan.position);
  object.position.set(base.x, base.y + size.y / 2, base.z);
  object.rotation.set(0, plan.yawDeg * DEG, 0);
  object.scale.copy(size);
}

export function updatePlanFromObject(plan: SceneObjectPlan, object: THREE.Object3D): void {
  const dimensions: Vector3Tuple = [
    Math.max(0.01, Math.abs(object.scale.x)),
    Math.max(0.01, Math.abs(object.scale.z)),
    Math.max(0.01, Math.abs(object.scale.y)),
  ];
  const center = object.position.clone();
  center.y -= dimensions[2] / 2;
  plan.position = threeToZUp(center);
  plan.dimensions = dimensions;
  plan.yawDeg = THREE.MathUtils.radToDeg(object.rotation.y);
}

export function roundPlanNumber(value: number): number {
  return Math.round(value * 1000) / 1000;
}

export function normalizePlanObject(plan: SceneObjectPlan): SceneObjectPlan {
  return {
    ...plan,
    position: plan.position.map(roundPlanNumber) as Vector3Tuple,
    dimensions: plan.dimensions.map(roundPlanNumber) as Vector3Tuple,
    yawDeg: roundPlanNumber(plan.yawDeg),
  };
}
