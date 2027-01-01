// node check.cjs <playwright> check <address> <page folder>        FAIL = fix it before the user sees the page
// node check.cjs <playwright> shot <address> <file.jpg> phone|desk [selector]
const [, , pw, job, url, out, size, el] = process.argv, { chromium } = require(pw)
const MAX_WORDS = 600, MAX_BLOCK = 32, wait = ms => new Promise(r => setTimeout(r, ms))

// A clean picture: no analytics, nothing sent, pictures that load on scroll are loaded, back at the top.
async function shot() {
  const b = await chromium.launch(), phone = size !== 'desk'
  const c = await b.newContext({ viewport: phone ? { width: 390, height: 664 } : { width: 1280, height: 800 }, deviceScaleFactor: phone ? 2 : 1.5, isMobile: phone, hasTouch: phone, colorScheme: 'light', serviceWorkers: 'block' })
  await c.route('**/*', r => { const q = r.request(); return q.method() !== 'GET' || /posthog|\/ingest\/|\/cdn-cgi\/|google-analytics|googletagmanager|plausible|segment\.|clarity\.ms|sentry|facebook\.net/.test(q.url()) ? r.abort() : r.continue() })
  const p = await c.newPage(); await p.goto(url, { waitUntil: 'load', timeout: 60000 }); await p.evaluate(() => document.fonts.ready)
  await p.evaluate(async () => { for (let y = 0; y < Math.min(document.documentElement.scrollHeight, 30000); y += innerHeight) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)) } scrollTo(0, 0) }); await wait(1500)
  const o = { path: out, type: 'jpeg', quality: 86 }; el ? await p.locator(el).first().screenshot(o) : await p.screenshot(o); await b.close(); console.log(out)
}

const look = MAX => {
  const main = document.querySelector('main'), all = s => [...document.querySelectorAll(s)], n = s => all(s).length, count = t => t.split(/\s+/).filter(x => /\w/.test(x)).length, seen = e => e.offsetParent
  const inline = e => /^(inline|contents)/.test(getComputedStyle(e).display), leaf = e => count(e.innerText) && [...e.children].every(k => inline(k) || !k.innerText)
  return {
    words: count(main.innerText), pictures: n('main img,main video'), icons: n('main svg.i'), buttons: n('main .btn'), dropdowns: n('main details'), sections: n('main section'),
    screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(1), wide: document.documentElement.scrollWidth - innerWidth, open: n('main details[open]'),
    long: all('main *').filter(e => seen(e) && !e.closest('details') && leaf(e) && count(e.innerText) > MAX).map(e => e.innerText.trim()),
    dead: all('img').filter(i => !i.closest('dialog') && !i.naturalWidth).map(i => i.getAttribute('src') || 'a picture with no file'),
    noalt: all('main img,main video').filter(i => !(i.hasAttribute('alt') || i.getAttribute('aria-label')) || (i.closest('.shot') && !(i.alt || i.getAttribute('aria-label')))).length,
    lost: [...all('a[href^="#"]').map(a => a.getAttribute('href')), ...all('[data-copy^="#"]').map(b => b.dataset.copy)].filter(h => h.length < 2 || !document.querySelector(h)),
    small: all('main button,main a.btn').filter(e => { const h = e.getBoundingClientRect().height; return h && !e.matches('.tick') && h < 38 }).length,
    cut: all('h1,h2,h3,.fact b,.btn').filter(e => seen(e) && e.scrollWidth > e.clientWidth + 2).map(e => e.innerText.slice(0, 40)),
  }
}

