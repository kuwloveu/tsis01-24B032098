# AI workflow and agentic review

## Context given to the agent

**How the site was built:** with Claude (claude.ai, agent mode with file, terminal and browser tools), model Claude Opus 5.5. The AI exchanges are recorded in `ai/exchange-01.md` … `ai/exchange-07.md`.

**Context engineering for the build** (exchange-02 and [docs/evidence/initial_prompt.md](evidence/initial_prompt.md)):
- the assistant was first given the requirements, privacy and design documents;
- then the repository map and the hard constraints of the automated grader;
- then a closed list of facts that may be published ("do not invent anything");
- and finally the style.

`AGENTS.md` keeps the same rules for any later agent: commands, conventions, the markers that must not break, and the acceptance criteria.

**Agentic review (2026-12-04, after deployment).** The review was done by a **separate AI agent**: a fresh general-purpose sub-agent of the same tool that had not seen how the code was written.
- **Access:** read-only access to a snapshot of the repository at commit `080b00c`. It was told not to modify files and to test only in `/tmp`.
- **Context it received:** `AGENTS.md`, `01_requirements.md`, `requirements.csv`, `02_content_privacy.md`, `03_design.md`, all files in `src/`, and the grader's hard constraints.
- **Focus areas:** correctness, accessibility (WCAG 2.1 AA), security, privacy, performance, maintainability, i18n quality, and mismatches between the docs and the code.
- **Output requested:** 8–12 concrete findings with file and line, a suggested change and a confidence level, including some debatable ones.
- **How it worked:** it served the site locally, ran Playwright and `tools/check_site.py` (28/28), and reproduced R-01 and R-02 in a browser.

It returned 11 findings. The author's decisions are below; "corrected" means the suggestion was accepted in a changed form.

## Review findings

| ID | Suggestion | Decision | Reason | Evidence (commit, file, test) |
| --- | --- | --- | --- | --- |
| R-01 | When the mobile menu is opened with the keyboard, focus goes to "Get in touch" because the nav is earlier in the DOM; move focus to the first menu link | accepted | Real keyboard bug (WCAG 2.4.3, AC-10); reproduced | `src/assets/js/main.js` `setMenu()`; check "R-01 opening menu moves focus to first link" in `tools/check_site.py`, `docs/evidence/checks_local_v2.txt` |
| R-02 | One Esc closes the menu and also leaves l33t mode (two listeners, wrong order) | accepted | Real bug; reproduced; fixed with a single Escape handler (menu first, then l33t) | `main.js` `initEscape()`; checks "R-02 first Esc closes menu only" / "second Esc leaves l33t" |
| R-03 | Language buttons show "KK" but `aria-label="Қазақша"` hides it (WCAG 2.5.3 label in name) | accepted | Voice-control users say what they see | `src/index.html`, `src/404.html` (`aria-label="KK — Қазақша"` …); check "R-03 lang button names contain visible text" |
| R-04 | Footer link to `…/tsis01-24B032098` publishes the student ID, while 02_content_privacy.md says it is not on the site | corrected | The link to the source code is useful and the repository is public by course rules, so the link stays; the privacy document was corrected to match the code | `docs/02_content_privacy.md` classification table |
| R-05 | 7-day caching without asset versions can mix new HTML with old `i18n.js`; `text/javascript` not covered | accepted | Every redeploy would risk stale texts for returning visitors | `src/.htaccess` (HTML `no-cache`, `text/javascript` rule), `?v=1.0` on CSS/JS in both pages |
| R-06 | The intro scan line animates forever (WCAG 2.2.2 pause, stop, hide) | corrected | Kept as a decorative effect but limited to 3 runs (~18 s) instead of infinite; still disabled with reduced motion. The second review (V-08) showed 18 s still breaks 2.2.2; now one run of 4 s | `src/assets/css/style.css` `.intro__scan` animation count 3 |
| R-07 | Toast texts "[ ACCESS GRANTED ]" / "[ LOGGED OUT ]" are hard-coded English, against the AGENTS rule | accepted | All texts must be in `i18n.js`; screen readers read the toast in the page language | `i18n.js` keys `toast.on`, `toast.off` in kk/ru/en (106 keys each) |
| R-08 | The letter-only shortcut "sudo" may be triggered by speech input (WCAG 2.1.4); add a delay or require a modifier | rejected | It is a documented hidden easter egg (FR-14, DD-06); the site has no text inputs where typing could trigger it by accident; it never hides content, and Esc or any language button exits it; a modifier key would break the "type sudo" idea | `docs/03_design.md` DD-06; checks "Esc leaves l33t mode", "lang button leaves l33t mode" |
| R-09 | `privacy.p1` says "uses no cookies" while `p3` and the real host set an anti-bot cookie; AC-09 copies the absolute claim | accepted | The statement must be true; the hosting cookie `__test` was observed on the live site | `privacy.p1` in kk/ru/en ("I do not set cookies…"); AC-09 reworded; T-09 |
| R-10 | Kazakh wording: "курсанттарының" → "оқушыларының", "колонкалар" → "дыбыс колонкалары", "қауіпсіздік тақырыптары" → "HTTP қауіпсіздік тақырыптамалары" | rejected | The author is fluent in Kazakh and approved the kk text; "курсант" and "колонка" are the words used by driving schools and sellers in Kazakhstan, and the header item is understood in context | Author review recorded in `ai/exchange-03.md` ("Казахский текст: норм") |
| R-11 | Projects details (payments role, 15 min, 2 h, 13 tests) are not listed in FR-07 or the 02 inventory | accepted | Docs must match the content; all details come from the author's BIS report, so the docs were updated rather than the site | `docs/requirements.csv` FR-07, `docs/02_content_privacy.md` inventory |

