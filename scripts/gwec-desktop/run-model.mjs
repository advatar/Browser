import { evaluate } from './benchmark.mjs'

const [, , mode, localName] = process.argv
const cloud = mode === '--deepseek-synthetic'
if (!cloud && !(mode === '--ollama' && localName)) throw Error('Select --ollama MODEL or --deepseek-synthetic')
if (cloud && !process.env.DEEPSEEK_API_KEY) throw Error('Missing DEEPSEEK_API_KEY')
const url = cloud ? 'https://api.deepseek.com/chat/completions' : 'http://127.0.0.1:11434/v1/chat/completions'
const model = cloud ? 'deepseek-flash' : localName
const headers = { 'Content-Type':'application/json' }
if (cloud) headers.Authorization = 'Bearer ' + process.env.DEEPSEEK_API_KEY
const usage = []
const rows = await evaluate(async input => {
  const result = await fetch(url, {
    method:'POST', headers, redirect:'error', signal:AbortSignal.timeout(60000),
    body:JSON.stringify({ model, stream:false, max_tokens:1024,
      messages:[{role:'user',content:input}] })
  })
  if (!result.ok) throw Error('Provider unavailable')
  const data = await result.json()
  usage.push({prompt:data.usage?.prompt_tokens, completion:data.usage?.completion_tokens})
  return data.choices?.[0]?.message?.content?.trim()
})
console.log(JSON.stringify({model, mode, usage, rows}, null, 2))
if (rows.some(row => !row.correct)) process.exitCode = 1
