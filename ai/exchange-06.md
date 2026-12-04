---
id: 6
date: 2026-12-05
tool: Claude (claude.ai, agent mode) — independent reviewer sub-agent (general-purpose), started by the main assistant
model: Claude Opus 5.5
stage: review
---
## Prompt summary

Agentic code review. A fresh reviewer agent that had not seen how the code was written got read-only access to a repository snapshot (commit `011fd75`). It received the conventions, requirements, privacy and design documents, the earlier review table and the grader's hard constraints. It was asked to (1) verify the fixes of the first review and (2) find new issues in security, accessibility, maintainability and i18n, with file, line, severity and confidence.

Why there is a second review: the exact prompt and response of the first reviewer were lost, because the chat turn in which it ran crashed and could not be reopened (see 05_ai_review.md). This exchange is a new, complete record.

## Exact prompt

```
You are an independent code reviewer. You have NOT seen how this project was written. Review it critically; do not modify any file in /home/claude/snap (work only in /tmp if you need to test).

PROJECT: TSIS #01 personal website of a KBTU student (static HTML/CSS/JS, kk/ru/en, deployed on InfinityFree). Repository snapshot: /home/claude/snap (commit 011fd75).

READ FIRST (context):
- /home/claude/snap/AGENTS.md (conventions, markers that must not break, acceptance criteria)
- /home/claude/snap/docs/requirements.csv and docs/01_requirements.md (FR-01..FR-14, NFR-01..NFR-08, AC-01..AC-14)
- /home/claude/snap/docs/02_content_privacy.md and docs/03_design.md
- /home/claude/snap/docs/05_ai_review.md (findings R-01..R-11 of an earlier review and how they were handled)
- all files in /home/claude/snap/src/

HARD CONSTRAINTS of the course grader: data-testid lang-kk/lang-ru/lang-en on every main page, data-testid=menu for the mobile menu button, <html lang> changes to kk/ru/en, data-section intro/education/subjects/activities/projects/plans/contact/privacy, meta charset + viewport + meaningful title, alt on every image, no horizontal scroll at 375 px, HTTPS only, no broken links, no http:// assets.

TASKS:
1. Verify that the fixes for R-01, R-02, R-03, R-05, R-06, R-07, R-09 are really present in src/ and correct.
2. Review src/ against requirements, security (CSP/.htaccess, XSS, privacy), accessibility (WCAG 2.1 AA), maintainability and i18n consistency. Look for NEW issues not already in 05_ai_review.md.
3. You may serve the site locally (cd /home/claude/snap/src && python3 -m http.server 8790) and run: python3 /home/claude/snap/tools/check_site.py http://localhost:8790/ /tmp/rv2

OUTPUT (plain text, in English):
A) Verification of earlier fixes: one line per R-ID (confirmed / not confirmed + why).
B) 5–8 NEW findings, numbered V-01…, each with: file and line, problem, suggested change, severity (high/medium/low), confidence. Include at least one debatable finding where reasonable people could disagree.
C) Result of check_site.py (passed/total).
Be concise; no praise.
```

## Complete response

