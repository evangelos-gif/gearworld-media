// Real screen recording of gearworldhub.com + one product page + one codes page, UK view, for the "Why Gear World" ad.
// Frames 1000x1400 (CSS 400x560 at DPR 2.5). Never opens /out/ or /go/ (aborted). Read-only.
const { chromium } = require('playwright');
const fs = require('fs');
const DPR = 2.5, VW = 400, VH = 560;
const UA = 'GearWorldQA-bot/1.0 (+read-only check)';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: DPR, isMobile: true, hasTouch: true, userAgent: UA, extraHTTPHeaders: { 'X-GW-QA-Country': 'GB' } });
  const p = await ctx.newPage();
  await p.route(/\/(out|go)\//, r => r.abort());
  await p.route(/gearworldhub\.com\/api\/search\?/, r => { const u = r.request().url(); r.continue({ url: /[?&]country=/.test(u) ? u : u + '&country=GB' }); });
  let scene = null;
  function start(name) { const dir = `rec/${name}`; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); scene = { name, dir, frames: [], taps: [], marks: {}, t0: Date.now(), n: 0 }; }
  async function snap() { const buf = await p.screenshot({ type: 'jpeg', quality: 90 }); const t = (Date.now() - scene.t0) / 1000; const f = `${scene.dir}/f${String(scene.n++).padStart(4, '0')}.jpg`; fs.writeFileSync(f, buf); scene.frames.push({ f, t }); }
  async function hold(ms) { const end = Date.now() + ms; while (Date.now() < end) await snap(); }
  async function box(loc) { const bb = await loc.boundingBox(); return bb ? [bb.x * DPR, bb.y * DPR, (bb.x + bb.width) * DPR, (bb.y + bb.height) * DPR] : null; }
  async function tap(loc, click = true) { const bb = await loc.boundingBox(); scene.taps.push({ t: (Date.now() - scene.t0) / 1000, x: (bb.x + bb.width / 2) * DPR, y: (bb.y + bb.height / 2) * DPR }); if (click) await loc.click(); }
  async function mark(key, loc) { scene.marks[key] = { t: (Date.now() - scene.t0) / 1000, box: await box(loc) }; }
  function end() { fs.writeFileSync(`${scene.dir}/meta.json`, JSON.stringify(scene)); console.log(scene.name, 'frames', scene.frames.length, 'dur', scene.frames.at(-1).t.toFixed(2), 'taps', scene.taps.length, 'marks', Object.keys(scene.marks).join(',')); }
  async function smooth(dy, steps) { for (let i = 0; i < steps; i++) { await p.mouse.wheel(0, dy / steps); await snap(); } }

  // ---------- Hub ----------
  await p.goto('https://gearworldhub.com/', { waitUntil: 'networkidle', timeout: 60000 });
  await p.click('#gwhAnalyticsReject').catch(() => {});
  // The recording machine is outside the UK: hide only the three strips that depend on the server's country
  // (Christmas delivery strip for the US, "We're adding retailers for your country" bar, Mega Stores names for the US).
  // A UK visitor gets no country bar, a UK Christmas strip (closable) and the UK Mega Stores names.
  await p.addStyleTag({ content: '.gwh-xmas,.gwh2-country-bar,.gwh2-mega-wrap{display:none!important}' });
  // e-mail pop-up appears after a scroll: trigger it and close it with its own ×
  await p.evaluate(() => document.querySelector('#gifts').scrollIntoView()); await p.mouse.wheel(0, 300); await p.waitForTimeout(2500);
  await p.click('section.gwh-pop button[aria-label="Close"]', { timeout: 3000 }).catch(() => {});
  await p.waitForTimeout(400);
  const yOf = async re => p.evaluate(src => { const r = new RegExp(src); const x = [...document.querySelectorAll('h1,h2,h3')].find(e => r.test(e.textContent)); return x ? x.getBoundingClientRect().top + window.scrollY : null; }, re.source);

  // 1) hook: the 13 worlds
  let y = await yOf(/CHOOSE A WORLD|Choose a world/);
  await p.evaluate(v => window.scrollTo(0, v - 14), y); await p.waitForTimeout(500);
  start('hook'); await hold(500); await smooth(260, 22); await hold(400); end();

  // 2) gift finder: Tech lover, Up to £50, Bluetooth speaker, Show me ideas
  y = await yOf(/Gift finder/);
  await p.evaluate(v => window.scrollTo(0, v - 20), y); await p.waitForTimeout(500);
  start('gift'); await hold(500);
  const g = p.locator('#gifts');
  await tap(g.getByRole('button', { name: 'Tech lover', exact: true })); await hold(600);
  await tap(g.getByRole('button', { name: 'Up to £50', exact: true })); await hold(600);
  await tap(g.getByRole('button', { name: /speaker/i })); await hold(500);
  const go = p.locator('#gwh2GiftGo'); await go.scrollIntoViewIfNeeded(); await hold(200);
  await tap(go); await hold(1400);
  await smooth(300, 10); await hold(700); end();

  // 3) search: mic + camera, type, results
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(500);
  start('search'); await hold(400);
  await mark('mic', p.locator('button.gw-voice-v2-button').first());
  await mark('cam', p.locator('button.gw-photo-v1-button').first());
  await mark('input', p.locator('#hubSearchInput'));
  await hold(900);
  await tap(p.locator('#hubSearchInput'));
  for (const ch of 'sony headphones') { await p.keyboard.type(ch); await snap(); }
  await hold(250);
  await tap(p.locator('button.gwh2-go').first()); await hold(1300);
  await smooth(330, 10); await hold(400);
  await mark('checked', p.getByText(/Price checked/).first());
  await hold(700); end();

  // 4) languages: 12 in the menu
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(400);
  const opts = await p.$$eval('#gwhLanguage option', o => o.map(x => x.value + ':' + x.textContent.trim()));
  console.log('LANG OPTIONS', opts.length, opts.join(' | '));
  start('lang'); await hold(500);
  const sel = p.locator('#gwhLanguage');
  for (const v of ['pl-PL', 'ro-RO', 'el-GR', 'pt-PT', 'de-DE']) {
    await tap(sel, false); await sel.selectOption(v); await p.waitForTimeout(150); await hold(520);
  }
  console.log('URL after languages', p.url());
  end();

  // ---------- product page (TGW, UK view) ----------
  await p.goto('https://technologygearworld.com/product/sony-wh-ch730-wireless-headphones-pink-433274/', { waitUntil: 'networkidle', timeout: 60000 });
  for (const s of ['button:has-text("Reject")', 'button:has-text("Decline")']) await p.click(s, { timeout: 800 }).catch(() => {});
  await p.waitForTimeout(500);
  start('product'); await hold(500);
  const name = p.getByRole('heading', { name: /WH-CH730/ }).first();
  const yy = await name.evaluate(e => e.getBoundingClientRect().top + window.scrollY);
  await smooth(yy - 24, 14); await hold(300);
  await mark('checked', p.getByText('Price checked', { exact: true }).first());
  await mark('checkedDate', p.getByText(/^\s*\d{1,2} \w{3} 2026\s*$/).first());
  await mark('sold', p.getByText(/not by Gear World/).first());
  await mark('viewat', p.getByRole('link', { name: /View at Joybuy/ }).first());
  await mark('buyon', p.getByText(/You buy on the Joybuy website/).first());
  await hold(3600); end();

  // ---------- codes page (HGW, UK view) ----------
  await p.goto('https://homegearworld.com/discount-codes/', { waitUntil: 'networkidle', timeout: 60000 });
  await p.waitForTimeout(500);
  await p.click('button:has-text("Reject")', { timeout: 3000 }).catch(() => console.log('no reject button'));
  await p.waitForTimeout(500);
  const hy = await p.getByRole('link', { name: 'Ecovacs UK', exact: true }).first().evaluate(e => e.getBoundingClientRect().top + window.scrollY);
  await p.evaluate(v => window.scrollTo(0, v - 16), hy); await p.waitForTimeout(500);
  start('codes');
  await mark('head', p.getByRole('link', { name: 'Ecovacs UK', exact: true }).first());
  await mark('code', p.getByText('ROBOT5', { exact: true }).first());
  await mark('what', p.getByText(/% off/).first());
  await mark('valid', p.getByText(/Valid until 31 Dec 2026/).first());
  await mark('view', p.getByRole('link', { name: /View at Ecovacs UK/ }).first());
  await hold(1500); end();
  await b.close();
})();
