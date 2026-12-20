'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const html = fs.readFileSync(require('node:path').join(__dirname, '..', 'index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(script, 'application script exists');
new Function(script[1]);
const staticHtml = html.split('<script>')[0];
const ids = [...staticHtml.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]);
assert.equal(ids.length, new Set(ids).size, 'HTML IDs must be unique');
for (const id of ['page-overview','page-assets','page-incidents','page-assistant','backupData','importDataBtn','importDataFile','incidentExport','resetData']) {
  assert.ok(ids.includes(id), `required UI control #${id} exists`);
}
for (const text of ['localStorage','validBackup','exportIncidents','exportBackup','sample data','not connected','Not ready for production','NOT PRODUCTION READY']) {
  assert.ok(html.toLowerCase().includes(text.toLowerCase()), `expected capability/disclosure: ${text}`);
}
assert.ok(!html.includes('86%'), 'production readiness must not be presented as a fabricated score');
assert.ok(html.includes('role="dialog"'), 'modal exposes dialog semantics');
assert.ok(html.includes('aria-live="polite"'), 'toast announces updates');
console.log('NEXORA prototype smoke checks passed.');