```
Independent review of /home/claude/snap at commit 011fd75. I changed no files in the snapshot. All tests ran from /tmp/rv and /tmp/rv2.

A) Verification of earlier fixes
- R-01: confirmed. `setMenu(true)` in main.js:213-217 moves focus to the first nav link. Reproduced at 375 px, and check_site's R-01 check passes.
- R-02: confirmed. There is one Escape handler (main.js:305-311): the first Esc closes the menu and returns focus to the button, the second Esc leaves l33t mode. Both check_site R-02 checks pass.
- R-03: confirmed. The language buttons in index.html:40-42 and 404.html:25-27 have names like `aria-label="KK — Қазақша"`, which start with the visible text.
- R-05: confirmed. .htaccess:31-35 sends HTML with no-cache, and :42 adds the text/javascript rule. Both pages load CSS/JS with `?v=1.0`. Caveat: the version bump is manual and nothing enforces it.
- R-06: done as described, but it does not fully fix WCAG 2.2.2. The scan line runs 3 times for 6 s each plus a 1.5 s delay (style.css:610), about 19.5 s with no way to pause it. 2.2.2 only exempts motion that lasts 5 s or less. The intro grid parallax (main.js:294-296) also moves, though only while the user scrolls.
- R-07: confirmed. `toast.on` and `toast.off` exist in kk/ru/en (106 keys each, same key set), and main.js:169 uses them.
- R-09: confirmed. `privacy.p1` says "I do not set cookies…" in all three languages, `p3` mentions the host's anti-bot cookie, and AC-09 in requirements.csv is reworded.

B) New findings

V-01 — src/assets/js/main.js:11 and 38-43 (`t()`), render() at 101-135
Problem: if i18n.js fails to load (network error, blocked, an old cached copy, or a syntax error), `dict` is `{}` and `t()` returns "". render() then writes "" into every element that has `data-i18n`, and also into document.title and the meta description. That wipes out the English fallback in the HTML. I reproduced it by blocking i18n.js: the h1, the title and every paragraph were empty. This breaks the "meaningful title" grader rule and goes against 03_design.md, which says a gap "never shows an empty element". A key missing from `en` blanks its element the same way.
Fix: in init(), if `!window.I18N || !I18N.en`, skip render and keep the HTML. In t(), return `null` when a key is missing, and have render() skip the write on `null` so the existing HTML text stays.
Severity: medium. Confidence: high.

V-02 — src/assets/css/style.css:635 (`@media (max-width:1099px) { .root-badge { display:none } }`)
Problem: on every viewport under 1100 px, l33t mode shows no root badge. AC-14 and FR-14 say a root badge appears. The 5-tap logo trigger exists mainly for touch devices, which are exactly the ones that never see the badge. Verified at 375 px: after typing "sudo", `.root-badge` is not visible. check_site's "5 taps… (mobile)" check passes anyway, so it apparently doesn't check the badge.
Fix: show a compact badge on mobile (for example "#" or "root" next to the logo, or absolutely positioned under the header), or change AC-14 to say the badge is desktop-only.
Severity: low. Confidence: high.

V-03 — src/assets/js/main.js:53, 109, 126, 133 (l33t applied to attributes and accessible names)
Problem: l33t mode also rewrites the image alt, the aria-labels and the title. The photo alt becomes "P0r7r417 0f Kh4554n0v R4m4z4n", the menu button becomes "0p3n m3nu", and the heading aria-label set at :109 gets the l33t text. All of it is announced with `lang="en"`. That contradicts FR-13 ("accessible name always holds the real text") and makes the alt text meaningless (WCAG 1.1.1) for as long as the mode is on.
Fix: apply `toLeet` only to visible textContent. Fill attributes and heading aria-labels from `t("en", key)`.
Severity: low. Confidence: high. Debatable: it is an opt-in easter egg, and some will say the screen-reader experience should match the visual joke.

V-04 (debatable) — src/assets/css/style.css:116 (`body { overflow-x: hidden; }`)
Problem: this rule clips any horizontal overflow instead of preventing it, so a future layout bug would pass the grader's "no horizontal scroll at 375 px" check while content is silently cut off. Right now it is unnecessary: with the rule overridden, scrollWidth is 375 in kk, ru and en, and no element extends past 376 px. `.intro` already clips its decorative layers.
Fix: remove the rule, or use `overflow-x: clip` only on the decorative containers, so check_site catches real regressions.
Severity: low. Confidence: medium. Others may prefer to keep it as defence in depth.

V-05 — src/assets/css/style.css:605 and 615 (`@keyframes type { clip-path: inset(...) }`)
Problem: the terminal typing animation animates `clip-path`. AGENTS.md says "Animations only with transform / opacity", and clip-path is not composited in every engine. The rule is turned off correctly under reduced motion, but it still breaks the project's own convention and the claim in 03_design.md DD-05.
Fix: use `transform: scaleX()` with `transform-origin: left` on a cover pseudo-element, or plain opacity. Otherwise, add an explicit exception to AGENTS.md.
Severity: low. Confidence: high.

V-06 — src/index.html:45 with style.css:257-258 and 637-651
Problem: without JavaScript, below 1100 px the menu button is shown but does nothing, and `.nav` stays `visibility:hidden`. Verified with JS disabled at 375 px: the button is visible, clicking it does nothing, and the nav links are not visible. No-JS mobile users lose section navigation, and assistive technology announces a dead "Open menu" button. This undercuts the documented "English in HTML as no-JS fallback".
Fix: limit the collapse to JS, e.g. `.js .nav { visibility:hidden… }` and `.js .menu-btn { display:flex }`, so that without JS the nav shows as a stacked list.
Severity: low. Confidence: high.

V-07 — src/assets/js/main.js:148-153 (setLang) vs 165-170 (setLeet)
Problem: leaving l33t mode with a language button (which FR-14 allows) shows no "logged out" toast. If the "ACCESS GRANTED" toast is still up, it stays visible in l33t text for up to 2.2 s after the page switches language. Verified: after `sudo` and then RU, the toast read "[ 4CC355 6R4N73D ] r007 m0d3". Feedback differs depending on how you exit, and the role=status region holds stale l33t text.
Fix: in setLang, if `leet` was true, call `toast(text("toast.off"))` after render, or hide the toast immediately.
Severity: low. Confidence: high.

V-08 — src/assets/css/style.css:610 (follow-up to R-06)
Problem: see the R-06 line in section A. The current version still runs about 19.5 s of looping motion with no pause control, so it does not meet 2.2.2. 05_ai_review.md presents R-06 as resolved.
Fix: run it once for 5 s or less (e.g. `scan 4s linear 0.5s 1`), or say in 05_ai_review.md that this is an accepted deviation from 2.2.2.
Severity: low. Confidence: medium.

Checked with no new issue found: XSS (all writes use textContent or setAttribute, no innerHTML), CSP and inline-style compatibility (the JS `style.transform` writes are allowed under CSP), the HTTPS redirect, HSTS, kk/ru/en key parity (106/106/106), the HTML English fallback matching `I18N.en` exactly, the 404 page, and muted-text contrast (about 7:1).

C) check_site.py result: 32/32 passed (http://localhost:8790/, screenshots in /tmp/rv2).
```

