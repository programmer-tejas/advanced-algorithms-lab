"""Generate the static site.

Usage:  python3 tools/build.py

Output:
  index.html                 chooser: Advanced Algorithms Lab / IDT Lab
  aa/index.html              Advanced Algorithms home (cards, search, summary)
  aa/practicals/*.html       one page per algorithm practical
  idt/index.html             Industry 4.0 and Digital Transformation home
  idt/practicals/*.html      one page per IDT practical
  practicals/*.html          redirects from the old Advanced Algorithms URLs
  programs/*.zip             all Advanced Algorithms programs in one zip

Every program in programs/ is executed; the build stops if its output does
not exactly match the manual's expected output stored in tools/content.py.
"""
import builtins
import html
import io
import keyword
import subprocess
import sys
import tokenize
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from content import PRACTICALS, SITE  # noqa: E402
import content_idt as IDT  # noqa: E402

BUILTINS = set(dir(builtins))
KEYWORDS = set(keyword.kwlist)


# ------------------------------------------------------------ highlight
def highlight(src):
    """Tiny Python syntax highlighter built on the standard tokenize module."""
    lines = src.splitlines(keepends=True)
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln))

    def off(pos):
        return starts[pos[0] - 1] + pos[1]

    spans, prev_name, fdepth, fstart = [], None, 0, None
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        name = tokenize.tok_name[tok.type]
        if name == "FSTRING_START":
            if fdepth == 0:
                fstart = off(tok.start)
            fdepth += 1
            continue
        if fdepth:
            if name == "FSTRING_END":
                fdepth -= 1
                if fdepth == 0:
                    spans.append((fstart, off(tok.end), "s"))
            continue
        cls = None
        if tok.type == tokenize.NAME:
            if tok.string in KEYWORDS:
                cls = "k"
            elif prev_name in ("def", "class"):
                cls = "f"
            elif tok.string in BUILTINS:
                cls = "b"
        elif tok.type == tokenize.STRING:
            cls = "s"
        elif tok.type == tokenize.NUMBER:
            cls = "n"
        elif tok.type == tokenize.COMMENT:
            cls = "c"
        if cls:
            spans.append((off(tok.start), off(tok.end), cls))
        if tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            prev_name = tok.string if tok.type == tokenize.NAME else None

    out, pos = [], 0
    for s, e, cls in spans:
        out.append(html.escape(src[pos:s], quote=False))
        out.append(f'<span class="t{cls}">{html.escape(src[s:e], quote=False)}</span>')
        pos = e
    out.append(html.escape(src[pos:], quote=False))
    return "".join(out)


# ------------------------------------------------------------ run programs
def run_program(p):
    path = ROOT / "programs" / p["program"]
    res = subprocess.run([sys.executable, "-I", str(path)], capture_output=True,
                         text=True, timeout=20)
    if res.returncode != 0:
        sys.exit(f"FAIL {path.name}: exit {res.returncode}\n{res.stderr}")
    out = res.stdout.rstrip("\n")
    if out != p["expected"]:
        sys.exit(f"FAIL {path.name}: output differs from manual\n--- got\n{out}\n--- expected\n{p['expected']}")
    return path.read_text(), out


# ------------------------------------------------------------ shared templates
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' "
           "height='32' rx='7' fill='%231d4ed8'/%3E%3Ctext x='16' y='22' font-family='Arial' font-size='14' "
           "font-weight='700' fill='white' text-anchor='middle'%3ELAB%3C/text%3E%3C/svg%3E")


