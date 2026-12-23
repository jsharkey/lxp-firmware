// Run a saved EG4 Monitor Center settings page offline and list its controls as JSON.
//
//   node tools/monitor_center_render.js PAGE.html SITE-SCRIPTS OUT.json [SLAVE FW]
//
// PAGE.html is a saved view-source window or the plain page. SITE-SCRIPTS holds the site's js/ and lib/ folders.
// SLAVE and FW (hex, as in ceaa-0709) render the page as if the unit ran that firmware. Only local files are
// served and every other request is refused, so nothing reaches the site. Needs Playwright. The pages and scripts are
// private (lxp-factory/monitor-center); tools/monitor_center.py calls this.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [, , page, scripts, out, slave, fw] = process.argv;

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({serviceWorkers: 'block'});
  let html = fs.readFileSync(page, 'utf8');
  if (html.includes('class="line-content"')) {          // a saved view-source window: one table row per line
    const p = await ctx.newPage();
    await p.setContent(html.replace(/<(script|link|img)\b[^>]*>/gi, ''));
    html = await p.evaluate(() => [...document.querySelectorAll('td.line-content')].map(td => td.textContent.replace(/\n$/, '')).join('\n'));
    await p.close();
  }
  if (slave) {
    const set = (name, v) => { html = html.replace(new RegExp(`(\\b${name} = )\\d+;`), `$1${parseInt(v, 16)};`); };
    set('currentSlaveVersion', slave); set('currentFwVersion', fw);
  }
  const tab = await ctx.newPage(), errors = [];
  tab.on('pageerror', e => errors.push(e.message));
  tab.on('dialog', d => d.dismiss());
  await ctx.route('**/*', r => {
    const q = r.request(), m = new URL(q.url()).pathname.match(/\/WManage\/web\/((?:js|lib)\/.*)$/);
    if (q.isNavigationRequest()) return r.fulfill({contentType: 'text/html; charset=utf-8', body: html});
    const f = m && path.join(scripts, m[1]);
    if (f && fs.existsSync(f)) return r.fulfill({contentType: 'application/javascript; charset=utf-8', body: fs.readFileSync(f)});
    return r.abort();
  });
  await tab.goto('https://offline.invalid/', {waitUntil: 'load'});
  await tab.waitForTimeout(3000);
  const res = await tab.evaluate(() => {
    const kinds = ['holdparam', 'bitparam', 'modelbitparam', 'functionparam'], controls = [];
    for (const e of document.querySelectorAll('[holdParam],[bitParam],[modelBitParam],[functionParam]')) {
      const kind = kinds.find(k => e.getAttribute(k));
      if (!kind) continue;
      const label = (e.closest('.paramSetHolder') || e.parentElement).querySelector('label'), hidden = [];
      for (let n = e; n && n.nodeType == 1; n = n.parentElement)
        if (getComputedStyle(n).display == 'none') hidden.push(String(n.className || n.id || n.tagName));
      controls.push({name: e.getAttribute(kind), kind, label: label ? label.textContent.replace(/\s+/g, ' ').trim() : '',
        min: e.getAttribute('min'), max: e.getAttribute('max'), shown: e.getAttribute('placeholder'), hidden,
        options: e.tagName == 'SELECT' ? [...e.options].map(o => [o.value, o.text]) : null});
    }
    const names = ['currentStandard', 'currentSlaveVersion', 'currentFwVersion', 'currentUsVersion'];
    return {unit: Object.fromEntries(names.map(n => [n, eval(n)])), controls};
  });
  await browser.close();
  if (errors.length) { console.error('page errors:', errors); process.exit(1); }
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
})();
