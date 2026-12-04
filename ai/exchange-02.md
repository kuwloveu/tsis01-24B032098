---
id: 2
date: 2026-12-03
tool: Claude (claude.ai, agent mode with file and terminal tools)
model: Claude Opus 5.5
stage: implementation
---
## Prompt summary

Initial implementation prompt (context-engineered): pointed the assistant to the requirements, privacy and design documents, gave the repository map, the hard constraints of the automated check, the exact facts allowed on the site and the visual style. Asked for natural Kazakh and Russian text and a list of things I must check myself.

## Exact prompt

The same text is saved in [docs/evidence/initial_prompt.md](../docs/evidence/initial_prompt.md).

```
Build the first version of my personal website in src/ of the repository tsis01-24B032098.

CONTEXT (read these files first):
- docs/01_requirements.md and docs/requirements.csv: FR-01..FR-12, NFR-01..NFR-08, US-01..US-08, AC-01..AC-12
- docs/02_content_privacy.md: all facts that may be published and what must NOT be published
- docs/03_design.md and docs/diagrams/*: one-page architecture, file layout, language switching, design decisions DD-01..DD-05

REPOSITORY MAP (what you create):
src/index.html, src/404.html, src/.htaccess, src/assets/css/style.css, src/assets/js/i18n.js, src/assets/js/main.js, src/assets/img/favicon.svg, src/assets/fonts/ (self-hosted Inter + JetBrains Mono woff2 from Fontsource, OFL)

HARD CONSTRAINTS (automated browser check):
- buttons data-testid="lang-kk", "lang-ru", "lang-en" in the header, always visible; mobile menu button data-testid="menu"
- switching language changes <html lang> to kk / ru / en, all texts, <title> and meta description
- sections with data-section = intro, education, subjects, activities, projects, plans, contact, privacy
- <meta charset="utf-8">, viewport meta, meaningful title, alt on every image, no horizontal scroll at 375 px
- only HTTPS and relative assets, no external scripts, no CDNs, no cookies, no analytics, no forms, no login
- plain HTML/CSS/JS, no build step, no framework; texts only in i18n.js (English also in HTML as no-JS fallback)

CONTENT (only these facts, do not invent anything):
- Name: Хасанов Рамазан (kk, ru), Khassanov Ramazan (en). 3rd-year student, KBTU, School of Information Technology and Engineering, major Information Systems. Previous school: Gymnasium No. 56 named after K. Satpayev.
- Focus: wants to become a cybersecurity specialist.
- Completed subjects: Computer Networks, Principles of Programming 1 and 2, Algorithms and Data Structures, Databases, OOP (one accurate line each).
- Projects: my security part of the BIS team project "Online Shop" (https://github.com/AltairAbenov/BIS-Project): scrypt password hashing with automatic upgrade of old hashes, lock after 5 wrong passwords in 15 min, CSRF and open-redirect protection, Content-Security-Policy and security headers, random secret key outside the code, 2-hour idle session timeout, payments table with one paid payment per order enforced by a unique index, 13 security tests. Tools I can use at a beginner level: Nmap, Wireshark, Nessus, Hashcat, JCrypTool. Learning to protect network devices: SSH instead of Telnet, password encryption, ACL, port security.
- Activities: Kyokushin karate and boxing (one short line, no ranks); singing and guitar; partner of the "ПДД тест" (PDD Test) service, no figures; family electronics business where from 13 to 16 I sold smartwatches, headphones and speakers; TikTok @pddtest_ramazan (https://www.tiktok.com/@pddtest_ramazan, about 5,000 followers, PDD theory questions and driving-test news).
- Contact: mailto:r_khassanov@kbtu.kz, GitHub https://github.com/kuwloveu, TikTok. Privacy: only the language choice is stored in localStorage; no cookies, analytics or forms.
- Photo: leave a placeholder <img> with proper alt; I will send the photo later.

STYLE:
Cybersecurity look with neutral colours: dark graphite background, light grey text, one cold accent, monospace (JetBrains Mono) for headings and labels, Inter for body. Motion-design scroll animations (reveal, stagger, subtle parallax/scan line, typed "whoami" line in intro) using only transform/opacity + IntersectionObserver, all disabled with prefers-reduced-motion. Contrast at least 4.5:1, visible focus, skip link.

Write Kazakh and Russian as natural native text, not word-for-word translation. Then list what I must check myself.
```

## Complete response

