// Spherical direct-geodesic display of a steady-state head-distance calculation.
// Not a fire perimeter, arrival-time field or terrain-aware spread solver.
export function headAdvance(origin,receipt,minutes){
  if(!Array.isArray(origin)||origin.length!==2||!origin.every(Number.isFinite)||
      Math.abs(origin[0])>180||Math.abs(origin[1])>85)throw new Error('Inicio geográfico inválido.');
  const duration=receipt?.inputs?.minutes,distance=receipt?.head_horizontal_distance_m??receipt?.head_distance_m,bearing=receipt?.results?.direction;
  if(receipt?.inputs?.slope_degrees>0&&!Number.isFinite(receipt?.head_horizontal_distance_m))throw new Error('Falta distancia horizontal de la ladera.');
  if(receipt?.operational!==false||receipt?.status!=='hypothetical_homogeneous_surface_fire'||
      ![duration,distance,bearing,minutes].every(Number.isFinite)||duration<=0||distance<0||distance>100000||
      bearing<0||bearing>=360||minutes<0||minutes>duration)throw new Error('Resultado o tiempo inválido.');
  const empty={type:'FeatureCollection',features:[]};
  if(!minutes||!distance)return empty;
  const length=distance*minutes/duration,angle=length/6371008.8,rad=Math.PI/180;
  const lat=origin[1]*rad,lon=origin[0]*rad,az=bearing*rad;
  const latitude=Math.asin(Math.sin(lat)*Math.cos(angle)+Math.cos(lat)*Math.sin(angle)*Math.cos(az));
  const longitude=lon+Math.atan2(Math.sin(az)*Math.sin(angle)*Math.cos(lat),Math.cos(angle)-Math.sin(lat)*Math.sin(latitude));
  const end=[((longitude/rad+540)%360)-180,latitude/rad];
  return {type:'FeatureCollection',features:[{type:'Feature',properties:{
    role:'idealized_head_advance_not_perimeter',elapsed_minutes:minutes,distance_m:length,
    terrain_used:false,operational:false},geometry:{type:'LineString',coordinates:[origin.slice(),end]}}]};
}
