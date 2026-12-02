// Real-time screencast (2x) of a cast on the Pond. Retries until all three STOPs land in their zones.
// node realrec.js <outdir>   → outdir/fr/*.jpg + outdir/info.json {times, ev}
const { chromium } = require('playwright');
const fs = require('fs');
const seed = JSON.parse(fs.readFileSync(__dirname + '/seed.json', 'utf8'));
seed['pritters_area_stamps'] = '["swamp","geyser","oasis","lake"]';
const out = process.argv[2] || 'realrec';
const URL = process.env.GAME_URL || 'http://localhost:8767/';
const ZONES = [0.07, 0.93, 0.5];
let LEADS = (process.env.LEADS || '0.03,0.03,0.03').split(',').map(Number);
async function attempt(b) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await ctx.addInitScript((s) => { if (!localStorage.getItem('__seeded')) { for (const [k, v] of Object.entries(s)) localStorage.setItem(k, v); localStorage.setItem('__seeded', '1'); } }, seed);
  await ctx.route(/timbukalso\.com|apple\.com|googlesyndication|doubleclick/, (r) => r.fulfill({ status: 200, headers: { date: new Date().toUTCString() }, body: '' }));
  // Hide the game's stop feedback words (NICE!, PERFECT!, Miss) so the clip is just the cast (Nick, Dec 2)
  await ctx.addInitScript(() => {
    const hide = () => document.querySelectorAll('div').forEach((d) => { if (d.childElementCount === 0 && /^(nice|perfect|good|great|miss|okay)!?$/i.test((d.textContent || '').trim())) { let p = d; for (let i = 0; i < 3 && p; i++) { p.style.opacity = '0'; p = p.parentElement && p.parentElement.childElementCount === 1 ? p.parentElement : null; } } });
    new MutationObserver(hide).observe(document, { subtree: true, childList: true, characterData: true });
  });
  const page = await ctx.newPage();
  await page.goto(URL, { waitUntil: 'networkidle' });
  await page.waitForTimeout(2500);
  const t = page.getByText('TAP TO START'); if (await t.count()) { await t.first().click(); await page.waitForTimeout(2500); }
  for (let pass = 0; pass < 2; pass++) for (const x of ['Maybe later', 'Thanks, Harry', "Let's fish", 'Got it', 'Keep fishing here', 'Close']) { const l = page.getByText(x, { exact: false }); if (await l.count()) { await l.first().click().catch(() => {}); await page.waitForTimeout(500); } }
  await page.waitForTimeout(1500);
  fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out + '/fr', { recursive: true });
  const cdp = await ctx.newCDPSession(page);
  const times = []; let n = 0;
  cdp.on('Page.screencastFrame', (f) => { fs.writeFileSync(`${out}/fr/${String(n++).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); times.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await page.waitForTimeout(300);
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 780, maxHeight: 1688 });
  await page.waitForTimeout(1200);
  const now = () => Date.now() / 1000;
  const ev = {};
  const bb = await page.getByLabel('Cast').boundingBox();
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  await page.mouse.move(cx, cy);
  // marker progress, read in the page so polling is cheap
  await page.evaluate(() => { window.__mk = () => { const m = [...document.querySelectorAll('div')].find((d) => /^translateX\([^)]*\)$/.test(d.style.transform.trim()) && d.offsetWidth > 0 && d.offsetWidth <= 14 && d.parentElement && d.parentElement.clientWidth > 200); if (!m) return -1; return (parseFloat(m.style.transform.match(/translateX\((-?[\d.]+)px/)[1]) + 1.5) / m.parentElement.clientWidth; }; });
  ev.cast = now(); await page.mouse.down(); await page.mouse.up();
  for (let st = 0; st < 3; st++) {
    const target = ZONES[st] - LEADS[st];
    // in-page wait: resolve on the first animation frame where the marker is moving right and has reached the target
    await page.evaluate((target) => new Promise((res) => { let prev = -1; const tick = () => { const p = window.__mk(); if (p >= 0 && prev >= 0 && p >= prev && p >= target && p < target + 0.2) return res(p); prev = p; requestAnimationFrame(tick); }; requestAnimationFrame(tick); }), target);
    ev['stop' + st] = now(); await page.mouse.down(); await page.waitForTimeout(40); await page.mouse.up();
    await page.waitForTimeout(60);
  }
  const stopped = await page.evaluate(() => [...document.querySelectorAll('div')].filter((d) => /%$/.test(d.style.left) && d.offsetWidth <= 14 && d.offsetHeight > 20).map((d) => parseFloat(d.style.left) / 100));
  await page.waitForTimeout(3800);
  await cdp.send('Page.stopScreencast');
  await ctx.close();
  // first three are the zone markers, the rest are our stops
  const stops = stopped.slice(3);
  return { times, ev, stops };
}
(async () => {
  const b = await chromium.launch();
  let best;
  for (let i = 0; i < 6; i++) {
    const r = await attempt(b);
    const errs = r.stops.map((s, k) => s - ZONES[k]);
    console.log('attempt', i, 'stops', r.stops.map((s) => s.toFixed(3)).join(' '), 'leads', LEADS.join(','));
    best = r;
    if (r.stops.length === 3 && errs.every((e) => Math.abs(e) <= 0.012)) break;
    LEADS = LEADS.map((l, k) => (errs[k] == null ? l : l + errs[k]));
  }
  fs.writeFileSync(`${out}/info.json`, JSON.stringify(best));
  await b.close();
})();
