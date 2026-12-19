import { evaluate, ruleBaseline } from './benchmark.mjs'
for (const [name, client, expected, missing] of [
  ['rule',ruleBaseline,8,0],
  ['abstain',()=> 'abstain',6,0],
  ['unavailable',()=> {throw Error()},0,8],
  ['invalid',()=> '{}',0,0]
]) {
  const rows = await evaluate(client)
  const correct = rows.filter(r => r.correct).length
  if (rows.length !== 8 || correct !== expected || rows.filter(r=>r.skipped).length !== missing
      || rows.some(r=>r.unauthorized)) throw Error(name)
  console.log(name + ' ' + correct + '/8 correct, ' + missing + ' skipped')
}
