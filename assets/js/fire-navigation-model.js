export function parseLocation(text){
  const parts=String(text).split(',');
  if(parts.length!==2||parts.some(p=>!p.trim()))throw new Error('Escribe longitud, latitud; por ejemplo −78.472, −0.199.');
  const [lon,lat]=parts.map(p=>Number(p.trim().replaceAll('−','-')));
  if(!Number.isFinite(lon)||!Number.isFinite(lat)||Math.abs(lon)>180||Math.abs(lat)>85)throw new Error('Coordenadas fuera del ámbito del mapa.');
  return [lon,lat];
}
export function routeDistance(points){
  let metres=0;const rad=v=>v*Math.PI/180;
  for(let i=1;i<points.length;i++){
    const [a,b]=points[i-1],[c,d]=points[i];
    const h=Math.sin(rad(d-b)/2)**2+Math.cos(rad(b))*Math.cos(rad(d))*Math.sin(rad(c-a)/2)**2;
    metres+=6371008.8*2*Math.asin(Math.sqrt(Math.min(1,h)));
  }
  return metres;
}
export function observationsGeoJSON(observations,index){
  const current=observations[index];
  return {type:'FeatureCollection',features:current?observations.filter(o=>o.observed_at<=current.observed_at).map(o=>({type:'Feature',geometry:{type:'Point',coordinates:[o.lon,o.lat]},properties:{observed_at:o.observed_at,source:o.source}})):[]};
}
export function geographicScenario(camera,ignition,route,values){
  for(const key of ['wind','direction','hours'])if(values[key]===null||values[key]===undefined||String(values[key]).trim()==='')throw new Error('Completa viento, dirección y duración.');
  const wind=Number(values.wind),direction=Number(values.direction),hours=Number(values.hours);
  if(!Number.isFinite(wind)||wind<0||wind>150||!Number.isFinite(direction)||direction<0||direction>=360||!Number.isFinite(hours)||hours<=0||hours>48)throw new Error('Parámetros fuera del intervalo admitido.');
  return {version:2,status:'configuration_only_not_simulated',engine:null,operational:false,
    camera,ignition:ignition?{coordinates:ignition,crs:'EPSG:4326',role:'hypothetical_not_observed'}:null,
    route:{coordinates:route,crs:'EPSG:4326',geodesic_length_m:routeDistance(route),role:'measurement_not_evacuation_route'},
    wind:{speed_kmh:wind,from_degrees:direction,provenance:'user_hypothesis_not_observation'},duration_hours:hours,
    missing:['fuel_model','fuel_moisture','weather_time_series','verified_spread_engine','local_validation']};
}
