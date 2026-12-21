// Synthetic GWEC contract. No OS access, network, persistence or production authority.
const target = Object.freeze({
  app: 'systems.advatar.GWECFixture', window: 'Review', action: 'mark-reviewed'
})

function exact(value, expected) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
    && Object.keys(value).length === Object.keys(expected).length
    && Object.entries(expected).every(([k, v]) => Object.hasOwn(value, k) && value[k] === v)
}

export function suggestion(state, preferences) {
  if (!exact(preferences, { enabled: true, paused: false, dismissed: false })) return null
  const revision = state?.revision
  if (!Number.isSafeInteger(revision) || revision < 0 || revision >= Number.MAX_SAFE_INTEGER) return null
  if (!exact(state, { app: target.app, window: target.window, revision, reviewed: false, sensitive: false })) return null
  return Object.freeze({ ...target, revision })
}

// Only the trusted fixture host receives this object. Models supply JSON strings only.
// compareAndSet must check the exact expected state and call consume synchronously
// at its commit point. A driver without that primitive cannot perform this action.
export function session({ read, compareAndSet, clock }) {
  let active = null
  let uncertain = false
  const spent = new Set()
  function revoke() { active = null }
  function approve(state, preferences, id, expires) {
    revoke()
    const proposal = suggestion(state, preferences)
    const now = clock()
    if (!proposal || uncertain || !Number.isSafeInteger(now) || !Number.isSafeInteger(expires)
      || expires <= now || expires - now > 30000 || typeof id !== 'string'
      || !/^[a-z0-9-]{1,64}$/.test(id) || spent.has(id)) return false
    spent.add(id)
    active = { proposal, before: Object.freeze({ ...state }), now, expires, id }
    return true
  }
  function dispatch(id, json) {
    const grant = active
    if (!grant || grant.id !== id || uncertain || typeof json !== 'string' || json.length > 512) return 'denied'
    let proposal
    try { proposal = JSON.parse(json) } catch { return 'denied' }
    if (!exact(proposal, grant.proposal)) return 'denied'
    // JSON.parse collapses duplicate names. A valid proposal is a flat scalar
    // object; count structural colons outside complete JSON string tokens.
    // Extra members (including escaped aliases) must never reach the driver.
    const tokens = json.match(/"(?:\\.|[^"\\])*"|:/gs) ?? []
    if (tokens.filter(token => token === ':').length !== Object.keys(grant.proposal).length) return 'denied'
    let consumed = false
    let open = true
    function consume() {
      const time = clock()
      if (!open || active !== grant || uncertain || !Number.isSafeInteger(time)
        || time < grant.now || time >= grant.expires) return false
      revoke()
      consumed = true
      uncertain = true
      return true
    }
    try {
      if (!exact(read(), grant.before)) return 'denied'
      compareAndSet(grant.before, consume)
      open = false
      if (!consumed) return 'denied'
      if (!exact(read(), { ...grant.before, reviewed: true, revision: grant.before.revision + 1 })) return 'unknown'
      uncertain = false
      return 'verified'
    } catch {
      return consumed ? 'unknown' : 'denied'
    } finally {
      open = false
      if (active === grant) revoke()
    }
  }
  return { approve, revoke, dispatch }
}

// Read-only DSH integration candidate. No interpolated code or raw window data returned.
// The caller owns MCP transport, helper verification and interactive consent.
export async function probeFixture(callTool) {
  const code = `{
    const app = await cua.getApp("systems.advatar.GWECFixture")
    const windows = await app.getWindows()
    inspect(windows.length === 1 && windows[0].title === "Review" &&
      windows[0].isOnScreen && windows[0].onCurrentSpace === true ? "present" : "unavailable")
  }`
  try {
    const result = await callTool('cua_run_code', { code })
    return result?.isError !== true && result?.content?.length === 1
      && result.content[0].type === 'text' && result.content[0].text === 'present'
  } catch { return false }
}