def head(title, prefix, desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
"""


def foot(text, prefix):
    return f"""<footer class="foot"><div class="wrap">{text}</div></footer>
<script src="{prefix}assets/app.js" defer></script>
</body>
</html>
"""


AA_FOOT = "Advanced Algorithms Lab · Practical Code &amp; Viva Revision · Content based on the LP-I Advanced Algorithms lab manual."
IDT_FOOT = "Industry 4.0 and Digital Transformation Lab · Viva Revision · Content based on the IDT laboratory manual (Practicals 01–08)."


def kind_tag(kind):
    k = kind.lower().replace(" ", "-").replace("·", "").replace("/", "-").replace("--", "-")
    return f'<span class="tag tag-{k}">{kind}</span>'


def topbar(prev_p, next_p, pos, home_label):
    prev_a = (f'<a href="{prev_p["slug"]}.html" title="Previous: {prev_p["title"]}">‹ Prev</a>'
              if prev_p else '<span class="off">‹ Prev</span>')
    next_a = (f'<a href="{next_p["slug"]}.html" title="Next: {next_p["title"]}">Next ›</a>'
              if next_p else '<span class="off">Next ›</span>')
    return f"""<header class="topbar">
  <div class="wrap topbar-in">
    <a class="home-link" href="../index.html">← Back to Home</a>
    <span class="crumb">{home_label} · {pos}</span>
    <span class="topnav">{prev_a}{next_a}</span>
  </div>
</header>"""


def pager(prev_p, next_p, word):
    a = (f'<a class="pg prev" href="{prev_p["slug"]}.html"><small>← Previous · {word} {prev_p["num"]}</small>'
         f'<span>{prev_p.get("short", prev_p["title"])}</span></a>') if prev_p else '<span class="pg empty"></span>'
    b = (f'<a class="pg next" href="{next_p["slug"]}.html"><small>Next · {word} {next_p["num"]} →</small>'
         f'<span>{next_p.get("short", next_p["title"])}</span></a>') if next_p else '<span class="pg empty"></span>'
    return f'<nav class="pager" aria-label="Practical navigation">{a}{b}</nav>'


def neighbours(items, i):
    return (items[i - 1] if i > 0 else None), (items[i + 1] if i < len(items) - 1 else None)


def subject_home(title, subtitle, note, cards, extra_top, extra_bottom, count, placeholder):
    return f"""<body>
<header class="hero">
  <div class="wrap">
    <a class="all-labs" href="../index.html">← All labs</a>
    <h1>{title}</h1>
    <p class="sub">{subtitle}</p>
    <p class="hero-note">{note}</p>
  </div>
</header>
<main class="wrap">
  <div class="search-row">
    <label for="q" class="sr-only">Search practicals</label>
    <input id="q" type="search" placeholder="{placeholder}" autocomplete="off">
    <span id="count" class="count" aria-live="polite">{count} practicals</span>
  </div>
  {extra_top}
  <div id="grid" class="grid">
{chr(10).join(cards)}
  </div>
  <p id="empty" class="empty" hidden>No practical matches your search.</p>
  {extra_bottom}
</main>
"""


def card(href, p, search):
    return f"""<a class="pcard" href="{href}" data-search="{html.escape(search.lower())}">
  <span class="pnum">{p["num"]}</span>
  <span class="pbody">
    <small>{p["label"]}</small>
    <strong>{p.get("short", p["title"])}</strong>
    <span class="pblurb">{p["blurb"]}</span>
    {kind_tag(p["kind"])}
  </span>
</a>"""


# ------------------------------------------------------------ Advanced Algorithms
def aa_practical_page(i, p, code, output):
    prev_p, next_p = neighbours(PRACTICALS, i)
    c = p["complexity"]
    manual_note = (f'<p class="callout info"><strong>Note from the manual:</strong> {p["manual_note"]}</p>'
                   if p.get("manual_note") else "")
    viva = "".join(f"<li><strong>{k}:</strong> {v}</li>" for k, v in p["viva"])
    title = f'Exp {p["num"]} · {p["title"]} — {SITE["title"]}'
    lines = code.count("\n")
    return head(title, "../../", f'{p["title"]}: aim, theory, example, Python program, complexity and viva points.') + f"""<body id="top">
{topbar(prev_p, next_p, f"{i + 1} of {len(PRACTICALS)}", "Advanced Algorithms")}
<main class="wrap page">
  <div class="page-head">
    <div class="eyebrow">{p["label"]} {kind_tag(p["kind"])}</div>
    <h1>{p["title"]}</h1>
    <nav class="jump" aria-label="Sections">
      <a href="#aim">Aim</a><a href="#theory">Theory</a><a href="#example">Example</a>
      <a href="#program">Program</a><a href="#complexity">Complexity</a><a href="#viva">Viva</a>
    </nav>
  </div>
  {manual_note}
  <section id="aim" class="card"><h2><span class="sec">A</span>Aim</h2><p>{p["aim"]}</p></section>
  <section id="theory" class="card"><h2><span class="sec">B</span>Theory / Definition</h2>{p["theory"]}</section>
  <section id="example" class="card"><h2><span class="sec">C</span>Working with a Small Example</h2>{p["example"]}</section>
  <section id="program" class="card"><h2><span class="sec">D</span>Python Program</h2>
    <div class="code-box">
      <div class="code-bar">
        <span>{p["program"]} · {lines} lines</span>
        <span class="code-actions">
          <button type="button" class="copy-btn" data-target="code">Copy Code</button>
          <a class="dl-btn" href="../../programs/{p["program"]}" download="{p["program"]}">Download .py</a>
        </span>
      </div>
      <pre class="code"><code id="code">{highlight(code)}</code></pre>
    </div>
    <h3>Output <small>(captured by running the program)</small></h3>
    <pre class="output">{html.escape(output)}</pre>
  </section>
  <section id="complexity" class="card"><h2><span class="sec">E</span>Complexity Analysis</h2>
    <div class="tbl-wrap"><table class="cx">
      <thead><tr><th>Case</th><th>Time complexity</th></tr></thead>
      <tbody>
        <tr><td>Best case</td><td><code>{c["best"]}</code></td></tr>
        <tr><td>Average case</td><td><code>{c["avg"]}</code></td></tr>
        <tr><td>Worst case</td><td><code>{c["worst"]}</code></td></tr>
        <tr class="space"><td>Space complexity</td><td><code>{c["space"]}</code></td></tr>
      </tbody>
    </table></div>
    <p class="cx-note">{c["note"]}</p>
  </section>
  <section id="viva" class="card"><h2><span class="sec">F</span>Important Viva Points</h2><ul class="viva">{viva}</ul></section>
  {pager(prev_p, next_p, "Exp")}
  <p class="back-bottom"><a href="../index.html">← Back to Home</a> · <a href="#top">Top ↑</a></p>
</main>
""" + foot(AA_FOOT, "../../")


def aa_index():
    cards = [card(f'practicals/{p["slug"]}.html', p,
                  " ".join([p["num"], "exp", "experiment", p["title"], p["kind"], p["keywords"]]))
             for p in PRACTICALS]
    rows = "".join(
        f'<tr><td><a href="practicals/{p["slug"]}.html">{p["num"]}</a></td><td>{p["title"]}</td><td>{p["kind"]}</td>'
        f'<td><code>{p["complexity"]["best"]}</code></td><td><code>{p["complexity"]["avg"]}</code></td>'
        f'<td><code>{p["complexity"]["worst"]}</code></td><td><code>{p["complexity"]["space"]}</code></td></tr>'
        for p in PRACTICALS)
    top = """<p class="dl-all"><a class="dl-btn" href="../programs/advanced-algorithms-lab-programs.zip" download>Download all programs (.zip)</a>
  <span>Every practical page also has <b>Copy Code</b> and <b>Download .py</b> buttons.</span></p>
  <p class="manual-note"><strong>Manual structure:</strong> the manual has 10 experiments. Experiment 1 has two parts
  (1A Merge Sort, 1B Insertion Sort), so there are 11 practical pages. Experiment 5 repeats Insertion Sort and Experiment 9
  uses Merge Sort as its divide and conquer example, because the syllabus lists them as separate questions.</p>"""
    bottom = f"""<section class="card summary">
    <h2>Complexity at a glance</h2>
    <div class="tbl-wrap"><table>
      <thead><tr><th>Exp</th><th>Algorithm</th><th>Type</th><th>Best</th><th>Average</th><th>Worst</th><th>Space</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </section>"""
    return (head(SITE["title"], "../", "Advanced Algorithms Lab practical code and viva revision: theory, examples, "
                 "Python programs and complexity.")
            + subject_home(SITE["title"], SITE["subtitle"],
                           "10 experiments from the lab manual · Aim · Theory · Example · Python program · Complexity · Viva",
                           cards, top, bottom, len(PRACTICALS), "Search practicals… e.g. sort, greedy, MST, 7")
            + foot(AA_FOOT, "../"))


# ------------------------------------------------------------ IDT
def idt_practical_page(i, p):
    items = IDT.PRACTICALS
    prev_p, next_p = neighbours(items, i)
    results = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in p["results"])
    qa = "".join(f'<li class="qa"><p class="q"><span class="qn">Q{n}.</span> {q}</p><p class="qa-ans">{a}</p></li>'
                 for n, (q, a) in enumerate(p["viva"], start=1))
    title = f'Practical {p["num"]} · {p["short"]} — {IDT.SUBJECT["title"]}'
    return head(title, "../../", f'{p["title"]}: aim, key concepts, example, key results and top 10 viva questions.') + f"""<body id="top">
{topbar(prev_p, next_p, f"{i + 1} of {len(items)}", "IDT")}
<main class="wrap page">
  <div class="page-head">
    <div class="eyebrow">{p["label"]} {kind_tag(p["kind"])}</div>
    <h1>{p["title"]}</h1>
    <nav class="jump" aria-label="Sections">
      <a href="#aim">Aim</a><a href="#concepts">Concepts</a><a href="#example">Example</a>
      <a href="#results">Key Results</a><a href="#viva">Top 10 Viva</a>
    </nav>
  </div>
  <section id="aim" class="card"><h2><span class="sec">A</span>Aim</h2><p>{p["aim"]}</p></section>
  <section id="concepts" class="card"><h2><span class="sec">B</span>Key Concepts</h2>{p["concepts"]}</section>
  <section id="example" class="card"><h2><span class="sec">C</span>Working &amp; Example</h2>{p["example"]}</section>
  <section id="results" class="card"><h2><span class="sec">D</span>Key Results to Remember</h2>
    <div class="tbl-wrap"><table class="results"><tbody>{results}</tbody></table></div>
  </section>
  <section id="viva" class="card"><h2><span class="sec">E</span>Top 10 Viva Questions</h2>
    <div class="qa-bar"><span>Short, easy answers with examples from the manual.</span>
      <button type="button" class="toggle-ans dl-btn" aria-pressed="false">Hide answers (self-test)</button></div>
    <ol class="qa-list">{qa}</ol>
  </section>
  {pager(prev_p, next_p, "Practical")}
  <p class="back-bottom"><a href="../index.html">← Back to Home</a> · <a href="#top">Top ↑</a></p>
</main>
""" + foot(IDT_FOOT, "../../")


def idt_index():
    items = IDT.PRACTICALS
    cards = [card(f'practicals/{p["slug"]}.html', p,
                  " ".join([p["num"], str(int(p["num"])), "practical", p["title"], p["kind"], p["keywords"],
                            " ".join(q for q, _ in p["viva"])]))
             for p in items]
    rows = "".join(
        f'<tr><td><a href="practicals/{p["slug"]}.html">{p["num"]}</a></td><td>{p["short"]}</td><td>{p["kind"]}</td>'
        f'<td>{p["results"][0][0]}: {p["results"][0][1]}</td></tr>' for p in items)
    top = """<p class="manual-note">Each practical page has the aim, key concepts in simple words, a worked example with the
  manual's numbers, key results to remember, and the <strong>top 10 viva questions</strong> with short answers.
  Tip: search also matches viva questions, e.g. “QoS”, “OEE”, “Merkle”, “NPV”.</p>"""
    bottom = f"""<section class="card summary">
    <h2>Headline result of each practical</h2>
    <div class="tbl-wrap"><table>
      <thead><tr><th>#</th><th>Practical</th><th>Domain</th><th>Key result</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </section>"""
    s = IDT.SUBJECT
    return (head(s["title"], "../", "Industry 4.0 and Digital Transformation lab: key concepts, results and top 10 viva "
                 "questions for each practical.")
            + subject_home(s["title"], s["subtitle"], s["note"], cards, top, bottom, len(items),
                           "Search practicals… e.g. MQTT, PLC, digital twin, OEE, 06")
            + foot(IDT_FOOT, "../"))


# ------------------------------------------------------------ chooser + redirects
def root_index():
    def lab(href, title, sub, lines, n):
        return f"""<a class="lab" href="{href}">
    <span class="lab-n">{n}</span>
    <strong>{title}</strong>
    <span class="lab-sub">{sub}</span>
    <span class="lab-lines">{lines}</span>
    <span class="lab-go">Open →</span>
  </a>"""
    labs = (lab("aa/index.html", SITE["title"], "Practical Code &amp; Viva Revision",
                "10 experiments (11 pages) · sorting, greedy, DP · Python programs with Copy &amp; Download", "AA")
            + lab("idt/index.html", IDT.SUBJECT["title"], "Concepts, Key Results &amp; Viva Revision",
                  "8 practicals · IIoT, PLC, ML, digital twin, edge, blockchain, OEE, RAMI 4.0 · Top 10 viva Q&amp;A each",
                  "IDT"))
    return head("Lab Practical Revision", "", "Practical exam and viva revision: Advanced Algorithms Lab and Industry 4.0 "
                "and Digital Transformation Lab.") + f"""<body>
<header class="hero">
  <div class="wrap">
    <h1>Lab Practical Revision</h1>
    <p class="sub">Choose your lab</p>
  </div>
</header>
<main class="wrap">
  <div class="labs">
  {labs}
  </div>
</main>
""" + foot("Lab Practical Revision · Advanced Algorithms Lab · Industry 4.0 and Digital Transformation Lab", "")


def redirect_page(target):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{target}">
<title>Moved</title></head>
<body><p>This page has moved: <a href="{target}">{target}</a></p></body></html>
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def main():
    for folder in ("aa/practicals", "idt/practicals", "practicals"):
        for old in (ROOT / folder).glob("*.html"):
            old.unlink()

    for i, p in enumerate(PRACTICALS):
        code, output = run_program(p)
        write(ROOT / "aa/practicals" / f'{p["slug"]}.html', aa_practical_page(i, p, code, output))
        write(ROOT / "practicals" / f'{p["slug"]}.html', redirect_page(f'../aa/practicals/{p["slug"]}.html'))
        print(f'ok  AA  Exp {p["num"]:>3}  {p["title"]:<32} (program output matches manual)')
    write(ROOT / "aa/index.html", aa_index())

    zpath = ROOT / "programs" / "advanced-algorithms-lab-programs.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in PRACTICALS:
            info = zipfile.ZipInfo(p["program"], date_time=(2026, 1, 1, 0, 0, 0))  # fixed date: stable zip
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (ROOT / "programs" / p["program"]).read_text())

    for i, p in enumerate(IDT.PRACTICALS):
        assert len(p["viva"]) == 10, f'{p["slug"]}: expected 10 viva questions'
        write(ROOT / "idt/practicals" / f'{p["slug"]}.html', idt_practical_page(i, p))
        print(f'ok  IDT P{p["num"]}  {p["short"]}')
    write(ROOT / "idt/index.html", idt_index())

    write(ROOT / "index.html", root_index())
    print("ok  index.html (chooser), aa/index.html, idt/index.html, redirects, zip")


if __name__ == "__main__":
    main()
