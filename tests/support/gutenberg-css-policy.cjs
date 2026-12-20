'use strict';
const { createHash } = require('node:crypto');
const policy = require('../fixtures/gutenberg-jsdom-css.json');

// Recognize only the reviewed core sheets that the pinned jsdom cannot parse.
// This does not validate CSS rendering or suppress other jsdom errors.
function knownCssWarning(kind, values, wordpress, jsdom) {
  const error = values[0];
  if (wordpress !== policy.wordpress || jsdom !== policy.jsdom || kind !== 'jsdomError' ||
      values.length !== 1 || !error || error.type !== 'css-parsing' ||
      error.cause?.message !== 'Identifier is expected' ||
      typeof error.sheetText !== 'string' || !error.sheetText.startsWith('@layer wp-ui{')) return null;
  const hash = createHash('sha256').update(error.sheetText).digest('hex');
  return Object.hasOwn(policy.counts, hash) ? hash : null;
}

function expectedCssWarnings(wordpress, jsdom) {
  return wordpress === policy.wordpress && jsdom === policy.jsdom ? policy.counts : {};
}

module.exports = { knownCssWarning, expectedCssWarnings };
