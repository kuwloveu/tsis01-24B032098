# Automated browser checks for the site (Playwright, Python).
# Usage: python3 tools/check_site.py https://<site-url>/ <screenshot-dir>
# Local: cd src && python3 -m http.server 8765, then run with http://localhost:8765/
import sys, json, re
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
res = []
def ok(name, cond, info=""):
    res.append((name, bool(cond), info)); print(("PASS" if cond else "FAIL"), name, info)
with sync_playwright() as p:
    b = p.chromium.launch()
    # key parity
    ctx = b.new_context(viewport={"width":1280,"height":800}, locale="en-US")
    pg = ctx.new_page(); errs=[]; pg.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type in ("error","warning") else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
    failed=[]; pg.on("requestfailed", lambda r: failed.append(r.url))
    bad=[]; pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status>=400 else None)
    pg.goto(URL); pg.wait_for_load_state("networkidle")
    keys = pg.evaluate("Object.fromEntries(Object.entries(window.I18N).map(([l,d])=>[l,Object.keys(d).sort()]))")
    ok("same keys in kk/ru/en", keys["kk"]==keys["ru"]==keys["en"], f"{len(keys['en'])} keys")
    used = pg.evaluate("[...document.querySelectorAll('[data-i18n]')].map(e=>e.dataset.i18n).concat([...document.querySelectorAll('[data-i18n-attr]')].flatMap(e=>e.dataset.i18nAttr.split(';').map(x=>x.split(':')[1])))")
    missing=[k for k in used if k not in keys["en"]]
    ok("all used keys exist", not missing, str(missing))
    ok("charset+viewport", pg.evaluate("!!document.querySelector('meta[charset]') && !!document.querySelector('meta[name=viewport]')"))
    secs = pg.evaluate("[...document.querySelectorAll('[data-section]')].map(e=>e.dataset.section)")
    ok("data-section all 8", set(secs)>= {"intro","education","subjects","activities","projects","plans","contact","privacy"}, str(secs))
    ok("images have alt", pg.evaluate("[...document.images].every(i=>i.alt && i.alt.trim())"))
    ok("no http:// assets", pg.evaluate("![...document.querySelectorAll('[src],[href]')].some(e=>(e.getAttribute('src')||e.getAttribute('href')).startsWith('http://'))"))
    for lang in ["kk","ru","en"]:
        pg.click(f'[data-testid="lang-{lang}"]')
        hl = pg.evaluate("document.documentElement.lang")
        title = pg.title()
        name = pg.inner_text("#intro-name")
        ok(f"switch {lang}: html lang", hl==lang, f"{hl} | {title} | {name}")
        pg.screenshot(path=f"{OUT}/desk_{lang}.png", full_page=True)
    pg.reload(); pg.wait_for_load_state("networkidle")
    ok("lang remembered after reload (en)", pg.evaluate("document.documentElement.lang")=="en")
    ok("no console errors", not errs, "; ".join(errs))
    ok("no failed/4xx requests", not failed and not bad, str(failed+bad))
    # mobile
    m = b.new_context(viewport={"width":375,"height":740}, is_mobile=True, has_touch=True, locale="ru-RU")
    mp = m.new_page(); mp.goto(URL); mp.wait_for_load_state("networkidle")
    ok("first visit uses browser lang ru", mp.evaluate("document.documentElement.lang")=="ru")
    sw = mp.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    ok("375 no horizontal scroll", sw[0]<=sw[1], str(sw))
    ok("menu button visible", mp.is_visible('[data-testid="menu"]'))
    ok("lang buttons visible on mobile", all(mp.is_visible(f'[data-testid="lang-{l}"]') for l in ["kk","ru","en"]))
    mp.screenshot(path=f"{OUT}/mob_ru_top.png")
    mp.click('[data-testid="menu"]'); mp.wait_for_timeout(400)
    mp.screenshot(path=f"{OUT}/mob_menu_open.png")
    mp.click('#site-nav a[href="#projects"]'); mp.wait_for_timeout(1200)
    ok("menu closes after link", mp.get_attribute('[data-testid="menu"]','aria-expanded')=="false")
    ok("scrolled to projects", mp.evaluate("Math.abs(document.getElementById('projects').getBoundingClientRect().top) < 120"))
    mp.click('[data-testid="lang-kk"]')
    sw = mp.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    ok("375 kk no horizontal scroll", sw[0]<=sw[1], str(sw))
    mp.screenshot(path=f"{OUT}/mob_kk_full.png", full_page=True)
    # reduced motion
    r = b.new_context(viewport={"width":1280,"height":800}, reduced_motion="reduce"); rp=r.new_page(); rp.goto(URL); rp.wait_for_load_state("networkidle")
    ok("reduced motion: reveal visible without scroll", rp.evaluate("[...document.querySelectorAll('.reveal')].every(e=>getComputedStyle(e).opacity==='1')"))
    # 404 page directly
    e = b.new_context(viewport={"width":375,"height":740}); ep=e.new_page(); ep.goto(URL+"404.html"); ep.wait_for_load_state("networkidle")
    ep.click('[data-testid="lang-kk"]')
    ok("404 kk", ep.evaluate("document.documentElement.lang")=="kk", ep.title())
    b.close()
fails=[r for r in res if not r[1]]
print(f"\n{len(res)-len(fails)}/{len(res)} passed")
