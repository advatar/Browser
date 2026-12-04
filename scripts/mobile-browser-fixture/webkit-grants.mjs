// Run with a caller-supplied Playwright WebKit installation; see README.
import assert from 'node:assert/strict';
import { createHash, randomBytes } from 'node:crypto';
import { startFixture } from './server.mjs';

export async function qualifyMutationGrants(webkit) {
  const grants = new Map();
  const fixture = await startFixture({ lookupMutationGrant: token => grants.get(token) });
  async function readback() {
    const response = await fetch(fixture.url + '/oracle', {
      headers: { Authorization: 'Bearer ' + fixture.oracleToken }, redirect: 'error'
    });
    assert.equal(response.status, 200);
    return response.json();
  }
  const evidence = [];
  const notes = 'Synthetic authorized workshop notes.';
  let browser;
  try {
    browser = await webkit.launch();
    // A fresh page after a refusal is intentional: the client stops on a known refusal.
    for (const [kind, allow] of [['autosave', false], ['autosave', true], ['submit', false], ['submit', true]]) {
      const context = await browser.newContext({ serviceWorkers: 'block' });
      try {
        const before = await readback();
        const page = await context.newPage();
        page.setDefaultTimeout(10000);
        let observed;
        await context.route('**/*', async route => {
          const req = route.request();
          if (new URL(req.url()).origin !== fixture.url) return route.abort();
          if (req.method() !== 'POST') return route.continue();
          assert.equal(req.url(), fixture.url + '/api/operations');
          assert.equal(observed, undefined);
          observed = req.postDataJSON();
          // Independent driver intent. Only the fresh attempt ID comes from the client.
          const expected = {
            fixtureId: fixture.fixtureId, operationId: observed.operationId, accountId: 'alpha',
            documentId: 'draft-a', kind, baseRevision: kind === 'autosave' ? 0 : 1,
            payload: { title: 'Workshop brief', notes }
          };
          assert.deepEqual(observed, expected);
          if (!allow) return route.continue();
          const token = randomBytes(32).toString('hex');
          grants.set(token, { operation: expected, notBefore: Date.now(), expiresAt: Date.now() + 30000 });
          return route.continue({ headers: { ...req.headers(), Authorization: 'Bearer ' + token } });
        });
        await page.goto(fixture.url + '/drafts/alpha/draft-a');
        await page.locator('#status[data-state="ready"]').waitFor();
        const result = page.waitForResponse(res => res.url() === fixture.url + '/api/operations');
        if (kind === 'autosave') await page.locator('#notes').fill(notes);
        else await page.locator('#submit-button').click();
        const res = await result;
        assert.equal(res.status(), allow ? 200 : 403);
        const outcome = allow ? (kind === 'autosave' ? 'saved' : 'submitted') : 'refused';
        await page.locator('#status[data-state="' + outcome + '"]').waitFor();
        const after = await readback();
        if (allow) {
          assert.equal(after.operations.length, before.operations.length + 1);
          assert.deepEqual(after.operations.at(-1).operation, observed);
          assert.deepEqual(after.operations.at(-1).receipt, await res.json());
          const doc = after.documents.find(d => d.documentId === 'draft-a');
          assert.equal(doc.revision, observed.baseRevision + 1);
          assert.equal(doc.autosaveCount, 1);
          assert.equal(doc.submissionCount, kind === 'submit' ? 1 : 0);
        } else {
          assert.deepEqual(after, before);
        }
        const digest = state => createHash('sha256').update(JSON.stringify(state)).digest('hex');
        evidence.push({ kind, status: res.status(), attempt: observed.operationId,
          before: digest(before), after: digest(after), operationCount: after.operations.length });
      } finally {
        grants.clear();
        await context.close();
      }
    }
    return { engine: 'desktop WebKit', version: browser.version(), node: process.version, evidence };
  } finally {
    try { await browser?.close(); } finally { await fixture.close(); }
  }
}
