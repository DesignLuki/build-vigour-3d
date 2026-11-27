import {describe,it,expect} from 'vitest';
import input from './fixtures/editor-plan.json';
import {defaultEditorConfig,resolveEditorConfig,transformObject,editOwnerId,layoutWarnings} from '../src/direct-layout';
import {createVersion} from '../src/plan';
import type {ScenePlan,SceneObjectPlan} from '../src/types';
function fixture():ScenePlan {
 const p=structuredClone(input) as ScenePlan;
 const add=(id:string,category:string,position:SceneObjectPlan['position'],dimensions:SceneObjectPlan['dimensions'],locked=false)=>p.objects.push({...structuredClone(p.objects[1]),id,label:id,category,position,dimensions,yawDeg:0,locked});
 add('parking','parking',[-80,50,0],[30,14,.1],true);
 add('car-one','vehicle',[-85,50,.1],[2,4,1.5]);add('car-two','vehicle',[-75,50,.1],[2,4,1.5]);
 add('trees','landscape',[-85,-20,0],[6,4,5]);return p;
}
const find=(p:ScenePlan,id:string)=>p.objects.find(o=>o.id===id)!;
describe('default direct editor',()=>{
 it('derives current plan IDs and explicit parking ownership while preserving locked roads',()=>{
  const p=fixture(),c=resolveEditorConfig(p,null);expect(c.editableIds).toContain('trees');expect(c.editableIds).toContain('parking');expect(c.editableIds).not.toContain('road-main');expect(c.editableIds).not.toContain('car-one');expect(editOwnerId('car-one',c)).toBe('parking');expect(c.unlockedIds).toContain('parking');expect(transformObject(p,c,'road-main',{position:[1,2,3]})).toEqual(p);
 });
 it('rejects stale IDs, duplicate ownership, child roots and unsupported rotated connections',()=>{
  const p=fixture(),c=defaultEditorConfig(p);expect(()=>resolveEditorConfig(p,{...c,editableIds:['unknown']})).toThrow();expect(()=>resolveEditorConfig(p,{...c,groups:[...c.groups!,...c.groups!]})).toThrow();expect(()=>resolveEditorConfig(p,{...c,editableIds:[...c.editableIds,'car-one']})).toThrow();expect(()=>resolveEditorConfig(p,{...c,connections:[{objectId:'building-a',pathId:'road-main',side:'south',roadY:-37}]})).toThrow();
 });
 it('rejects non-path, shared, rotated and member connection targets',()=>{
  const p=fixture(),c=defaultEditorConfig(p);const bind=(pathId:string)=>({objectId:'parking',pathId,side:'south' as const,roadY:0});
  expect(()=>resolveEditorConfig(p,{...c,connections:[bind('parking')]})).toThrow();
  expect(()=>resolveEditorConfig(p,{...c,connections:[bind('car-one')]})).toThrow();
  p.objects.push({...find(p,'road-main'),id:'link',category:'path',yawDeg:0});
  expect(()=>resolveEditorConfig(p,{...c,connections:[bind('link'),bind('link')]})).toThrow();
  expect(()=>resolveEditorConfig(p,{...c,connections:[{...bind('link'),objectId:'building-a'}]})).toThrow(/axis-aligned/);
  find(p,'link').yawDeg=15;expect(()=>resolveEditorConfig(p,{...c,connections:[bind('link')]})).toThrow(/axis-aligned/);
 });
 it('does not invent membership where multiple parking areas contain a vehicle',()=>{
  const p=fixture();p.objects.push({...find(p,'parking'),id:'overlapping-parking'});const c=defaultEditorConfig(p);expect(c.editableIds).toContain('car-one');expect(editOwnerId('car-one',c)).toBe('car-one');
 });
 it('moves and resizes parking and cars atomically, independently on XY and Z',()=>{
  const p=fixture(),c=defaultEditorConfig(p);let q=transformObject(p,c,'parking',{position:[-78,51,999],dimensions:[15,7,.1]});expect(find(q,'parking').position).toEqual([-78,51,0]);expect(find(q,'car-one').position).toEqual([-80.5,51,.1]);expect(find(q,'car-one').dimensions).toEqual([1,2,1.5]);q=transformObject(q,c,'parking',{dimensions:[15,7,.2]});expect(find(q,'car-one').position[2]).toBe(.2);expect(find(q,'car-one').dimensions).toEqual([1,2,3]);expect(find(p,'parking').position).toEqual([-80,50,0]);
 });
 it('does not accumulate meaningful resize drift and leaves other tree groups intact',()=>{
  const p=fixture(),c=defaultEditorConfig(p);let q=p;for(let i=0;i<20;i++){q=transformObject(q,c,'parking',{dimensions:[45,21,.2]});q=transformObject(q,c,'parking',{dimensions:[30,14,.1]});}find(q,'car-one').position.forEach((v,i)=>expect(v).toBeCloseTo(find(p,'car-one').position[i],10));expect(find(q,'trees')).toEqual(find(p,'trees'));
 });
 it('applies the first edit after a reviewed version without mutating its content',async()=>{
  const p=fixture(),reviewed=(await createVersion(p,'under-review')).plan,c=defaultEditorConfig(p),before=JSON.stringify(reviewed);const q=transformObject(reviewed,c,'trees',{dimensions:[3,2,10]});expect(q.status).toBe('draft');expect(q.hash).toBeUndefined();expect(q.parentHash).toBe(reviewed.hash);expect(find(q,'trees').dimensions).toEqual([3,2,10]);expect(JSON.stringify(reviewed)).toBe(before);
 });
 it('accepts initial grouping but warns when trees cross a road or a site boundary',()=>{
  const p=fixture(),c=defaultEditorConfig(p);expect(layoutWarnings(p,c)).toEqual([]);expect(layoutWarnings(transformObject(p,c,'trees',{position:[0,-46,0]}),c).some(x=>x.includes('主道路'))).toBe(true);expect(layoutWarnings(transformObject(p,c,'trees',{position:[-130,0,0]}),c).some(x=>x.includes('边界'))).toBe(true);
 });
});
