'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const path = require('node:path');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const css = fs.readFileSync(path.join(root, 'styles.css'), 'utf8');
const script = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
const source = `${html}\n${script}`;
assert.ok(html.includes('href="styles.css"'), 'stylesheet is linked');
assert.ok(html.includes('src="app.js"'), 'application script is linked');
assert.ok(css.includes('.app{') && css.includes('@media'), 'application styles and responsive rules exist');
new Function(script);
const staticHtml = html;
const ids = [...staticHtml.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]);
assert.equal(ids.length, new Set(ids).size, 'HTML IDs must be unique');
for (const id of ['page-overview','page-assets','page-incidents','page-assistant','backupData','importDataBtn','importDataFile','incidentExport','resetData']) {
  assert.ok(ids.includes(id), `required UI control #${id} exists`);
}
for (const text of ['localStorage','validBackup','exportIncidents','exportBackup','sample data','not connected','Not ready for production','NOT PRODUCTION READY']) {
  assert.ok(source.toLowerCase().includes(text.toLowerCase()), `expected capability/disclosure: ${text}`);
}
assert.ok(!html.includes('86%'), 'production readiness must not be presented as a fabricated score');
assert.ok(html.includes('role="dialog"'), 'modal exposes dialog semantics');
assert.ok(html.includes('aria-live="polite"'), 'toast announces updates');
console.log('NEXORA prototype smoke checks passed.');
