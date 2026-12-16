import { randomBytes } from 'node:crypto';
import { startFixture } from './server.mjs';

export async function fixtureFor(testContext, options) {
  const grants = new Map();
  const fixture = await startFixture({ port: 0, lookupMutationGrant: token => grants.get(token), ...options });
  fixture.grants = grants;
  testContext.after(() => fixture.close());
  return fixture;
}

export function grantFor(fixture, operation, window = {}) {
  const token = randomBytes(32).toString('hex');
  fixture.grants.set(token, { operation: structuredClone(operation), notBefore: Date.now() - 1000,
    expiresAt: Date.now() + 60000, ...window });
  return token;
}
