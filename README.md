# TSIS #01 personal website

## Student

- Khassanov Ramazan, student ID 24B032098
- KBTU, School of Information Technology and Engineering, Information Systems, 3rd year
- Software Engineering, group: Thu, 14 - 17

## Links

- Website: https://rr-khassanov.infinityfree.me (InfinityFree free subdomain, HTTPS)
- Repository: https://github.com/kuwloveu/tsis01-24B032098
- Vibe-coding assistant: Claude (claude.ai). The chat is private; the exact prompts and responses are in `ai/` (https://github.com/kuwloveu/tsis01-24B032098/tree/main/ai) and `submission/03_AI_Evidence.pdf`

## Scope

A one-page personal website in Kazakh, Russian and English with sections intro, education, subjects, activities, projects, plans, contact and privacy, plus a 404 page. Static HTML/CSS/JavaScript, no backend, no forms, no login, no cookies or analytics. Full scope, constraints and exclusions: `docs/01_requirements.md`.

## How to run

The site needs no build step.

```bash
# run locally
cd src
python3 -m http.server 8765
# open http://localhost:8765/

# automated checks (Python 3 + Playwright)
pip install playwright && python3 -m playwright install chromium
python3 tools/check_site.py http://localhost:8765/ /tmp/shots

# render diagrams
npx @mermaid-js/mermaid-cli -i docs/diagrams/component.mmd -o component.png
```

Deploy: upload the contents of `src/` (including the hidden `.htaccess`) into `htdocs/` of the InfinityFree account using the File Manager or FTP. See `docs/06_deployment.md`.

## Repository map

```
src/                 website as uploaded to htdocs/
  index.html, 404.html, .htaccess
  assets/css/        style.css
  assets/js/         i18n.js (kk/ru/en texts), main.js (behaviour)
  assets/img/        favicon, photo
  assets/fonts/      self-hosted woff2 + licence texts
docs/                T1–T8 documents, requirements.csv, tests.csv
  diagrams/          Mermaid sources, wireframes (SVG), rendered PNG
  evidence/          initial prompt, first output, screenshots, check logs
ai/                  AI exchanges exchange-01.md ...
tools/check_site.py  automated browser checks
submission/          files for the final submission
AGENTS.md            instructions for AI coding agents
LICENSES.md          sources and licenses of reused items
submission.json      data for the submission form
```

> This repository is public. Never commit passwords, tokens, test logins or private data.
> Every hosting platform and public URL used in this project must work over HTTPS.
