/* Personal website of Khassanov Ramazan — behaviour.
   1) language switching (kk / ru / en)  2) mobile menu  3) scroll effects.
   No external libraries, no network requests, no cookies. */
(function () {
  "use strict";

  var LANGS = ["kk", "ru", "en"];
  var STORAGE_KEY = "lang";
  var root = document.documentElement;
  var dict = window.I18N || {};
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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
    var nav = (navigator.languages && navigator.languages[0]) || navigator.language || "";
    nav = nav.toLowerCase();
    if (nav.indexOf("kk") === 0) return "kk";
    if (nav.indexOf("ru") === 0) return "ru";
    return "en";
  }

  /* ---------- translation ---------- */
  function t(lang, key) {
    var table = dict[lang] || {};
    if (Object.prototype.hasOwnProperty.call(table, key)) return table[key];
    if (window.console) console.warn("[i18n] missing key '" + key + "' for '" + lang + "'");
    return (dict.en && dict.en[key]) || "";
  }

  function applyLang(lang) {
    if (LANGS.indexOf(lang) === -1) lang = "en";
    var i, el;

    var textNodes = document.querySelectorAll("[data-i18n]");
    for (i = 0; i < textNodes.length; i++) {
      el = textNodes[i];
      el.textContent = t(lang, el.getAttribute("data-i18n"));
    }

    // data-i18n-attr="alt:key;aria-label:key2"
    var attrNodes = document.querySelectorAll("[data-i18n-attr]");
    for (i = 0; i < attrNodes.length; i++) {
      el = attrNodes[i];
      var pairs = el.getAttribute("data-i18n-attr").split(";");
      for (var j = 0; j < pairs.length; j++) {
        var parts = pairs[j].split(":");
        if (parts.length === 2) el.setAttribute(parts[0].trim(), t(lang, parts[1].trim()));
      }
    }

    root.setAttribute("lang", lang);
    var page = root.getAttribute("data-page") === "404" ? "404" : "";
    document.title = t(lang, "meta.title" + page);
    var desc = document.querySelector('meta[name="description"]');
    if (desc) desc.setAttribute("content", t(lang, "meta.description" + page));

    var buttons = document.querySelectorAll("[data-lang]");
    for (i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute("aria-pressed", buttons[i].getAttribute("data-lang") === lang ? "true" : "false");
    }

    currentLang = lang;
    updateMenuLabel();
  }

  var currentLang = detectLang();

  /* ---------- mobile menu ---------- */
  var menuBtn = document.querySelector('[data-testid="menu"]');
  var nav = document.getElementById("site-nav");

  function isMenuOpen() {
    return menuBtn && menuBtn.getAttribute("aria-expanded") === "true";
  }
  function updateMenuLabel() {
    if (!menuBtn) return;
    menuBtn.setAttribute("aria-label", t(currentLang || "en", isMenuOpen() ? "menu.close" : "menu.open"));
  }
  function setMenu(open) {
    if (!menuBtn || !nav) return;
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    nav.classList.toggle("is-open", open);
    updateMenuLabel();
  }

  /* ---------- init ---------- */
  function init() {
    applyLang(currentLang);

    var langButtons = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < langButtons.length; i++) {
      langButtons[i].addEventListener("click", function () {
        var lang = this.getAttribute("data-lang");
        applyLang(lang);
        save(lang);
      });
    }

    if (menuBtn && nav) {
      menuBtn.addEventListener("click", function () { setMenu(!isMenuOpen()); });
      nav.addEventListener("click", function (e) {
        if (e.target.closest && e.target.closest("a")) setMenu(false);
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && isMenuOpen()) { setMenu(false); menuBtn.focus(); }
      });
      document.addEventListener("click", function (e) {
        if (isMenuOpen() && !nav.contains(e.target) && !menuBtn.contains(e.target)) setMenu(false);
      });
      window.matchMedia("(min-width: 1100px)").addEventListener("change", function (mq) {
        if (mq.matches) setMenu(false);
      });
    }

    initReveal();
    initActiveLink();
    initScrollEffects();
  }

  /* reveal sections on scroll */
  function initReveal() {
    var items = document.querySelectorAll(".reveal");
    if (reduceMotion || !("IntersectionObserver" in window)) {
      for (var i = 0; i < items.length; i++) items[i].classList.add("is-visible");
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });
    for (var k = 0; k < items.length; k++) io.observe(items[k]);
  }

  /* highlight the nav link of the section in view */
  function initActiveLink() {
    if (!("IntersectionObserver" in window)) return;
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

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
