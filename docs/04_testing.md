# Testing, security and quality

All test cases with results are in [tests.csv](tests.csv) (24 tests; every acceptance criterion AC-01 … AC-14 is covered at least once; T-15 … T-22 are extra security, performance, error-handling and i18n tests without an AC; T-23 is a second test for AC-14; T-24 is the manual test with another person).

## Automated checks

**Tool:** [tools/check_site.py](../tools/check_site.py), Python + Playwright (Chromium). Run with `python3 tools/check_site.py <url> <screenshot-dir>`.

**What it checks (40 checks):**
- the same keys exist in kk/ru/en, and every `data-i18n` key used in the HTML exists;
- `meta charset` and `viewport` are present, all eight `data-section` blocks exist, every image has alt text, there are no `http://` assets;
- the KK, RU and EN buttons change `<html lang>`, the title and the name, and the choice is remembered after a reload;
- there are no console errors or warnings and no failed or 4xx requests;
- 375 px viewport (mobile, touch): no horizontal scroll in ru and kk, the menu button and the language buttons are visible, and the menu closes after a section link and scrolls to it;
- the first visit with browser language `ru-RU` opens in Russian;
- decrypt headings settle to the real ru/kk title and `aria-label`, and re-run on a language switch;
- easter egg: `sudo` turns on l33t mode (html lang `en`, badge); Esc and the language buttons leave it; 5 logo taps on mobile;
- `prefers-reduced-motion: reduce`: all content is visible without animation;
- the 404 page switches language;
- regression checks for the review findings: R-01 … R-03 (menu focus, single Esc, accessible names) and V-01 … V-08 (i18n.js blocked keeps the English HTML, compact root badge on mobile, real alt and aria-labels in l33t mode, element-box overflow at 375 px, no-JS navigation, logged-out toast, scan line under 5 s).

**Extra one-off measurements** (iteration 1):
- no element is wider than the viewport at 320 / 375 / 414 / 768 / 1024 / 1100 / 1180 / 1280 / 1440 / 1920 px in all three languages;
- fontTools check that all fonts contain the Kazakh letters ә ғ қ ң ө ұ ү һ і.

**Results**

| Run | Where | Result | Evidence |
| --- | --- | --- | --- |
| First output (iteration 1) | local server | 21/21 checks passed | [first_output_checks.txt](evidence/first_output_checks.txt) |
| Iteration 2 (decrypt, l33t) | local server | 28/28 checks passed | [checks_local_v1.txt](evidence/checks_local_v1.txt) |
| After review 1 fixes (R-01 … R-09) | local server | 32/32 checks passed | [checks_local_v2.txt](evidence/checks_local_v2.txt) |
| After review 2 fixes (V-01 … V-08) | local server | 39/39 checks passed | [checks_local_v3.txt](evidence/checks_local_v3.txt) |
| After refactoring (F-01 … F-03, V-09) | local server | 40/40 checks passed | [checks_local_v4.txt](evidence/checks_local_v4.txt) |
| Hosted site | https://rr-khassanov.infinityfree.me in Chrome (author's laptop) | all checks passed | [checks_hosted_v1.txt](evidence/checks_hosted_v1.txt) |

The hosted site cannot be reached from the sandbox where Playwright runs (its network allows only package registries and GitHub). So the hosted checks were run in the author's real Chrome through the Claude in Chrome extension. The uploaded files were compared with the repository by SHA-1.

## Manual user testing

**Status: done.** A fellow KBTU student ran the checklist below on his own phone (iPhone 17 Pro, Safari) on the hosted site before the v1.0 tag.

Checklist for the tester (about 15 minutes, any phone, no login needed):
1. Open https://rr-khassanov.infinityfree.me. Is the page readable without zooming, and is there no sideways scrolling?
2. Switch KK → RU → EN. Does all text change? Is the Kazakh text natural?
3. Open the menu (☰), go to "Projects". Does the menu close and the page scroll there?
4. Open the team repository link, the GitHub profile and the TikTok link. Do they open?
5. Tap the e-mail address. Does the mail app open with the right address?
6. Open https://rr-khassanov.infinityfree.me/abc. Is there a helpful error page?
7. Tap the `>_ rk` logo 5 times quickly. What happens? How do you get back?
8. What was confusing or broken? What would you change?

The results and the tester's feedback are recorded in the table below and in `tests.csv` (T-24).