Summary: 7 accepted, 2 corrected, 2 rejected. Automated checks after the fixes: 32/32 passed ([checks_local_v2.txt](evidence/checks_local_v2.txt)). The fixed version was redeployed and rechecked on the hosted site (see 06_deployment.md).


## Second review (verification of the fixes)

**Why a second review:** the exact prompt and response of the first reviewer agent were lost. The chat turn in which it ran crashed and could not be reopened, so its exchange file could not be written. The table above was recorded from the agent's findings in that turn. To keep the AI evidence real, a **new independent reviewer agent** was started on 2026-12-05 with read-only access to a snapshot at commit `011fd75`. Its exact prompt and complete response are in [ai/exchange-06.md](../ai/exchange-06.md).

It confirmed R-01, R-02, R-03, R-05, R-07 and R-09, found that R-06 was not fully fixed, and returned 8 new findings. I verified each one myself in the browser before deciding.

| ID | Suggestion | Decision | Reason | Evidence (commit, file, test) |
| --- | --- | --- | --- | --- |
| V-01 | If `i18n.js` fails to load, `render()` writes empty strings into every text, the title and the meta description, wiping the English fallback | accepted | Reproduced by blocking `i18n.js`: an empty title and h1 would also fail the grader's "meaningful title" rule | `main.js` `t()` returns `null` for unknown keys, `render()` skips them, `lang` stays `en`; check "V-01 i18n.js blocked: English HTML kept" |
| V-02 | Below 1100 px the root badge is hidden, but AC-14 says a badge appears, and the 5-tap trigger exists for phones | corrected | A full `root@rk:~#` badge does not fit next to the logo, three language buttons and the menu at 375 px, so a compact `#` badge is shown instead | `style.css` (max-width 1099 px) `.root-badge::before { content: "#" }`; check "V-02 root badge visible at 375 px in l33t"; `docs/evidence/review2_mobile_leet.png` |
| V-03 | l33t mode also rewrites alt text, aria-labels and the heading accessible names ("P0r7r417 0f…"), against FR-13 and WCAG 1.1.1 | accepted | The joke is visual; screen-reader users should still get real words | `main.js` new `label()` used for attributes, aria-labels and the meta description; check "V-03 l33t keeps real alt / aria-labels" |
| V-04 | Remove `body { overflow-x: hidden }`, because it hides future overflow from the 375 px check | rejected | It is defence in depth: a visitor should never get sideways scrolling, even after a future bug. Instead the test now measures element boxes, so a hidden overflow is still caught | check "V-04 no element wider than 375 px (box measurement)" in `tools/check_site.py` |
| V-05 | The terminal typing animation uses `clip-path`, while AGENTS.md says "only transform / opacity" | corrected | The effect stays (0.5 s per line, only on page load, off under reduced motion), but the rule now names this one exception instead of silently breaking it | `AGENTS.md` conventions, `03_design.md` DD-05 |
| V-06 | Without JavaScript the menu button is shown but does nothing and the section links are hidden below 1100 px | accepted | The English no-JS fallback should be fully usable | `style.css`: drop-down and menu button only under `.js`; without JS the links wrap under the logo; check "V-06 no-JS 375 px" |
| V-07 | Leaving l33t with a language button gives no "logged out" feedback, and an old l33t toast stays visible | accepted | The two exits should behave the same | `main.js` `setLang()` shows `toast.off` in the new language; check "V-07 lang button leaving l33t shows logged-out toast in ru" |
| V-08 | The scan line still loops for about 19.5 s with no pause control (WCAG 2.2.2 exempts only motion of 5 s or less) | accepted | Correct; this also finishes R-06 | `style.css` `.intro__scan` `scan 4s linear 1.2s 1`; check "V-08 scan line runs once, under 5 s" |

