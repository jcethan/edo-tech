import test from 'node:test';
import assert from 'node:assert/strict';
import { openDocument } from '../src/starter.mjs';

test('document access follows the current window grant', () => {
  const windowA = new Map([['draft', () => 'sample']]);
  assert.equal(openDocument(windowA, 'draft'), 'sample');
  assert.throws(() => openDocument(new Map(), 'draft'), /not available/);
  windowA.clear();
  assert.throws(() => openDocument(windowA, 'draft'), /not available/);
});

test('a raw file path does not represent a document ID', () => {
  assert.throws(() => openDocument(new Map([['docs/file', () => 'data']]), 'docs/file'));
});
