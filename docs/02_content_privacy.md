# Content, privacy and ethics

## Content inventory (kk, ru, en)

All text lives in one dictionary file, `src/assets/js/i18n.js`, with the same keys for `kk`, `ru` and `en`. English is also written directly into `index.html` so the page is readable without JavaScript. Every Kazakh and Russian string is reviewed by the author (native Russian speaker, fluent in Kazakh).

| Section (`data-section`) | Content | kk | ru | en | Source / owner |
| --- | --- | --- | --- | --- | --- |
| navigation, buttons, title, meta description | Section names, language buttons, menu button, skip link, page title | yes | yes | yes | Author |
| `intro` | Name (Хасанов Рамазан / Khassanov Ramazan), one-paragraph introduction, cybersecurity focus, profile photo | yes | yes | yes | Author; photo taken of and owned by the author |
| `education` | KBTU, School of Information Technology and Engineering, Information Systems, 3rd year; Gymnasium No. 56 named after K. Satpayev | yes | yes | yes | Author |
| `subjects` | Computer Networks, Web Development, Architecture of Computer Systems, Algorithms and Data Structures, Databases, OOP, one line each | yes | yes | yes | Author (course names as in the KBTU curriculum) |
| `activities` | Kyokushin karate and boxing; singing and guitar; partner of the PDD Test information system (manages driving-school student logins and access as an individual entrepreneur, B2B); family electronics business (sold smartwatches, headphones and speakers from 13 to 16); TikTok @pddtest_ramazan (~5,000 followers, PDD theory and driving-test news) | yes | yes | yes | Author |
| `projects` | Security part of the BIS team project "Online Shop" — author's role: payments and security (scrypt hashing with hash upgrade, lockout after 5 wrong passwords in 15 minutes, CSRF and open-redirect protection, CSP and security headers, secret key outside code, 2-hour idle session timeout, payments table with one paid payment per order enforced by a unique index, 13 security tests); beginner-level tools: Nmap, Wireshark, Nessus, Hashcat, JCrypTool; network device hardening (SSH instead of Telnet, password encryption, ACL, port security) | yes | yes | yes | Author; facts from the author's BIS individual report; team repository github.com/AltairAbenov/BIS-Project (public) |
| `plans` | Goal: cybersecurity specialist; next steps | yes | yes | yes | Author |
| `contact` | E-mail r_khassanov@kbtu.kz, GitHub kuwloveu, TikTok @pddtest_ramazan | yes | yes | yes | Author |
| `privacy` | What the site stores (only language choice in localStorage), no cookies / analytics / forms | yes | yes | yes | Author |
| 404 page | Error message and link home | yes | yes | yes | Author |

External items:

| Item | Source | Owner | License |
| --- | --- | --- | --- |
| Profile photo | Provided by the author; cropped to 4:5, resized to 480×600, re-encoded as WebP and JPEG with all EXIF/metadata removed | Khassanov Ramazan | All rights reserved, used with the owner's consent |
| Icons (menu, external link, e-mail, GitHub, TikTok outline) | Inline SVG drawn for this site | Author | Same as the site; brand names used only as text labels |
| Fonts | Self-hosted via Fontsource (see LICENSES.md) | Font authors | SIL Open Font License 1.1 |

No certificates, diplomas or documents are published.

## Public / private / omitted

| Personal detail | Classification | Reason |
| --- | --- | --- |
| Full name | Public | Needed to identify the author |
| Student ID 24B032098 | Public in the repository name; appears on the site only inside the footer link to the source repository | Required by the course for the repository name; the repository is public anyway (decision R-04 in 05_ai_review.md) |
| University, school, major, year | Public | Required content |
| Previous school (gymnasium name and number) | Public | Required content; no years or class are given |
| Completed subjects | Public | Required content |
| Grades, GPA, transcript | Omitted | Forbidden by the brief |
| University e-mail | Public | The single contact channel |
| Phone number, WhatsApp | Omitted | Forbidden; also used for work |
| Home address, city district | Omitted | Forbidden |
| Date of birth, age | Omitted | Not needed |
| Photo of the author | Public | Author's own photo, author consents |
| Hobbies (karate, boxing, singing, guitar) | Public | Required content; no clubs, schedules or locations |
| Work as PDD Test partner (individual entrepreneur, B2B) | Public, without figures | Role only; no income, prices, client names, driving-school names, logins or accounts |
| Family electronics business | Public, general | No family names, business name, address or figures |
| TikTok account | Public | Public account owned by the author |
| GitHub username | Public | Professional link |
| Team members of the Online Shop project | Omitted on the site | Only the public repository link; no names of other people |
| Private repositories, hosting and e-mail credentials | Private | Never in the site, the repository or the submission |

## Permissions

- No other person appears in any photo or text on the site.
- The family business is mentioned without naming family members or the business; the author confirmed he is comfortable with that.
- The Online Shop repository is public (checked with `git ls-remote` on 2026-12-03). The site links to it and describes only the author's own part.

## Risk assessment: oversharing, copyright, false claims, bias, account security

| Risk | What could go wrong | Control |
| --- | --- | --- |
| Oversharing | A detail (school, TikTok, work) lets someone locate or profile the author | Classification table above; no locations, schedules, figures or family names; the author reviews the deployed site before release |
| Copyright | Copied text, photos, icons or fonts without a licence | Text written for this site; own photo; hand-drawn SVG icons; OFL fonts; every reused item listed in LICENSES.md; no reference-site content reused |
| False claims | AI-generated text inflates skills (e.g. "expert", invented ranks or awards) | Tools are described as "beginner level"; no karate/boxing ranks; every claim traced to a fact the author stated or to the BIS report; author checks all three languages |
| Bias in generated text | AI text in one language becomes more boastful, formal or gendered than the others; machine-sounding Kazakh | One dictionary with the same keys for all languages; the author compares kk/ru/en line by line; neutral wording |
| Account security | Takeover of GitHub, InfinityFree or e-mail lets an attacker change the site | Unique strong passwords stored in a password manager; two-factor authentication on GitHub; no credentials in the repository or history; the agent never types passwords |
| Spam | Public e-mail address attracts spam | University mailbox has a spam filter; accepted trade-off for a simple, reliable contact |

## Contact method

A `mailto:r_khassanov@kbtu.kz` link plus links to GitHub and TikTok. There is no contact form, so the site does not receive, process or store any visitor data. Only the university mailbox is exposed, which is already semi-public inside KBTU.
