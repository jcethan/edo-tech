import test from 'node:test';
import assert from 'node:assert/strict';
import { reconcile } from '../src/starter.mjs';
const draft = { account: 'a', editId: 'edit-2', text: 'offline', status: 'pending' };
const receipt = { account: 'a', editId: 'edit-2', success: true };

test('invalid identifiers cannot confirm a save', () => {
  for (const key of ['account', 'editId']) {
    for (const invalid of [null, '   ', 12]) {
      const pending = { ...draft, [key]: invalid };
      assert.equal(reconcile(pending, { ...receipt, [key]: invalid }), pending);
    }
  }
});

test('ignore stale and other-account receipts', () => {
  assert.equal(reconcile(draft, { ...receipt, editId: 'edit-1' }), draft);
  assert.equal(reconcile(draft, { ...receipt, account: 'b' }), draft);
});

test('failure keeps edits, successful retry wins over a late failure', () => {
  const failure = { ...receipt, success: false };
  const retry = reconcile(draft, failure);
  assert.deepEqual(retry, { ...draft, status: 'retry' });
  const saved = reconcile(retry, receipt);
  assert.equal(saved.status, 'saved');
  assert.equal(reconcile(saved, failure), saved);
});
