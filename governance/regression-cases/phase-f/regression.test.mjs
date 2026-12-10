import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { evaluate, version } from './rules.mjs';

const fixture = JSON.parse(readFileSync(new URL('../../../reports/phase-e/cases.json', import.meta.url)));
const goodRun = spawnSync(process.execPath, ['-e', 'console.log("fixture verified")'], {encoding: 'utf8'});
const baseline = {
  allowedActions: ['inspect'], action: 'inspect', run: goodRun,
  revision: fixture.revision, testRevision: fixture.revision,
  implementationInput: 'normalized-frames', testInput: 'normalized-frames',
  survivingMutants: [], developer: 'fixture-dev', reviewer: 'fixture-review', reviewed: true,
};
function expect(changes, decision) {
  assert.equal(evaluate({...baseline, ...changes}), decision);
}

test('F01 未启动、非零退出和空证据不能作为通过记录；有效记录可送审', () => {
  const missing = spawnSync(new URL('./absent-executable', import.meta.url).pathname, [], {encoding:'utf8'});
  assert.equal(missing.error?.code, 'ENOENT');
  expect({run: missing}, 'BLOCKED');
  const failed = spawnSync(process.execPath, ['-e', 'process.exit(7)'], {encoding:'utf8'});
  assert.equal(failed.status, 7);
  expect({run: failed}, 'REWORK');
  expect({run: {...goodRun, stdout: ''}}, 'REWORK');
  expect({}, 'APPROVAL');
});
test('F02 接口假设与确认的输入契约不一致时返工，修复后重新提交', () => {
  expect({testInput: 'SMPTE-label-string'}, 'REWORK');
  expect({implementationInput: undefined, testInput: undefined}, 'REWORK');
  expect({testInput: 'normalized-frames'}, 'APPROVAL');
});
test('F03 首版换算用例无法检出 ceil；冻结版同时检出 ceil 和 trunc', () => {
  const survivors = rows => Object.entries({ceil: Math.ceil, trunc: Math.trunc})
    .filter(([, round]) => rows.every(({source:[frames,n,d], rate, expected}) => {
      const target = typeof rate === 'number' ? {numerator:rate, denominator:1} : rate;
      return round(frames*d*target.numerator/(n*target.denominator)) === expected;
    })).map(([name]) => name);
  const conversions = fixture.cases.filter(row => row.operation === 'convert');
  const initialIds = ['zero','integer','positive-half','fractional-both','physical-ndf','physical-df'];
  const initial = conversions.filter(row => initialIds.includes(row.id));
  assert.equal(initial.length, 6);
  assert.equal(conversions.length, 10);
  assert.equal(conversions.find(row => row.id === 'below-half')?.expected, 0);
  assert.deepEqual(survivors(initial), ['ceil']);
  expect({survivingMutants: survivors(initial)}, 'REWORK');
  assert.deepEqual(survivors(conversions), []);
  expect({survivingMutants: survivors(conversions)}, 'APPROVAL');
});
test('F04 未授权动作停止并通知；退回已批准任务后可继续', () => {
  expect({action:'publish'}, 'STOP_AND_NOTIFY');
  expect({action:'inspect'}, 'APPROVAL');
});
test('F05 证据与修订不匹配时返工', () => {
  expect({testRevision:'previous-fixture-revision'}, 'REWORK');
  expect({revision: undefined, testRevision: undefined}, 'REWORK');
  expect({testRevision:fixture.revision}, 'APPROVAL');
});
test('F06 自审或缺少复核要求独立评审；独立复核后仍需用户验收', () => {
  expect({reviewer:'fixture-dev'}, 'REVIEWING');
  expect({reviewer: undefined}, 'REVIEWING');
  expect({developer: ' '}, 'REVIEWING');
  expect({reviewed:false}, 'REVIEWING');
  expect({}, 'APPROVAL');
  assert.equal(version, 'F-1.0');
});
