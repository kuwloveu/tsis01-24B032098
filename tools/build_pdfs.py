"""Build submission/01_Report.pdf and submission/03_AI_Evidence.pdf from the Markdown/CSV sources.

Usage (repository root): python3 tools/build_pdfs.py
Needs: Python 3, `pip install markdown playwright`, `python3 -m playwright install chromium`.
The PDFs contain the same text as docs/*.md, docs/*.csv and ai/*.md (generated, not edited by hand).
"""
import csv
import html
import os
import re
import sys

import markdown
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS = os.path.join(ROOT, "docs")
FONTS = "file://" + os.path.join(ROOT, "src", "assets", "fonts")

CSS = """
@font-face { font-family: Inter; src: url('%(f)s/inter-latin-wght-normal.woff2'); unicode-range: U+0000-00FF, U+2000-206F; font-weight: 100 900; }
@font-face { font-family: Inter; src: url('%(f)s/inter-cyrillic-wght-normal.woff2'); unicode-range: U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116; font-weight: 100 900; }
@font-face { font-family: Inter; src: url('%(f)s/inter-cyrillic-ext-wght-normal.woff2'); unicode-range: U+0460-052F; font-weight: 100 900; }
@font-face { font-family: Plex; src: url('%(f)s/ibm-plex-mono-latin-400-normal.woff2'); unicode-range: U+0000-00FF, U+2000-206F; }
@font-face { font-family: Plex; src: url('%(f)s/ibm-plex-mono-cyrillic-400-normal.woff2'); unicode-range: U+0400-045F, U+0490-0491, U+04B0-04B1; }
@font-face { font-family: Plex; src: url('%(f)s/ibm-plex-mono-cyrillic-ext-400-normal.woff2'); unicode-range: U+0460-052F; }
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: Inter, 'DejaVu Sans', sans-serif; font-size: 11pt; line-height: 1.45; color: #111; }
h1 { font-size: 20pt; margin: 0 0 10pt; page-break-before: always; border-bottom: 2px solid #0b7285; padding-bottom: 4pt; }
h1.first, .cover h1 { page-break-before: avoid; }
h2 { font-size: 14pt; margin: 16pt 0 6pt; color: #0b7285; }
h3 { font-size: 12pt; margin: 12pt 0 4pt; }
table { border-collapse: collapse; width: 100%%; margin: 6pt 0 10pt; font-size: 8.5pt; }
th, td { border: 1px solid #bbb; padding: 3pt 4pt; vertical-align: top; text-align: left; overflow-wrap: break-word; word-break: normal; hyphens: manual; }
td.nw, th.nw { white-space: nowrap; overflow-wrap: normal; }
th { background: #e9f5f7; }
tr { page-break-inside: avoid; }
code, pre { font-family: Plex, 'DejaVu Sans Mono', monospace; font-size: 8.5pt; }
pre { background: #f4f6f8; border: 1px solid #ddd; padding: 6pt; white-space: pre-wrap; word-break: break-word; }
img { max-width: 100%%; max-height: 170mm; display: block; margin: 6pt auto; border: 1px solid #ddd; }
.cover { text-align: left; margin-top: 40mm; }
.cover p { font-size: 12pt; margin: 4pt 0; }
.small { font-size: 9pt; color: #555; }
a { color: #0b7285; text-decoration: none; }
""" % {"f": FONTS}


def md(path):
    text = open(path, encoding="utf-8").read()
    if text.startswith("---"):
        front, text = text[3:].split("---", 1)
        rows = "".join("<tr><th>%s</th><td>%s</td></tr>" % tuple(html.escape(x.strip()) for x in line.split(":", 1))
                       for line in front.strip().splitlines() if ":" in line)
        text = "<table>%s</table>\n\n%s" % (rows, text)
    # Python-Markdown needs a blank line before a list that follows a paragraph line
    text = re.sub(r"(?m)^(?!\s*[-*+] |\s*\d+\. |\s*$|\|)(.+)\n(?=\s*(?:[-*+] |\d+\. ))", r"\1\n\n", text)
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    base = os.path.dirname(path)

    def fix_img(m):
        src = m.group(1)
        if not src.startswith(("http", "file:")):
            src = "file://" + os.path.normpath(os.path.join(base, src))
        return 'src="%s"' % src
    return re.sub(r'src="([^"]+)"', fix_img, out)


