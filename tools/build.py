"""Generate the static site: index.html + practicals/*.html.

Usage:  python3 tools/build.py

Every program in programs/ is executed; the build stops if its output does
not exactly match the manual's expected output stored in tools/content.py.
The page shows the real output captured from that run.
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


# ------------------------------------------------------------ templates
def head(title, prefix, desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231d4ed8'/%3E%3Ctext x='16' y='22' font-family='Arial' font-size='15' font-weight='700' fill='white' text-anchor='middle'%3EAA%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
"""


FOOT = """<footer class="foot"><div class="wrap">Advanced Algorithms Lab · Practical Code &amp; Viva Revision ·
Content based on the LP-I Advanced Algorithms lab manual.</div></footer>
"""


def kind_tag(kind):
    k = kind.lower().replace(" ", "-")
    return f'<span class="tag tag-{k}">{kind}</span>'


def practical_page(i, p, code, output):
    prev_p = PRACTICALS[i - 1] if i > 0 else None
    next_p = PRACTICALS[i + 1] if i < len(PRACTICALS) - 1 else None
    c = p["complexity"]
    pos = f"{i + 1} of {len(PRACTICALS)}"

    def pager(cls):
        a = (f'<a class="pg prev" href="{prev_p["slug"]}.html"><small>← Previous · Exp {prev_p["num"]}</small>'
             f'<span>{prev_p["title"]}</span></a>') if prev_p else '<span class="pg empty"></span>'
        b = (f'<a class="pg next" href="{next_p["slug"]}.html"><small>Next · Exp {next_p["num"]} →</small>'
             f'<span>{next_p["title"]}</span></a>') if next_p else '<span class="pg empty"></span>'
        return f'<nav class="pager {cls}" aria-label="Practical navigation">{a}{b}</nav>'

    manual_note = (f'<p class="callout info"><strong>Note from the manual:</strong> {p["manual_note"]}</p>'
                   if p.get("manual_note") else "")
    viva = "".join(f"<li><strong>{k}:</strong> {v}</li>" for k, v in p["viva"])
    title = f'Exp {p["num"]} · {p["title"]} — {SITE["title"]}'
    lines = code.count("\n")

    return head(title, "../", f'{p["title"]}: aim, theory, example, Python program, complexity and viva points.') + f"""<body id="top">
<header class="topbar">
  <div class="wrap topbar-in">
    <a class="home-link" href="../index.html">← Back to Home</a>
    <span class="crumb">{pos}</span>
    <span class="topnav">
      {f'<a href="{prev_p["slug"]}.html" title="Previous: {prev_p["title"]}">‹ Prev</a>' if prev_p else '<span class="off">‹ Prev</span>'}
      {f'<a href="{next_p["slug"]}.html" title="Next: {next_p["title"]}">Next ›</a>' if next_p else '<span class="off">Next ›</span>'}
    </span>
  </div>
</header>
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
          <a class="dl-btn" href="../programs/{p["program"]}" download="{p["program"]}">Download .py</a>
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
  {pager("bottom")}
  <p class="back-bottom"><a href="../index.html">← Back to Home</a> · <a href="#top">Top ↑</a></p>
</main>
{FOOT}<script src="../assets/app.js" defer></script>
</body>
</html>
"""


def index_page():
    cards = []
    for p in PRACTICALS:
        search = " ".join([p["num"], "exp", "experiment", p["title"], p["kind"], p["keywords"]]).lower()
        cards.append(f"""<a class="pcard" href="practicals/{p["slug"]}.html" data-search="{html.escape(search)}">
  <span class="pnum">{p["num"]}</span>
  <span class="pbody">
    <small>{p["label"]}</small>
    <strong>{p["title"]}</strong>
    <span class="pblurb">{p["blurb"]}</span>
    {kind_tag(p["kind"])}
  </span>
</a>""")
    rows = "".join(
        f'<tr><td><a href="practicals/{p["slug"]}.html">{p["num"]}</a></td><td>{p["title"]}</td><td>{p["kind"]}</td>'
        f'<td><code>{p["complexity"]["best"]}</code></td><td><code>{p["complexity"]["avg"]}</code></td>'
        f'<td><code>{p["complexity"]["worst"]}</code></td><td><code>{p["complexity"]["space"]}</code></td></tr>'
        for p in PRACTICALS)
    return head(SITE["title"], "", "Advanced Algorithms Lab practical code and viva revision: 10 experiments with "
                "theory, examples, Python programs and complexity.") + f"""<body>
<header class="hero">
  <div class="wrap">
    <h1>{SITE["title"]}</h1>
    <p class="sub">{SITE["subtitle"]}</p>
    <p class="hero-note">10 experiments from the lab manual · Aim · Theory · Example · Python program · Complexity · Viva</p>
  </div>
</header>
<main class="wrap">
  <div class="search-row">
    <label for="q" class="sr-only">Search practicals</label>
    <input id="q" type="search" placeholder="Search practicals… e.g. sort, greedy, MST, 7" autocomplete="off">
    <span id="count" class="count" aria-live="polite">{len(PRACTICALS)} practicals</span>
  </div>
  <p class="dl-all"><a class="dl-btn" href="programs/advanced-algorithms-lab-programs.zip" download>Download all programs (.zip)</a>
  <span>Every practical page also has <b>Copy Code</b> and <b>Download .py</b> buttons.</span></p>
  <p class="manual-note"><strong>Manual structure:</strong> the manual has 10 experiments. Experiment 1 has two parts
  (1A Merge Sort, 1B Insertion Sort), so there are 11 practical pages. Experiment 5 repeats Insertion Sort and Experiment 9
  uses Merge Sort as its divide and conquer example, because the syllabus lists them as separate questions.</p>
  <div id="grid" class="grid">
{chr(10).join(cards)}
  </div>
  <p id="empty" class="empty" hidden>No practical matches your search.</p>

  <section class="card summary">
    <h2>Complexity at a glance</h2>
    <div class="tbl-wrap"><table>
      <thead><tr><th>Exp</th><th>Algorithm</th><th>Type</th><th>Best</th><th>Average</th><th>Worst</th><th>Space</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </section>
</main>
{FOOT}<script src="assets/app.js" defer></script>
</body>
</html>
"""


def main():
    out_dir = ROOT / "practicals"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.html"):
        old.unlink()
    for i, p in enumerate(PRACTICALS):
        code, output = run_program(p)
        (out_dir / f'{p["slug"]}.html').write_text(practical_page(i, p, code, output))
        print(f'ok  Exp {p["num"]:>3}  {p["title"]:<32} -> practicals/{p["slug"]}.html')
    zpath = ROOT / "programs" / "advanced-algorithms-lab-programs.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in PRACTICALS:
            info = zipfile.ZipInfo(p["program"], date_time=(2026, 1, 1, 0, 0, 0))  # fixed date: stable zip
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (ROOT / "programs" / p["program"]).read_text())
    print(f"ok  {zpath.relative_to(ROOT)}")
    (ROOT / "index.html").write_text(index_page())
    print("ok  index.html")


if __name__ == "__main__":
    main()