async function check() {
  const b = await chromium.launch(), bad = [], note = []
  for (const [n, width, height] of [['desk', 1280, 800], ['phone', 390, 780], ['small', 360, 640]]) {
    const c = await b.newContext({ viewport: { width, height }, deviceScaleFactor: n === 'desk' ? 1 : 2, hasTouch: n !== 'desk', isMobile: n !== 'desk', permissions: ['clipboard-read', 'clipboard-write'] })
    const p = await c.newPage(), fail = t => bad.push(n + ': ' + t), full = s => p.screenshot({ path: `${out}/check-${s}.png`, fullPage: true })
    p.on('pageerror', e => fail('script error: ' + e.message.slice(0, 120)))
    p.on('response', r => { if (r.status() >= 400 && !/favicon/.test(r.url())) fail(r.status() + ' ' + r.url().slice(0, 100)) })
    const html = await (await p.goto(url, { waitUntil: 'load' })).text(); await p.evaluate(() => { document.querySelectorAll('img').forEach(i => { i.loading = 'eager' }); return document.fonts.ready }); await wait(600)
    const { words, pictures, icons, buttons, dropdowns, sections, screens, ...r } = await p.evaluate(look, MAX_BLOCK)
    console.log(n, JSON.stringify({ words, pictures, icons, buttons, dropdowns, sections, screens }))
    if (n === 'desk') { const left = html.replace(/<!--[\s\S]*?-->/g, '').match(/\[\[[^\]]*\]\]/g); if (left) fail('starter words are still there: ' + [...new Set(left)].slice(0, 6).join(' ')) }
    if (words > MAX_WORDS) fail(`${words} words before any dropdown is opened, the most is ${MAX_WORDS}. Move the extras into a dropdown.`)
    r.long.forEach(t => fail(`a block over ${MAX_BLOCK} words: "${t.slice(0, 60)}..."`))
    r.dead.forEach(s => fail('picture does not load: ' + s)); r.cut.forEach(t => fail(`words cut or spilling: "${t}"`)); r.lost.forEach(h => fail('a link or copy button points at nothing: ' + h))
    if (r.wide > 0) fail(`the page is ${r.wide} px too wide`)
    if (r.noalt) fail(r.noalt + ' pictures with no words for a screen reader (alt="" is fine only for decoration)')
    if (r.open) fail(r.open + ' dropdowns start open')
    if (!pictures) fail('no picture'); if (!icons) fail('no icon'); if (!buttons) fail('no button')
    if (!dropdowns) note.push(n + ': no dropdown'); if (sections > 5) note.push(`${n}: ${sections} sections, 5 is plenty`); if (r.small) note.push(`${n}: ${r.small} buttons under 38 px high`)
    await full(n)
    // press everything, dropdowns still closed, as the user finds them
    for (const x of await p.locator('[data-copy]').all()) {
      await p.evaluate(() => navigator.clipboard.writeText('')); const was = await x.innerText(); await x.click(); await x.click(); await wait(100)
      if (!(await p.evaluate(() => navigator.clipboard.readText())).trim()) fail(`"${was}" copies nothing`); await wait(1900); if (await x.innerText() !== was) fail(`"${was}" does not get its label back`)
    }
    for (const x of await p.locator('.tick').all()) { const v = await x.getAttribute('aria-pressed'); await x.click(); if (await x.getAttribute('aria-pressed') === v) fail('a tick does not work'); await x.click() }
    const flips = await p.locator('[data-flip]').all()
    for (const x of flips) { await x.locator('.flip button').first().click(); if (await x.getAttribute('data-show') !== 'was') fail('a before switch does not work') }
    const pic = p.locator('button.shot').first(); if (await pic.count()) { await pic.click(); if (!await p.locator('dialog[open]').count()) fail('a picture does not open bigger'); await p.keyboard.press('Escape'); await wait(100) }
    if (n !== 'small') {
      if (n === 'desk' && flips.length) { await wait(300); await full('desk-before') }
      if (n === 'phone' && await p.locator('.cards').count()) { await p.addStyleTag({ content: '.cards{display:grid!important;grid-template-columns:1fr 1fr!important}' }); await p.locator('.cards').first().screenshot({ path: `${out}/check-phone-cards.png` }) }
    }
    await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true })); await wait(350)
    if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) fail('too wide when the dropdowns are open')
    if (n !== 'small') await full(n + '-open'); await c.close()
  }
  await b.close(); note.forEach(x => console.log('note', x)); bad.forEach(x => console.log('FAIL', x))
  console.log(bad.length ? bad.length + ' to fix' : 'PASS', '| now look at the check-*.png files in', out); process.exit(bad.length ? 1 : 0)
}
(job === 'shot' ? shot() : check()).catch(e => { console.log('FAIL', e.message.slice(0, 400)); process.exit(1) })
