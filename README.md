# Lab Practical Revision

A small static website for practical-exam and viva revision. The main link opens a chooser with two labs:

1. **Advanced Algorithms Lab**: Practical Code & Viva Revision (`aa/`)
2. **Industry 4.0 and Digital Transformation Lab**: Viva Questions & Answers (`idt/`)

## Advanced Algorithms Lab

Each practical has its own page with:

- **Aim**
- **Theory / definition**
- **A small worked example**, step by step
- **A short Python program** with **Copy Code** and **Download .py** buttons (or download all as a .zip from the home page)
- **Complexity analysis**: best, average and worst case, plus space
- **Important viva points**

**Live site:** https://programmer-tejas.github.io/advanced-algorithms-lab/

### Practicals

The lab manual has 10 experiments. Experiment 1 has two parts, so the site has 11 practical pages.

| Exp | Algorithm | Type | Program |
|-----|-----------|------|---------|
| 1A | Merge Sort | Divide and Conquer | [exp01a_merge_sort.py](programs/exp01a_merge_sort.py) |
| 1B | Insertion Sort | Incremental | [exp01b_insertion_sort.py](programs/exp01b_insertion_sort.py) |
| 2 | Prim's Algorithm | Greedy | [exp02_prims_algorithm.py](programs/exp02_prims_algorithm.py) |
| 3 | Kruskal's Algorithm | Greedy | [exp03_kruskals_algorithm.py](programs/exp03_kruskals_algorithm.py) |
| 4 | Dijkstra's Algorithm | Greedy | [exp04_dijkstras_algorithm.py](programs/exp04_dijkstras_algorithm.py) |
| 5 | Insertion Sort (repeated in syllabus) | Incremental | [exp05_insertion_sort.py](programs/exp05_insertion_sort.py) |
| 6 | Selection Sort | Incremental | [exp06_selection_sort.py](programs/exp06_selection_sort.py) |
| 7 | Job Sequencing with Deadlines | Greedy | [exp07_job_sequencing.py](programs/exp07_job_sequencing.py) |
| 8 | 0/1 Knapsack | Dynamic Programming | [exp08_knapsack_01.py](programs/exp08_knapsack_01.py) |
| 9 | Divide and Conquer (Merge Sort) | Divide and Conquer | [exp09_divide_and_conquer.py](programs/exp09_divide_and_conquer.py) |
| 10 | Quick Sort | Divide and Conquer | [exp10_quick_sort.py](programs/exp10_quick_sort.py) |

Each program needs only Python 3 and no extra packages: `python3 programs/exp07_job_sequencing.py`

## Industry 4.0 and Digital Transformation Lab

IDT is examined by viva only, so each of its 8 practical pages has just questions and answers:

- **Top 10 Viva Questions** (Q1–Q10)
- **Question Bank from the Manual** (Q11–Q16): the manual's own section 9 viva questions plus its further work

Every answer is in plain English and has an **Example** taken from the manual's numbers. A "Hide answers"
button in each section turns the questions into a self-test.

| # | Practical |
|---|-----------|
| 01 | IIoT Sensor Network over MQTT with Real-Time Visualisation |
| 02 | PLC Ladder Logic for a Conveyor and a Traffic Light |
| 03 | Predictive Maintenance on NASA C-MAPSS with Machine Learning |
| 04 | Digital Twin Dashboard for a CNC Spindle |
| 05 | Edge-Computing Digital Twin with Predictive Analytics |
| 06 | Blockchain-Based Product Traceability |
| 07 | End-to-End Smart-Manufacturing Monitoring |
| 08 | Digital-Maturity Assessment, RAMI 4.0 and Transformation ROI |

## Project layout

```
index.html            chooser: Advanced Algorithms Lab / IDT Lab
aa/index.html         Advanced Algorithms home (cards, search, complexity summary)
aa/practicals/*.html  one generated page per algorithm practical
idt/index.html        IDT home (cards, search)
idt/practicals/*.html one generated page per IDT practical
practicals/*.html     redirects from the first version's URLs
programs/*.py         the Python programs (shown on the pages) + all-programs zip
assets/style.css      styles (no external fonts or libraries)
assets/app.js         copy-code button and search filter
tools/content.py      Advanced Algorithms text: aim, theory, examples, complexity, viva
tools/content_idt.py  IDT viva text: top 10 questions + manual question bank, each (question, answer, example)
tools/build.py        builds the HTML; runs each program and checks its output
tools/test_site.py    runs all programs and checks every link
```

## Editing

1. Change text in `tools/content.py` / `tools/content_idt.py`, or code in `programs/`.
2. Rebuild: `python3 tools/build.py`
   The build runs every program and **stops if the output differs from the manual's expected output**.
   Each page shows the output from that real run.
3. Test: `python3 tools/test_site.py` (runs all programs, checks every IDT page has 10 viva questions + the question bank, each with an example, checks every link)
4. Commit and push. GitHub Pages serves the files from the `main` branch.

Syntax highlighting is done at build time with Python's `tokenize` module, so the site loads no JavaScript libraries.
