"""Check every program and every page.

Usage:  python3 tools/test_site.py
  1. runs each program in programs/ and compares stdout with the manual's output
  2. checks that each program uses no built-in sort for the algorithm it implements
  3. checks that every IDT practical page exists with 10 viva questions + the manual's question bank,
     and that every question has an answer and an example
  4. checks that every local link / asset in all HTML pages exists
"""
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from content import PRACTICALS  # noqa: E402

SORT_PROGRAMS = {"merge", "insertion", "selection", "quick", "divide"}
fail = 0

for p in PRACTICALS:
    path = ROOT / "programs" / p["program"]
    src = path.read_text()
    ast.parse(src)  # syntax check
    res = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True, timeout=20)
    ok = res.returncode == 0 and res.stdout.rstrip("\n") == p["expected"]
    if any(k in path.name for k in SORT_PROGRAMS) and re.search(r"\bsorted\(|\.sort\(", src):
        ok = False
        print(f"  {path.name}: uses built-in sorting")
    html_file = ROOT / "aa" / "practicals" / f'{p["slug"]}.html'
    if not html_file.exists():
        ok = False
        print(f"  missing page {html_file.name}")
    print(("PASS" if ok else "FAIL"), path.name)
    if not ok:
        fail += 1
        print(res.stdout, res.stderr)

pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
import content_idt  # noqa: E402
for p in content_idt.PRACTICALS:
    page = ROOT / "idt" / "practicals" / f'{p["slug"]}.html'
    want = len(p["viva"]) + len(p["bank"])
    html = page.read_text() if page.exists() else ""
    ok = (len(p["viva"]) == 10 and len(p["bank"]) >= 5
          and all(len(t) == 3 and all(x.strip() for x in t) for t in p["viva"] + p["bank"])
          and html.count('class="qa"') == want and html.count('class="qa-eg"') == want)
    if not ok:
        fail += 1
        print(f"FAIL IDT page {p['slug']}: missing page, wrong question count, or a question without answer/example")
for page in pages:
    text = page.read_text()
    for ref in re.findall(r'(?:href|src)="([^"#:]+)(?:#[^"]*)?"', text):
        if not (page.parent / ref).resolve().exists():
            fail += 1
            print(f"FAIL broken link in {page.relative_to(ROOT)}: {ref}")
    for anchor in re.findall(r'href="#([^"]+)"', text):
        if f'id="{anchor}"' not in text:
            fail += 1
            print(f"FAIL missing anchor #{anchor} in {page.relative_to(ROOT)}")
print(f"checked {len(pages)} pages")

sys.exit(1 if fail else 0)
