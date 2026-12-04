# Requirements baseline

Project: TSIS #01 personal website of Khassanov Ramazan (24B032098), KBTU.
Machine-readable list of all requirements, user stories and acceptance criteria: [requirements.csv](requirements.csv).

## Target audience

| Audience | What they need from the site |
| --- | --- |
| Course teacher and graders (incl. an automated browser check) | Required sections, three languages, valid markers, HTTPS, evidence that the site matches the documents |
| Recruiters and internship mentors in cybersecurity / IT | Quick overview of education, security skills, project evidence and a contact |
| Fellow KBTU students | Who I am, what I study, how to reach me |
| Followers of my TikTok and people from my work | A trustworthy page about the person behind the account |

## User goals

- Read the whole site in Kazakh, Russian or English and switch language from any section in one click.
- Understand in under a minute who I am, what I study at KBTU and where I am heading (cybersecurity).
- See concrete evidence of skills (security part of the Online Shop team project, tools I can use) instead of vague claims.
- Contact me without the site exposing unnecessary personal data.
- Use the site comfortably on a phone (375 px) and on a desktop.

## Scope

In scope:
- One-page static website (landing page with anchored sections) plus a custom 404 page.
- Sections: intro, education, subjects, activities (incl. work experience), projects / skills, plans, contact, privacy.
- Full kk / ru / en versions of all content, navigation, buttons, page title and meta description.
- Responsive layout, keyboard-accessible navigation, scroll animations that respect `prefers-reduced-motion`.
- Deployment to InfinityFree (free subdomain, HTTPS).
- Engineering evidence: documents in `docs/`, AI exchanges in `ai/`, release tag `v1.0`.

## Constraints

- Deadline: 6 December 2026, 23:59 (UTC+5). Individual work.
- Hosting: InfinityFree free plan and free subdomain only; nothing is purchased (no domain, no hosting, no AI subscription).
- Static files only (HTML, CSS, JavaScript); no build step, no backend, no database.
- Public GitHub repository `tsis01-24B032098`: no secrets, phone numbers, address, grades or documents in the repository or its history.
- Markers required by the automated check: `data-testid="lang-kk|lang-ru|lang-en"`, `data-testid="menu"`, `data-section="…"`, `<html lang>` updated on switch.
- AI assistant used for vibe coding: Claude (claude.ai). Platform choice must be confirmed with the teacher.

## Risks

| ID | Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- | --- |
| RK-01 | Deadline is 3.5 days away; scope creep | High | High | Two short iterations; iteration 2 only polish |
| RK-02 | Incorrect or machine-sounding Kazakh text | Medium | High | Author reviews every kk string himself (native-level reader) |
| RK-03 | AI generates false claims (achievements, skills) | Medium | High | Every claim checked against facts given by the author; no ranks/medals invented |
| RK-04 | Oversharing personal data | Low | High | Content classified in 02_content_privacy.md; no phone, address, grades |
| RK-05 | InfinityFree limits (SSL activation delay, file manager quirks, ads/redirects) | Medium | Medium | Deploy early (iteration 1), record limitations in 06_deployment.md |
| RK-06 | Animations hurt performance or accessibility | Medium | Medium | CSS transforms/opacity only, IntersectionObserver, reduced-motion fallback |
| RK-07 | No supervision checkpoints held with the teacher | High | Medium | Recorded honestly in 08_checkpoints.md; ask for review before the deadline if possible |

## Exclusions

- No authentication or private area (no private content to protect; a login page would add attack surface without value).
- No contact form, comments or any server-side input processing; contact is a `mailto:` link.
- No analytics, cookies or third-party trackers.
- No grades, transcripts, certificates, phone number, home address or personal documents.
- No custom domain.

## Backlog and iterations

Priorities: high = needed for the definition of done, medium = expected quality, low = nice to have.

| Rank | Item | Requirements | Priority | Iteration | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Page skeleton with all eight sections and markers | FR-01, FR-03…FR-09 | high | 1 | planned |
| 2 | kk / ru / en dictionaries, language switch, `<html lang>`, saved choice | FR-01, FR-02, NFR-07 | high | 1 | planned |
| 3 | Responsive layout and mobile menu | FR-10, NFR-01 | high | 1 | planned |
| 4 | Real content for all sections (author-verified) | FR-03…FR-09 | high | 1 | planned |
| 5 | First deployment to InfinityFree over HTTPS | NFR-04 | high | 1 | planned |
| 6 | Accessibility pass (contrast, focus, alt, skip link) | NFR-02 | high | 2 | planned |
| 7 | Scroll / motion animations with reduced-motion fallback | FR-11, NFR-05 | medium | 2 | planned |
| 8 | Custom 404 page in three languages | FR-12 | medium | 2 | planned |
| 9 | Security headers via .htaccess, no external scripts | NFR-04 | medium | 2 | planned |
| 10 | Profile photo with alt text | FR-03 | medium | 2 | done |
| 11 | Decrypt animation of section headings | FR-13 | low | 2 | done |
| 12 | Hidden l33t mode easter egg | FR-14 | low | 2 | done |

Iteration 1 (3–4 Dec 2026): items 1–5, a working trilingual site on the public URL.
Iteration 2 (5–6 Dec 2026): items 6–10, tests, agentic review and corrections, release `v1.0`.

### Changes after supervision checkpoints

No supervision checkpoint with the teacher took place before this baseline was written (see 08_checkpoints.md). Changes made in each iteration are recorded here and in the commit history.

| Date | Source of change | Change |
| --- | --- | --- |
| 2026-12-03 | Baseline | Initial requirements (this document) |
| 2026-12-03 | Iteration 1, first build | FR-10: menu breakpoint changed from 768 px to 1100 px (kk/ru navigation did not fit at 768–1099 px). Heading font changed from JetBrains Mono to IBM Plex Mono (Kazakh letters missing). |
| 2026-12-04 | Iteration 2, author review | FR-05: Principles of Programming 1 and 2 replaced with Web Development and Architecture of Computer Systems. FR-06: PDD Test work described as managing driving-school student logins as an individual entrepreneur (B2B). |
| 2026-12-04 | Iteration 2, author idea | Added FR-13 (decrypt headings), FR-14 (l33t easter egg), US-09, AC-13, AC-14. Author's first idea, a full-screen multilingual "hello" splash that requires scrolling, was rejected: it could block the automated check and hurts keyboard and mobile use. |
| 2026-12-04 | Deployment | Site moved to a new InfinityFree account (https://rr-khassanov.infinityfree.me) because FTP login failed on the first account. |
| 2026-12-04 | Agentic review (05_ai_review.md) | FR-07 lists the payments part of the author's role; AC-09 reworded ("the author sets no cookies") because the hosting sets an anti-bot cookie; accessibility fixes R-01–R-03, caching R-05, scan line R-06, toast i18n R-07. |
