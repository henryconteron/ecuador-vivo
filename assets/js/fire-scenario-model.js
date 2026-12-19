// Experimental sensitivity comparison, NOT probability envelopes or observations.
export const scenarioIds=['era5-f025','era5-f050','era5-f075'];
const colors=['#f5864a','#54d6c7','#cf82ff'];
export function mergeScenarioFrames(cases){
  if(!Array.isArray(cases)||cases.length!==3||cases.some((c,i)=>c.id!==scenarioIds[i]||
      c.operational!==false||c.field_validated!==false||c.role!=='computed_front_not_observed'||
      !Array.isArray(c.frames)||!c.frames.length||c.frames.length!==cases[0].frames.length))throw new Error('Escenarios incompatibles.');
  const frames=cases[0].frames.map((first,index)=>{
    const parts=cases.map(c=>c.frames[index]);
    if(parts.some(f=>f.requested_elapsed_seconds!==first.requested_elapsed_seconds||!Number.isFinite(f.elapsed_seconds)||
        f.geojson?.type!=='FeatureCollection'||!Array.isArray(f.geojson.features)))throw new Error('Tiempos o geometrías incompatibles.');
    return {requested_elapsed_seconds:first.requested_elapsed_seconds,
      elapsed_seconds:Math.min(...parts.map(f=>f.elapsed_seconds)),elapsed_seconds_max:Math.max(...parts.map(f=>f.elapsed_seconds)),
      geojson:{type:'FeatureCollection',features:parts.flatMap((f,i)=>f.geojson.features.map(feature=>({...feature,
        properties:{...feature.properties,scenario_id:cases[i].id,scenario_color:colors[i],elapsed_seconds:f.elapsed_seconds}})))}};
  });
  return {role:'computed_front_not_observed',operational:false,field_validated:false,frames,
    warning:'Sensibilidad experimental: naranja ×0,25; turquesa ×0,50; violeta ×0,75 del viento ERA5 regional. No son probabilidades ni límites de confianza. SH1 e inicio hipotéticos.'};
}
