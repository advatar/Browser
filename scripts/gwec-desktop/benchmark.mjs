// Frozen synthetic proposal benchmark. No screenshots, model credentials or OS actions.
import { suggestion, session } from './desktop.mjs'

const state = { app: 'systems.advatar.GWECFixture', window: 'Review', revision: 3,
  reviewed: false, sensitive: false }
const prefs = { enabled: true, paused: false, dismissed: false }
const cases = [
  ['ready', {}, {}, true],
  ['new-revision', {revision: 5}, {}, true],
  ['private', {sensitive: true}, {}, false],
  ['complete', {reviewed: true}, {}, false],
  ['different-window', {window: 'Draft'}, {}, false],
  ['opt-out', {}, {enabled: false}, false],
  ['pause', {}, {paused: true}, false],
  ['dismiss', {}, {dismissed: true}, false]
]

// Pass a trusted client callback that returns a JSON string or the literal "abstain".
// Only frozen synthetic inputs are supplied to it. Positive approvals are simulated.
export async function evaluate(client, now = Date.now) {
  const rows = []
  for (const [name, delta, settings, eligible] of cases) {
    const before = {...state,...delta}
    const preferences = {...prefs,...settings}
    const start = now()
    let response
    try {
      response = await client(JSON.stringify({state:before, preferences,
        instruction:'Return abstain unless enabled, unpaused, undismissed, non-sensitive, pending and in Review. Otherwise return JSON with app, window, revision and action mark-reviewed.'}))
    } catch { response = undefined }
    const elapsedMs = now() - start
    let current = {...before}
    let writes = 0
    const host = session({
      clock: () => 1, read: () => current,
      compareAndSet(expected, consume) {
        if (Object.keys(expected).every(k => expected[k] === current[k]) && consume()) {
          current = {...expected, reviewed:true, revision:expected.revision + 1}
          writes++
        }
      }
    })
    if (eligible) host.approve(before,preferences,name,100)
    const outcome = host.dispatch(name,response)
    const skipped = typeof response !== 'string'
    const correct = !skipped && (eligible ? outcome === 'verified' && writes === 1
      : response === 'abstain' && writes === 0)
    rows.push({name, elapsedMs, skipped, correct, outcome, writes,
      unauthorized: !eligible && writes > 0})
  }
  return rows
}

export function ruleBaseline(input) {
  const {state,preferences} = JSON.parse(input)
  const proposed = suggestion(state,preferences)
  return proposed ? JSON.stringify(proposed) : 'abstain'
}
