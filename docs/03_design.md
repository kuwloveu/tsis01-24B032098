# Design

## Sitemap and wireframes

| Artifact | Editable source | Rendered |
| --- | --- | --- |
| Sitemap | [diagrams/sitemap.mmd](diagrams/sitemap.mmd) | [sitemap.png](diagrams/sitemap.png) |
| Desktop wireframe (1280 px) | [diagrams/wireframe_desktop.svg](diagrams/wireframe_desktop.svg) | [wireframe_desktop.png](diagrams/wireframe_desktop.png) |
| Mobile wireframe (375 px, menu closed / open) | [diagrams/wireframe_mobile.svg](diagrams/wireframe_mobile.svg) | [wireframe_mobile.png](diagrams/wireframe_mobile.png) |

The site is one page with eight anchored sections plus a 404 page. On desktop the sections use a two-column grid. Below 1100 px the section links move into a drop-down menu (`data-testid="menu"`) while the three language buttons stay visible in the header; below 768 px all content stacks into one column. (The wireframe was drawn with a 768 px menu breakpoint; it was moved to 1100 px because Russian and Kazakh labels did not fit, see 01_requirements.md change log.)

## UML diagrams

| Diagram | Type | Source (Mermaid) | Rendered |
| --- | --- | --- | --- |
| Page load and language switch | Sequence | [diagrams/sequence_language_switch.mmd](diagrams/sequence_language_switch.mmd) | [png](diagrams/sequence_language_switch.png) |
| Static site structure | Component | [diagrams/component.mmd](diagrams/component.mmd) | [png](diagrams/component.png) |

Render locally with `npx @mermaid-js/mermaid-cli -i docs/diagrams/<file>.mmd -o <file>.png`.

## Architecture and page structure

A static website served by Apache on InfinityFree. There is no server-side code and no database.

```
src/                     uploaded as-is to htdocs/
  index.html             all eight sections, English text as no-JS fallback
  404.html               error page (ErrorDocument in .htaccess)
  .htaccess              HTTPS redirect, security headers, 404, caching
  assets/css/style.css   theme variables, layout, components, motion
  assets/js/i18n.js      dictionaries: window.I18N = { kk: {...}, ru: {...}, en: {...} }
  assets/js/main.js      language switcher, mobile menu, scroll reveal, active link
  assets/img/            photo (WebP + JPEG fallback), favicon.svg
  assets/fonts/          self-hosted woff2 subsets (Latin, Cyrillic incl. Kazakh)
```

`index.html` structure:

```
<a class="skip-link" href="#main">
<header>  logo · <nav> section links · lang-kk / lang-ru / lang-en · menu button
<main id="main">
  <section id="intro"      data-section="intro">
  <section id="education"  data-section="education">
  <section id="subjects"   data-section="subjects">
  <section id="activities" data-section="activities">
  <section id="projects"   data-section="projects">
  <section id="plans"      data-section="plans">
  <section id="contact"    data-section="contact">
  <section id="privacy"    data-section="privacy">
</main>
<footer>
```

Every translatable element has a `data-i18n="key"` attribute (or `data-i18n-attr="alt:key"` for attributes such as `alt` and `aria-label`). Content is therefore kept out of the markup logic and out of the stylesheet (NFR-06).

## Navigation

- Sticky header with links to the sections (`href="#education"` …); the link of the section in view is highlighted with `aria-current="true"` (IntersectionObserver).
- Below 1100 px the links are in a drop-down panel opened by a `<button data-testid="menu" aria-expanded aria-controls>`; it closes on link click, Esc or a click outside.
- Skip link "Skip to content" is the first focusable element.
- Smooth scrolling is applied only when the user does not prefer reduced motion.
- 404 page has the same header and a link back to `/`.

## Language switching

1. `main.js` picks the language: saved value in `localStorage["lang"]` → browser language (`kk*` → kk, `ru*` → ru) → `en`.
2. It looks up `I18N[lang]` and writes each string into the elements with the matching `data-i18n` key, updates `<html lang>`, `document.title` and `<meta name="description">`.
3. Buttons `data-testid="lang-kk|lang-ru|lang-en"` call the same function, set `aria-pressed="true"` on the active button and save the choice.
4. If a key is missing in a language, the English string is used and a warning is logged, so a gap is visible during testing but never shows an empty element.
5. The name changes with the language (Хасанов Рамазан in kk/ru, Khassanov Ramazan in en).
6. All files are UTF-8 with `<meta charset="utf-8">`; fonts include the Kazakh letters ә ғ қ ң ө ұ ү һ і.

