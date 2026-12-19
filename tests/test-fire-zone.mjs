import assert from 'node:assert/strict';
import {acceptZoneResult} from '../assets/js/fire-zone-controls.js';
const feature={type:'Feature',geometry:{type:'LineString',coordinates:[[0,0],[1,0],[0,1],[0,0]]},properties:{}};
const value={role:'computed_front_not_observed',operational:false,field_validated:false,
  request:{minutes:5},frames:[0,300].map(t=>({elapsed_seconds:t,requested_elapsed_seconds:t,
    geojson:{type:'FeatureCollection',features:[feature]}}))};
assert.equal(acceptZoneResult(value),value);
for(const invalid of [null,{...value,operational:true},{...value,field_validated:true},
  {...value,frames:[]},{...value,request:{minutes:30}},
  {...value,frames:[value.frames[0],{...value.frames[1],elapsed_seconds:NaN}]}]){
  assert.throws(()=>acceptZoneResult(invalid));
}
console.log('Local zone results: non-operational flags, final duration and native times verified.');
