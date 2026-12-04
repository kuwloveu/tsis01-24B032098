---
id: 7
date: 2026-12-05
tool: Claude (claude.ai, agent mode) — the same independent reviewer sub-agent as in exchange-06, asked a follow-up by the main assistant
model: Claude Opus 5.5
stage: refactoring
---
## Prompt summary

Refactoring for maintainability. After the review fixes, `main.js` had three overlapping text helpers (`t`, `text`, `label`) and null checks spread across several functions. The reviewer agent was asked to propose the 2–3 most valuable refactorings without changing behaviour, list what should not be refactored, and name the risks for the 39 automated checks.

## Exact prompt

```
Follow-up task (refactoring). The snapshot /home/claude/snap/src was updated with fixes for your findings V-01…V-08 (read docs/05_ai_review.md, section "Second review"). Read /home/claude/snap/src/assets/js/main.js again. After the fixes there are three text helpers (t, text, label) plus null checks spread over render(), updateMenuLabel() and setLang().

Propose a refactoring for maintainability only — no behaviour change. Requirements: plain ES5-style JS as in the file (no modules, no build), keep every data-testid / data-section / data-i18n contract, keep the behaviour covered by tools/check_site.py (39 checks).

Output: (1) the 2–3 most valuable refactorings, each with the problem, the change, and a short code snippet; (2) anything you would deliberately NOT refactor and why; (3) any risk for the checks. Do not modify files in /home/claude/snap. Be concise.
```

## Complete response

I read the updated /home/claude/snap/src/assets/js/main.js and the "Second review" section of docs/05_ai_review.md, and changed no files in /home/claude/snap. The refactor proposal is below, but first a real bug I found while checking it.

**Bug: one V-01 path still fails.** The heading observer calls `decrypt(el, text(key), …)` (main.js:276) with no null check. With i18n.js blocked, scrolling to a section heading throws "Cannot read properties of null (reading 'length')". Separately, the page logs 103 "missing key" warnings, because `t()` warns once per key whenever the dictionary is missing. The heading text survives only because the error is thrown before anything is written. The V-01 check passes because it doesn't scroll and doesn't count warnings. This is a behaviour fix, not part of the refactor, but the refactor below fixes it for free, so it changes behaviour on this failure path only. Please re-add a check: block i18n.js, scroll to #projects, expect no page error.

**(1) Most valuable refactorings**

**R1. Have one function resolve a key into both strings.** Today `t`, `text` and `label` each repeat the null check and the leet branching, and every caller has its own `!== null` guard (lines 113, 117-118, 137, 146, 149, 223 and the missing one at 276). Replace them with `t()` plus a single `strings(key)` that returns `{ shown, name }` or `null`:
```js
// shown = visible text (l33t-able); name = real words for aria/alt/meta
function strings(key) {
  var v = t(leet ? "en" : currentLang, key);
  if (v === null) return null;
  return { shown: leet ? toLeet(v) : v, name: v };
}
```
- `label(key)` is identical to `t(leet ? "en" : currentLang, key)`, so `name` matches it exactly.
- `text(key)` is the same value passed through `toLeet` when leet is on, so `shown` matches it exactly.
- Each caller then needs one guard: `var s = strings(key); if (!s) return;`. That includes the heading observer, which fixes the bug above.

