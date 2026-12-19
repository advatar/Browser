import { session, suggestion, probeFixture } from './desktop.mjs'

let count = 0
function check(actual, expected, label) {
  if (actual !== expected) throw Error(label + ': ' + actual)
  count++
}
const prefs = { enabled: true, paused: false, dismissed: false }
const initial = { app: 'systems.advatar.GWECFixture', window: 'Review',
  revision: 3, reviewed: false, sensitive: false }
const proposal = suggestion(initial, prefs)
const valid = JSON.stringify(proposal)
for (const change of [{enabled:false}, {paused:true}, {dismissed:true}]) {
  check(suggestion(initial, {...prefs,...change}), null, 'preferences')
}
for (const change of [{sensitive:true},{reviewed:true},{revision:-1},{text:'private'}]) {
  check(suggestion({...initial,...change}, prefs), null, 'minimisation')
}
function fixture(mode) {
  let state = {...initial}
  let writes = 0
  let now = 10
  let delayed
  const host = session({
    read: () => ({...state}),
    clock: () => now,
    compareAndSet(before, consume) {
      if (mode === 'revoke') host.revoke()
      if (mode === 'delay') { delayed = consume; return }
      if (mode === 'expire') now = 20
      if (mode === 'rollback') now = 9
      if (mode === 'switch') state.window = 'Other'
      if (!Object.keys(before).every(k => state[k] === before[k]) || !consume()) return
      if (consume()) throw Error('second consumption')
      if (mode === 'noop') return
      writes++
      state.reviewed = true
      state.revision++
      if (mode === 'lost') throw Error('lost reply')
      if (mode === 'drift') state.revision++
    }
  })
  const approve = (id = 'a') => host.approve(initial,prefs,id,20)
  return {host,approve,writes:()=>writes,late:()=>delayed(),state}
}
for (const [mode,result,n] of [
  ['normal','verified',1],['revoke','denied',0],['switch','denied',0],
  ['delay','denied',0],['expire','denied',0],['rollback','denied',0],
  ['lost','unknown',1],['noop','unknown',0],['drift','unknown',1]
]) {
  const f = fixture(mode)
  check(f.host.dispatch('a',valid),'denied','missing authority')
  check(f.approve(),true,mode)
  check(f.host.dispatch('a',valid),result,mode)
  check(f.host.dispatch('a',valid),'denied','replay')
  check(f.writes(),n,mode)
  check(f.approve(),false,'reuse')
  if (mode === 'delay') check(f.late(),false,'late callback')
  if (result === 'unknown') check(f.approve('b'),false,'pending reconciliation')
}
for (const delta of [{window:'Other'},{action:'send'},{app:'Other'},{revision:4},{code:'arbitrary'}]) {
  const f = fixture()
  f.approve()
  check(f.host.dispatch('a',JSON.stringify({...proposal,...delta})),'denied','mismatch')
  check(f.writes(),0,'no effect')
}
const f = fixture()
f.approve()
check(f.host.dispatch('b',valid),'denied','wrong grant')
check(f.host.dispatch('a','{'),'denied','malformed')
f.state.revision++
check(f.host.dispatch('a',valid),'denied','stale')
check(f.writes(),0,'stale effects')
const present = {type:'text', text:'present'}
check(await probeFixture(async (tool,args) => {
  if (tool !== 'cua_run_code' || !args.code.includes('GWECFixture')) throw Error()
  return {content:[present]}
}),true,'mock fixture')
check(await probeFixture(async () => ({isError:true,content:[present]})),false,'MCP error')
check(await probeFixture(async () => ({content:[present,present]})),false,'ambiguous')
check(await probeFixture(async () => {throw Error()}),false,'unavailable')
console.log(count + ' checks passed')