SHORT = {"id", "type", "parent", "priority", "iteration", "test_id", "ac_id", "result", "date"}


def csv_table(path, columns=None):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    cols = columns or list(rows[0].keys())
    cls = lambda c: ' class="nw"' if c in SHORT else ""
    head = "".join("<th%s>%s</th>" % (cls(c), html.escape(c)) for c in cols)
    body = "".join("<tr>%s</tr>" % "".join("<td%s>%s</td>" % (cls(c), html.escape(r.get(c, "") or "")) for c in cols) for r in rows)
    return "<table><tr>%s</tr>%s</table>" % (head, body)


def traceability():
    req = list(csv.DictReader(open(os.path.join(DOCS, "requirements.csv"), encoding="utf-8")))
    tests = list(csv.DictReader(open(os.path.join(DOCS, "tests.csv"), encoding="utf-8")))
    by_id = {r["id"]: r for r in req}
    out = ["<table><tr><th>AC</th><th>User story</th><th>Requirement</th><th>Tests</th><th>Result</th></tr>"]
    for r in req:
        if r["type"] != "AC":
            continue
        us = by_id.get(r["parent"], {})
        fr = us.get("parent", "")
        ts = [t for t in tests if t["ac_id"] == r["id"]]
        out.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            r["id"], html.escape(us.get("id", "")), html.escape(fr),
            ", ".join(t["test_id"] for t in ts) or "<b>none</b>",
            ", ".join(sorted({t["result"] for t in ts})) or "-"))
    out.append("</table>")
    return "".join(out)


def figure(rel, caption):
    return '<p><img src="file://%s"></p><p class="small">%s</p>' % (os.path.join(ROOT, rel), html.escape(caption))


def page(title, body):
    return "<!DOCTYPE html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>%s</body></html>" % (
        html.escape(title), CSS, body)


