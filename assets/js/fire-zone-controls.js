import {parseLocation} from './fire-navigation-model.js';

export function acceptZoneResult(data){
  const invalid=()=>{throw new Error('Resultado espacial incompleto o incompatible; no se mostrará.');};
  if(!data||data.role!=='computed_front_not_observed'||data.operational!==false||data.field_validated!==false||
     !Array.isArray(data.frames)||data.frames.length<2||!Number.isInteger(data.request?.minutes))invalid();
  let previous=-1;
  for(const frame of data.frames){
    if(!Number.isFinite(frame.elapsed_seconds)||frame.elapsed_seconds<=previous||
       !Number.isFinite(frame.requested_elapsed_seconds)||frame.geojson?.type!=='FeatureCollection'||!frame.geojson.features?.length)invalid();
    previous=frame.elapsed_seconds;
    for(const feature of frame.geojson.features){
      const geometry=feature.geometry;
      if(geometry?.type!=='LineString'||!Array.isArray(geometry.coordinates)||geometry.coordinates.length<4||
        geometry.coordinates.some(p=>!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite)))invalid();
    }
  }
  if(data.frames[0].requested_elapsed_seconds!==0||data.frames.at(-1).requested_elapsed_seconds!==data.request.minutes*60)invalid();
  return data;
}

