// Requires a project-local tools-node with @gltf-transform/{core,functions,extensions}.
// Bounded to static scenes. Deduplicate identical accessors only: no simplify,
// quantization, mesh merging, texture resizing, pruning or semantic node removal.
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {readFile,writeFile,stat,rename,unlink} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const [toolDir,input,output,report]=process.argv.slice(2);
if(!report)throw new Error('Usage: node dedup_gltf_lossless.mjs tools-node input.glb output.glb report.json');
if(resolve(input)===resolve(output))throw new Error('Preserve source: input/output must differ');
const require=createRequire(resolve(toolDir,'package.json'));
const {NodeIO,PropertyType}=require('@gltf-transform/core');
const {ALL_EXTENSIONS}=require('@gltf-transform/extensions');
const {dedup}=require('@gltf-transform/functions');
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const hash=b=>createHash('sha256').update(b).digest('hex');
const bytes=a=>a?hash(Buffer.from(a.buffer,a.byteOffset,a.byteLength)):null;
async function signature(doc){
 const root=doc.getRoot();
 if(root.listAnimations().length||root.listSkins().length)throw new Error('Animated/skinned assets require separate invariant coverage');
 if(root.listMeshes().some(m=>m.listPrimitives().some(p=>p.listTargets().length)))throw new Error('Morph targets require separate invariant coverage');
 const json=(await io.writeJSON(doc)).json;
 return JSON.stringify({
  nodes:root.listNodes().map(n=>({name:n.getName(),extras:n.getExtras(),matrix:n.getMatrix(),
   children:n.listChildren().map(c=>root.listNodes().indexOf(c)),mesh:n.getMesh()?.getName(),
   primitives:n.getMesh()?.listPrimitives().map(p=>({mode:p.getMode(),extras:p.getExtras(),
    material:p.getMaterial()?.getName(),indices:bytes(p.getIndices()?.getArray()),
    attributes:p.listSemantics().sort().map(s=>{const a=p.getAttribute(s);return[s,a.getType(),a.getComponentType(),a.getNormalized(),a.getExtras(),bytes(a.getArray())];})}))})),
  node_schema:json.nodes,scene:json.scene,asset:json.asset,
  mesh_schema:json.meshes?.map(m=>({...m,primitives:m.primitives.map(p=>({...p,attributes:undefined,indices:undefined}))})),
  scenes:json.scenes,materials:json.materials,cameras:json.cameras,extensions:json.extensions,
  texture_schema:json.textures,samplers:json.samplers,
  textures:root.listTextures().map(t=>({name:t.getName(),extras:t.getExtras(),mime:t.getMimeType(),data:bytes(t.getImage())}))
 });
}
const source=await readFile(input);
if(source.toString('ascii',0,4)!=='glTF'||source.readUInt32LE(4)!==2)throw new Error('Expected GLB 2.0');
const inputJSON=JSON.parse(source.subarray(20,20+source.readUInt32LE(12)).toString('utf8'));
const supported=new Set(ALL_EXTENSIONS.map(e=>e.EXTENSION_NAME));
if((inputJSON.extensionsUsed||[]).some(e=>!supported.has(e)))throw new Error('Unknown extension; refuse potentially destructive rewrite');
const doc=await io.read(input);const before=await signature(doc);
const accessorsBefore=doc.getRoot().listAccessors().length;
await doc.transform(dedup({propertyTypes:[PropertyType.ACCESSOR],keepUniqueNames:true}));
const temp=output+'.pending.glb';
try{
 await io.write(temp,doc);const reopened=await io.read(temp);const after=await signature(reopened);
 if(before!==after)throw new Error('Invariant mismatch after writing/reloading: output rejected');
 await rename(temp,output);
 const result={status:'PASS',scope:'static scene, identical accessor dedup only',source_sha256:hash(source),
  output_sha256:hash(await readFile(output)),before_bytes:source.length,after_bytes:(await stat(output)).size,
  accessors_before:accessorsBefore,accessors_after:reopened.getRoot().listAccessors().length,
  nodes:reopened.getRoot().listNodes().length,geometry_and_semantics_unchanged:true,
  textures_byte_identical:true,limitations:'No draw-call reduction, no quantization or simplification; does not certify visual quality'};
 await writeFile(report,JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
}catch(e){await unlink(temp).catch(()=>{});throw e;}
