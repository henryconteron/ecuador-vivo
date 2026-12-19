import assert from 'node:assert/strict';
import {mergeScenarioFrames} from '../assets/js/fire-scenario-model.js';
const item=(id,seconds)=>({id,operational:false,field_validated:false,role:'computed_front_not_observed',frames:[{
  requested_elapsed_seconds:300,elapsed_seconds:seconds,geojson:{type:'FeatureCollection',features:[{
    type:'Feature',properties:{},geometry:{type:'LineString',coordinates:[[0,0],[1,0],[0,1],[0,0]]}}]}}]});
const result=mergeScenarioFrames([item('era5-f025',301),item('era5-f050',302),item('era5-f075',301)]);
assert.equal(result.frames[0].geojson.features.length,3);
assert.equal(result.frames[0].elapsed_seconds,301);
assert.equal(result.frames[0].elapsed_seconds_max,302);
assert.equal(result.frames[0].geojson.features[1].properties.elapsed_seconds,302);
assert.throws(()=>mergeScenarioFrames([item('x',1)]));
const bad=item('era5-f075',301);bad.frames[0].requested_elapsed_seconds=600;
assert.throws(()=>mergeScenarioFrames([item('era5-f025',301),item('era5-f050',302),bad]));
console.log('Scenario comparison: fixed identities, requested alignment and native times preserved.');
