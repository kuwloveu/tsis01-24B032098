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
