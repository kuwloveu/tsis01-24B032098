# Reflection (400-600 words)

## From first prompt to launch

I started with an assignment PDF, a template and three and a half days until the deadline. Before any code was written, I asked Claude to read everything and only ask me questions. It was the most useful step. It made me decide what I am willing to publish (my university e-mail, my TikTok and my work at "ПДД тест", but no phone, address or grades). It also corrected wrong assumptions early: I am in the 3rd year, not the 2nd, and my real project evidence is my security part of the Online Shop team project, not a home lab. My first implementation prompt then pointed the assistant to the requirements, privacy and design documents.

The first output already worked, but it was not what I had literally asked for. The heading font I requested had no Kazakh letters, the 768 px menu breakpoint did not fit the Russian and Kazakh menus, and the Kazakh intro overflowed on a phone by 17 px. In iteration 2 I replaced two subject descriptions with my real courses, rewrote the PDD Test text, added my photo and two ideas of my own: headings that "decrypt" and a hidden l33t mode behind `sudo`. I also dropped my first idea, a full-screen "hello in many languages" page you have to scroll past, because it could block the automated grader and keyboard users.

Deployment was the hardest part, and it was not about code. My first InfinityFree account was created during a long outage of their control panel, and its FTP login never worked, even after a password change. The FileZilla log showed that TLS worked and only the password was rejected. That convinced me to stop waiting and create a new account. I also pasted the FTP password into the chat by mistake; the assistant refused to use it.

## What I verified

- An automated Playwright script (32 checks) for languages, `<html lang>`, the grader markers, alt text, 375 px width, console errors, failed requests, reduced motion, the decrypt animation, the easter egg and the 404 page.
- The hosted site in my own Chrome: HTTPS, the HTTP→HTTPS redirect, all assets with status 200, page weight, the real 404 status and the Content-Security-Policy. The CSP was proven by real blocked requests, because external scanners only see the host's anti-bot page.
- An independent AI review. I accepted the real bugs (keyboard focus in the mobile menu, one Esc doing two things, language-button names, caching, a too absolute privacy sentence) and rejected suggestions that conflicted with my decisions, such as rewording Kazakh text I had already approved.
- The repository history for secrets, and every fact on the site against what I actually did.
- A manual test on a phone with another KBTU student (results in 04_testing.md).

## Remaining limitations

The Kazakh and Russian versions need JavaScript. Without it the page falls back to English. The free host adds an anti-bot cookie and occasional outages. The placeholder `index2.html` is still on the server. No supervision checkpoint with the teacher took place, so my requirements and design were never approved by anyone but me.

## Next improvement

I would generate three static language versions (`/kk/`, `/ru/`, `/en/`) at build time from the same dictionary. That way search engines and visitors without JavaScript get every language, and the client-side switcher keeps working. I would also add a short projects page with screenshots of my security tests and run accessibility checks with a screen reader, not only with scripts.
