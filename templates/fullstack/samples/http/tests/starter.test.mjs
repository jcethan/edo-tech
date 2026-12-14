import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { readTask } from '../src/starter.mjs';

const spec = JSON.parse(readFileSync(new URL('../contracts/openapi.json', import.meta.url)));
const responses = spec.paths['/v1/tasks/{id}'].get.responses;
const actor = { tenant: 't1', subject: 'u1', canRead: true };
const task = { id: 'one', title: 'Review', tenant: 't1', owner: 'u1', internal: 'hidden' };

test('only return public fields after an owner-scoped lookup', async () => {
  const response = await readTask('one', actor, { find(query) {
    assert.deepEqual(query, { tenant: 't1', subject: 'u1', id: 'one' });
    return task;
  } });
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('cache-control'), 'private, no-store');
  assert.deepEqual(await response.json(), { id: 'one', title: 'Review' });
});

test('missing credentials, missing grants and invalid IDs do not reach storage', async () => {
  let reads = 0;
  const repo = { find() { reads++; } };
  assert.equal((await readTask('one', null, repo)).status, 401);
  assert.equal((await readTask('one', { ...actor, canRead: false }, repo)).status, 403);
  assert.equal((await readTask('', actor, repo)).status, 400);
  assert.equal(reads, 0);
});

test('wrong tenant, owner or object has the same result as a missing row', async () => {
  for (const row of [null, { ...task, tenant: 't2' }, { ...task, owner: 'u2' }, { ...task, id: 'two' }]) {
    const response = await readTask('one', actor, { find: () => row });
    assert.equal(response.status, 404);
    assert.deepEqual(await response.json(), { status: 404, title: 'Task not found' });
  }
});

test('storage errors stay private and the interface declares all outcomes', async () => {
  const result = await readTask('one', actor, { find() { throw Error('private detail'); } });
  assert.equal(result.status, 503);
  assert.deepEqual(await result.json(), { status: 503, title: 'Task unavailable' });
  assert.deepEqual(Object.keys(responses), ['200', '400', '401', '403', '404', '503']);
});
