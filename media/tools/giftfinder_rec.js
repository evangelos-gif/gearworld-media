const { chromium } = require('playwright');
const fs = require('fs');
// Options (all optional; without them it records the original Her / Up to £50 / Perfume run):
// GF_WHO, GF_BUDGET, GF_IDEA = gift finder buttons; GF_COUNTRY = e.g. GB, added to /api/search so the results are that
// country's view; GF_PICK = part of a product link to scroll to and mark (never clicked); GF_OUT = output folder (default rec).
const WHO = process.env.GF_WHO || 'Her', BUDGET = process.env.GF_BUDGET || 'Up to £50', IDEA = process.env.GF_IDEA || 'Perfume';
const COUNTRY = process.env.GF_COUNTRY || '', PICK = process.env.GF_PICK || '', OUT = process.env.GF_OUT || 'rec';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' });
  const p = await ctx.newPage();
  await p.route(/\/(out|go)\//, r => r.abort());
  if (COUNTRY) await p.route(/\/api\/search\?/, r => { const u = r.request().url(); r.continue({ url: /[?&]country=/.test(u) ? u : u + '&country=' + COUNTRY }); });
  await p.goto('https://gearworldhub.com/', { waitUntil: 'networkidle', timeout: 60000 });
  await p.click('#gwhAnalyticsReject').catch(() => {});
  // The e-mail sign-up pop-up shows after a scroll and would cover the results: close it with its own × first.
  await p.evaluate(() => document.querySelector('#gifts').scrollIntoView()); await p.mouse.wheel(0, 300); await p.waitForTimeout(2500);
  await p.click('section.gwh-pop button[aria-label="Close"]', { timeout: 3000 }).catch(() => {});
  await p.waitForTimeout(400);
  const h = await p.evaluate(() => { const x = [...document.querySelectorAll('h1,h2,h3')].find(e => /Gift finder/.test(e.textContent)); return x.getBoundingClientRect().top + window.scrollY; });
  await p.evaluate(y => window.scrollTo(0, y - 40), h);
  await p.waitForTimeout(600);
  const frames = []; const taps = []; const t0 = Date.now(); let n = 0;
  async function snap() { const buf = await p.screenshot({ type: 'jpeg', quality: 88 }); const t = (Date.now() - t0) / 1000; const f = `${OUT}/f${String(n++).padStart(4, '0')}.jpg`; fs.writeFileSync(f, buf); frames.push({ f, t }); }
  async function hold(ms) { const end = Date.now() + ms; while (Date.now() < end) await snap(); }
  async function tap(loc) { const bb = await loc.boundingBox(); taps.push({ t: (Date.now() - t0) / 1000, x: (bb.x + bb.width / 2) * 2.5, y: (bb.y + bb.height / 2) * 2.5 }); await loc.click(); }
  await hold(700);
  const g = p.locator('#gifts');
  await tap(g.getByRole('button', { name: WHO, exact: true })); await hold(800);
  await tap(g.getByRole('button', { name: BUDGET, exact: true })); await hold(700);
  if (IDEA !== '-') { await tap(g.getByRole('button', { name: IDEA, exact: true })); await hold(700); }
  await tap(p.locator('#gwh2GiftGo')); await hold(1500);
  if (PICK) {
    const card = g.locator(`a[href*="${PICK}"]`).first();
    for (let i = 0; i < 40; i++) {
      const bb = await card.boundingBox(); if (!bb) break;
      if (bb.y + bb.height / 2 < 768 * 0.55) break;
      await p.mouse.wheel(0, 70); await snap();
    }
    await hold(300);
    const bb = await card.boundingBox();
    if (bb) taps.push({ t: (Date.now() - t0) / 1000, x: (bb.x + bb.width / 2) * 2.5, y: (bb.y + bb.height / 2) * 2.5, mark: true });
    await hold(1300);
  } else {
    for (let i = 0; i < 14; i++) { await p.mouse.wheel(0, 70); await snap(); }
    await hold(900);
  }
  fs.writeFileSync(`${OUT}/meta.json`, JSON.stringify({ frames, taps }));
  console.log('frames', frames.length, 'dur', frames[frames.length - 1].t, 'taps', JSON.stringify(taps));
  await b.close();
})();
