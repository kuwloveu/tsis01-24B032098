# Deployment and launch

## Hosting platforms (all must use HTTPS)

| Platform | Use | HTTPS |
| --- | --- | --- |
| InfinityFree (free plan), hosting account `if0_43614784` | Hosts the website (`htdocs/` = contents of `src/`) | Yes: free subdomain covered by InfinityFree's system-wide certificate; `.htaccess` redirects `http://` → `https://` and sends HSTS |
| GitHub, https://github.com/kuwloveu/tsis01-24B032098 | Public repository, source of truth, release tag | Yes |
| Claude (claude.ai) | Vibe-coding assistant (no hosting) | Yes |

No domain, hosting plan or AI subscription was bought.

## Public URL

**https://rr-khassanov.infinityfree.me**

History: the first hosting account (`if0_43608715`, `khassanov-ramazan.freedev.app`) was created on 2026-12-03 during an InfinityFree control-panel outage. Its FTP login never worked ("FTP login failed" in the File Manager, `530 Login authentication failed` in FileZilla over TLS), even after a password change. On 2026-12-04 a second hosting account was created and the site was deployed there (see `ai/exchange-04.md`, defect D-07 in 04_testing.md). The first account is not used.

## Release tag

`v1.0` on the final commit of the repository. The full 40-character SHA (`git rev-parse v1.0`) is entered in the submission form and in `submission/04_Demo.txt`.

## Launch date

- First upload: 2026-12-04, 23:19 (UTC+5), commit `f80fe0a`.
- Re-upload after the agentic-review fixes (R-01 … R-09): 2026-12-04, 23:37 (UTC+5), `src/` as of commit `11d3571` (sizes on the host match: index.html 17.07 KB, 404.html 2.22 KB, .htaccess 1.75 KB).
- Re-upload after the second review (V-01 … V-08, assets `?v=1.1`): 2026-12-05, 00:05 (UTC+5); checked on the hosted site ([checks_hosted_v2.txt](evidence/checks_hosted_v2.txt)).
- Re-upload after the refactoring (F-01 … F-03, V-09, assets `?v=1.2`): 2026-12-05, about 00:35 (UTC+5); checked on the hosted site ([checks_hosted_v3.txt](evidence/checks_hosted_v3.txt)).
- Release `v1.0`: after the manual user test and the final documents (see the tag date in the repository).

## Deployment procedure

1. Build a zip of the committed `src/` (including `.htaccess`, excluding `.DS_Store`).
2. InfinityFree dashboard → account → File Manager → `htdocs` → Upload & Extract.
3. Alternative route: `python3 tools/deploy_ftp.py <ftp-user>` uploads `src/` over FTPS. The password is asked interactively and never stored.
4. After every upload, open the site with a cache-busting query (`/?nocache=<date>`), then run the hosted checks below.

## Screenshots

- [Hosted, desktop, English](evidence/hosted_desktop_en.png)
- [Hosted, desktop, Russian](evidence/hosted_desktop_ru.png)
- [Hosted, desktop, Kazakh, v1.1](evidence/hosted_desktop_kk_v11.png)
- Mobile (375 px) screenshots of the same build: [Russian](evidence/local_mobile375_ru.png), [Kazakh, full page](evidence/local_mobile375_kk_full.png), [menu open](evidence/local_mobile375_menu_open.png)

## Checks on hosted site

Full log: [evidence/checks_hosted_v1.txt](evidence/checks_hosted_v1.txt). Run in Google Chrome on the author's laptop.

| Check | Result |
| --- | --- |
| HTTPS without certificate warnings | pass |
| `http://` → `https://` redirect | pass |
| KK / RU / EN change `<html lang>`, title and the h1 | pass |
| 8 `data-section` blocks; `lang-kk`, `lang-ru`, `lang-en`, `menu` test IDs | pass |
| All 11 resources status 200; no `http://` references; all images have alt | pass |
| Page weight | about 150 KB |
| `/no-such-page` returns status 404 with the site's own 404 page | pass |
| CSP from `.htaccess` active (inline script, external image, external fetch blocked) | pass |
| After the re-upload: `?v=1.0` on CSS/JS, review fixes present (checked with a cache-busting URL) | pass |
| After the second re-upload: `?v=1.1`, V-03 / V-07 / V-08 fixes present, three languages | pass ([checks_hosted_v2.txt](evidence/checks_hosted_v2.txt)) |
| After the refactoring re-upload: `?v=1.2`, three languages, markers, l33t labels, Esc | pass ([checks_hosted_v3.txt](evidence/checks_hosted_v3.txt)) |
| Mobile on a real phone (iPhone 17 Pro, Safari) | pass: manual test with another person, T-24 in tests.csv |

## Hosting limitations

- **Anti-bot check.** On the first visit InfinityFree runs a JavaScript check (redirect to `?i=1`) and sets the cookie `__test`. Visitors without JavaScript and simple bots do not reach the site.
- **External scanners.** Header scanners (securityheaders.com) receive the anti-bot page, so they report missing security headers. The headers were verified in a real browser instead.
- **Reliability.** During this project InfinityFree had a 23-hour control-panel outage, a 4-hour members-area outage and dashboard 504 errors (status.infinityfree.com).
- **Placeholder file.** InfinityFree's `index2.html` is still in `htdocs`; `index.html` is served first, so visitors do not see it.
- **Caching.** Browsers that cached the first upload could show old HTML until the cache expires. Since the re-upload, HTML is sent with `no-cache` and CSS/JS carry a version (`?v=1.2` now).
- **No server-side features.** The free plan has PHP and MySQL, but the site uses neither (no forms, no login).
