import {parseLocation,routeDistance,observationsGeoJSON,geographicScenario} from './fire-navigation-model.js';
import {headAdvance} from './fire-projection-model.js';
import {mergeScenarioFrames,scenarioIds} from './fire-scenario-model.js';
import {createZoneControls} from './fire-zone-controls.js';

export function createWorldView(){
  const el=id=>document.getElementById(id),say=text=>{el('world-status').textContent=text;};
  const spatialPanel=document.createElement('section');
  spatialPanel.className='engine-state';
  spatialPanel.innerHTML='<h3>ForeFire · caso espacial Quito</h3><p>DSM real de 30 m. SH1, viento e inicio hipotéticos. Contorno calculado, no observado; no es pronóstico. Este caso guardado no cambia con los parámetros del ensayo uniforme inferior.</p><button id="spatial-load" class="fire-primary">Abrir frente espacial calculado</button><div id="spatial-controls" hidden><label for="spatial-time">Estado nativo · <output id="spatial-label"></output></label><input id="spatial-time" type="range" min="0" max="0" value="0" step="1"><button id="spatial-play">Reproducir estados</button><button id="spatial-hide">Ocultar caso</button><p>Contorno coral: frente de ForeFire. Sin interpolación temporal ni estimación de área quemada. El fondo satelital y su relieve son referencias distintas del DSM de cálculo.</p></div>';
  document.querySelector('[data-panel-content="scenario"]').prepend(spatialPanel);
  const chooser=document.createElement('div');
  chooser.innerHTML='<label for="spatial-choice">Escenario experimental guardado</label><select id="spatial-choice"><option value="baseline">Base · viento constante supuesto · 10 min</option><option value="era5-f025">ERA5 regional ×0,25 · 2 h</option><option value="era5-f050">ERA5 regional ×0,50 · 2 h</option><option value="era5-f075">ERA5 regional ×0,75 · 2 h</option><option value="compare">Comparar los tres factores · 2 h</option></select><p>Los factores son hipótesis de sensibilidad, no una conversión calibrada a viento de ladera. El inicio no corresponde a una ignición histórica verificada.</p>';
  spatialPanel.insertBefore(chooser,el('spatial-load'));
  const scenarioSummary=document.createElement('p');scenarioSummary.id='spatial-summary';scenarioSummary.setAttribute('role','status');
  spatialPanel.insertBefore(scenarioSummary,el('spatial-controls'));
  el('spatial-controls').querySelector('p').textContent='Frentes calculados, sin interpolación ni estimación de área quemada. Al comparar: naranja ×0,25; turquesa ×0,50; violeta ×0,75. El fondo y su relieve son referencias distintas del DSM de cálculo.';
  let map=null,lib=null,tool='explore',ignition=null,route=[],observations=[],index=0,ready=false,timer=null;
  const places={quito:[-78.472,-.199,13.8],cuenca:[-79.004,-2.9,12.8],loja:[-79.2,-3.99,12.8],galapagos:[-90.32,-.65,10.5],ecuador:[-79,-1.6,6.5]};
  const empty=()=>({type:'FeatureCollection',features:[]});
  let projection=null;
  let spatialCase=null,spatialTimer=null;
  let customCase=null;
  function resetSpatial(){
    if(spatialTimer)clearInterval(spatialTimer);spatialTimer=null;spatialCase=null;
    scenarioSummary.textContent='';el('spatial-play').textContent='Reproducir estados';el('spatial-controls').hidden=true;
    if(ready)map.getSource('spatial-front').setData(empty());
  }
  function displayCase(data){
    resetSpatial();spatialCase=data;scenarioSummary.textContent=data.warning;
    el('spatial-controls').hidden=false;el('spatial-time').max=data.frames.length-1;el('spatial-time').value=data.frames.length-1;
    projection=null;drawProjection();showSpatialFrame();
  }
  const zoneControls=createZoneControls({getMap:()=>ready?map:null,say,onStart:resetSpatial,onResult:data=>{
    customCase=data;
    if(!el('spatial-choice').querySelector('[value="custom"]')){
      const option=document.createElement('option');option.value='custom';option.textContent='Mi zona calculada · última ejecución';el('spatial-choice').append(option);
    }
    el('spatial-choice').value='custom';displayCase(data);
    fitSpatialFront(data);
    say('Zona calculada. Desplázate hacia abajo para reproducir sus estados o exporta el resultado. '+data.warning);
  }});
  function fitSpatialFront(data){
    const bounds=new lib.LngLatBounds();
    data.frames.at(-1).geojson.features.flatMap(f=>f.geometry.coordinates).forEach(p=>bounds.extend(p.slice(0,2)));
    // Keep breathing room for terrain draping and the floating inspector.
    map.fitBounds(bounds,{padding:{top:80,bottom:100,left:90,right:340},maxZoom:16,pitch:0,duration:400});
  }
  function showSpatialFrame(){
    if(!spatialCase||!ready)return;
    const frame=spatialCase.frames[Number(el('spatial-time').value)];
    map.getSource('spatial-front').setData(frame.geojson);
    const native=frame.elapsed_seconds_max!==undefined&&frame.elapsed_seconds_max!==frame.elapsed_seconds?`${frame.elapsed_seconds}–${frame.elapsed_seconds_max}`:frame.elapsed_seconds;
    el('spatial-label').textContent=`${native} s nativos · solicitado ${frame.requested_elapsed_seconds} s`;
  }
  function drawProjection(){
    if(ready)map.getSource('head-advance').setData(projection&&ignition?headAdvance(ignition,projection.receipt,projection.minutes):empty());
  }
  const changed=()=>{
    if(!map)return;const c=map.getCenter();el('world-coordinates').textContent=`${c.lng.toFixed(5)}, ${c.lat.toFixed(5)} · z${map.getZoom().toFixed(1)} · inclinación ${map.getPitch().toFixed(0)}°`;
  };
  function update(){
    if(!ready)return;
    map.getSource('observations').setData(observationsGeoJSON(observations,index));
    map.getSource('ignition').setData(ignition?{type:'FeatureCollection',features:[{type:'Feature',geometry:{type:'Point',coordinates:ignition},properties:{}}]}:empty());
    map.getSource('measure').setData(route.length>1?{type:'FeatureCollection',features:[{type:'Feature',geometry:{type:'LineString',coordinates:route},properties:{}}]}:empty());
    el('world-measurement').textContent=route.length?`${route.length} vértices · ${(routeDistance(route)/1000).toFixed(3)} km geodésicos. No es ruta de evacuación.`:'Sin medición. Activa Medir y marca dos o más puntos.';
    el('world-ignition').textContent=ignition?`${ignition[0].toFixed(5)}, ${ignition[1].toFixed(5)} · inicio hipotético`:'Ningún inicio seleccionado';
    el('world-point-count').textContent=`${observations.length} detecciones cargadas`;
  }
  function jump(place){
    if(!map){say('Activa primero la navegación conectada.');return;}
    const [lng,lat,zoom]=places[place]||places.quito;
    map.flyTo({center:[lng,lat],zoom,pitch:place==='ecuador'?0:62,bearing:-25,duration:matchMedia('(prefers-reduced-motion: reduce)').matches?0:1300});
  }
  async function activate(){
    if(map)return;el('world-connect').disabled=true;say('Preparando mapa continuo…');
    try{
      lib=await import('../vendor/maplibre-6.14.0/maplibre-gl.mjs');
      lib.setWorkerCount(2);
      map=new lib.Map({container:'world-map',center:[-78.472,-.199],zoom:13.8,pitch:62,bearing:-25,maxPitch:85,maxZoom:18,
        attributionControl:false,canvasContextAttributes:{antialias:true},
        style:{version:8,sources:{
          imagery:{type:'raster',tiles:['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'],tileSize:256,maxzoom:19,
            attribution:'Imagery © Esri, Vantor, Earthstar Geographics and GIS User Community'},
          streets:{type:'raster',tiles:['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],tileSize:256,maxzoom:19,
            attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>'},
          elevation:{type:'raster-dem',tiles:['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'],encoding:'terrarium',tileSize:256,maxzoom:15,
            attribution:'Terrain: <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md" target="_blank" rel="noopener">Mapzen / Tilezen · source credits</a>'}},
          layers:[{id:'background',type:'background',paint:{'background-color':'#263945'}},
            {id:'imagery',type:'raster',source:'imagery'},{id:'streets',type:'raster',source:'streets',layout:{visibility:'none'}}]}});
      map.addControl(new lib.NavigationControl({visualizePitch:true}),'top-right');
      map.addControl(new lib.ScaleControl({maxWidth:140,unit:'metric'}),'bottom-left');
      map.addControl(new lib.AttributionControl({compact:true}),'bottom-left');
      map.on('error',()=>say('Alguna tesela no pudo cargarse. Comprueba la conexión; una zona vacía no indica ausencia de terreno o fuego.'));
      map.on('load',()=>{
        for(const id of ['observations','ignition','measure','head-advance','spatial-front','zone-boundary','zone-start'])map.addSource(id,{type:'geojson',data:empty()});
        map.addLayer({id:'zone-fill',type:'fill',source:'zone-boundary',paint:{'fill-color':'#69decb','fill-opacity':.06}});
        map.addLayer({id:'zone-boundary',type:'line',source:'zone-boundary',paint:{'line-color':'#8ce5d0','line-width':2,'line-dasharray':[4,2]}});
        map.addLayer({id:'spatial-front',type:'line',source:'spatial-front',paint:{'line-color':['coalesce',['get','scenario_color'],'#ff704d'],'line-width':4}});
        map.addLayer({id:'head-advance',type:'line',source:'head-advance',paint:{'line-color':'#ffb94f','line-width':5,'line-dasharray':[2,1]}});
        map.addLayer({id:'measure',type:'line',source:'measure',paint:{'line-color':'#6ee7df','line-width':3}});
        map.addLayer({id:'observations',type:'circle',source:'observations',paint:{'circle-color':'#ffcb73','circle-radius':6,'circle-stroke-width':2,'circle-stroke-color':'#342719'}});
        map.addLayer({id:'ignition',type:'circle',source:'ignition',paint:{'circle-color':'#f47456','circle-radius':8,'circle-stroke-width':3,'circle-stroke-color':'#fff8e5'}});
        map.addLayer({id:'zone-start',type:'circle',source:'zone-start',paint:{'circle-color':'#dc523e','circle-radius':7,'circle-stroke-width':2,'circle-stroke-color':'#fff8e5'}});
        map.setTerrain({source:'elevation',exaggeration:1});ready=true;update();changed();
        el('world-welcome').hidden=true;el('world-export').disabled=false;
        say('Navegación libre activa. Arrastra para desplazarte; botón derecho para orientar; rueda para acercarte.');
      });
      map.on('move',changed);
      map.on('click',event=>{
        const p=[event.lngLat.lng,event.lngLat.lat];
        if(zoneControls.isPicking()){zoneControls.handleClick(p);return;}
        if(tool==='ignite'){ignition=p;projection=null;drawProjection();document.dispatchEvent(new Event('fire-ignition-change'));update();say('Inicio hipotético colocado. Recalcula el ensayo para proyectar su avance.');}
        else if(tool==='measure'){if(route.length>=1000){say('Medición limitada a 1000 vértices.');return;}route.push(p);update();}
        else{
          const elevation=map.queryTerrainElevation(event.lngLat);
          el('world-inspection').textContent=`${p[0].toFixed(5)}, ${p[1].toFixed(5)} · altura del terreno de referencia ${Number.isFinite(elevation)?Math.round(elevation)+' m':'no disponible'}. Resolución y fecha variables; no inspección de campo.`;
        }
      });
    }catch(error){say(`No fue posible iniciar WebGL: ${error.message}`);if(map)map.remove();map=null;el('world-connect').disabled=false;}
  }
  el('world-connect').addEventListener('click',activate);
  el('spatial-load').addEventListener('click',async()=>{
    if(!ready){say('Activa primero la navegación conectada.');return;}
    const button=el('spatial-load'),choice=el('spatial-choice').value;button.disabled=true;el('spatial-choice').disabled=true;
    if(spatialTimer){clearInterval(spatialTimer);spatialTimer=null;el('spatial-play').textContent='Reproducir estados';}
    try{
      const load=async path=>{
        const response=await fetch(path,{signal:AbortSignal.timeout(10000)});
        if(!response.ok)throw new Error('Caso espacial no disponible. Usa el servidor local actualizado en el puerto 8543.');
        return response.json();
      };
      if(choice!=='baseline'&&choice!=='compare'&&choice!=='custom'&&!scenarioIds.includes(choice))throw new Error('Escenario desconocido.');
      const data=choice==='custom'?customCase:choice==='compare'?mergeScenarioFrames(await Promise.all(scenarioIds.map(id=>load('/api/fire/scenarios/'+id)))):
        await load(choice==='baseline'?'/api/fire/quito-fronts':'/api/fire/scenarios/'+choice);
      if(data.operational!==false||data.field_validated!==false||data.role!=='computed_front_not_observed'||!Array.isArray(data.frames)||!data.frames.length)throw new Error('Caso incompatible.');
      spatialCase=data;el('spatial-controls').hidden=false;
      scenarioSummary.textContent=data.warning;
      el('spatial-time').max=data.frames.length-1;el('spatial-time').value=0;
      projection=null;drawProjection();showSpatialFrame();
      fitSpatialFront(data);
      say(data.warning+' La imagen de fondo no es el DSM usado por el motor.');
    }catch(error){say(error.message);}finally{button.disabled=false;el('spatial-choice').disabled=false;}
  });
  el('spatial-choice').addEventListener('change',()=>{
    if(spatialTimer){clearInterval(spatialTimer);spatialTimer=null;}
    spatialCase=null;scenarioSummary.textContent='';el('spatial-play').textContent='Reproducir estados';el('spatial-controls').hidden=true;
    if(ready)map.getSource('spatial-front').setData(empty());
    say('Selección cambiada. Pulsa Abrir frente espacial calculado para cargarla.');
  });
  el('spatial-time').addEventListener('input',showSpatialFrame);
  el('spatial-play').addEventListener('click',()=>{
    if(spatialTimer){clearInterval(spatialTimer);spatialTimer=null;el('spatial-play').textContent='Reproducir estados';return;}
    if(!spatialCase)return;
    el('spatial-play').textContent='Pausar';
    spatialTimer=setInterval(()=>{const slider=el('spatial-time');slider.value=(Number(slider.value)+1)%spatialCase.frames.length;showSpatialFrame();},800);
  });
  el('spatial-hide').addEventListener('click',()=>{
    if(spatialTimer)clearInterval(spatialTimer);spatialTimer=null;spatialCase=null;
    scenarioSummary.textContent='';el('spatial-play').textContent='Reproducir estados';el('spatial-controls').hidden=true;
    if(ready)map.getSource('spatial-front').setData(empty());
  });
  el('world-place').addEventListener('change',e=>jump(e.target.value));
  el('world-locate').addEventListener('submit',e=>{e.preventDefault();try{const c=parseLocation(el('world-location').value);if(!map)throw new Error('Activa primero la navegación.');map.flyTo({center:c,zoom:14,pitch:60,duration:800});}catch(error){say(error.message);}});
  for(const button of document.querySelectorAll('[data-world-tool]'))button.addEventListener('click',()=>{
    tool=button.dataset.worldTool;
    document.querySelectorAll('[data-world-tool]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
    if(map)map.getCanvas().style.cursor=tool==='explore'?'grab':'crosshair';
    say(tool==='ignite'?'Haz clic en el territorio para marcar un inicio hipotético.':tool==='measure'?'Haz clic para añadir vértices de medición.':'Arrastra y recorre el territorio libremente.');
  });
  el('world-clear').addEventListener('click',()=>{route=[];ignition=null;projection=null;drawProjection();document.dispatchEvent(new Event('fire-ignition-change'));update();});
  el('world-flat').addEventListener('click',()=>map?.easeTo({pitch:0,bearing:0,duration:400}));
  el('world-oblique').addEventListener('click',()=>map?.easeTo({pitch:65,duration:400}));
  el('world-low').addEventListener('click',()=>{map?.easeTo({pitch:82,zoom:Math.max(map.getZoom(),15.5),duration:800});say('Vista baja del relieve, no Street View ni fotogrametría de edificios.');});
  el('world-home').addEventListener('click',()=>jump('ecuador'));
  el('world-north').addEventListener('click',()=>map?.easeTo({bearing:0,duration:350}));
  el('world-basemap').addEventListener('change',()=>{if(!ready)return;const imagery=el('world-basemap').value==='imagery';map.setLayoutProperty('imagery','visibility',imagery?'visible':'none');map.setLayoutProperty('streets','visibility',imagery?'none':'visible');});
  el('world-terrain').addEventListener('change',()=>{if(ready)map.setTerrain(el('world-terrain').checked?{source:'elevation',exaggeration:1}:null);});
  el('world-detections-visible').addEventListener('change',()=>{if(ready)map.setLayoutProperty('observations','visibility',el('world-detections-visible').checked?'visible':'none');});
  el('world-fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch{say('El navegador no permitió pantalla completa.');}});
  el('world-export').addEventListener('click',()=>{
    try{
      if(!ready)throw new Error('El mapa todavía no está listo.');
      const c=map.getCenter(),state=geographicScenario({center:[c.lng,c.lat],zoom:map.getZoom(),pitch:map.getPitch(),bearing:map.getBearing()},ignition,route,
        {wind:el('engine-wind').value,direction:el('engine-direction').value,hours:Number(el('engine-minutes').value)/60});
      const payload={...state,observations,background:'reference_imagery_not_simulation_input',created_at:new Date().toISOString()};
      const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='ecuador-vivo-exploracion-incendios.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
      say('Exploración exportada localmente. No es una simulación ni una ruta segura.');
    }catch(error){say(error.message);}
  });
  // No pointer lock: keyboard movement works only when the actual map has focus.
  el('world-map').addEventListener('keydown',e=>{
    if(!map||!['w','a','s','d','q','e'].includes(e.key.toLowerCase()))return;e.preventDefault();
    const key=e.key.toLowerCase();
    if(key==='q'||key==='e')map.setBearing(map.getBearing()+(key==='q'?-4:4));
    else map.panBy([key==='a'?-60:key==='d'?60:0,key==='w'?-60:key==='s'?60:0],{duration:100});
  });
  el('world-play').addEventListener('click',()=>{
    if(timer){clearInterval(timer);timer=null;el('world-play').textContent='▶';el('world-play').setAttribute('aria-label','Reproducir observaciones');return;}
    if(!observations.length){say('Carga detecciones fechadas para reproducir observaciones. No se inventan fechas.');return;}
    el('world-play').textContent='Ⅱ';el('world-play').setAttribute('aria-label','Pausar observaciones');
    timer=setInterval(()=>{const slider=el('fire-time');slider.value=(Number(slider.value)+1)%observations.length;slider.dispatchEvent(new Event('input'));},800);
  });
  return {resize:()=>map?.resize(),getIgnition:()=>ignition?.slice()||null,
    setProjection:(receipt,minutes)=>{
      projection=receipt&&ignition?{receipt,minutes}:null;drawProjection();
      return Boolean(projection);
    },setDetections:(items,current)=>{
    observations=items;index=current;
    if(!observations.length&&timer){clearInterval(timer);timer=null;el('world-play').textContent='▶';el('world-play').setAttribute('aria-label','Reproducir observaciones');}
    update();
  }};
}