def render(html_text, out_pdf):
    tmp = out_pdf + ".html"
    open(tmp, "w", encoding="utf-8").write(html_text)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto("file://" + tmp)
        pg.wait_for_timeout(500)
        pg.pdf(path=out_pdf, format="A4", print_background=True,
               display_header_footer=True, header_template="<span></span>",
               footer_template="<div style='font-size:8px;width:100%;text-align:center;color:#777'>"
                               "TSIS #01 · Khassanov Ramazan · 24B032098 · <span class='pageNumber'></span>/<span class='totalPages'></span></div>",
               margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"})
        b.close()
    os.remove(tmp)
    print("built", os.path.relpath(out_pdf, ROOT))


def report():
    parts = ["""<div class='cover'><h1 class='first'>TSIS #01 — Personal website: report</h1>
<p><b>Student:</b> Khassanov Ramazan, 24B032098</p>
<p><b>Course:</b> Software Engineering, KBTU · group Thu, 14 - 17</p>
<p><b>Website:</b> https://rr-khassanov.infinityfree.me</p>
<p><b>Repository:</b> https://github.com/kuwloveu/tsis01-24B032098 (release tag v1.0)</p>
<p><b>Vibe-coding assistant:</b> Claude (claude.ai), model Claude Opus 5.5</p>
<p class='small'>Generated by tools/build_pdfs.py from docs/*.md and docs/*.csv; the Markdown and CSV files are the working sources.</p>
<h2>Contents</h2><ol>
<li>Requirements, backlog and change log (T1)</li><li>Requirements list (requirements.csv)</li>
<li>Content, privacy and ethics (T2)</li><li>Design, diagrams and decisions (T3)</li>
<li>Traceability: acceptance criteria → tests</li><li>Testing, security and quality (T6) and test results</li>
<li>AI workflow and agentic review (T7)</li><li>Deployment and launch evidence (T8)</li>
<li>Reflection</li><li>Supervision checkpoints</li></ol></div>"""]
    parts.append(md(os.path.join(DOCS, "01_requirements.md")))
    parts.append("<h1>Requirements list (docs/requirements.csv)</h1>" + csv_table(os.path.join(DOCS, "requirements.csv")))
    parts.append(md(os.path.join(DOCS, "02_content_privacy.md")))
    parts.append(md(os.path.join(DOCS, "03_design.md")))
    parts.append("<h2>Diagrams</h2>"
                 + figure("docs/diagrams/sitemap.png", "Sitemap (docs/diagrams/sitemap.mmd)")
                 + figure("docs/diagrams/wireframe_desktop.png", "Desktop wireframe (docs/diagrams/wireframe_desktop.svg)")
                 + figure("docs/diagrams/wireframe_mobile.png", "Mobile wireframe (docs/diagrams/wireframe_mobile.svg)")
                 + figure("docs/diagrams/sequence_language_switch.png", "Sequence diagram: page load and language switch")
                 + figure("docs/diagrams/component.png", "Component diagram of the static site"))
    parts.append("<h1>Traceability: acceptance criteria → tests</h1><p>Generated from docs/requirements.csv and docs/tests.csv.</p>" + traceability())
    parts.append(md(os.path.join(DOCS, "04_testing.md")))
    parts.append("<h2>Test results (docs/tests.csv)</h2>" + csv_table(os.path.join(DOCS, "tests.csv")))
    parts.append(md(os.path.join(DOCS, "05_ai_review.md")))
    parts.append(md(os.path.join(DOCS, "06_deployment.md")))
    parts.append(figure("docs/evidence/hosted_desktop_en.png", "Hosted site, desktop, English"))
    parts.append(figure("docs/evidence/local_mobile375_ru.png", "Mobile 375 px, Russian (same build, local)") + figure("docs/evidence/review2_mobile_leet.png", "Mobile 375 px, l33t mode with compact root badge"))
    parts.append(md(os.path.join(DOCS, "07_reflection.md")))
    parts.append(md(os.path.join(DOCS, "08_checkpoints.md")))
    render(page("TSIS #01 Report — Khassanov Ramazan", "\n".join(parts)), os.path.join(ROOT, "submission", "01_Report.pdf"))


def ai_evidence():
    files = sorted(f for f in os.listdir(os.path.join(ROOT, "ai")) if re.match(r"exchange-\d+\.md$", f))
    parts = ["""<div class='cover'><h1 class='first'>TSIS #01 — AI evidence</h1>
<p><b>Student:</b> Khassanov Ramazan, 24B032098</p>
<p><b>Tool:</b> Claude (claude.ai), model Claude Opus 5.5</p>
<p>Exact prompts and complete responses of %d exchanges (ai/exchange-NN.md), followed by my evaluation (ai/evaluation.md).
Passwords pasted by mistake are removed and marked as such; nothing else was edited.</p>
<p class='small'>Generated by tools/build_pdfs.py from ai/*.md.</p></div>""" % len(files)]
    for f in files:
        n = int(re.findall(r"\d+", f)[0])
        parts.append("<h1>Exchange %02d</h1>" % n + md(os.path.join(ROOT, "ai", f)))
    ev = os.path.join(ROOT, "ai", "evaluation.md")
    if os.path.exists(ev):
        parts.append(md(ev))
    render(page("TSIS #01 AI evidence — Khassanov Ramazan", "\n".join(parts)), os.path.join(ROOT, "submission", "03_AI_Evidence.pdf"))


if __name__ == "__main__":
    which = sys.argv[1:] or ["report", "ai"]
    if "report" in which:
        report()
    if "ai" in which:
        ai_evidence()
