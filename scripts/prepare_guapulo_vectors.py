"""Archive public municipal vectors, without assigning missing event identities.

Affectation polygons lack event/time fields; operational quadrants are NOT
burned area. Never turn temporal service metadata into observation timestamps.
"""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import requests
from pyproj import Transformer,CRS
import shapely
from shapely.geometry import shape,box,mapping
from shapely.ops import transform,unary_union
from shapely.validation import explain_validity
import rasterio

ROOT=Path(__file__).resolve().parents[1]
CASE=ROOT/'_local/fire-history/guapulo-20240924'
OUT=CASE/'municipal-vectors'
BASE='https://geoquito.quito.gob.ec/server/rest/services/Hosted/incendios_forestales_dmq_a/FeatureServer'

def analysis_geometry(original):
    repaired=original if original.is_valid else shapely.make_valid(original,method='linework')
    if repaired.geom_type not in ('Polygon','MultiPolygon') or repaired.is_empty or not repaired.is_valid:
        raise ValueError('Repair requires manual review of nonpolygon/collapsed parts')
    return repaired,{'repair_applied':not original.is_valid,'source_validity':explain_validity(original),
                     'algorithm':'GEOS make_valid linework' if not original.is_valid else 'none',
                     'shapely_version':shapely.__version__,'original_area_raw_m2':original.area,
                     'analysis_area_m2':repaired.area,'independent_positional_validation':False}

def overlap_metrics(polygons,crop,crs):
    if CRS.from_user_input(crs)!=CRS.from_epsg(32717):raise ValueError('Explicit local metric CRS required')
    if not polygons or any(not p.is_valid or p.is_empty for p in polygons):raise ValueError('Invalid/empty polygon')
    union=unary_union(polygons)
    area=union.area
    if area<=0:raise ValueError('No polygon area')
    return {'candidate_union_area_ha':area/10000,'inside_crop_ha':union.intersection(crop).area/10000,
            'fraction_inside_crop':union.intersection(crop).area/area,
            'case_identity_verified':False,'observed_at':None}

def acquire(name,url,params):
    path=OUT/name
    if path.exists():raw=path.read_bytes()
    else:
        response=requests.get(url,params=params,timeout=(10,45));response.raise_for_status()
        raw=response.content
        if len(raw)>12_000_000:raise ValueError('Download budget exceeded')
        data=json.loads(raw)
        if 'error' in data:raise ValueError('ArcGIS service error')
        path.write_bytes(raw)
    return json.loads(raw),{'file':name,'url':url,'params':params,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    records=[];layers={}
    service,record=acquire('service.json',BASE,{'f':'pjson'});records.append(record)
    item,record=acquire('portal-item.json','https://geoquito.quito.gob.ec/portal/sharing/rest/content/items/'+service['serviceItemId'],{'f':'json'});records.append(record)
    for index,name in [(1,'affectation'),(2,'intervention-quadrants')]:
        meta,record=acquire(name+'-metadata.json',BASE+'/'+str(index),{'f':'pjson'});records.append(record)
        if meta['geometryType']!='esriGeometryPolygon' or meta['extent']['spatialReference'].get('wkid')!=4326:
            raise ValueError('Unexpected source geometry/CRS')
        data,record=acquire(name+'.geojson',BASE+'/'+str(index)+'/query',
            {'f':'geojson','where':'1=1','outFields':'*','outSR':4326,'returnGeometry':'true','resultRecordCount':100})
        if data.get('exceededTransferLimit') or len(data['features'])>=100:raise ValueError('Truncated query')
        layers[name]=data;records.append(record)
        count,count_record=acquire(name+'-count.json',BASE+'/'+str(index)+'/query',
                                   {'f':'json','where':'1=1','returnCountOnly':'true'})
        records.append(count_record)
        if count['count']!=len(data['features']):raise ValueError('Incomplete source snapshot')
    with rasterio.open(CASE/'spectral-change/nbr-pre-post-difference.tif') as src:crop=box(*src.bounds)
    project=Transformer.from_crs(4326,32717,always_xy=True).transform
    candidates=[];polygons=[];features=[]
    for feature in layers['affectation']['features']:
        polygon=transform(project,shape(feature['geometry']))
        polygon,repair=analysis_geometry(polygon)
        if polygon.intersects(crop):
            candidates.append({'objectid':feature['properties']['objectid'],'source_attributes':feature['properties'],
                               'metric_area_ha':polygon.area/10000,'bounds_utm17s':polygon.bounds,'topology':repair})
            polygons.append(polygon)
            inverse=Transformer.from_crs(32717,4326,always_xy=True).transform
            features.append({'type':'Feature','geometry':mapping(transform(inverse,polygon)),
                             'properties':{'objectid':feature['properties']['objectid'],
                                           'role':'municipal_spatial_candidate_NOT_verified_event',
                                           'case_identity_verified':False,'observed_at':None,'repair_applied':repair['repair_applied']}})
    (OUT/'analysis-candidates.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features}),encoding='utf-8')
    result={'status':'official_source_spatial_candidates_NOT_verified_event_perimeter',
            'accessed_utc':datetime.now(timezone.utc).isoformat(),'sources':records,
            'source_item_created_ms':item.get('created'),'source_item_modified_ms':item.get('modified'),
            'source_license_text':item.get('licenseInfo'),'public_redistribution_authorized':False,
            'affectation_total_features':len(layers['affectation']['features']),
            'quadrants_total_features':len(layers['intervention-quadrants']['features']),
            'candidates':candidates,'metrics':overlap_metrics(polygons,crop,'EPSG:32717') if polygons else None,
            'limits':['Source affectation attributes have no event/date identifier',
                      'Spatial proximity and shape alone do not establish event identity',
                      'Quadrants are operational sectors, not burned polygons',
                      'No timed observed perimeter or ignition obtained',
                      'Crop coverage fraction describes selected candidates only, not complete historical event extent',
                      'Source publication/modification time is not observation time',
                      'No explicit redistribution terms found; local research archive only']}
    (OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'candidates':len(candidates),'metrics':result['metrics']}))

if __name__=='__main__':main()