// Local-only authoring flow. No invented progress percentages or live forecast.
export function createZoneControls({getMap,say,onStart,onResult}){
  const section=document.createElement('section');section.className='zone-builder';
  section.innerHTML=`<h3>Simular otra zona de Quito</h3>
    <p>Relieve real · combustible e inicio hipotéticos. Área piloto: Quito centro/sur y valles, no todo el DMQ.</p>
    <details id="zone-settings" open><summary>Zona, ignición y parámetros</summary><form id="zone-form">
      <label for="zone-center">Centro · longitud, latitud</label>
      <input id="zone-center" type="text" placeholder="−78.500, −0.220" required>
      <div class="zone-actions"><button type="button" id="zone-pick">Elegir zona en el mapa</button><button type="button" id="zone-preview">Ver límites</button></div>
      <label for="zone-side">Lado de la zona</label><select id="zone-side"><option value="1800">1,8 km · 60 × 60 celdas</option><option value="2400" selected>2,4 km · 80 × 80 celdas</option><option value="3600">3,6 km · 120 × 120 celdas</option></select>
      <label for="zone-ignition">Ignición · longitud, latitud</label><input id="zone-ignition" type="text" placeholder="Selecciona un punto interior" required>
      <button type="button" id="zone-pick-start">Colocar ignición en el mapa</button>
      <div class="zone-fields"><div><label for="zone-minutes">Duración · min</label><input id="zone-minutes" type="number" min="5" max="60" step="1" value="30" required></div><div><label for="zone-wind">Viento supuesto · m/s</label><input id="zone-wind" type="number" min="0" max="8" step="0.1" value="1" required></div></div>
      <label for="zone-from">Viento procedente de · grados</label><input id="zone-from" type="number" min="0" max="359.9" step="0.1" value="270" required>
      <small>0° norte · 90° este · 180° sur · 270° oeste. Viento efectivo constante del modelo, no observación ni pronóstico meteorológico.</small>
      <details><summary>Supuestos y límites</summary><p>Copernicus DSM de 30 m (incluye vegetación/edificios); SH1 en toda la zona, incluso donde no represente la cobertura real; humedad del combustible 6%. Sin extinción ni barreras urbanas observadas. Ignición a más de 150 m del borde. Si el frente alcanza el margen de seguridad, se rechaza el resultado.</p><p>Área piloto: longitud −78,65 a −78,30; latitud −0,45 a −0,03. Es un límite de cómputo, no una delimitación administrativa.</p></details>
      <button id="zone-run" class="fire-primary" type="submit">Calcular con ForeFire</button>
    </form></details><p id="zone-status" role="status" aria-live="polite">Elige la zona y después su punto de inicio.</p>
    <button id="zone-recover" type="button" hidden>Consultar cálculo pendiente</button>
    <button id="zone-export" type="button" hidden>Exportar resultado y parámetros</button>`;
  document.querySelector('[data-panel-content="scenario"]').prepend(section);
  const el=id=>section.querySelector('#'+id);
  let picking=null,preview=null,busy=false,jobUrl=null,result=null;
  function message(text){el('zone-status').textContent=text;say(text);}
  function setPicking(mode){
    if(busy)return;
    if(!getMap()){message('Activa primero el mapa conectado.');return;}
    picking=mode;getMap().getCanvas().style.cursor='crosshair';
    message(mode==='center'?'Haz clic para centrar la zona cuadrada.':'Haz clic dentro de la zona para colocar la ignición.');
  }
  function values(centerOverride){
    const center=centerOverride||parseLocation(el('zone-center').value);
    return {center,ignition:centerOverride?center:parseLocation(el('zone-ignition').value),
      side_m:Number(el('zone-side').value),minutes:Number(el('zone-minutes').value),
      wind_ms:Number(el('zone-wind').value),wind_from:Number(el('zone-from').value)};
  }
  async function request(path,payload){
    const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal:AbortSignal.timeout(15000)});
    const data=await response.json();if(!response.ok)throw new Error(data.error||'No se pudo preparar la zona.');return data;
  }
  async function previewZone(center){
    if(!getMap())throw new Error('Activa primero el mapa conectado.');
    preview=await request('/api/fire/zone/preview',values(center));
    onStart();result=null;el('zone-export').hidden=true;
    el('zone-center').value=center.map(n=>n.toFixed(6)).join(', ');
    el('zone-ignition').value='';
    getMap().getSource('zone-start').setData({type:'FeatureCollection',features:[]});
    getMap().getSource('zone-boundary').setData({type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[preview.ring]}});
    const xs=preview.ring.map(p=>p[0]),ys=preview.ring.map(p=>p[1]);
    getMap().fitBounds([[Math.min(...xs),Math.min(...ys)],[Math.max(...xs),Math.max(...ys)]],{padding:{top:50,bottom:50,left:80,right:340},pitch:0,duration:400});
    message('Límite preparado. Coloca la ignición dentro de la zona, alejada al menos 150 m del borde.');
  }
  function drawStart(point){
    el('zone-ignition').value=point.map(n=>n.toFixed(6)).join(', ');
    getMap().getSource('zone-start').setData({type:'Feature',properties:{},geometry:{type:'Point',coordinates:point}});
  }
  function lock(value){
    busy=value;section.querySelectorAll('form input,form select,form button').forEach(e=>{e.disabled=value;});
    el('zone-run').textContent=value?'Cálculo en curso…':'Calcular con ForeFire';
  }
  async function poll(){
    let terminal=false;
    try{
      const response=await fetch(jobUrl,{signal:AbortSignal.timeout(10000)});
      const data=await response.json();if(!response.ok)throw new Error(data.error||'No se encuentra el cálculo.');
      message(data.message);terminal=data.state==='complete'||data.state==='failed';
      if(data.state==='complete'){
        result=acceptZoneResult(data.result);el('zone-settings').open=false;onResult(result);el('zone-export').hidden=false;lock(false);jobUrl=null;
      }else if(data.state==='failed'){lock(false);jobUrl=null;}
      else{setTimeout(poll,1500);}
    }catch(error){
      if(terminal){lock(false);jobUrl=null;message(error.message);return;}
      message('Se perdió la consulta, no necesariamente el cálculo. Pulsa Consultar cálculo pendiente; no inicies otro.');
      el('zone-recover').hidden=false;
    }
  }
  el('zone-pick').addEventListener('click',()=>setPicking('center'));
  el('zone-pick-start').addEventListener('click',()=>{
    if(!preview){message('Primero elige la zona y pulsa Ver límites.');return;}setPicking('ignition');
  });
  el('zone-preview').addEventListener('click',async()=>{try{await previewZone(parseLocation(el('zone-center').value));}catch(e){message(e.message);}});
  el('zone-side').addEventListener('change',()=>{
    preview=null;onStart();
    if(getMap())for(const id of ['zone-boundary','zone-start'])getMap().getSource(id).setData({type:'FeatureCollection',features:[]});
    message('Tamaño cambiado. Pulsa Ver límites y vuelve a colocar la ignición.');
  });
  el('zone-form').addEventListener('submit',async event=>{
    event.preventDefault();if(busy)return;
    try{
      if(!preview)throw new Error('Pulsa Ver límites antes de calcular.');
      const payload=values();lock(true);
      // Preview again validates a manually entered ignition and current extent.
      const verified=await request('/api/fire/zone/preview',payload);
      getMap().getSource('zone-boundary').setData({type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[verified.ring]}});
      drawStart(payload.ignition);lock(true);picking=null;getMap().getCanvas().style.cursor='grab';
      result=null;el('zone-export').hidden=true;onStart();message('Solicitando recorte real y cálculo local…');
      const job=await request('/api/fire/zone/run',payload);jobUrl=job.status_url;poll();
    }catch(e){lock(false);message(e.message);}
  });
  el('zone-recover').addEventListener('click',()=>{el('zone-recover').hidden=true;if(jobUrl)poll();});
  el('zone-export').addEventListener('click',()=>{
    if(!result)return;const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
    const link=document.createElement('a');link.href=url;link.download='ecuador-vivo-zona-experimental.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  return {handleClick:async point=>{
    if(!picking||busy)return false;
    const mode=picking;picking=null;getMap().getCanvas().style.cursor='grab';
    try{if(mode==='center')await previewZone(point);else{drawStart(point);message('Inicio colocado. Ajusta duración y viento; después calcula.');}}
    catch(e){message(e.message);}return true;
  },isPicking:()=>Boolean(picking)};
}