Found while checking V-02: on a 375 px screen the toast wrapped onto two lines, because with `left: 50%` it only had half of the width. Fixed with `width: max-content` (`style.css`).

| V-09 | (found during the refactoring review, ai/exchange-07.md) With `i18n.js` blocked, scrolling to a section heading still throws "Cannot read properties of null" because the heading observer called `decrypt()` without a null check, and the console shows 103 "missing key" warnings | accepted | Reproduced; my V-01 fix was incomplete and my test did not scroll. Fixed by the refactoring: one `strings()` lookup that every caller guards, and no warnings when there is no dictionary | `main.js` `strings()`, `hasDict`; new check "V-01b i18n.js blocked + scroll: no errors" (40/40, `docs/evidence/checks_local_v4.txt`) |

Second review summary: 6 accepted, 2 corrected, 1 rejected. After the fixes: `tools/check_site.py` passed 39/39 on a local server (`docs/evidence/checks_local_v3.txt`) and 40/40 after the refactoring (`checks_local_v4.txt`). CSS/JS versions were bumped to `?v=1.1` and then `?v=1.2`, and the build was re-uploaded and checked on the hosted site (06_deployment.md).

**Total for both reviews: 13 accepted, 4 corrected, 3 rejected.**

## Refactoring suggestions (ai/exchange-07.md)

| ID | Suggestion | Decision | Reason | Evidence |
| --- | --- | --- | --- | --- |
| F-01 | Replace `t` / `text` / `label` and the scattered null checks with one `strings(key)` returning `{ shown, name }` | accepted | One place decides what is visible and what is announced; fixes V-09 | `main.js` `strings()` |
| F-02 | Split `render()` into `applyTexts`, `applyAttrs`, `applyMeta`, `applyState`, with one `hasDict` guard | accepted | Each part is small and testable; a missing dictionary is handled in one line | `main.js` render section |
| F-03 | One `setState(lang, leet, animate)` for language and l33t changes | accepted | The toast is read after the state change in exactly one place (V-07 cannot regress) | `main.js` `setState()` |
| F-04 | (not to refactor) Merge the `sudo` and Escape keydown listeners | rejected (the reviewer advised against it too) | Merging could bring back the R-02 ordering bug | `main.js` `initEscape()` and `initEasterEgg()` stay separate |
