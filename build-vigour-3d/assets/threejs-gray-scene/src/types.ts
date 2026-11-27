export type Vector3Tuple = [number, number, number];
export type PlanStatus = 'draft' | 'saved' | 'under-review' | 'frozen' | 'superseded';
export type SourceStatus = 'confirmed' | 'inferred' | 'unverified';
export type ProxyShape = 'box' | 'cylinder';

export interface CameraPreset {
  id: string;
  label: string;
  position: Vector3Tuple;
  target: Vector3Tuple;
}

export interface SceneObjectPlan {
  id: string;
  label: string;
  category: string;
  shape: ProxyShape;
  position: Vector3Tuple;
  dimensions: Vector3Tuple;
  yawDeg: number;
  anchor: 'ground-center';
  color?: string;
  locked?: boolean;
  sourceStatus: SourceStatus;
  source?: string;
  notes?: string;
}

export interface ScenePlan {
  schemaVersion: 1;
  projectId: string;
  title?: string;
  units: 'm';
  upAxis: 'Z';
  status: PlanStatus;
  revision: number;
  parentHash?: string;
  hash?: string;
  savedAt?: string;
  site: {
    width: number;
    depth: number;
    groundElevation: number;
    gridSize?: number;
  };
  camera: {
    position: Vector3Tuple;
    target: Vector3Tuple;
    fov: number;
    near: number;
    far: number;
    presets: CameraPreset[];
  };
  lighting: {
    sunDirection: Vector3Tuple;
    sunIntensity: number;
    skyColor: string;
    groundColor: string;
    ambientIntensity: number;
  };
  objects: SceneObjectPlan[];
  notes?: string[];
}

export interface ValidationFinding {
  severity: 'error' | 'warning';
  code: string;
  objectIds: string[];
  message: string;
}

export interface SavedPlanVersion {
  hash: string;
  revision: number;
  status: PlanStatus;
  savedAt: string;
  plan: ScenePlan;
}