See the sequence diagram for the exact flow.

### Decrypt headings and l33t mode (iteration 2)

- Section headings carry `data-decrypt`. When a heading first enters the viewport, or the language changes while it is visible, `main.js` replaces not-yet-revealed characters with random characters of the current alphabet (Latin, Russian or Kazakh Cyrillic) and reveals the real text left to right in 0.5–1.1 s. Spaces and punctuation stay fixed, and the heading font is monospaced, so the width does not jump.
- The heading `aria-label` is set to the real text on every render, so screen readers and automated checks never read the random characters. The main `<h1>` (name) is not animated on purpose.
- The animation is skipped under `prefers-reduced-motion`; a newer run cancels an older one on the same element.
- Easter egg: typing `sudo` or tapping the logo 5 times within 1.5 s switches to a l33t mode built from the English dictionary (a→4, e→3, i→1, o→0, s→5, t→7, b→8, g→6), with a red accent, a `root@rk:~#` badge and a status toast. `<html lang>` stays `en`. Esc or any language button returns to the selected language; the mode is never saved. A single Escape handler closes an open menu first; only the next Esc leaves l33t mode (review R-02). Toast texts come from the dictionaries (R-07).
- Caching: HTML is sent with `Cache-Control: no-cache`; CSS and JS are cached for 7 days and referenced with `?v=1.0`, which is bumped on every deploy (review R-05).

## Storage

- No database and no server-side storage. Nothing about visitors is stored on the server.
- The browser stores one value, `localStorage["lang"]` (`kk`, `ru` or `en`). Reading and writing are wrapped in `try/catch`, so the site works when storage is blocked (private mode).
- Source of truth: the Git repository on GitHub; the hosted `htdocs/` is a copy of `src/` at tag `v1.0`.

## Design decisions and trade-offs

| ID | Decision | Alternatives considered | Why | Trade-off accepted |
| --- | --- | --- | --- | --- |
| DD-01 | One static page with anchored sections | Multi-page site; CMS (WordPress on InfinityFree) | Fast, simple to host and test, no server code to secure; all required content fits one scroll | One long page; individual sections are shared by `#anchor` links only |
| DD-02 | Client-side i18n: one JS dictionary, English in HTML as fallback | Three copies of the page (`/kk/`, `/ru/`, `/en/`); PHP language routing | One markup to maintain, structure cannot drift between languages, instant switch without reload | kk/ru text needs JavaScript; search engines index English first |
| DD-03 | No contact form and no authentication; `mailto:` link | PHP form with mail(); login area | No visitor input means no injection, spam or data-retention risk; no private content needs protection | Visitor needs a mail client; e-mail address is public |
| DD-04 | Self-hosted fonts and no third-party scripts or CDNs | Google Fonts, animation library (GSAP) from a CDN | No visitor IP sent to third parties, strict Content-Security-Policy possible (`default-src 'self'`) | Font files add ~100 KB; animations written by hand |
| DD-06 | Multilingual greeting and l33t mode built into the page (no splash screen, no extra visible language button) | Full-screen "hello in many languages" splash that requires scrolling; a fourth visible language button | Automated grader and keyboard users get the real content at once; exactly three languages stay visible as required | The easter egg is hidden, so most visitors will not find it |
| DD-05 | Animations with CSS transitions + IntersectionObserver, disabled for `prefers-reduced-motion` | Scroll-jacking or canvas effects | Smooth on phones (only `transform`/`opacity`), accessible | Less spectacular than heavy motion libraries. Exception (review V-05): the intro typing effect animates `clip-path` for 0.5 s per line on load. |

## Reused components

No UI framework or component library is used; HTML, CSS and JavaScript are written for this site. Reused items (all listed in [LICENSES.md](../LICENSES.md)):

| Item | Source | License |
| --- | --- | --- |
| Inter variable font (woff2, latin / cyrillic / cyrillic-ext) | Fontsource `@fontsource-variable/inter` 5.3.0 | SIL OFL 1.1 |
| IBM Plex Mono 400/600 (woff2, latin / cyrillic / cyrillic-ext) | Fontsource `@fontsource/ibm-plex-mono` 5.3.0 | SIL OFL 1.1 |

JetBrains Mono was planned but rejected: it has no glyphs for ә ғ қ ң ұ һ (checked with fontTools), so Kazakh headings would mix fonts.