## Output used

- Confirmation of R-01, R-02, R-03, R-05, R-07 and R-09.
- V-01, V-03, V-06, V-07 and V-08 accepted, V-02 and V-05 corrected, V-04 rejected. Every decision with its reason and evidence is in docs/05_ai_review.md ("Second review").
- 7 new regression checks in tools/check_site.py (now 39), tests T-21 … T-23 in docs/tests.csv.

## Problems found

- The first review's R-06 fix (3 loops, about 19.5 s) still did not meet WCAG 2.2.2. 05_ai_review.md had presented it as resolved.
- The most important finding (V-01) was a real robustness bug: if i18n.js fails, the site becomes blank instead of falling back to English. None of my own tests covered it.
- The reviewer's line numbers matched the snapshot. I checked every finding in the browser before deciding.
- V-04 conflicts with defence in depth. I kept the rule and changed the test instead.

## Changes made

- `src/assets/js/main.js`: `t()` returns `null` for unknown keys and `render()` keeps the HTML text; a new `label()` gives real text for alt, aria-label and the meta description in l33t mode; `setLang()` shows the logged-out toast when it leaves l33t mode; `lang` stays `en` if the dictionary is missing.
- `src/assets/css/style.css`: compact `#` root badge below 1100 px; the drop-down menu and menu button only with JavaScript; the scan line runs once for 4 s; the toast is `width: max-content`.
- `AGENTS.md`: the clip-path exception, the rule that labels use real words, and the version-bump rule. `03_design.md` DD-05 exception. CSS/JS `?v=1.1`.

## Verification sources

- `tools/check_site.py`: 39/39 passed on a local server (docs/evidence/checks_local_v3.txt).
- Screenshot docs/evidence/review2_mobile_leet.png (compact badge, one-line toast at 375 px).
- Visual check of the no-JS layout at 375 px (section links wrap under the logo).
- Hosted re-check after re-upload (docs/06_deployment.md, docs/evidence/checks_hosted_v2.txt).
