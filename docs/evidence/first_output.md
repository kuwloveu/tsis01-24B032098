# First usable output (T4)

- Date: 2026-12-03
- Tool / model: Claude (claude.ai, agent mode with file and terminal tools) / Claude Opus 5.5
- Prompt: [initial_prompt.md](initial_prompt.md) (sent by me exactly as saved)
- Commit with this output: the commit "T4: first vibe-coded version of the site" in the repository history (all files under `src/` at that commit are the first usable output)

## What the assistant produced

| File | Content |
| --- | --- |
| `src/index.html` | Header (logo, 7 section links, KK/RU/EN buttons, menu button), 8 sections with `data-section`, footer; English text as fallback, `data-i18n` keys |
| `src/404.html` | Error page with language buttons and link home |
| `src/assets/js/i18n.js` | 104 keys × 3 languages |
| `src/assets/js/main.js` | Language detection/switching, localStorage, mobile menu, scroll reveal, active link, progress bar, parallax |
| `src/assets/css/style.css` | Dark theme, IBM Plex Mono + Inter, responsive layout, motion with reduced-motion fallback |
| `src/.htaccess` | HTTPS redirect, CSP and other security headers, 404, caching |
| `src/assets/img/` | favicon.svg, photo-placeholder.svg |
| `src/assets/fonts/` | 9 woff2 subsets + OFL licence texts |

## Deviations from the prompt made by the assistant (and why)

1. **JetBrains Mono replaced by IBM Plex Mono.** A glyph check (fontTools) showed JetBrains Mono has no ә ғ қ ң ұ һ, so Kazakh headings would mix fonts. IBM Plex Mono covers all Kazakh letters.
2. **Mobile-menu breakpoint 1100 px instead of 768 px.** At 768–1099 px the Russian and Kazakh navigation labels did not fit in the header (buttons overflowed to 866 px on a 768 px screen).
3. **Intro grid column `minmax(0, 1fr)`.** In kk/ru the intro overflowed by 17 px at 375 px; `body { overflow-x: hidden }` hid the scrollbar, so the bug was only found by measuring element boxes.

These were found by the assistant's own automated checks before it presented the output; the result of the final run is in [first_output_checks.txt](first_output_checks.txt) (21/21 passed on a local server).

## Screenshots

- [Desktop, Russian, top](first_output_desktop_ru.png)
- [Desktop, Russian, projects](first_output_desktop_ru_projects.png)
- [Desktop, English, full page](first_output_desktop_en_full.png)
- [Mobile 375 px, Kazakh](first_output_mobile_kk.png)
- [Mobile 375 px, Kazakh, menu open](first_output_mobile_kk_menu.png)

## Still to do after the first output

- Real photo instead of the placeholder.
- My own review of every Kazakh and Russian string and of the subject descriptions.
- Deployment to InfinityFree and checks on the hosted site.
