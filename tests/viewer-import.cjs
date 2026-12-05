const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
class Element {
  constructor() { this.children = []; this.textContent = ''; this.hidden = true; this.attrs = {}; }
  setAttribute(k, v) { this.attrs[k] = v; }
  getAttribute(k) { return this.attrs[k]; }
  appendChild(n) { this.children.push(n); return n; }
  removeChild(n) { this.children.splice(this.children.indexOf(n), 1); }
  get firstChild() { return this.children[0]; }
  addEventListener() {}
}
const nodes = {};
const document = {
  getElementById: id => nodes[id] ||= new Element(),
  createElement: () => new Element(), createElementNS: () => new Element(),
  createTextNode: text => Object.assign(new Element(), {textContent: text}),
  querySelectorAll: () => [], documentElement: new Element(),
};
let nextText = '';
class FileReader {
  readAsText() { this.result = nextText; this.onload(); }
}
const window = {MT_EXAMPLES: [], matchMedia: () => ({matches: false, addEventListener() {}})};
const file = path.join(__dirname, '../src/metric_tree/viewer/app.js');
let code = fs.readFileSync(file, 'utf8');
code = code.replace('  pick(0);', '  window.openFileForTest = openFile; window.stateForTest = state;');
vm.runInNewContext(code, {document, window, FileReader});
const valid = {
  tool: 'metric-tree', product: 'A product', finding: 'A valid result', context: 'Example',
  tree: {name: 'North star', metrics: [{name: 'Input', drivers: [{name: 'Driver', events: [{name: 'event', status: 'missing'}]}]}]},
  plate: {wide: {w: 500, h: 300, items: []}, narrow: {w: 350, h: 600, items: []}},
  summary: {metrics: 1, drivers: 1, leaves: 1, features: 0, unlinked_features: 0, unmeasurable_drivers: 1, measurability: null}, advice: [],
};
nextText = JSON.stringify(valid);
assert.doesNotThrow(() => window.openFileForTest({name: 'valid.json', size: 100}));
const previous = window.stateForTest.report;
assert.equal(document.getElementById('title').children[0]?.textContent || document.getElementById('title').textContent, 'A valid result');
for (const bad of [
  {tool: 'metric-tree', tree: {}, plate: {wide: {items: []}}, summary: {}},
  {...valid, tree: {metrics: [{drivers: [{}]}]}},
  {...valid, plate: {wide: valid.plate.wide}},
  {...valid, advice: [null]},
]) {
  nextText = JSON.stringify(bad);
  assert.doesNotThrow(() => window.openFileForTest({name: 'broken.json', size: 100}));
  assert.strictEqual(window.stateForTest.report, previous);
  assert.equal(document.getElementById('error').hidden, false);
  assert.match(document.getElementById('error').textContent, /valid metric-tree|not written by metric-tree/i);
}
nextText = '{';
assert.doesNotThrow(() => window.openFileForTest({name: 'broken.json', size: 100}));
assert.match(document.getElementById('error').textContent, /not valid JSON/);
console.log('Viewer import validation and last-valid state regression checks passed');
