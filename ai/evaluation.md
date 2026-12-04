# My evaluation of the AI work

Tool: Claude (claude.ai, agent mode with file, terminal and browser tools), model Claude Opus 5.5, used as the vibe-coding assistant from 3 to 5 December 2026. Exchanges 06 and 07 were done by an independent reviewer sub-agent of the same tool, which had not seen how the code was written.

| # | Stage | What the AI did well | What I had to correct or reject | How I verified it |
| --- | --- | --- | --- | --- |
| 01 | planning | Asked questions before writing anything; caught missing decisions (group, contact, photo, checkpoints, testing partner) | Wrong year (2nd → 3rd), Aircrack-ng in my tools, a home lab as my "project"; my wish for a different repository name was against the guide | Assignment PDF, submission guide, my BIS report |
| 02 | implementation | Working trilingual site on the first try; ran its own checks and fixed three real problems (font without Kazakh letters, 768 px breakpoint, 17 px overflow) | Generic descriptions of two subjects I never took as described; the PDD Test wording | 21 automated checks, screenshots, my own reading of every kk/ru/en string |
| 03 | implementation | Turned my "decrypt" idea into an accessible version; argued me out of a splash screen that could break the grader | I changed the root-mode colour to red; I replaced PP1/PP2 with my real subjects | 28 checks, screenshots of the animation and l33t mode |
| 04 | debugging | Read the File Manager's network response, separated "general outage" from "this account is broken", refused to use the password I pasted | Its first guess (wait for the outage) was wrong; the FileZilla log decided it | FileZilla log, status page, the working second account |
| 05 | testing | Tested the hosted site in a real browser; noticed the header scanner was looking at the anti-bot page and proved the CSP another way | The privacy sentence "uses no cookies" was too absolute | Browser script output, `securitypolicyviolation` events, 404 status |
| 06 | review | Confirmed earlier fixes and found 8 new issues with file and line; the most important (an empty site if i18n.js fails) I had never tested | V-04 rejected, V-02 and V-05 accepted in a changed form | Reproduced every finding in the browser before deciding; 39 checks |
| 07 | refactoring | Found that my V-01 fix was still incomplete; proposed a smaller, clearer text lookup and said what NOT to refactor | Adjusted the split of `applyLangState` so `lang` stays `en` without a dictionary | 40 checks, hosted re-check of v1.2 |

## What worked

- **Context engineering beats a short prompt.** The implementation prompt pointed to the requirements, privacy and design documents and gave a closed list of facts, so the AI did not invent achievements.
- **Asking it to check its own output with tools** (Playwright, glyph checks, element measurements) found bugs that a screenshot would not show.
- **An independent reviewer agent** found problems that the writing agent and I had both missed.

## What did not work or needed care

- **The AI was confidently wrong more than once.** Examples: the general-outage theory for FTP, and the claim that its V-01 fix was complete. Every important claim had to be checked.
- **A crashed chat turn lost the exact prompt and response of the first reviewer.** I could not include it as evidence and ran a second, fully recorded review instead.
- **Generated SVG and PNG files carried hidden C2PA metadata**, which I found by file size and removed. The use of AI is disclosed in this document, LICENSES.md and README.md instead.
- **I made a security mistake myself** (pasting a password into the chat). The AI refused to use it; the account was abandoned.

## My responsibility

I reviewed every published fact, the Kazakh and Russian texts, and every review decision. I can explain the language switching, the CSP and `.htaccess` rules, the l33t mode, the tests and the deployment.
