# Agent instructions

Instructions for any AI coding agent working in this repository.

## Scope

- Personal website of Khassanov Ramazan for TSIS #01 (Software Engineering, KBTU).
- Only `src/` is deployed. Documentation is in `docs/`, AI records in `ai/`.
- Read before changing anything: `docs/01_requirements.md`, `docs/requirements.csv`, `docs/02_content_privacy.md`, `docs/03_design.md`.
- Do not add content that is not listed in `docs/02_content_privacy.md`. Never invent achievements, ranks, grades, dates or numbers.

## Commands

```bash
cd src && python3 -m http.server 8765          # local preview
python3 tools/check_site.py http://localhost:8765/ /tmp/shots   # automated checks, must end with all passed
```

## Conventions

- Plain HTML, CSS and JavaScript. No frameworks, build tools, CDNs or external scripts; all assets are relative paths in `src/assets/`.
- All visible text goes into `src/assets/js/i18n.js` under the same key in `kk`, `ru` and `en`. The English text is also written in `index.html` as the no-JavaScript fallback and must stay identical to `I18N.en`.
- Mark translatable elements with `data-i18n="key"`; attributes with `data-i18n-attr="attr:key;attr2:key2"`.
- Keep the markers required by the automated grader: `data-testid="lang-kk|lang-ru|lang-en"`, `data-testid="menu"`, `data-section="intro|education|subjects|activities|projects|plans|contact|privacy"`.
- No inline `style` attributes or inline scripts (Content-Security-Policy in `.htaccess` blocks them).
- Animations only with `transform` / `opacity`, and every animation must be disabled under `prefers-reduced-motion: reduce`. The one exception is the short terminal typing effect in the intro (`clip-path`, 0.5 s per line, on page load only). Looping motion must stop within 5 s (WCAG 2.2.2).
- Translations: visible text may be stylised (l33t mode), but `alt`, `aria-label` and the meta description always use real words. A missing key must leave the HTML text untouched.
- After changing CSS or JS, bump `?v=` in both HTML pages.
- Files are UTF-8. Commit messages start with the task: `T4: ...`, `T6: ...`.
- Never commit secrets, passwords, phone numbers, addresses, grades or private photos.

## Acceptance criteria

A change is done only when:

- Every acceptance criterion AC-01 … AC-12 in `docs/requirements.csv` still holds.
- `tools/check_site.py` reports all checks passed (three languages, `<html lang>`, sections, alt text, no horizontal scroll at 375 px, no console errors, no failed requests, 404 page).
- kk / ru / en dictionaries have identical keys.
- `docs/tests.csv` and the relevant document are updated.

- Public repository: no secrets or private data.
- All hosting platforms, URLs and assets use HTTPS.
