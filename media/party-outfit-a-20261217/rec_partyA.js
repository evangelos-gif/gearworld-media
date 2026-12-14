// Real screen recording, UK view, of the 2 product pages for "Party outfit A". Read-only. Never opens /out/ or /go/.
const { chromium } = require('playwright');
const fs = require('fs');
const DPR = 2.5, VW = 400, VH = 560;
const UA = 'GearWorldQA-bot/1.0 (+read-only check)';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: DPR, isMobile: true, hasTouch: true, userAgent: UA, extraHTTPHeaders: { 'X-GW-QA-Country': 'GB' } });
  const p = await ctx.newPage();
  await p.route(/\/(out|go)\//, r => r.abort());
  let scene = null;
  function start(name) { const dir = `rec/${name}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); scene = { name, dir, frames: [], marks: {}, t0: Date.now(), n: 0 }; }
  async function snap() { const buf = await p.screenshot({ type: 'jpeg', quality: 90 }); const t = (Date.now() - scene.t0) / 1000; const f = `${scene.dir}/f${String(scene.n++).padStart(4, '0')}.jpg`; fs.writeFileSync(f, buf); scene.frames.push({ f, t }); }
  async function hold(ms) { const end = Date.now() + ms; while (Date.now() < end) await snap(); }
  async function box(loc) { const bb = await loc.boundingBox(); return bb ? [bb.x * DPR, bb.y * DPR, (bb.x + bb.width) * DPR, (bb.y + bb.height) * DPR] : null; }
  async function mark(key, loc) { try { scene.marks[key] = { t: (Date.now() - scene.t0) / 1000, box: await box(loc) }; } catch (e) { console.log('mark fail', key); } }
  function end() { fs.writeFileSync(`${scene.dir}/meta.json`, JSON.stringify(scene)); console.log(scene.name, 'frames', scene.frames.length, 'dur', scene.frames.at(-1).t.toFixed(2), 'marks', Object.keys(scene.marks).join(',')); }
  async function smooth(dy, steps) { for (let i = 0; i < steps; i++) { await p.mouse.wheel(0, dy / steps); await snap(); } }
  for (const [name, url, re] of [['blazer', 'https://mensgearworld.com/product/cavani-rosa-navy-velvet-blazer-55735/', /Cavani Rosa/], ['dress', 'https://womensgearworld.com/product/part-two-eyvora-velvet-dress-24964/', /Eyvora/]]) {
    await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
    for (const s of ['button:has-text("Reject")', 'button:has-text("Decline")', '#gwhAnalyticsReject']) await p.click(s, { timeout: 800 }).catch(() => {});
    await p.waitForTimeout(600);
    await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(300);
    start(name); await hold(500);
    const h = p.getByRole('heading', { name: re }).first();
    const yy = await h.evaluate(e => e.getBoundingClientRect().top + window.scrollY);
    await smooth(Math.max(0, yy - 24), 14); await hold(300);
    await mark('price', p.getByText(/£\d+\.\d\d/).first());
    await mark('checked', p.getByText('Price checked', { exact: true }).first());
    await mark('sold', p.getByText(/not by Gear World/).first());
    await mark('delivers', p.getByText(/delivers to United Kingdom/).first());
    await hold(3800); end();
  }
  await b.close();
})();
