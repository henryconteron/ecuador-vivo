// Offline smoke test. Does not replace real-browser layout inspection.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = path.resolve(__dirname, '../_local/mazar-research/revision/index.html');
const html = fs.readFileSync(file, 'utf8');
const nodes = {};
const get = id => nodes[id] ||= {
  value: '0', attributes: {}, children: [],
  setAttribute(key, value) { this.attributes[key] = value; },
  getAttribute(key) { return this.attributes[key]; },
  replaceChildren(...children) { this.children = children; this.value = children[0]?.value ?? ''; },
};
get('guides').setAttribute('aria-pressed', 'true');
const guides = [{}, {}];
const context = {
  location: { pathname: '/revision/index.html' },
  document: {
    getElementById: get, createElement: () => ({}),
    querySelectorAll: selector => selector === '.guide' ? guides : [],
  }, URL, console,
};
vm.createContext(context);
for (const match of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(match[1], context);
assert.match(get('left').src, /2025-02-04\.png$/);
assert.match(get('right').src, /2026-08-13\.png$/);
assert.match(get('change').textContent, /nivel (bajó|subió|no cambió)/);
assert.match(get('cloud-note').textContent, /nubes/);
for (let reach = 0; reach < 2; reach++) {
  get('reach').value = String(reach);
  for (let date = 0; date < 4; date++) {
    get('after').value = String(date);
    get('after').onchange();
    for (const id of ['left', 'right']) assert.ok(fs.existsSync(path.resolve(path.dirname(file), get(id).src)));
  }
}
get('before').value = get('after').value;
get('before').onchange();
assert.equal(get('change').textContent, 'Estás viendo la misma fecha');
get('guides').onclick();
assert.ok(guides.every(guide => guide.hidden));
get('appearance').value = 'map';
get('appearance').onchange();
assert.equal(get('map-note').hidden, false);
for (const id of ['left', 'right']) {
  assert.match(get(id).src, /-scl-map\.png$/);
  assert.ok(fs.existsSync(path.resolve(path.dirname(file), get(id).src)));
}
get('guides').onclick();
assert.ok(guides.every(guide => guide.hidden), 'Photo guides must stay hidden on a classified map');
get('appearance').value = 'photo';
get('appearance').onchange();
assert.ok(guides.every(guide => !guide.hidden));
for (let block = 0; block < 2; block++) {
  get('radar-block').value = String(block);
  get('radar-block').onchange();
  for (const option of get('radar-date').children) {
    get('radar-date').value = option.value;
    get('radar-date').onchange();
    for (const id of ['radar-dam', 'radar-upstream']) assert.ok(fs.existsSync(path.resolve(path.dirname(file), get(id).src)));
  }
}
console.log('PASS: optical dates, both reaches, level text, cloud warning, guide toggle and all radar paths.');
