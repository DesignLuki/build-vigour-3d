/** Instanced semantic assets with screen-space LOD and hysteresis. Three.js r180.
 * Input prototypes are loaded glTF scenes. CPU transforms are retained by semantic ID.
 * Does not merge independent buildings into an unidentifiable city mesh.
 */
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {chooseLevel} from './lod_policy.mjs';
export {chooseLevel};

function parts(scene){scene.updateMatrixWorld(true);const mats=new Map();scene.traverse(o=>{if(!o.isMesh)return;if(Array.isArray(o.material))throw Error('Multi-material primitive must be split before instancing');let g=o.geometry.clone();g.applyMatrix4(o.matrixWorld);if(g.index)g=g.toNonIndexed();g.deleteAttribute('tangent');g.deleteAttribute('color');if(!g.getAttribute('uv'))g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count*2),2));const key=o.material.uuid;if(!mats.has(key))mats.set(key,{material:o.material,geometries:[],roles:[]});mats.get(key).geometries.push(g);mats.get(key).roles.push(o.userData.component??o.name);});return [...mats.values()].map(({material,geometries,roles})=>{const geometry=mergeGeometries(geometries,false);if(!geometry)throw Error('Incompatible prototype attributes');geometries.forEach(g=>g.dispose());geometry.computeBoundingBox();geometry.computeBoundingSphere();return {geometry,material,roles};});}
export class InstancedLodSet{
 constructor(scene,loaded,placements,{tileSize=100}={}){
  if(!placements?.length||!Number.isFinite(tileSize)||tileSize<=0)throw Error('Nonempty instances and positive tile size required');
  for(const d of placements){if(typeof d.id!=='string'||!d.id||!Array.isArray(d.position)||d.position.length!==3||d.position.some(v=>!Number.isFinite(v))||!Number.isFinite(d.yaw)||!Array.isArray(d.scale)||d.scale.length!==3)throw Error('Invalid instance transform');}
  const verifiedIds=new Set();for(const d of placements){if(verifiedIds.has(d.id))throw Error('Duplicate semantic instance');verifiedIds.add(d.id);if(d.scale.some(v=>!Number.isFinite(v)||v<=0))throw Error('Positive scale required');for(let level=0;level<3;level++){const source=loaded.get(`${d.kind}-${d.variant}-${level}`);if(!source?.isObject3D)throw Error('Missing LOD prototype');let found=false;source.traverse(o=>{if(o.isMesh){if(Array.isArray(o.material)||!o.geometry?.getAttribute('position')?.count)throw Error('Invalid prototype primitive');found=true;}});if(!found)throw Error('Empty LOD prototype');}}
  this.root=new THREE.Group();this.root.name='semantic_instances';scene.add(this.root);this.items=[];this.tiles=new Map();this.revision=0;this.mode='adaptive';this.totalTransitions=0;
  const ids=new Set();for(const d of placements){if(ids.has(d.id))throw Error('Duplicate semantic instance');ids.add(d.id);if(d.scale.some(v=>v<=0||!Number.isFinite(v)))throw Error('Positive scale required');const m=new THREE.Matrix4().compose(new THREE.Vector3(d.position[0],d.position[2],-d.position[1]),new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),THREE.MathUtils.degToRad(d.yaw)),new THREE.Vector3(d.scale[0],d.scale[2],d.scale[1]));const key=`${d.kind}-${d.variant}`;const bounds=new THREE.Box3().setFromObject(loaded.get(key+'-0'));const center=bounds.getCenter(new THREE.Vector3()).applyMatrix4(m);const height=bounds.getSize(new THREE.Vector3()).y*d.scale[2];const tkey=key+'/'+Math.floor(d.position[0]/tileSize)+'/'+Math.floor(d.position[1]/tileSize);const item={id:d.id,matrix:m,center,height,level:-1,pixels:0};this.items.push(item);if(!this.tiles.has(tkey))this.tiles.set(tkey,{key,items:[],levels:[]});this.tiles.get(tkey).items.push(item);}
  const proto=new Map();for(const tile of this.tiles.values()){
   for(let l=0;l<3;l++){const key=tile.key+'-'+l;if(!proto.has(key))proto.set(key,parts(loaded.get(key)));const meshes=proto.get(key).map(({geometry,material,roles})=>{const mesh=new THREE.InstancedMesh(geometry,material,tile.items.length);mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);mesh.count=0;mesh.castShadow=true;mesh.receiveShadow=true;mesh.userData.roles=roles;mesh.userData.instanceIds=[];this.root.add(mesh);return mesh;});tile.levels.push(meshes);}
  }this.proto=proto;this.ids=ids;
 }
 setMode(mode){if(!['adaptive','high'].includes(mode))throw Error('Unknown LOD mode');this.mode=mode;this.items.forEach(x=>x.level=-1);}
 update(camera,height){if(!camera?.isPerspectiveCamera||!Number.isFinite(height)||height<=0)throw Error('Perspective camera and positive viewport height required');camera.updateMatrixWorld();const f=height/(2*Math.tan(THREE.MathUtils.degToRad(camera.fov*.5)));let changed=false;let frameTransitions=0;const counts=[0,0,0];const forward=new THREE.Vector3();camera.getWorldDirection(forward);
  for(const tile of this.tiles.values()){
   let dirty=false;
   for(const x of tile.items){const depth=Math.max(camera.near,x.center.clone().sub(camera.position).dot(forward));x.pixels=x.height*f/depth;const next=this.mode==='high'?0:chooseLevel(x.pixels,x.level);counts[next]++;if(next!==x.level){if(x.level>=0){frameTransitions++;this.totalTransitions++;}x.level=next;dirty=true;}}
   if(!dirty)continue;changed=true;
   for(let l=0;l<3;l++){const list=tile.items.filter(x=>x.level===l);for(const mesh of tile.levels[l]){mesh.count=list.length;mesh.visible=list.length>0;mesh.userData.instanceIds=list.map(x=>x.id);list.forEach((x,i)=>mesh.setMatrixAt(i,x.matrix));mesh.instanceMatrix.needsUpdate=true;if(list.length){mesh.computeBoundingBox();mesh.computeBoundingSphere();}}}
  }
  this.counts=counts;this.frameTransitions=frameTransitions;if(changed)this.revision++;return changed;
 }
 setUnbatched(enabled){
  if(enabled&&this.items.some(x=>x.level<0))throw Error('Update LOD before diagnostic baseline');
  if(this.unbatched){this.unbatched.removeFromParent();this.unbatched=null;}
  this.root.visible=!enabled;if(!enabled)return;
  this.unbatched=new THREE.Group();this.root.parent.add(this.unbatched);
  for(const tile of this.tiles.values())for(const x of tile.items){
   for(const part of this.proto.get(tile.key+'-'+x.level)){
    const o=new THREE.Mesh(part.geometry,part.material);o.matrixAutoUpdate=false;o.matrix.copy(x.matrix);o.castShadow=true;o.receiveShadow=true;this.unbatched.add(o);
   }
  }
 }
 identity(hit){return hit.object.userData.instanceIds?.[hit.instanceId]??null;}
 audit(){const rendered=new Map();for(const tile of this.tiles.values())for(let l=0;l<3;l++){const meshes=tile.levels[l];const a=meshes[0]?.userData.instanceIds??[];if(meshes.some(m=>m.count!==a.length||m.userData.instanceIds.join('|')!==a.join('|')))throw Error('LOD component identity mismatch');for(const id of a)rendered.set(id,(rendered.get(id)??0)+1);}const bad=[...this.ids].filter(id=>rendered.get(id)!==1);return {total:this.items.length,assigned:[...rendered.values()].reduce((a,b)=>a+b,0),invalidIds:bad,levels:this.counts,transitions:this.totalTransitions,revision:this.revision};}
 dispose(){if(this.unbatched){this.unbatched.removeFromParent();this.unbatched=null;}this.root.removeFromParent();this.root.traverse(o=>{if(o.isInstancedMesh)o.dispose();});for(const arr of this.proto.values())arr.forEach(x=>x.geometry.dispose());}
}