**R2. Split `render()` into small appliers, and run them only when a dictionary exists.** render() is about 55 lines that do five jobs. Break it into `applyTexts(animate)`, `applyAttrs()`, `applyMeta()` and `applyLangState()`, plus the existing `updateMenuLabel()`. Add one guard up front, `var hasDict = !!(window.I18N && window.I18N.en);`, and use it in two places:
- `render()` does nothing except `root.classList.toggle("leet", leet)`, the button `aria-pressed` updates and the badge when `!hasDict`. This replaces the scattered `if (dict.en)` at line 142.
- The `console.warn` in `t()` fires only when `hasDict` is true, so a missing dictionary logs nothing instead of 103 warnings. That is a logging-only change.
```js
function applyMeta() {
  var page = root.getAttribute("data-page") === "404" ? "404" : "";
  var ti = strings("meta.title" + page), de = strings("meta.description" + page);
  var desc = document.querySelector('meta[name="description"]');
  if (ti) document.title = ti.shown;          // title stays l33t, as now
  if (de && desc) desc.setAttribute("content", de.name);
}
```
Keep two current details exactly: the title uses `shown` (it turns l33t today) and the description uses `name` (it doesn't). Also keep the heading `aria-label` coming from `name`.

**R3. Give the l33t mode one state-change function.** `setLang` and `setLeet` each save the old state, change it, call render and show a toast. Combine them:
```js
function setState(lang, leetOn, animate) {
  var was = leet;
  currentLang = LANGS.indexOf(lang) !== -1 ? lang : "en";
  leet = leetOn;
  render(animate);
  if (was !== leet) { var s = strings(leet ? "toast.on" : "toast.off"); if (s) toast(s.shown); }
}
// setLang(l, a) -> setState(l, false, a);   setLeet(on) -> if (leet !== on) setState(currentLang, on, true);
```
Ordering matters: `toast.off` must be read after `leet = false` so it comes out in the new language, as V-07 requires. In the sketch it is read after render(), so that holds. Two smaller points:
- If you pass `animate=false` on init, init never shows a toast, because `was === leet`.
- `toast()` already ignores empty messages, so its `!msg` check can stay.

**(2) What I would deliberately not refactor**
- **The `decrypt()` loop, the GLYPHS and KEEP tables, and the WeakMap run-token logic.** They are subtle, the checks cover their timing ("decrypt settles", "re-runs on lang switch"), and they gain nothing from a rewrite.
- **The `data-i18n` / `data-i18n-attr` string format and its `split(";")` / `split(":")` parsing.** It is a contract with the HTML and AGENTS.md. A JSON attribute or a regex parser would be "cleaner" but would touch both pages.
- **The ES5 style, the IIFE and the `var` declarations.** These are project rules (no build step). Don't switch to classes, modules or arrow functions.
- **The escape, menu, scroll and active-link initialisers.** They are already small and independent. Merging the two keydown listeners (sudo and Escape) looks tidy but would bring back the risk of the R-02 ordering bug.
- **Lifting `menuBtn` / `nav` lookups into a config object.** It adds indirection for two elements.

**(3) Risks for the 39 checks**
- **Title vs description in l33t mode.** If both end up using `name` or both using `shown`, the "sudo enables l33t" check and any title assertions change. Keep title = `shown` and description = `name`.
- **`toast.off` timing.** If it is read before `leet = false`, the V-07 check ("logged-out toast in ru") fails.
- **The `!hasDict` early return in render() must still update `aria-pressed`, the `leet` class and the badge.** Otherwise the l33t and V-02 badge checks break when the dictionary is missing. It must also leave `<html lang="en">` and the English text alone, or the V-01 check breaks.
- **Heading `aria-label` must still come from `name` while text animates.** That is what the "decrypt settles… + aria-label" and V-03 checks rely on.
- **The checks count console warnings as failures.** Any new `console.warn` on the normal path would fail "no console errors".
- **Cache version.** After the change, bump `?v=1.1` to `1.2` in both HTML files. Otherwise returning visitors get the new HTML with the old cached JS.
- **Re-run check_site.py (expect 39/39)**, plus the i18n-blocked plus scroll check suggested above.

## Output used

- R1 → `strings(key)` returning `{ shown, name }`, used by every caller (F-01).
- R2 → `render()` split into `applyState`, `applyTexts`, `applyAttrs`, `applyMeta` with one `hasDict` guard; no warnings without a dictionary (F-02).
- R3 → one `setState(lang, leet, animate)`; `setLang` and `setLeet` are one-line wrappers (F-03).
- The bug it found (V-09) was fixed by R1, and the suggested check was added ("V-01b").
- Kept as advised: decrypt loop, data-i18n format, ES5 style, separate keydown listeners (F-04 rejected).

## Problems found

- My V-01 fix from exchange-06 was incomplete: with i18n.js blocked, scrolling threw a null error, and my test did not scroll.
- The reviewer's R2 name `applyLangState()` was split into `applyState()` (class, buttons, badge, which runs even without a dictionary) and the `lang` attribute inside `applyMeta()` (which only runs with a dictionary), so that `lang` stays `en` when i18n.js fails.

## Changes made

- `src/assets/js/main.js` text-lookup, render and state sections rewritten as above (behaviour unchanged on the normal path).
- `tools/check_site.py`: new check "V-01b i18n.js blocked + scroll: no errors, heading stays English".
- CSS/JS cache version `?v=1.2` in both pages.

## Verification sources

- `tools/check_site.py`: 40/40 passed on a local server (`docs/evidence/checks_local_v4.txt`), including all l33t, toast, aria-label and V-01/V-01b checks the reviewer listed as risks.
- `node` syntax check of `main.js`; search confirmed no remaining calls to the old `text()` / `label()` helpers.
- Hosted re-check after uploading v1.2 (`docs/evidence/checks_hosted_v3.txt`).