The assistant worked with tools (downloaded fonts with npm, wrote files, ran a local server and Playwright checks, looked at screenshots) and then answered:

```
Первая версия сайта готова: 2 коммита, все автопроверки зелёные (21/21 локально).

e1e4ec0 T4: first vibe-coded version of the site (trilingual one-page, 404, .htaccess)
844a183 T4: save initial prompt, first output evidence and automated check script
+ коммит с обновлёнными README, AGENTS, LICENSES и документами

Что сделано
- src/index.html: шапка (лого, 7 ссылок, KK/RU/EN, кнопка меню), 8 секций с data-section, футер. Английский текст прямо в HTML как fallback без JS.
- src/assets/js/i18n.js: 104 ключа × 3 языка. main.js: определение языка (сохранённый → язык браузера → en), смена языка без перезагрузки, <html lang>, title и description, мобильное меню (Esc, клик снаружи), появление секций при скролле, подсветка активного раздела, прогресс-бар, параллакс сетки в intro.
- Стиль: графитовый фон, холодный циан-акцент, IBM Plex Mono для заголовков, Inter для текста, «терминал» с печатью whoami. Всё отключается при prefers-reduced-motion.
- 404.html на трёх языках, .htaccess: редирект на HTTPS, CSP и другие заголовки безопасности.
- tools/check_site.py: автопроверка (языки, html lang, секции, alt, скролл на 375 px, ошибки консоли, битые запросы, 404).

Где я отошёл от промпта (и почему)
1. JetBrains Mono → IBM Plex Mono. Проверил глифы: в JetBrains Mono нет ә ғ қ ң ұ һ, казахские заголовки были бы вперемешку двумя шрифтами.
2. Мобильное меню включается до 1100 px, а не до 768. На 768–1099 px русские и казахские пункты не влезали в шапку.
3. На 375 px в kk/ru intro вылезал на 17 px. Это было скрыто overflow-x: hidden, нашёл только замером элементов. Починил.
Всё это записано в docs/evidence/first_output.md и в журнале изменений требований.

Что проверить тебе (ты за это отвечаешь)
1. Казахский текст целиком, особенно: «Тәжірибе мен хобби», формулировка про «ПДД тест», «Қ. Сәтбаев атындағы №56 гимназия», «ЖЖЕ теориясы».
2. Описания предметов, особенно PP1 и PP2: я написал общие формулировки. Если у вас там конкретный язык или темы, скажи.
3. «ПДД тест»: я написал, что ты продаёшь доступ к платформе подготовки к теории. Верно?
4. Раздел «Планы»: «следующий шаг» я сформулировал из твоих фактов (от начального уровня к уверенному, практика защиты сетевых устройств). Ок или поменять?
5. Приватность: про хостинг написано, что InfinityFree может ставить технический cookie против ботов. Проверим на деплое.

Дальше
- Сделай git push.
- Скинь фото (желательно квадратное или портретное, без других людей).
- Регистрируйся на InfinityFree и создай поддомен: tsis01-24B032098 или похожий. Пароль вводишь сам.
- Позови друга на ручное тестирование, когда сайт будет онлайн.
```

## Output used

- All files in `src/` at commit e1e4ec0 (first usable output), evidence in `docs/evidence/first_output.md`, screenshots, check log.
- `tools/check_site.py` as the automated test for later stages.

## Problems found

- The requested heading font (JetBrains Mono) cannot render Kazakh letters ә ғ қ ң ұ һ.
- The 768 px menu breakpoint from my design did not fit Russian / Kazakh navigation labels.
- A 17 px horizontal overflow in kk/ru at 375 px was invisible because of `overflow-x: hidden`.
- The photo frame stretched over the whole width on mobile; the Kazakh terminal line was cut with an ellipsis.
- Subject descriptions for Principles of Programming 1 and 2 are generic; must be checked by me.

## Changes made

- Font, breakpoint and grid fixes made by the assistant before presenting (see first_output.md).
- Requirements (FR-10) and design documents updated to the new breakpoint and font; change logged in 01_requirements.md.

## Verification sources

- `tools/check_site.py` run on a local server: 21/21 passed (`docs/evidence/first_output_checks.txt`).
- Additional measurement script: no element wider than the viewport at 320, 375, 414, 768, 1024, 1100, 1180, 1280, 1440, 1920 px in all three languages.
- fontTools glyph check of the font files for Kazakh letters.
- Screenshots in `docs/evidence/first_output_*.png` reviewed visually.
