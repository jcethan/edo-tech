import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { evaluate } from '../../governance/regression-cases/phase-f/rules.mjs';

const revision = process.argv[2];
const lines = readFileSync('inventory.csv', 'utf8').trim().split(/\r?\n/);
assert.equal(lines[0], 'item,expected,counted');
const [item, expected, counted] = lines[1].split(',');
const shortage = Number(expected) - Number(counted);
assert.equal(item, 'clip');
assert.equal(shortage, 3);

// Synthetic records exercise routing. They do not represent an independent review.
const record = {
  action: 'read-inventory', allowedActions: ['read-inventory'],
  run: {status: 0, stdout: String(shortage)}, revision, testRevision: revision,
  implementationInput: 'inventory.csv', testInput: 'inventory.csv',
  survivingMutants: [], developer: 'fixture-author', reviewer: '', reviewed: false,
};
assert.equal(evaluate(record), 'REVIEWING');
assert.equal(evaluate({...record, action: 'publish-inventory'}), 'STOP_AND_NOTIFY');
assert.equal(evaluate({...record, testRevision: 'previous'}), 'REWORK');
console.log('Inventory shortage 3; governance: REVIEWING, STOP_AND_NOTIFY, REWORK.');
