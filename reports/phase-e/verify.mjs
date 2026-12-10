// Run from the CrossChatCut Git root with its installed tsx loader.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const fixture = JSON.parse(readFileSync(new URL('./cases.json', import.meta.url), 'utf8'));
assert.ok(Array.isArray(fixture.cases) && fixture.cases.length > 0, 'expected test cases');
assert.equal(new Set(fixture.cases.map(row => row.id)).size, fixture.cases.length, 'duplicate case ID');
const git = (...args) => execFileSync('git', ['--no-optional-locks', ...args], { encoding: 'utf8' }).trim();
assert.equal(git('rev-parse', 'HEAD'), fixture.revision, 'unexpected project revision');
assert.equal(git('status', '--porcelain', '--untracked-files=all'), '', 'expected clean baseline');

const api = await import(pathToFileURL(resolve('src/editor/timecode.ts')).href);
const clock = ([frameCount, numerator, denominator, dropFrame = false]) => ({
  frameCount, frameRate: { numerator, denominator }, dropFrame,
});
const operations = {
  convert: ({ source, rate }) => api.sourceClockToTimelineFrame(clock(source), rate),
  offset: ({ reference, follower, rate }) =>
    api.sourceClockOffsetInTimelineFrames(clock(reference), clock(follower), rate),
  clipIn: ({ source, trim, rate }) => api.sourceClockFrameAtItemIn(clock(source), { srcInFrame: trim }, rate),
};

let failed = 0;
for (const row of fixture.cases) {
  const actual = operations[row.operation](row);
  // Object.is distinguishes a canonical +0 from -0 in the public offset.
  const matches = Object.is(actual, row.expected);
  if (!matches) failed++;
  const shown = Object.is(actual, -0) ? '-0' : String(actual);
  console.log(`${matches ? 'PASS' : 'FAIL'} ${row.id} expected=${row.expected} actual=${shown}`);
}
console.log(`revision=${fixture.revision} passed=${fixture.cases.length - failed}/${fixture.cases.length}`);
if (failed) process.exitCode = 1;
