import * as THREE from '../vendor/three-r180/three.module.min.js';
import {validateTerrain,validateDetections,scenario,terrainCellInfo,cellSlopeInput} from './fire-workspace-model.js';
import {createWorldView} from './fire-world-view.js';
const el=id=>document.getElementById(id);
const world=createWorldView();
const moistureKeys=['dead_1h','dead_10h','dead_100h','live_herb','live_woody'];
let engineReceipt=null,engineGeneration=0,slopeProvenance=null;
function clearEngine(){
  engineGeneration++;engineReceipt=null;world.setProjection(null,0);
  el('engine-download').disabled=true;el('engine-map-controls').hidden=true;
}
document.addEventListener('fire-ignition-change',()=>{clearEngine();el('engine-result').textContent='Inicio cambiado. Recalcula para proyectar el ensayo.';});
el('engine-time').addEventListener('input',()=>{
  if(!engineReceipt)return;
  const minutes=Number(el('engine-time').value);
  world.setProjection(engineReceipt,minutes);el('engine-time-label').textContent=`${minutes} min`;
});
el('engine-calculate').addEventListener('click',async()=>{
  const button=el('engine-calculate'),status=el('engine-result');
  clearEngine();const generation=engineGeneration;
  if(location.origin!=='http://127.0.0.1:8543'){
    status.textContent='Abre http://127.0.0.1:8543/incendios.html para usar el motor local.';
    return;
  }
  button.disabled=true;status.textContent='Calculando en este equipo…';
  try{
    const wind=el('engine-wind').value,minutes=el('engine-minutes').value,direction=el('engine-direction').value;
    const slope=el('engine-slope').value,aspect=el('engine-aspect').value;
    if([wind,minutes,direction,slope,aspect].some(v=>!v.trim()))throw new Error('Completa viento, dirección, tiempo y ladera.');
    const moisture={};
    for(const key of moistureKeys){
      const input=el('engine-'+key);
      if(!input.value.trim()||!input.checkValidity())throw new Error('Revisa los cinco porcentajes de humedad.');
      moisture[key]=Number(input.value);
    }
    const response=await fetch('/api/fire/calculate',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({fuel:el('engine-fuel').value,wind_kmh:Number(wind),minutes:Number(minutes),wind_from_degrees:Number(direction),moisture_percent:moisture,slope_degrees:Number(slope),aspect_degrees:Number(aspect)}),
      signal:AbortSignal.timeout(15000)
    });
    const receipt=await response.json();
    if(generation!==engineGeneration)return;
    if(!response.ok)throw new Error(receipt.error||'Cálculo no disponible.');
    engineReceipt={...receipt,input_context:{slope:slopeProvenance||{source:'manual_hypothesis'},aspect:'manual_true_north_hypothesis; not copied from DEM'}};
    const r=receipt.results;
    status.textContent=`Avance de cabeza: ${(r.spread_rate*1000).toFixed(1)} m/h · llama: ${r.flame_length.toFixed(2)} m · intensidad: ${r.fireline_intensity.toFixed(0)} kW/m. Distancia sobre ladera: ${receipt.head_distance_m.toFixed(1)} m; horizontal para el mapa: ${receipt.head_horizontal_distance_m.toFixed(1)} m. No es un perímetro ni una predicción local.`;
    el('engine-download').disabled=false;
    const origin=world.getIgnition();
    if(origin&&(receipt.inputs.wind_kmh>0||receipt.inputs.slope_degrees>0)){
      engineReceipt={...engineReceipt,display_origin_wgs84:origin,display_role:'idealized_head_advance_not_perimeter'};
      el('engine-time').max=receipt.inputs.minutes;el('engine-time').value=receipt.inputs.minutes;
      el('engine-time-label').textContent=`${receipt.inputs.minutes} min`;
      el('engine-map-controls').hidden=false;world.setProjection(receipt,receipt.inputs.minutes);
    }else status.textContent+=receipt.inputs.wind_kmh===0&&receipt.inputs.slope_degrees===0?' Sin viento ni pendiente no hay una dirección preferente: no se dibuja una línea arbitraria.':' Marca Inicio en el mapa y recalcula para ver la línea de avance.';
  }catch(error){if(generation===engineGeneration)status.textContent=error.name==='TimeoutError'?'El cálculo superó el tiempo límite.':error.message;}
  finally{button.disabled=false;}
});
for(const id of ['engine-fuel','engine-wind','engine-minutes','engine-direction','engine-slope','engine-aspect',...moistureKeys.map(key=>'engine-'+key)])el(id).addEventListener('input',()=>{
  if(id==='engine-slope'){
    slopeProvenance=null;
    el('engine-slope-source').textContent='Pendiente editada manualmente; ya no se atribuye al DEM.';
  }
  clearEngine();el('engine-result').textContent='Parámetros cambiados. Recalcula el ensayo.';
});
el('engine-use-cell').addEventListener('click',()=>{
  try{
    if(!terrain)throw new Error('Carga un DEM en Datos.');
    const value=cellSlopeInput(terrain,Number(el('fire-col').value),Number(el('fire-row').value));
    clearEngine();el('engine-slope').value=value.slope_degrees;
    slopeProvenance=value.provenance;
    el('engine-slope-source').textContent=`Pendiente ${value.slope_degrees.toFixed(2)}° copiada de celda ${value.provenance.col},${value.provenance.row}, paso ${value.provenance.cell_size_m} m. Orientación UTM ${value.provenance.aspect_grid_degrees===null?'indefinida':value.provenance.aspect_grid_degrees.toFixed(1)+'°'}: NO copiada. Revisa la orientación geográfica manual. Fuente: ${value.provenance.source}`;
    el('engine-result').textContent='Pendiente local copiada; se extenderá como hipótesis uniforme. Recalcula el ensayo.';
  }catch(error){el('engine-slope-source').textContent=error.message;}
});
el('engine-download').addEventListener('click',()=>{
  if(!engineReceipt)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(engineReceipt,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='ecuador-vivo-ensayo-superficial.json';a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
function setView(view){
  const local=view==='local';el('world-map').hidden=local;el('local-view').hidden=!local;
  el('world-welcome').hidden=local||el('world-export').disabled===false;
  document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));
  if(local){selectPanel('data');draw();}else world.resize();
}
function selectPanel(name){
  document.querySelectorAll('[data-panel-content]').forEach(p=>p.hidden=p.dataset.panelContent!==name);
  document.querySelectorAll('[data-panel]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.panel===name)));
}
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
document.querySelectorAll('[data-panel]').forEach(b=>b.addEventListener('click',()=>selectPanel(b.dataset.panel)));
el('toggle-inspector').addEventListener('click',()=>{
  const hidden=document.body.classList.toggle('inspector-hidden');el('toggle-inspector').setAttribute('aria-expanded',String(!hidden));world.resize();
});
if(matchMedia('(max-width:900px)').matches){document.body.classList.add('inspector-hidden');el('toggle-inspector').setAttribute('aria-expanded','false');}
let terrain=null,observations=[],mesh=null,marker=null,yaw=.45,pitch=.8,zoom=2.2,drag=null;
const scene=new THREE.Scene();scene.background=new THREE.Color('#132b46');
const camera=new THREE.PerspectiveCamera(45,1,.01,100);
let renderer;
try{renderer=new THREE.WebGLRenderer({canvas:el('fire-canvas'),antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));}
catch{el('fire-status').textContent='WebGL no disponible. La configuración y descarga siguen disponibles.';}
scene.add(new THREE.HemisphereLight(0xffffff,0x31452d,2));
const sun=new THREE.DirectionalLight(0xffffff,2);sun.position.set(-2,5,3);scene.add(sun);
function draw(){
  if(!renderer)return;
  const c=el('fire-canvas'),w=c.clientWidth,h=c.clientHeight;
  if(!w||!h)return;
  renderer.setSize(w,h,false);camera.aspect=w/h;
  const r=3.2/zoom;camera.position.set(Math.sin(yaw)*Math.cos(pitch)*r,Math.sin(pitch)*r,Math.cos(yaw)*Math.cos(pitch)*r);
  camera.lookAt(0,0,0);camera.updateProjectionMatrix();renderer.render(scene,camera);
}
function buildTerrain(){
  if(slopeProvenance){
    slopeProvenance=null;clearEngine();
    el('engine-slope-source').textContent='DEM cambiado: se retiró la atribución anterior. Copia la nueva celda o introduce pendiente manual.';
  }
  if(mesh){scene.remove(mesh);mesh.geometry.dispose();mesh.material.dispose();}
  const t=terrain,valid=t.elevations.filter(v=>v!==null),base=Math.min(...valid);
  if(!valid.length)throw new Error('El terreno no contiene alturas válidas.');
  const scale=Math.max(t.width,t.height)*t.cellSize,vertices=[],indices=[];
  t.elevations.forEach((z,i)=>vertices.push(((i%t.width+.5)-t.width/2)*t.cellSize/scale,z===null?0:(z-base)/scale,((Math.floor(i/t.width)+.5)-t.height/2)*t.cellSize/scale));
  for(let r=0;r<t.height-1;r++)for(let c=0;c<t.width-1;c++){
    const a=r*t.width+c,b=a+1,d=a+t.width,e=d+1;
    for(const tri of [[a,d,b],[b,d,e]])if(tri.every(i=>t.elevations[i]!==null))indices.push(...tri);
  }
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));g.setIndex(indices);g.computeVertexNormals();
  mesh=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0xa4ba8b,side:THREE.DoubleSide,roughness:1}));scene.add(mesh);
  el('fire-col').max=t.width-1;el('fire-row').max=t.height-1;
  el('fire-col').value=Math.floor(t.width/2);el('fire-row').value=Math.floor(t.height/2);
  el('fire-source').textContent=`${t.source} · ${t.width} × ${t.height} · paso ${t.cellSize} m · EPSG:32717 · vertical 1×`;
  el('fire-export').disabled=false;placeMarker();
}
function placeMarker(){
  el('engine-use-cell').disabled=true;
  if(marker){scene.remove(marker);marker.geometry.dispose();marker.material.dispose();marker=null;}
  if(!terrain||!mesh)return;
  const col=Number(el('fire-col').value),row=Number(el('fire-row').value);
  if(!Number.isInteger(col)||!Number.isInteger(row)||col<0||row<0||col>=terrain.width||row>=terrain.height||terrain.elevations[row*terrain.width+col]===null){el('fire-cell').textContent='Inicio fuera de la grilla o sin altura válida.';draw();return;}
  const index=row*terrain.width+col,p=mesh.geometry.attributes.position;
  marker=new THREE.Mesh(new THREE.SphereGeometry(.012,12,8),new THREE.MeshBasicMaterial({color:0xff805b}));
  marker.position.set(p.getX(index),p.getY(index)+.012,p.getZ(index));scene.add(marker);draw();
  const info=terrainCellInfo(terrain,col,row);
  el('fire-cell').textContent=`Este ${info.easting.toFixed(1)} m · Norte ${info.northing.toFixed(1)} m · altura DSM ${info.elevation.toFixed(1)} m · pendiente local ${info.slopeDegrees===null?'sin soporte':info.slopeDegrees.toFixed(1)+'°'} · orientación cuesta abajo de cuadrícula UTM ${info.aspectGridDegrees===null?'indefinida':info.aspectGridDegrees.toFixed(1)+'°'}. No es norte geográfico ni velocidad de propagación.`;
  el('engine-use-cell').disabled=info.slopeDegrees===null||info.slopeDegrees>45;
}
async function loadFile(event,consume){
  const file=event.target.files[0];if(!file)return;
  try{if(file.size>5_000_000)throw new Error('Archivo demasiado grande: máximo 5 MB.');consume(JSON.parse(await file.text()));}
  catch(error){el('fire-status').textContent=error.message;}
  finally{event.target.value='';}
}
el('fire-terrain').addEventListener('change',e=>loadFile(e,input=>{
  const next=validateTerrain(input);if(!next.elevations.some(v=>v!==null))throw new Error('DEM sin alturas válidas.');
  terrain=next;buildTerrain();el('fire-status').textContent='Terreno cargado localmente. No se ejecutó una simulación.';
  setView('local');
}));
el('fire-quito').addEventListener('click',async()=>{
  const button=el('fire-quito');button.disabled=true;
  try{
    const response=await fetch('data/fire/quito-terrain.json');if(!response.ok)throw new Error('No se encontró el recorte de Quito en este servidor.');
    const input=await response.json();const next=validateTerrain(input);
    if(!next.elevations.some(v=>v!==null))throw new Error('DSM sin alturas válidas.');
    terrain=next;buildTerrain();
    setView('local');
    el('fire-status').textContent='Relieve real de Quito cargado. Es un DSM histórico: no representa un incendio ni el estado actual del combustible.';
  }catch(error){el('fire-status').textContent=error.message;}
  finally{button.disabled=false;}
});
function showObservation(){
  const i=Number(el('fire-time').value),o=observations[i];
  el('fire-observation').textContent=o?`${i+1}/${observations.length} · ${o.observed_at} · ${o.lat.toFixed(5)}, ${o.lon.toFixed(5)} · ${o.source}. Detección térmica, no incendio confirmado ni frente de fuego.`:'Sin observaciones cargadas.';
  el('world-time-label').textContent=o?o.observed_at:'Sin observaciones fechadas';
  el('timeline-count').textContent=`${observations.length} registros`;
  world.setDetections(observations,i);
}
el('fire-detections').addEventListener('change',e=>loadFile(e,input=>{
  observations=validateDetections(input);el('fire-time').max=Math.max(0,observations.length-1);el('fire-time').value=0;el('fire-time').disabled=!observations.length;showObservation();
  el('world-play').disabled=!observations.length;
  el('fire-status').textContent='Detecciones listas para el mapa continuo, en sus coordenadas originales. No son un frente interpolado.';
}));
el('fire-time').addEventListener('input',showObservation);
for(const key of ['col','row'])el('fire-'+key).addEventListener('input',placeMarker);
el('fire-export').addEventListener('click',()=>{
  try{
    const values={wind:el('engine-wind').value,direction:el('engine-direction').value,hours:Number(el('engine-minutes').value)/60,col:el('fire-col').value,row:el('fire-row').value};
    const result={...scenario(values,terrain),observations,created_at:new Date().toISOString(),author:'Ecuador Vivo / Henry P. Conteron Moreta'};
    const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download='ecuador-vivo-escenario-no-simulado.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    el('fire-status').textContent='Configuración exportada; no contiene una predicción ni propagación calculada.';
  }catch(error){el('fire-status').textContent=error.message;}
});
const canvas=el('fire-canvas');
canvas.addEventListener('dblclick',e=>{
  if(!mesh||!renderer)return;
  const rect=canvas.getBoundingClientRect(),pointer=new THREE.Vector2((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);
  const ray=new THREE.Raycaster();ray.setFromCamera(pointer,camera);const hit=ray.intersectObject(mesh)[0];if(!hit)return;
  const scale=Math.max(terrain.width,terrain.height)*terrain.cellSize;
  const col=Math.floor(hit.point.x*scale/terrain.cellSize+terrain.width/2),row=Math.floor(hit.point.z*scale/terrain.cellSize+terrain.height/2);
  if(col<0||row<0||col>=terrain.width||row>=terrain.height||terrain.elevations[row*terrain.width+col]===null)return;
  el('fire-col').value=col;el('fire-row').value=row;placeMarker();
});
canvas.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{if(!drag)return;yaw-=(e.clientX-drag.x)*.008;pitch=Math.max(.15,Math.min(1.5,pitch+(e.clientY-drag.y)*.008));drag={x:e.clientX,y:e.clientY};draw();});
for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,()=>{drag=null;});
canvas.addEventListener('keydown',e=>{
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;e.preventDefault();
  yaw+=e.key==='ArrowLeft'?-.1:e.key==='ArrowRight'?.1:0;pitch=Math.max(.15,Math.min(1.5,pitch+(e.key==='ArrowUp'?.1:e.key==='ArrowDown'?-.1:0)));draw();
});
el('fire-zoom').addEventListener('input',e=>{zoom=Number(e.target.value);draw();});
el('fire-zoom').value=String(zoom);
new ResizeObserver(draw).observe(canvas);draw();
