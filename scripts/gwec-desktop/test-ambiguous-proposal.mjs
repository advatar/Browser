import test from 'node:test'
import assert from 'node:assert/strict'
import {session} from './desktop.mjs'
const before = {app:'systems.advatar.GWECFixture',window:'Review',revision:3,reviewed:false,sensitive:false}
const prefs = {enabled:true,paused:false,dismissed:false}
const valid = '{"app":"systems.advatar.GWECFixture","window":"Review","action":"mark-reviewed","revision":3}'
function run(json) {
  let state = {...before}, writes=0, commits=0
  const host = session({clock:()=>10,read:()=>({...state}),compareAndSet(expected,consume){
    commits++
    assert.deepEqual(state,expected)
    if(consume()){writes++;state={...state,reviewed:true,revision:4}}
  }})
  assert.equal(host.approve(before,prefs,'test',20),true)
  return {outcome:host.dispatch('test',json),writes,commits}
}
for (const [name,json] of [
  ['conflicting duplicate action',valid.replace('"action":','"action":"send","action":')],
  ['identical duplicate action',valid.replace('"action":','"action":"mark-reviewed","action":')],
  ['escaped duplicate name',valid.replace('"action":','"\\u0061ction":"send","action":')],
  ['duplicate revision',valid.replace('"revision":','"revision":99,"revision":')],
  ['nested shadowed value',valid.replace('"window":','"window":{"nested":"Draft"},"window":')],
]) test(name,()=>assert.deepEqual(run(json),{outcome:'denied',writes:0,commits:0}))
for (const [name,json] of [
  ['normal proposal',valid],
  ['whitespace and reordered fields','{ "revision": 3, "action": "mark-reviewed", "window":"Review", "app":"systems.advatar.GWECFixture" }'],
  ['escaped unique key',valid.replace('"action":','"\\u0061ction":')],
]) test(name,()=>assert.deepEqual(run(json),{outcome:'verified',writes:1,commits:1}))
