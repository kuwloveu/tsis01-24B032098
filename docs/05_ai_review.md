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
| R-06 | The intro scan line animates forever (WCAG 2.2.2 pause, stop, hide) | corrected | Kept as a decorative effect but limited to 3 runs (~18 s) instead of infinite; still disabled with reduced motion | `src/assets/css/style.css` `.intro__scan` animation count 3 |
| R-07 | Toast texts "[ ACCESS GRANTED ]" / "[ LOGGED OUT ]" are hard-coded English, against the AGENTS rule | accepted | All texts must be in `i18n.js`; screen readers read the toast in the page language | `i18n.js` keys `toast.on`, `toast.off` in kk/ru/en (106 keys each) |
| R-08 | The letter-only shortcut "sudo" may be triggered by speech input (WCAG 2.1.4); add a delay or require a modifier | rejected | It is a documented hidden easter egg (FR-14, DD-06); the site has no text inputs where typing could trigger it by accident; it never hides content, and Esc or any language button exits it; a modifier key would break the "type sudo" idea | `docs/03_design.md` DD-06; checks "Esc leaves l33t mode", "lang button leaves l33t mode" |
| R-09 | `privacy.p1` says "uses no cookies" while `p3` and the real host set an anti-bot cookie; AC-09 copies the absolute claim | accepted | The statement must be true; the hosting cookie `__test` was observed on the live site | `privacy.p1` in kk/ru/en ("I do not set cookies…"); AC-09 reworded; T-09 |
| R-10 | Kazakh wording: "курсанттарының" → "оқушыларының", "колонкалар" → "дыбыс колонкалары", "қауіпсіздік тақырыптары" → "HTTP қауіпсіздік тақырыптамалары" | rejected | The author is fluent in Kazakh and approved the kk text; "курсант" and "колонка" are the words used by driving schools and sellers in Kazakhstan, and the header item is understood in context | Author review recorded in `ai/exchange-03.md` ("Казахский текст: норм") |
| R-11 | Projects details (payments role, 15 min, 2 h, 13 tests) are not listed in FR-07 or the 02 inventory | accepted | Docs must match the content; all details come from the author's BIS report, so the docs were updated rather than the site | `docs/requirements.csv` FR-07, `docs/02_content_privacy.md` inventory |

Summary: 7 accepted, 2 corrected, 2 rejected. Automated checks after the fixes: 32/32 passed ([checks_local_v2.txt](evidence/checks_local_v2.txt)). The fixed version was redeployed and rechecked on the hosted site (see 06_deployment.md).
