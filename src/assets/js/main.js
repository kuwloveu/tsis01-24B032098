/* Personal website of Khassanov Ramazan — behaviour.
   1) language switching (kk / ru / en)  2) decrypt animation of headings
   3) hidden "l33t" mode (easter egg)  4) mobile menu  5) scroll effects.
   No external libraries, no network requests, no cookies. */
(function () {
  "use strict";

  var LANGS = ["kk", "ru", "en"];
  var STORAGE_KEY = "lang";
  var root = document.documentElement;
  var dict = window.I18N || {};
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasIO = "IntersectionObserver" in window;

  var currentLang = "en";
  var leet = false;

  root.classList.add("js");

  /* ---------- storage (may be blocked in private mode) ---------- */
  function readSaved() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function save(lang) {
    try { window.localStorage.setItem(STORAGE_KEY, lang); } catch (e) { /* ignore */ }
  }

  function detectLang() {
    var saved = readSaved();
    if (LANGS.indexOf(saved) !== -1) return saved;
    var nav = ((navigator.languages && navigator.languages[0]) || navigator.language || "").toLowerCase();
    if (nav.indexOf("kk") === 0) return "kk";
    if (nav.indexOf("ru") === 0) return "ru";
    return "en";
  }

  /* ---------- text lookup ---------- */
  var hasDict = !!(dict.en); // false if i18n.js failed to load: the English HTML stays as it is

  function t(lang, key) {
    var table = dict[lang] || {};
    if (Object.prototype.hasOwnProperty.call(table, key)) return table[key];
    if (!hasDict) return null;
    if (window.console) console.warn("[i18n] missing key '" + key + "' for '" + lang + "'");
    if (Object.prototype.hasOwnProperty.call(dict.en, key)) return dict.en[key];
    return null; // unknown key: caller keeps the text that is already in the HTML
  }

  var LEET_MAP = { a: "4", e: "3", i: "1", o: "0", s: "5", t: "7", b: "8", g: "6",
                   A: "4", E: "3", I: "1", O: "0", S: "5", T: "7", B: "8", G: "6" };
  function toLeet(str) {
    return str.replace(/[aeiostbgAEIOSTBG]/g, function (c) { return LEET_MAP[c]; });
  }

  // Resolve a key once: `shown` is the visible text (l33t in l33t mode),
  // `name` is always real words (alt, aria-label, meta description). null = keep the HTML.
  function strings(key) {
    var v = t(leet ? "en" : currentLang, key);
    if (v === null) return null;
    return { shown: leet ? toLeet(v) : v, name: v };
  }

  /* ---------- decrypt animation ---------- */
  var GLYPHS = {
    en: "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&*<>/",
    ru: "АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ0123456789#%&*<>/",
    kk: "АӘБВГҒДЕЖЗИКҚЛМНҢОӨПРСТУҰҮФХҺЫІЭЮЯ0123456789#%&*<>/"
  };
  var KEEP = /[\s·.,:;!?()«»“”"'\/—–&-]/;
  var runs = typeof WeakMap === "function" ? new WeakMap() : null;

  function decrypt(el, finalText, glyphLang, duration) {
    if (reduceMotion || !runs || !window.requestAnimationFrame) { el.textContent = finalText; return; }
    var token = {};
    runs.set(el, token);
    var glyphs = GLYPHS[glyphLang] || GLYPHS.en;
    var len = finalText.length;
    var start = null;
    duration = duration || Math.min(500 + len * 25, 1100);

    function frame(ts) {
      if (runs.get(el) !== token) return; // a newer run took over
      if (start === null) start = ts;
      var p = Math.min((ts - start) / duration, 1);
      var revealed = Math.floor(p * len);
      var out = "";
      for (var i = 0; i < len; i++) {
        var c = finalText.charAt(i);
        out += (i < revealed || KEEP.test(c)) ? c : glyphs.charAt((Math.random() * glyphs.length) | 0);
      }
      el.textContent = out;
      if (p < 1) window.requestAnimationFrame(frame);
      else { el.textContent = finalText; runs.delete(el); }
    }
    window.requestAnimationFrame(frame);
  }

  function inViewport(el) {
    var r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < (window.innerHeight || document.documentElement.clientHeight);
  }

  /* ---------- render ---------- */
  function applyTexts(animate) {
    var glyphLang = leet ? "en" : currentLang;
    var nodes = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var s = strings(el.getAttribute("data-i18n"));
      if (!s) continue;
      if (el.hasAttribute("data-decrypt")) {
        // the accessible name of the heading always holds the real text
        var heading = el.closest("h1, h2, h3");
        if (heading) heading.setAttribute("aria-label", s.name);
        if (animate && el.getAttribute("data-seen") === "true" && inViewport(el)) {
          decrypt(el, s.shown, glyphLang);
          continue;
        }
        if (runs) runs.delete(el);
      }
      el.textContent = s.shown;
    }
  }

  // data-i18n-attr="alt:key;aria-label:key2" (always real words)
  function applyAttrs() {
    var nodes = document.querySelectorAll("[data-i18n-attr]");
    for (var i = 0; i < nodes.length; i++) {
      var pairs = nodes[i].getAttribute("data-i18n-attr").split(";");
      for (var j = 0; j < pairs.length; j++) {
        var parts = pairs[j].split(":");
        if (parts.length !== 2) continue;
        var s = strings(parts[1].trim());
        if (s) nodes[i].setAttribute(parts[0].trim(), s.name);
      }
    }
  }

  function applyMeta() {
    var page = root.getAttribute("data-page") === "404" ? "404" : "";
    var title = strings("meta.title" + page);
    var desc = strings("meta.description" + page);
    var meta = document.querySelector('meta[name="description"]');
    if (title) document.title = title.shown; // the tab title is part of the l33t joke
    if (desc && meta) meta.setAttribute("content", desc.name);
    root.setAttribute("lang", leet ? "en" : currentLang);
  }

  function applyState() {
    root.classList.toggle("leet", leet);
    var buttons = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < buttons.length; i++) {
      var active = !leet && buttons[i].getAttribute("data-lang") === currentLang;
      buttons[i].setAttribute("aria-pressed", active ? "true" : "false");
    }
    var badge = document.querySelector(".root-badge");
    if (badge) badge.hidden = !leet;
  }

  function render(animate) {
    applyState();
    if (!hasDict) return; // keep the English HTML and lang="en"
    applyTexts(animate);
    applyAttrs();
    applyMeta();
    updateMenuLabel();
  }

  /* ---------- state: language and l33t mode ---------- */
  var toastTimer = null;
  function toast(msg) {
    var el = document.querySelector(".toast");
    if (!el || !msg) return;
    el.textContent = msg;
    el.classList.add("is-shown");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove("is-shown"); }, 2200);
  }

  function setState(lang, leetOn, animate) {
    var wasLeet = leet;
    currentLang = LANGS.indexOf(lang) !== -1 ? lang : "en";
    leet = leetOn;
    render(animate);
    if (wasLeet !== leet) { // read after the change, so "logged out" is in the new language
      var s = strings(leet ? "toast.on" : "toast.off");
      if (s) toast(s.shown);
    }
  }
  function setLang(lang, animate) { setState(lang, false, animate); }
  function setLeet(on) { if (leet !== on) setState(currentLang, on, true); }

  /* ---------- easter egg: l33t mode ---------- */
  function initEasterEgg() {
    var typed = "";
    document.addEventListener("keydown", function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (!e.key || e.key.length !== 1) return;
      typed = (typed + e.key.toLowerCase()).slice(-4);
      if (typed === "sudo") { typed = ""; setLeet(!leet); }
    });

    var logo = document.querySelector(".logo");
    var taps = 0, tapTimer = null;
    if (logo) {
      logo.addEventListener("click", function () {
        taps++;
        clearTimeout(tapTimer);
        tapTimer = setTimeout(function () { taps = 0; }, 1500);
        if (taps >= 5) { taps = 0; setLeet(!leet); }
      });
    }

    if (window.console && console.info) {
      console.info("%c>_ psst... try typing `sudo` on this page", "color:#5ccfe6;font-family:monospace;font-size:13px");
    }
  }

  /* ---------- mobile menu ---------- */
  var menuBtn = document.querySelector('[data-testid="menu"]');
  var nav = document.getElementById("site-nav");

  function isMenuOpen() {
    return !!menuBtn && menuBtn.getAttribute("aria-expanded") === "true";
  }
  function updateMenuLabel() {
    if (!menuBtn) return;
    var s = strings(isMenuOpen() ? "menu.close" : "menu.open");
    if (s) menuBtn.setAttribute("aria-label", s.name);
  }
  function setMenu(open) {
    if (!menuBtn || !nav) return;
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    nav.classList.toggle("is-open", open);
    updateMenuLabel();
    if (open) {
      // move keyboard focus into the opened menu (the nav comes earlier in the DOM)
      var first = nav.querySelector("a");
      if (first) first.focus();
    }
  }

  function initMenu() {
    if (!menuBtn || !nav) return;
    menuBtn.addEventListener("click", function () { setMenu(!isMenuOpen()); });
    nav.addEventListener("click", function (e) {
      if (e.target.closest && e.target.closest("a")) setMenu(false);
    });
    document.addEventListener("click", function (e) {
      if (isMenuOpen() && !nav.contains(e.target) && !menuBtn.contains(e.target)) setMenu(false);
    });
    var mq = window.matchMedia("(min-width: 1100px)");
    var onChange = function (m) { if (m.matches) setMenu(false); };
    if (mq.addEventListener) mq.addEventListener("change", onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }

  /* ---------- scroll: reveal + first decrypt ---------- */
  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    var heads = document.querySelectorAll("[data-decrypt]");
    var i;
    if (reduceMotion || !hasIO) {
      for (i = 0; i < items.length; i++) items[i].classList.add("is-visible");
      for (i = 0; i < heads.length; i++) heads[i].setAttribute("data-seen", "true");
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });
    for (i = 0; i < items.length; i++) io.observe(items[i]);

    var hio = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        el.setAttribute("data-seen", "true");
        var s = strings(el.getAttribute("data-i18n"));
        if (s) decrypt(el, s.shown, leet ? "en" : currentLang);
        hio.unobserve(el);
      });
    }, { rootMargin: "0px 0px -15% 0px" });
    for (i = 0; i < heads.length; i++) hio.observe(heads[i]);
  }

  /* highlight the nav link of the section in view */
  function initActiveLink() {
    if (!hasIO) return;
    var links = document.querySelectorAll(".nav__link");
    var map = {};
    for (var i = 0; i < links.length; i++) map[links[i].getAttribute("href").slice(1)] = links[i];
    var sections = document.querySelectorAll("main section[id]");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        for (var j = 0; j < links.length; j++) links[j].removeAttribute("aria-current");
        var link = map[entry.target.id];
        if (link) link.setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    for (var k = 0; k < sections.length; k++) io.observe(sections[k]);
  }

  /* progress bar and subtle parallax of the intro grid */
  function initScrollEffects() {
    var bar = document.querySelector(".progress__bar");
    var grid = document.querySelector(".intro__grid-bg");
    var ticking = false;
    function update() {
      ticking = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var y = window.scrollY || window.pageYOffset;
      if (bar) bar.style.transform = "scaleX(" + (max > 0 ? Math.min(y / max, 1) : 0) + ")";
      if (grid && !reduceMotion && y < window.innerHeight * 1.5) {
        grid.style.transform = "translateY(" + (y * 0.25).toFixed(1) + "px)";
      }
    }
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* one Escape handler: close the menu first; only a second Esc leaves l33t mode */
  function initEscape() {
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      if (isMenuOpen()) { setMenu(false); if (menuBtn) menuBtn.focus(); return; }
      if (leet) setLeet(false);
    });
  }

  /* ---------- init ---------- */
  function init() {
    setLang(detectLang(), false);

    var langButtons = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < langButtons.length; i++) {
      langButtons[i].addEventListener("click", function () {
        var lang = this.getAttribute("data-lang");
        setLang(lang, true);
        save(lang);
      });
    }

    initMenu();
    initEscape();
    initReveal();
    initActiveLink();
    initScrollEffects();
    initEasterEgg();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
