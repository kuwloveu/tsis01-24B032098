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
    for _ in range(5): mp.click('.logo')
    mp.wait_for_timeout(1200)
    ok("5 taps on logo enable l33t (mobile)", mp.evaluate("document.documentElement.classList.contains('leet')"))
    mp.click('[data-testid="lang-kk"]')
    sw = mp.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    ok("375 kk no horizontal scroll", sw[0]<=sw[1], str(sw))
    mp.screenshot(path=f"{OUT}/mob_kk_full.png", full_page=True)
    # decrypt headings settle to the real text, aria-label holds it
    d = b.new_context(viewport={"width":1280,"height":800}, locale="en-US"); dp=d.new_page(); derrs=[]; dp.on("console", lambda m: derrs.append(m.text) if m.type in ("error","warning") else None); dp.on("pageerror", lambda e: derrs.append(str(e))); dp.goto(URL); dp.wait_for_load_state("networkidle")
    dp.click('[data-testid="lang-ru"]')
    dp.evaluate("document.getElementById('projects').scrollIntoView()"); dp.wait_for_timeout(1800)
    pt = dp.evaluate("[document.querySelector('#projects-title [data-decrypt]').textContent, document.getElementById('projects-title').getAttribute('aria-label'), window.I18N.ru['projects.title']]")
    ok("decrypt settles to ru title + aria-label", pt[0]==pt[2] and pt[1]==pt[2], str(pt))
    dp.click('[data-testid="lang-kk"]'); dp.wait_for_timeout(1500)
    pt = dp.evaluate("[document.querySelector('#projects-title [data-decrypt]').textContent, window.I18N.kk['projects.title']]")
    ok("decrypt re-runs on lang switch (kk)", pt[0]==pt[1], str(pt))
    # easter egg
    dp.keyboard.type("sudo"); dp.wait_for_timeout(1500)
    st = dp.evaluate("[document.documentElement.lang, document.documentElement.classList.contains('leet'), !document.querySelector('.root-badge').hidden, document.querySelector('#projects-title [data-decrypt]').textContent]")
    ok("sudo enables l33t mode", st[0]=="en" and st[1] and st[2] and st[3]=="Pr0j3c75 & 5k1ll5", str(st))
    dp.keyboard.press("Escape"); dp.wait_for_timeout(1500)
    st = dp.evaluate("[document.documentElement.lang, document.documentElement.classList.contains('leet'), document.querySelector('#projects-title [data-decrypt]').textContent]")
    ok("Esc leaves l33t mode back to kk", st[0]=="kk" and not st[1] and st[2]==dp.evaluate("window.I18N.kk['projects.title']"), str(st))
    dp.keyboard.type("sudo"); dp.wait_for_timeout(300); dp.click('[data-testid="lang-en"]'); dp.wait_for_timeout(1500)
    ok("lang button leaves l33t mode", dp.evaluate("document.documentElement.lang")=="en" and not dp.evaluate("document.documentElement.classList.contains('leet')"))
    ok("no console errors (decrypt/leet)", not derrs, str(derrs))
    # review fixes R-01 / R-02 / R-03 (mobile keyboard focus, single Esc, accessible names)
    k = b.new_context(viewport={"width":375,"height":740}); kp=k.new_page(); kp.goto(URL); kp.wait_for_load_state("networkidle")
    kp.focus('[data-testid="menu"]'); kp.keyboard.press("Enter"); kp.wait_for_timeout(300)
    ok("R-01 opening menu moves focus to first link", kp.evaluate("document.activeElement.classList.contains('nav__link')"))
    kp.keyboard.type("sudo"); kp.wait_for_timeout(300)
    if kp.get_attribute('[data-testid="menu"]','aria-expanded') != "true":
        kp.click('[data-testid="menu"]'); kp.wait_for_timeout(300)
    kp.keyboard.press("Escape"); kp.wait_for_timeout(300)
    st = kp.evaluate("[document.querySelector('[data-testid=menu]').getAttribute('aria-expanded'), document.documentElement.classList.contains('leet')]")
    ok("R-02 first Esc closes menu only, l33t stays", st[0]=="false" and st[1], str(st))
    kp.keyboard.press("Escape"); kp.wait_for_timeout(300)
    ok("R-02 second Esc leaves l33t", not kp.evaluate("document.documentElement.classList.contains('leet')"))
    ok("R-03 lang button names contain visible text", kp.evaluate("[...document.querySelectorAll('[data-lang]')].every(b=>b.getAttribute('aria-label').startsWith(b.textContent.trim()))"))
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