| Tester | Device / browser | Date | Findings | Changes made |
| --- | --- | --- | --- | --- |
| Fellow KBTU student (name not published) | iPhone 17 Pro, Safari | 2026-12-05 | Reported that all 8 checklist steps worked; no defects and no confusing parts reported. No other details were reported | None needed |

## Defects and corrections

| # | Found by | Defect | Correction | Commit / evidence |
| --- | --- | --- | --- | --- |
| D-01 | automated glyph check | JetBrains Mono has no ә ғ қ ң ұ һ, so Kazakh headings mixed two fonts | replaced with IBM Plex Mono | first_output.md |
| D-02 | automated width check | at 768–1099 px the ru/kk navigation did not fit and overflowed to 866 px | mobile-menu breakpoint moved to 1100 px (FR-10 updated) | first_output.md, 01_requirements.md change log |
| D-03 | element-box measurement | 17 px horizontal overflow in kk/ru at 375 px, hidden by `overflow-x: hidden` | intro grid column `minmax(0, 1fr)` | first_output.md |
| D-04 | screenshot review | photo frame stretched to full width on mobile; Kazakh terminal line cut with an ellipsis | `width: fit-content` on figure; terminal output wraps on mobile | first_output.md |
| D-05 | test review | console-error check listened to the wrong page | listener attached to the tested page | exchange-03 |
| D-06 | file-size check | generated SVG/PNG files contained embedded C2PA metadata blocks (favicon 8 KB instead of 0.3 KB) | metadata stripped; `tools/strip_metadata.py` added | exchange-03 |
| D-07 | deployment | hosting account 1 (created during the InfinityFree control-panel outage): "FTP login failed" in File Manager and FileZilla (530), also after a password change | new hosting account, site at https://rr-khassanov.infinityfree.me | exchange-05, 06_deployment.md |
| D-08 | agentic review 1 | see [05_ai_review.md](05_ai_review.md) (R-01 … R-11) | see review table | 05_ai_review.md |
| D-09 | agentic review 2 | if `i18n.js` failed, all texts and the title became empty; no-JS mobile menu was dead; l33t mode broke alt texts; scan line looped 19.5 s | see V-01 … V-08 | 05_ai_review.md, ai/exchange-06.md |
| D-11 | refactoring review (V-09) | with `i18n.js` blocked, scrolling threw a null error; 103 console warnings | one guarded `strings()` lookup; no warnings without a dictionary | 05_ai_review.md, exchange-07 |
| D-10 | own check while fixing V-02 | toast wrapped onto two lines at 375 px | `width: max-content` | 05_ai_review.md |

## HTTPS, input validation, secrets, authentication, failure handling, backup

- **HTTPS:** the free subdomain uses InfinityFree's system-wide certificate. `.htaccess` redirects http to https and sends HSTS. All assets are relative, and external links use https (T-15, T-17).
- **Security headers:** CSP `default-src 'self'` with no inline scripts or styles, `connect-src 'none'`, `form-action 'none'` and `frame-ancestors 'none'`. Also X-Content-Type-Options, X-Frame-Options, Referrer-Policy and Permissions-Policy. The CSP was proven by real browser violations (T-16). External scanners only see InfinityFree's anti-bot page, so they cannot confirm the headers.
- **Input validation:** the site has no forms, no query parameters it reads and no server-side code. The only input is the language code: it is read from localStorage and accepted only if it is one of `kk`, `ru`, `en`. All texts are inserted with `textContent`, never `innerHTML`, so dictionary content cannot inject markup.
- **Secrets:** the repository and its history contain no passwords, tokens or keys (T-18). The deploy script asks for the FTP password interactively and never stores it. The password of the first hosting account was exposed once in the AI chat; that account was abandoned, and the password never entered the repository.
- **Authentication:** none, by design (DD-03): there is no private content, so a login would only add attack surface.
- **Failure handling:** if JavaScript is off, the page shows the English text from the HTML. If localStorage is blocked, the language still switches for the visit (try/catch). If a translation key is missing, English is shown and a console warning is logged; if `i18n.js` does not load at all, the English HTML text, title and `lang="en"` stay untouched (V-01). Without JavaScript the mobile navigation is shown as a plain list (V-06). Wrong URLs get the 404 page. Every animation turns off under reduced motion.
- **Backup:** the GitHub repository is the source of truth. `src/` at tag `v1.0` can be re-uploaded with `tools/deploy_ftp.py` or the File Manager zip upload in minutes.
