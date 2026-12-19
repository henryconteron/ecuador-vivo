// Workspace contracts only: this module does NOT calculate fire spread.
export function validateTerrain(input) {
  if(input?.version!==1||input.crs!=='EPSG:32717'||input.units!=='m')throw new Error('Se requiere terreno v1, EPSG:32717 y alturas en metros.');
  const {width,height,cellSize,origin,elevations,source}=input;
  if(!Number.isInteger(width)||!Number.isInteger(height)||width<2||height<2||width>200||height>200)throw new Error('Grilla admitida: de 2 a 200 filas y columnas.');
  if(!Number.isFinite(cellSize)||cellSize<1||cellSize>1000||!Array.isArray(origin)||origin.length!==2||!origin.every(Number.isFinite))throw new Error('Paso y origen métricos inválidos.');
  if(!Array.isArray(elevations)||elevations.length!==width*height||!elevations.every(v=>v===null||(Number.isFinite(v)&&v>=-500&&v<=9000)))throw new Error('Alturas inválidas; NoData debe ser null.');
  if(typeof source!=='string'||!source.trim()||source.length>500)throw new Error('Indica la procedencia del DEM.');
  return {version:1,crs:input.crs,units:'m',width,height,cellSize,origin:[...origin],elevations:[...elevations],source};
}
export function scenario(values,terrain) {
  if(!terrain)throw new Error('Carga primero un terreno con procedencia.');
  for(const key of ['wind','direction','hours','col','row'])if(values[key]===null||values[key]===undefined||String(values[key]).trim()==='')throw new Error('Completa todos los parámetros; un campo vacío no equivale a cero.');
  const wind=Number(values.wind),direction=Number(values.direction),hours=Number(values.hours);
  if(!Number.isFinite(wind)||wind<0||wind>150||!Number.isFinite(direction)||direction<0||direction>=360||!Number.isFinite(hours)||hours<=0||hours>48)throw new Error('Viento: 0–150 km/h; dirección: 0–359°; duración: hasta 48 h.');
  const col=Number(values.col),row=Number(values.row);
  if(!Number.isInteger(col)||!Number.isInteger(row)||col<0||col>=terrain.width||row<0||row>=terrain.height||terrain.elevations[row*terrain.width+col]===null)throw new Error('El inicio debe caer en una celda válida.');
  return {version:1,status:'configuration_only_not_simulated',engine:null,operational:false,
    terrain:{crs:terrain.crs,source:terrain.source,width:terrain.width,height:terrain.height,cellSize:terrain.cellSize,origin:terrain.origin},
    ignition:{col,row,easting:terrain.origin[0]+(col+.5)*terrain.cellSize,northing:terrain.origin[1]-(row+.5)*terrain.cellSize},
    wind:{speed_kmh:wind,from_degrees:direction,provenance:'user_hypothesis_not_observation'},duration_hours:hours,
    missing:['validated_fuel_model','fuel_moisture','weather_time_series','licensed_verified_engine','local_validation']};
}
export function terrainCellInfo(terrain,col,row){
  if(!Number.isInteger(col)||!Number.isInteger(row)||col<0||row<0||col>=terrain.width||row>=terrain.height)throw new Error('Celda fuera del terreno.');
  const {width,height,cellSize,origin,elevations:z}=terrain,index=row*width+col;
  let slopeDegrees=null,aspectGridDegrees=null;
  if(z[index]!==null&&col>0&&row>0&&col<width-1&&row<height-1){
    const neighbours=[z[index-1],z[index+1],z[index-width],z[index+width]];
    if(neighbours.every(v=>v!==null)){
      const dx=(neighbours[1]-neighbours[0])/(2*cellSize),dy=(neighbours[3]-neighbours[2])/(2*cellSize);
      slopeDegrees=Math.atan(Math.hypot(dx,dy))*180/Math.PI;
      // Raster rows increase southward. Downslope vector in east/north axes:
      // east=-dx, north=dy. This is GRID north in EPSG:32717, not true north.
      if(Math.hypot(dx,dy)>1e-12)aspectGridDegrees=(Math.atan2(-dx,dy)*180/Math.PI+360)%360;
    }
  }
  return {easting:origin[0]+(col+.5)*cellSize,northing:origin[1]-(row+.5)*cellSize,elevation:z[index],slopeDegrees,aspectGridDegrees};
}
export function cellSlopeInput(terrain,col,row){
  const cell=terrainCellInfo(terrain,col,row);
  if(cell.slopeDegrees===null)throw new Error('La celda necesita cuatro vecinos válidos; bordes y NoData no permiten calcular la pendiente.');
  if(cell.slopeDegrees>45)throw new Error('Pendiente superior al límite de 45° del ensayo. No se recorta ni sustituye por cero.');
  return {slope_degrees:cell.slopeDegrees,provenance:{
    role:'single_cell_slope_extended_as_uniform_hypothesis',source:terrain.source,
    crs:terrain.crs,cell_size_m:terrain.cellSize,col,row,
    easting_m:cell.easting,northing_m:cell.northing,elevation_m:cell.elevation,
    aspect_grid_degrees:cell.aspectGridDegrees,aspect_reference:'grid north; NOT true north',
    method:'central differences; 4 cardinal neighbours',terrain_used_for_spatial_spread:false}};
}
export function validateDetections(input) {
  if(input?.type!=='FeatureCollection'||!Array.isArray(input.features)||input.features.length>5000)throw new Error('GeoJSON FeatureCollection, hasta 5000 puntos.');
  return input.features.map(f=>{
    const c=f.geometry?.coordinates,p=f.properties;
    if(f.geometry?.type!=='Point'||!Array.isArray(c)||c.length!==2||!c.every(Number.isFinite)||c[0]<-93||c[0]>-74||c[1]<-6||c[1]>2)throw new Error('Puntos WGS84 fuera del ámbito de Ecuador y su entorno.');
    if(typeof p?.observed_at!=='string'||!/^\d{4}-\d{2}-\d{2}T.*(?:Z|[+-]\d{2}:\d{2})$/.test(p.observed_at)||!Number.isFinite(Date.parse(p.observed_at))||typeof p.source!=='string'||!p.source.trim()||p.source.length>300)throw new Error('Cada punto requiere observed_at ISO con zona horaria y source.');
    return {lon:c[0],lat:c[1],observed_at:new Date(p.observed_at).toISOString(),source:p.source};
  }).sort((a,b)=>a.observed_at.localeCompare(b.observed_at));
}
