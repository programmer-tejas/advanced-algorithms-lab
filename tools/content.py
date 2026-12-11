"""Page content for every practical (source: Advanced Algorithms Lab manual).

Edit text here, then run `python3 tools/build.py` to regenerate the HTML.
Each `expected` string is the manual's printed output; the build fails if a
program's real output differs from it.
"""

# ---------------------------------------------------------------- helpers

def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def arr(values, hl=(), done=(), pivot=()):
    """Render an array as a row of boxes. hl/done/pivot are index sets."""
    cells = []
    for i, v in enumerate(values):
        c = "cell"
        if i in pivot:
            c += " pivot"
        elif i in hl:
            c += " hl"
        elif i in done:
            c += " done"
        cells.append(f'<span class="{c}">{v}</span>')
    return f'<span class="arr">{"".join(cells)}</span>'


def levels(title, rows):
    """Merge-sort style tree: rows = list of levels, each a list of groups."""
    out = [f'<div class="tree"><div class="tree-title">{title}</div>']
    for groups in rows:
        g = "".join(arr(grp) for grp in groups)
        out.append(f'<div class="tree-row">{g}</div>')
    out.append("</div>")
    return "".join(out)


POS = {0: (50, 50), 1: (190, 50), 2: (330, 50), 3: (50, 200), 4: (260, 200)}
EDGES = [(0, 1, 2), (0, 3, 6), (1, 2, 3), (1, 3, 8), (1, 4, 5), (2, 4, 7), (3, 4, 9)]


def graph_svg(highlight=(), node_labels=None, caption=""):
    hl = {frozenset(e) for e in highlight}
    parts = ['<figure class="graph"><svg viewBox="0 0 380 250" role="img" '
             f'aria-label="{caption}">']
    for u, v, w in EDGES:
        (x1, y1), (x2, y2) = POS[u], POS[v]
        cls = "e on" if frozenset((u, v)) in hl else "e"
        parts.append(f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    for u, v, w in EDGES:
        (x1, y1), (x2, y2) = POS[u], POS[v]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        cls = "w on" if frozenset((u, v)) in hl else "w"
        parts.append(f'<rect class="wbg" x="{mx-11}" y="{my-10}" width="22" height="20" rx="4"/>'
                     f'<text class="{cls}" x="{mx}" y="{my+5}">{w}</text>')
    for n, (x, y) in POS.items():
        parts.append(f'<circle class="n" cx="{x}" cy="{y}" r="17"/>'
                     f'<text class="nt" x="{x}" y="{y+5}">{n}</text>')
        if node_labels:
            ly = y - 26 if y < 100 else y + 36
            parts.append(f'<text class="nl" x="{x}" y="{ly}">{node_labels[n]}</text>')
    parts.append(f'</svg><figcaption>{caption}</figcaption></figure>')
    return "".join(parts)


def steps(items):
    return "<ol class='steps'>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def note(text):
    return f'<p class="callout">{text}</p>'


# ------------------------------------------------------- shared blocks

MERGE_THEORY = """
<p><strong>Merge Sort</strong> is a <strong>Divide and Conquer</strong> sorting algorithm. It keeps splitting
the array into halves until each piece has one element, then merges the pieces back together in sorted order.</p>
<p><strong>Why it is used:</strong> it always runs in O(n log n), it is <em>stable</em>
(equal elements keep their order), and it works well for large data and linked lists.</p>
<p><strong>Working principle — three stages:</strong></p>
""" + steps([
    "<strong>Divide</strong>: split the array into two halves at <code>mid = n // 2</code>.",
    "<strong>Conquer</strong>: recursively sort each half. A list of 0 or 1 element is already sorted (base case).",
    "<strong>Combine</strong>: <em>merge</em> the two sorted halves by repeatedly taking the smaller front element.",
]) + "<p>It is <strong>not in-place</strong>: merging needs extra memory for the result list.</p>"

MERGE_EXAMPLE = (
    "<p>Input: <code>[45, 12, 89, 23, 56, 10]</code></p>"
    + '<div class="tree-pair">'
    + levels("1 · Divide (split at middle)", [
        [[45, 12, 89, 23, 56, 10]],
        [[45, 12, 89], [23, 56, 10]],
        [[45], [12, 89], [23], [56, 10]],
        [[45], [12], [89], [23], [56], [10]],
    ])
    + levels("2 · Merge (combine sorted halves)", [
        [[45], [12], [89], [23], [56], [10]],
        [[45], [12, 89], [23], [10, 56]],
        [[12, 45, 89], [10, 23, 56]],
        [[10, 12, 23, 45, 56, 89]],
    ])
    + "</div>"
    + "<p><strong>Last merge, step by step</strong> — compare the front elements of both lists, take the smaller:</p>"
    + table(["Left", "Right", "Compare", "Result so far"], [
        ["<b>12</b>, 45, 89", "<b>10</b>, 23, 56", "10 &lt; 12 → take 10", "10"],
        ["<b>12</b>, 45, 89", "<b>23</b>, 56", "12 &lt; 23 → take 12", "10, 12"],
        ["<b>45</b>, 89", "<b>23</b>, 56", "23 &lt; 45 → take 23", "10, 12, 23"],
        ["<b>45</b>, 89", "<b>56</b>", "45 &lt; 56 → take 45", "10, 12, 23, 45"],
        ["<b>89</b>", "<b>56</b>", "56 &lt; 89 → take 56", "10, 12, 23, 45, 56"],
        ["89", "—", "copy leftover", "10, 12, 23, 45, 56, 89"],
    ])
    + "<p><strong>Final output:</strong> <code>[10, 12, 23, 45, 56, 89]</code></p>"
)

MERGE_COMPLEXITY = dict(
    best="O(n log n)", avg="O(n log n)", worst="O(n log n)", space="O(n)",
    note="Recurrence <code>T(n) = 2T(n/2) + O(n)</code> → Master Theorem case 2 (a = 2, b = 2, f(n) = n) → "
         "<strong>Θ(n log n)</strong>. There are log n levels and each level merges n elements. "
         "Extra O(n) space is used for the temporary merged lists.",
)

INSERTION_THEORY = """
<p><strong>Insertion Sort</strong> is an <strong>incremental</strong> (decrease and conquer) sorting algorithm.
It works like sorting playing cards in your hand: pick the next card and insert it at its correct place among the
cards already sorted.</p>
<p><strong>Why it is used:</strong> it is simple, sorts <em>in place</em>, is <em>stable</em>, and is very fast for
small or nearly sorted arrays.</p>
<p><strong>Working principle:</strong></p>
""" + steps([
    "The array has a <strong>sorted prefix</strong> <code>arr[0..i-1]</code> and an unsorted part <code>arr[i..n-1]</code>.",
    "Take the next element as the <strong>key</strong> (<code>key = arr[i]</code>).",
    "Shift every element of the sorted prefix that is <strong>greater than key</strong> one place to the right.",
    "Put the key into the gap (<code>arr[j+1] = key</code>). Repeat for i = 1 … n−1.",
])

INSERTION_EXAMPLE = (
    "<p>Input: <code>[45, 12, 89, 23, 56, 10]</code>. "
    "<span class='legend'><span class='cell hl'>key</span> = inserted element, "
    "<span class='cell done'>&nbsp;</span> = sorted prefix</span></p>"
    + table(["Step", "Key", "Shifted right", "Array after the step"], [
        ["Start", "—", "—", arr([45, 12, 89, 23, 56, 10], done={0})],
        ["i = 1", "12", "45", arr([12, 45, 89, 23, 56, 10], hl={0}, done={1})],
        ["i = 2", "89", "none", arr([12, 45, 89, 23, 56, 10], hl={2}, done={0, 1})],
        ["i = 3", "23", "89, 45", arr([12, 23, 45, 89, 56, 10], hl={1}, done={0, 2, 3})],
        ["i = 4", "56", "89", arr([12, 23, 45, 56, 89, 10], hl={3}, done={0, 1, 2, 4})],
        ["i = 5", "10", "89, 56, 45, 23, 12", arr([10, 12, 23, 45, 56, 89], hl={0}, done={1, 2, 3, 4, 5})],
    ], cls="steps-table")
    + "<p><strong>Final output:</strong> <code>[10, 12, 23, 45, 56, 89]</code></p>"
)

INSERTION_COMPLEXITY = dict(
    best="O(n)", avg="O(n²)", worst="O(n²)", space="O(1)",
    note="<strong>Best</strong> (already sorted): no shifts, only n−1 comparisons. "
         "<strong>Worst</strong> (reverse sorted): 1 + 2 + … + (n−1) = n(n−1)/2 shifts. "
         "<strong>Average</strong>: about n(n−1)/4 shifts. Recurrence <code>T(n) = T(n−1) + O(n) = O(n²)</code>. "
         "Sorting is done in place, so extra space is O(1).",
)

# ------------------------------------------------------------ practicals

PRACTICALS = [
    # ------------------------------------------------------------- 1A
    dict(
        slug="exp01a-merge-sort", num="1A", label="Experiment 1 · Part A",
        title="Merge Sort", kind="Divide and Conquer",
        program="exp01a_merge_sort.py", blurb="Split into halves, sort recursively, merge.",
        keywords="merge sort divide conquer recursion stable",
        aim="Write a Python program to sort the array <code>45, 12, 89, 23, 56, 10</code> using "
            "<strong>Merge Sort</strong>, display the original and sorted arrays, and state the time complexity.",
        theory=MERGE_THEORY, example=MERGE_EXAMPLE, complexity=MERGE_COMPLEXITY,
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Algorithm type", "Divide and Conquer (divide → conquer → combine)."),
            ("Data structure", "Array / Python list, plus a temporary list in <code>merge()</code> and the recursion stack."),
            ("Key property", "<strong>Stable</strong> — <code>left[i] &lt;= right[j]</code> takes the left element on ties, "
                             "so equal elements keep their original order."),
            ("Limitation", "Not in-place: needs O(n) extra memory."),
            ("Recurrence", "<code>T(n) = 2T(n/2) + O(n)</code> = O(n log n) in best, average and worst case."),
            ("Viva Q&amp;A", "<em>Q: Why is Merge Sort's time the same in every case?</em><br>"
                             "A: It always splits at the middle and always merges all n elements at each of the log n levels, "
                             "whatever the input order."),
        ],
    ),
    # ------------------------------------------------------------- 1B
    dict(
        slug="exp01b-insertion-sort", num="1B", label="Experiment 1 · Part B",
        title="Insertion Sort", kind="Incremental",
        program="exp01b_insertion_sort.py", blurb="Insert each key into the sorted prefix.",
        keywords="insertion sort incremental decrease conquer stable adaptive in-place",
        aim="Write a Python program to sort the array <code>45, 12, 89, 23, 56, 10</code> using "
            "<strong>Insertion Sort</strong>, display the original and sorted arrays, and state the time complexity.",
        theory=INSERTION_THEORY, example=INSERTION_EXAMPLE, complexity=INSERTION_COMPLEXITY,
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Algorithm type", "Incremental / decrease and conquer, comparison-based sort."),
            ("Data structure", "Array (list): a sorted prefix that grows by one element each pass."),
            ("Key property", "<strong>Stable</strong>, <strong>in-place</strong> (O(1) space) and <strong>adaptive</strong> "
                             "(O(n) on already-sorted input)."),
            ("Limitation", "O(n²) on large or reverse-sorted input."),
            ("Inner-loop condition", "<code>while j &gt;= 0 and arr[j] &gt; key</code> — strict <code>&gt;</code> keeps it stable."),
            ("Viva Q&amp;A", "<em>Q: When is Insertion Sort the best choice?</em><br>"
                             "A: For small or nearly sorted arrays. That is why hybrid sorts such as Timsort use it for small runs."),
        ],
    ),
    # ------------------------------------------------------------- 2
    dict(
        slug="exp02-prims-algorithm", num="2", label="Experiment 2",
        title="Prim's Algorithm", kind="Greedy",
        program="exp02_prims_algorithm.py", blurb="Grow one MST from a start vertex using a min-heap.",
        keywords="prim prims mst minimum spanning tree greedy heap priority queue graph",
        aim="Write a Python program to implement <strong>Prim's Algorithm</strong> on a weighted undirected graph with "
            "5 vertices, find its <strong>Minimum Spanning Tree (MST)</strong>, and display the selected edges and the total cost.",
        theory="""
<p>A <strong>spanning tree</strong> of a connected undirected graph includes every vertex, is connected, and has exactly
<strong>V − 1</strong> edges (no cycle). A <strong>Minimum Spanning Tree (MST)</strong> is the spanning tree with the
smallest total edge weight.</p>
<p><strong>Prim's Algorithm</strong> is a <strong>greedy</strong> algorithm that grows <em>one tree</em> from a start vertex.
It is used to connect all points (cities, computers, wires) at the minimum total cost.</p>
<p><strong>Working principle:</strong></p>
""" + steps([
            "Start with only the start vertex in the tree: <code>key[start] = 0</code>, all other keys = ∞.",
            "<code>key[v]</code> = cheapest edge connecting unvisited vertex v to the tree. Keep <code>(key, vertex)</code> in a <strong>min-heap</strong>.",
            "Pop the unvisited vertex with the smallest key and add it to the tree.",
            "For each neighbour v of that vertex: if <code>weight &lt; key[v]</code>, update <code>key[v]</code>, <code>parent[v]</code> and push it into the heap.",
            "Stop when all V vertices are in the tree. MST edges are <code>(parent[v], v)</code>.",
        ]) + "<p>Correctness comes from the <strong>cut property</strong>: the lightest edge crossing any cut belongs to some MST.</p>",
        example=(
            '<div class="split">'
            + graph_svg(highlight=[(0, 1), (1, 2), (1, 4), (0, 3)],
                        caption="Demo graph — blue edges form the MST (cost 16)")
            + "<div><p><strong>Adjacency list</strong> <code>(neighbour, weight)</code>:</p><pre class='plain'>"
              "0: (1,2) (3,6)\n1: (0,2) (2,3) (3,8) (4,5)\n2: (1,3) (4,7)\n3: (0,6) (1,8) (4,9)\n4: (1,5) (2,7) (3,9)</pre></div>"
            + "</div>"
            + "<p><strong>Step-by-step (start vertex 0):</strong></p>"
            + table(["Step", "Vertex added", "key[0..4] after update", "Edge added"], [
                ["Start", "0", "<code>[0, 2, ∞, 6, ∞]</code>", "—"],
                ["1", "1", "<code>[0, 2, 3, 6, 5]</code>", "0 – 1 (2)"],
                ["2", "2", "<code>[0, 2, 3, 6, 5]</code>", "1 – 2 (3)"],
                ["3", "4", "<code>[0, 2, 3, 6, 5]</code>", "1 – 4 (5)"],
                ["4", "3", "<code>[0, 2, 3, 6, 5]</code>", "0 – 3 (6)"],
            ])
            + "<p><strong>Final output:</strong> MST edges 0–1, 1–2, 0–3, 1–4 · total cost = 2 + 3 + 6 + 5 = <strong>16</strong> "
              "(V − 1 = 4 edges).</p>"
        ),
        complexity=dict(
            best="O(E log V)", avg="O(E log V)", worst="O(E log V)", space="O(V + E)",
            note="With an adjacency list and binary min-heap: V pops × O(log V) + E pushes × O(log V) = "
                 "<code>O((V + E) log V) = O(E log V)</code>. The simple adjacency-matrix version without a heap is "
                 "<strong>O(V²)</strong> (better only for very dense graphs). Space: adjacency list O(V + E), "
                 "key/parent/visited O(V), heap up to O(E).",
        ),
        expected="Edges in the Minimum Spanning Tree:\n  0 - 1   weight = 2\n  1 - 2   weight = 3\n"
                 "  0 - 3   weight = 6\n  1 - 4   weight = 5\nTotal cost of MST: 16",
        viva=[
            ("Algorithm type", "Greedy — always adds the cheapest edge that connects the tree to a new vertex."),
            ("Data structure", "Adjacency list + <strong>min-heap</strong> (<code>heapq</code>) + <code>key</code>, "
                               "<code>parent</code>, <code>visited</code> arrays."),
            ("Condition", "Graph must be <strong>connected, undirected and weighted</strong>."),
            ("Key property", "An MST always has exactly <strong>V − 1</strong> edges and no cycle."),
            ("Stale entries", "Old heap entries are skipped with <code>if visited[u]: continue</code> (lazy deletion instead of decrease-key)."),
            ("Viva Q&amp;A", "<em>Q: Difference between Prim's and Kruskal's?</em><br>"
                             "A: Prim's grows a single tree vertex by vertex (good for dense graphs); Kruskal's sorts all edges "
                             "and joins separate components (good for sparse graphs). Both give an MST of the same cost."),
        ],
    ),
    # ------------------------------------------------------------- 3
    dict(
        slug="exp03-kruskals-algorithm", num="3", label="Experiment 3",
        title="Kruskal's Algorithm", kind="Greedy",
        program="exp03_kruskals_algorithm.py", blurb="Sort edges, add cheapest that forms no cycle (union–find).",
        keywords="kruskal kruskals mst minimum spanning tree greedy union find disjoint set dsu cycle",
        aim="Write a Python program to implement <strong>Kruskal's Algorithm</strong> on a weighted undirected graph, "
            "display the edges selected in the <strong>Minimum Spanning Tree (MST)</strong>, and print the minimum total cost.",
        theory="""
<p><strong>Kruskal's Algorithm</strong> is a <strong>greedy</strong> algorithm for finding a Minimum Spanning Tree.
Unlike Prim's (which grows one tree), Kruskal's starts with every vertex as its own component and joins components
using the cheapest edges.</p>
<p><strong>Why it is used:</strong> it is simple and efficient for <em>sparse</em> graphs (few edges), e.g. network or road design.</p>
<p><strong>Working principle:</strong></p>
""" + steps([
            "Sort all edges in increasing order of weight.",
            "Take the next cheapest edge (u, v).",
            "If u and v are in <strong>different components</strong> (<code>find(u) != find(v)</code>), add the edge and <strong>union</strong> the components.",
            "Otherwise the edge would form a <strong>cycle</strong> — reject it.",
            "Stop after V − 1 edges are accepted.",
        ]) + "<p>Cycle detection uses a <strong>Disjoint Set Union (Union–Find)</strong>: each set has a root; "
             "two vertices are connected if they have the same root.</p>",
        example=(
            '<div class="split">'
            + graph_svg(highlight=[(0, 1), (1, 2), (1, 4), (0, 3)],
                        caption="Same 5-vertex graph — blue edges accepted (cost 16)")
            + "<div><p><strong>Edges sorted by weight:</strong></p>"
            + table(["Edge", "Weight", "Action"], [
                ["0 – 1", "2", "<span class='ok'>accept</span>"],
                ["1 – 2", "3", "<span class='ok'>accept</span>"],
                ["1 – 4", "5", "<span class='ok'>accept</span>"],
                ["0 – 3", "6", "<span class='ok'>accept</span>"],
                ["2 – 4", "7", "<span class='no'>reject</span> — cycle 2–1–4"],
                ["1 – 3", "8", "<span class='no'>reject</span> — already connected"],
                ["3 – 4", "9", "<span class='no'>reject</span> — already connected"],
            ])
            + "</div></div>"
            + "<p><strong>Final output:</strong> edges 0–1, 1–2, 1–4, 0–3 · minimum total cost = 2 + 3 + 5 + 6 = <strong>16</strong>.</p>"
        ),
        complexity=dict(
            best="O(E log E)", avg="O(E log E)", worst="O(E log E)", space="O(V + E)",
            note="Sorting E edges takes O(E log E); union–find over E edges is almost O(1) each "
                 "(O(α(V)) with path compression + union by rank). Sorting dominates. Since E ≤ V², "
                 "<code>O(E log E) = O(E log V)</code>. Space: parent array O(V) + edge list O(E).",
        ),
        expected="Edges selected by Kruskal's algorithm:\n  0 - 1   weight = 2\n  1 - 2   weight = 3\n"
                 "  1 - 4   weight = 5\n  0 - 3   weight = 6\nMinimum total cost: 16",
        viva=[
            ("Algorithm type", "Greedy — picks edges in increasing order of weight."),
            ("Data structure", "Sorted edge list + <strong>Disjoint Set Union (Union–Find)</strong> using a <code>parent</code> array."),
            ("Cycle check", "Edge (u, v) makes a cycle if <code>find(u) == find(v)</code> (same root)."),
            ("Condition", "Undirected weighted graph. On a disconnected graph it gives a minimum spanning <em>forest</em>."),
            ("Key property", "Result has V − 1 edges; total cost is minimum (same cost as Prim's)."),
            ("Viva Q&amp;A", "<em>Q: Why is union–find better than DFS for cycle detection here?</em><br>"
                             "A: Union–find checks each edge in almost O(1); running a DFS for every edge would cost O(V) per edge."),
        ],
    ),
    # ------------------------------------------------------------- 4
    dict(
        slug="exp04-dijkstras-algorithm", num="4", label="Experiment 4",
        title="Dijkstra's Algorithm", kind="Greedy",
        program="exp04_dijkstras_algorithm.py", blurb="Single-source shortest paths, non-negative weights.",
        keywords="dijkstra dijkstras shortest path single source greedy relaxation graph",
        aim="Write a Python program to implement <strong>Dijkstra's Algorithm</strong> and find the shortest distance "
            "from a given source vertex to all other vertices of a weighted graph.",
        theory="""
<p><strong>Dijkstra's Algorithm</strong> solves the <strong>single-source shortest path</strong> problem on a graph with
<strong>non-negative</strong> edge weights. It is a <strong>greedy</strong> algorithm.</p>
<p><strong>Why it is used:</strong> GPS / map routing, network routing protocols (OSPF), and any problem that needs the
cheapest path from one source.</p>
<p><strong>Working principle:</strong></p>
""" + steps([
            "Set <code>dist[source] = 0</code> and every other distance to ∞.",
            "Pick the <strong>unvisited</strong> vertex u with the <strong>smallest</strong> <code>dist</code>.",
            "Mark u visited — its distance is now final.",
            "<strong>Relax</strong> each edge (u, v): if <code>dist[u] + w(u, v) &lt; dist[v]</code>, set <code>dist[v] = dist[u] + w</code>.",
            "Repeat until all reachable vertices are visited.",
        ]) + "<p>It looks like Prim's, but the priority is the <em>total distance from the source</em>, not a single edge weight.</p>",
        example=(
            '<div class="split">'
            + graph_svg(highlight=[(0, 1), (1, 2), (0, 3), (1, 4)],
                        node_labels={0: "d=0", 1: "d=2", 2: "d=5", 3: "d=6", 4: "d=7"},
                        caption="Source 0 — blue edges form the shortest-path tree")
            + "<div><p><strong>Adjacency matrix</strong> (0 = no edge):</p><pre class='plain'>"
              "     0  1  2  3  4\n 0 [ 0  2  0  6  0 ]\n 1 [ 2  0  3  8  5 ]\n 2 [ 0  3  0  0  7 ]\n"
              " 3 [ 6  8  0  0  9 ]\n 4 [ 0  5  7  9  0 ]</pre></div>"
            + "</div>"
            + "<p><strong>Step-by-step (source = 0):</strong></p>"
            + table(["Step", "Vertex finalised", "dist[0..4]", "Relaxations"], [
                ["Start", "—", "<code>[0, ∞, ∞, ∞, ∞]</code>", "—"],
                ["1", "0", "<code>[0, 2, ∞, 6, ∞]</code>", "0→1 = 2, 0→3 = 6"],
                ["2", "1", "<code>[0, 2, 5, 6, 7]</code>", "1→2 = 2+3 = 5, 1→4 = 2+5 = 7, 1→3 = 10 (no)"],
                ["3", "2", "<code>[0, 2, 5, 6, 7]</code>", "2→4 = 5+7 = 12 (no)"],
                ["4", "3", "<code>[0, 2, 5, 6, 7]</code>", "3→4 = 6+9 = 15 (no)"],
                ["5", "4", "<code>[0, 2, 5, 6, 7]</code>", "done"],
            ])
            + table(["Vertex", "Shortest distance", "Path"], [
                ["0", "0", "—"], ["1", "2", "0 → 1"], ["2", "5", "0 → 1 → 2"],
                ["3", "6", "0 → 3"], ["4", "7", "0 → 1 → 4"],
            ])
        ),
        complexity=dict(
            best="O(V²)", avg="O(V²)", worst="O(V²)", space="O(V)",
            note="This program uses an <strong>adjacency matrix + linear scan</strong>: V iterations × (O(V) to find the minimum "
                 "+ O(V) to relax) = <code>O(V²)</code>. With an adjacency list + binary heap it is "
                 "<code>O((V + E) log V)</code>. Extra space O(V) for <code>dist</code> and <code>visited</code> "
                 "(the V × V matrix itself is O(V²)).",
        ),
        expected="Shortest distances from vertex 0:\n  to 0 : 0\n  to 1 : 2\n  to 2 : 5\n  to 3 : 6\n  to 4 : 7",
        viva=[
            ("Algorithm type", "Greedy — always finalises the nearest unvisited vertex."),
            ("Data structure", "Adjacency matrix + <code>dist[]</code> and <code>visited[]</code> arrays "
                               "(a min-heap / priority queue in the optimised version)."),
            ("Limitation", "Does <strong>not</strong> work with <strong>negative edge weights</strong> — use Bellman–Ford instead."),
            ("Key step", "<strong>Relaxation</strong>: <code>if dist[u] + w &lt; dist[v]: dist[v] = dist[u] + w</code>."),
            ("Key property", "Once a vertex is visited, its distance is final and never changes."),
            ("Viva Q&amp;A", "<em>Q: Why does Dijkstra fail with negative weights?</em><br>"
                             "A: A vertex is finalised as soon as it is picked. A negative edge found later could give it a "
                             "shorter path, but the greedy algorithm never goes back to update it."),
        ],
    ),
    # ------------------------------------------------------------- 5
    dict(
        slug="exp05-insertion-sort", num="5", label="Experiment 5",
        title="Insertion Sort", kind="Incremental",
        program="exp05_insertion_sort.py", blurb="Repeat of 1B, listed separately in the syllabus.",
        keywords="insertion sort incremental stable adaptive in-place repeat",
        manual_note="The manual lists Insertion Sort again as Experiment 5 because the syllabus has it as a separate "
                    "practical question. The program and output are the same as Experiment 1 · Part B.",
        aim="Write a Python program to implement <strong>Insertion Sort</strong> on the array "
            "<code>45, 12, 89, 23, 56, 10</code>, display the original and the sorted array, and state the time complexity.",
        theory=INSERTION_THEORY, example=INSERTION_EXAMPLE, complexity=INSERTION_COMPLEXITY,
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Algorithm type", "Incremental / decrease and conquer: <code>T(n) = T(n−1) + O(n)</code>."),
            ("Data structure", "Array (list) with a sorted prefix and an unsorted suffix."),
            ("Key property", "Stable, in-place, adaptive and <em>online</em> (can sort data as it arrives)."),
            ("Limitation", "O(n²) comparisons and shifts in the average and worst case."),
            ("Best vs worst", "Already sorted → n − 1 comparisons, 0 shifts (O(n)). Reverse sorted → n(n−1)/2 shifts (O(n²))."),
            ("Viva Q&amp;A", "<em>Q: Insertion Sort vs Selection Sort?</em><br>"
                             "A: Insertion Sort is stable and adaptive (O(n) best case). Selection Sort is always O(n²) and not "
                             "stable, but does at most n − 1 swaps."),
        ],
    ),
    # ------------------------------------------------------------- 6
    dict(
        slug="exp06-selection-sort", num="6", label="Experiment 6",
        title="Selection Sort", kind="Incremental",
        program="exp06_selection_sort.py", blurb="Select the minimum, swap it to the front.",
        keywords="selection sort minimum swap in-place not stable",
        aim="Write a Python program to implement <strong>Selection Sort</strong> to sort an array in ascending order, "
            "and display the original and the sorted array.",
        theory="""
<p><strong>Selection Sort</strong> is a simple <strong>incremental</strong>, comparison-based sorting algorithm. In each pass
it <em>selects</em> the smallest element of the unsorted part and swaps it to the front.</p>
<p><strong>Why it is used:</strong> it is very easy to write, sorts in place, and does at most <strong>n − 1 swaps</strong>,
which helps when writing to memory is costly.</p>
<p><strong>Working principle:</strong></p>
""" + steps([
            "Split the array into a sorted prefix <code>arr[0..i-1]</code> and unsorted part <code>arr[i..n-1]</code>.",
            "Find <code>min_index</code> — the position of the smallest element in the unsorted part.",
            "Swap <code>arr[i]</code> with <code>arr[min_index]</code>; now position i is final.",
            "Repeat for i = 0 … n−1.",
        ]) + "<p>It is <strong>in-place</strong> but <strong>not stable</strong> (a long swap can change the order of equal "
             "elements) and <strong>not adaptive</strong> (same work even if the array is already sorted).</p>",
        example=(
            "<p>Input: <code>[45, 12, 89, 23, 56, 10]</code>. "
            "<span class='legend'><span class='cell hl'>&nbsp;</span> = placed this pass, "
            "<span class='cell done'>&nbsp;</span> = sorted</span></p>"
            + table(["Pass", "Unsorted part", "Min", "Action", "Array after the pass"], [
                ["1", "45, 12, 89, 23, 56, 10", "10", "swap 45 ↔ 10", arr([10, 12, 89, 23, 56, 45], hl={0})],
                ["2", "12, 89, 23, 56, 45", "12", "already in place", arr([10, 12, 89, 23, 56, 45], hl={1}, done={0})],
                ["3", "89, 23, 56, 45", "23", "swap 89 ↔ 23", arr([10, 12, 23, 89, 56, 45], hl={2}, done={0, 1})],
                ["4", "89, 56, 45", "45", "swap 89 ↔ 45", arr([10, 12, 23, 45, 56, 89], hl={3}, done={0, 1, 2})],
                ["5", "56, 89", "56", "already in place", arr([10, 12, 23, 45, 56, 89], hl={4}, done={0, 1, 2, 3, 5})],
            ], cls="steps-table")
            + "<p><strong>Final output:</strong> <code>[10, 12, 23, 45, 56, 89]</code></p>"
        ),
        complexity=dict(
            best="O(n²)", avg="O(n²)", worst="O(n²)", space="O(1)",
            note="Pass i makes n − 1 − i comparisons: (n−1) + (n−2) + … + 1 = <code>n(n−1)/2 = O(n²)</code> in "
                 "<strong>every</strong> case, even for sorted input. Swaps are at most one per pass → O(n). Sorting is in place → O(1) space.",
        ),
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Algorithm type", "Incremental, comparison-based (brute-force selection of the minimum)."),
            ("Data structure", "Array (list); sorted prefix + unsorted suffix."),
            ("Key property", "At most <strong>n − 1 swaps</strong> (O(n)) — the fewest swaps of the simple sorts."),
            ("Limitation", "Always O(n²) comparisons; <strong>not stable</strong> and <strong>not adaptive</strong>."),
            ("Number of comparisons", "Exactly <code>n(n−1)/2</code> — for n = 6 that is 15."),
            ("Viva Q&amp;A", "<em>Q: Why is Selection Sort not stable?</em><br>"
                             "A: The swap can jump over equal elements. Example <code>[5a, 5b, 2]</code>: swapping 5a with 2 gives "
                             "<code>[2, 5b, 5a]</code>, so the two 5s change order."),
        ],
    ),
    # ------------------------------------------------------------- 7
    dict(
        slug="exp07-job-sequencing", num="7", label="Experiment 7",
        title="Job Sequencing with Deadlines", kind="Greedy",
        program="exp07_job_sequencing.py", blurb="Highest profit first, latest free slot before deadline.",
        keywords="job sequencing deadlines profit greedy scheduling slots",
        aim="Write a Python program for <strong>Job Sequencing with Deadlines</strong>. Accept the deadline and profit of "
            "different jobs, then display the selected jobs and the maximum profit.",
        theory="""
<p>In <strong>Job Sequencing with Deadlines</strong>, each job takes <strong>one unit of time</strong>, has a
<strong>deadline d</strong> (it must finish in one of slots 1 … d), and gives a <strong>profit</strong> only if it finishes by
its deadline. Only one job runs at a time. The goal is to choose jobs that all meet their deadlines and give the
<strong>maximum total profit</strong>.</p>
<p><strong>Why it is used:</strong> scheduling tasks on a single machine/CPU where each task has a deadline and a reward.</p>
<p><strong>Greedy strategy:</strong></p>
""" + steps([
            "Sort jobs in <strong>decreasing order of profit</strong>.",
            "For each job, place it in the <strong>latest free slot</strong> on or before its deadline.",
            "If no free slot exists, <strong>reject</strong> the job.",
        ]) + "<p>Taking the most profitable job first is safe, and putting it in the <em>latest</em> free slot keeps earlier "
             "slots free for jobs with tighter deadlines.</p>",
        example=(
            '<div class="split">'
            + "<div>" + table(["Job", "Deadline", "Profit"], [
                ["J1", "2", "100"], ["J2", "1", "19"], ["J3", "2", "27"], ["J4", "1", "25"], ["J5", "3", "15"],
            ]) + "</div>"
            + "<div><p><strong>Sorted by profit:</strong><br>J1 (100), J3 (27), J4 (25), J2 (19), J5 (15)</p>"
              "<p><strong>Final schedule:</strong></p>"
              '<div class="slots"><div><span>Slot 1</span><b>J3</b><em>27</em></div>'
              '<div><span>Slot 2</span><b>J1</b><em>100</em></div>'
              '<div><span>Slot 3</span><b>J5</b><em>15</em></div></div></div>'
            + "</div>"
            + "<p><strong>Step-by-step:</strong></p>"
            + table(["Job", "Deadline", "Slots [1, 2, 3] before", "Decision", "Slots after"], [
                ["J1", "2", "<code>[ _, _, _ ]</code>", "<span class='ok'>take slot 2</span>", "<code>[ _, J1, _ ]</code>"],
                ["J3", "2", "<code>[ _, J1, _ ]</code>", "<span class='ok'>take slot 1</span>", "<code>[ J3, J1, _ ]</code>"],
                ["J4", "1", "<code>[ J3, J1, _ ]</code>", "<span class='no'>no free slot ≤ 1</span>", "<code>[ J3, J1, _ ]</code>"],
                ["J2", "1", "<code>[ J3, J1, _ ]</code>", "<span class='no'>no free slot ≤ 1</span>", "<code>[ J3, J1, _ ]</code>"],
                ["J5", "3", "<code>[ J3, J1, _ ]</code>", "<span class='ok'>take slot 3</span>", "<code>[ J3, J1, J5 ]</code>"],
            ])
            + "<p><strong>Final output:</strong> selected jobs J3, J1, J5 · maximum profit = 27 + 100 + 15 = <strong>142</strong>.</p>"
        ),
        complexity=dict(
            best="O(n log n + n·d)", avg="O(n log n + n·d)", worst="O(n log n + n·d)", space="O(d)",
            note="n = number of jobs, d = maximum deadline. Sorting by profit O(n log n) + for each job scanning up to d slots "
                 "O(n·d). Since d ≤ n usually, this is <strong>O(n²)</strong> in the worst case. "
                 "Space: slot array O(d) (plus O(n) for the jobs). Using union–find over free slots makes it O(n log n).",
        ),
        expected="Selected jobs in time-slot order:\n  Slot 1: J3  (profit = 27)\n  Slot 2: J1  (profit = 100)\n"
                 "  Slot 3: J5  (profit = 15)\nMaximum profit: 142",
        viva=[
            ("Algorithm type", "Greedy — highest profit first."),
            ("Data structure", "List of jobs sorted by profit + <code>slots</code> array of size max deadline."),
            ("Condition", "Each job takes exactly 1 unit of time, a single machine, and profit only if finished by the deadline."),
            ("Key rule", "Place each job in the <strong>latest free slot ≤ its deadline</strong>."),
            ("Max jobs", "At most <code>max_deadline</code> jobs can be selected (one per slot)."),
            ("Viva Q&amp;A", "<em>Q: Why put a job in the latest free slot instead of the earliest?</em><br>"
                             "A: It keeps earlier slots free for jobs with smaller deadlines, so more profitable jobs can still fit."),
        ],
    ),
    # ------------------------------------------------------------- 8
    dict(
        slug="exp08-knapsack-01", num="8", label="Experiment 8",
        title="0/1 Knapsack", kind="Dynamic Programming",
        program="exp08_knapsack_01.py", blurb="DP table: skip or take each item.",
        keywords="0/1 knapsack 01 knapsack dynamic programming dp table optimal substructure",
        aim="Write a Python program to solve the <strong>0/1 Knapsack Problem</strong> using <strong>Dynamic Programming</strong>. "
            "Accept item weights, profits, and knapsack capacity, then display the maximum achievable profit.",
        theory="""
<p>There are n items, each with a weight <code>w<sub>i</sub></code> and profit <code>v<sub>i</sub></code>, and a knapsack of
capacity W. Each item is taken <strong>whole or not at all</strong> (hence “0/1”). Goal: <strong>maximise Σ profit</strong>
such that <strong>Σ weight ≤ W</strong>.</p>
<p><strong>Why DP and not greedy?</strong> Items cannot be split, so picking by best profit/weight ratio can waste capacity.
Capacity 10, items A (7, 14), B (5, 9), C (5, 9): greedy takes A → profit 14, but B + C gives <strong>18</strong>.</p>
<p>DP works because the problem has <strong>optimal substructure</strong> and <strong>overlapping subproblems</strong>.
<code>dp[i][c]</code> = max profit using the first i items with capacity c:</p>
<pre class="plain">dp[0][c] = 0
dp[i][c] = dp[i-1][c]                                if w_i &gt; c   (cannot take)
dp[i][c] = max(dp[i-1][c], dp[i-1][c - w_i] + v_i)   if w_i ≤ c   (skip or take)</pre>
<p>Fill the table row by row; the answer is <code>dp[n][W]</code>.</p>
""",
        example=(
            table(["Item", "Weight", "Profit"], [["1", "10", "60"], ["2", "20", "100"], ["3", "30", "120"]])
            + "<p>Capacity <strong>W = 50</strong>. DP table (columns shown in steps of 10):</p>"
            + table(["Items considered", "c=0", "10", "20", "30", "40", "50"], [
                ["none (i=0)", "0", "0", "0", "0", "0", "0"],
                ["item 1 (i=1)", "0", "60", "60", "60", "60", "60"],
                ["items 1–2 (i=2)", "0", "60", "100", "160", "160", "160"],
                ["items 1–3 (i=3)", "0", "60", "100", "160", "180", "<b class='ans'>220</b>"],
            ], cls="dp")
            + "<p><strong>Example cell:</strong> <code>dp[3][50] = max(dp[2][50], dp[2][50−30] + 120) = max(160, 100 + 120) = 220</code>.</p>"
            + "<p><strong>Final output:</strong> maximum profit = <strong>220</strong> (take items 2 and 3: weight 20 + 30 = 50, profit 100 + 120).</p>"
        ),
        complexity=dict(
            best="O(n·W)", avg="O(n·W)", worst="O(n·W)", space="O(n·W)",
            note="The table has (n + 1) × (W + 1) cells and each is filled in O(1) → <code>O(n·W)</code>. "
                 "Space can be reduced to <strong>O(W)</strong> with one row, iterating capacity downwards. "
                 "This is <strong>pseudo-polynomial</strong>: polynomial in the <em>value</em> of W, not in its number of bits.",
        ),
        expected="Item weights: [10, 20, 30]\nItem profits: [60, 100, 120]\nKnapsack capacity: 50\nMaximum profit: 220",
        viva=[
            ("Algorithm type", "<strong>Dynamic Programming</strong> (bottom-up tabulation)."),
            ("Data structure", "2-D table <code>dp[n+1][W+1]</code>."),
            ("DP properties", "Optimal substructure + overlapping subproblems."),
            ("Condition", "Items cannot be split (0 or 1); weights and capacity are integers."),
            ("Key property", "Time O(n·W) is <strong>pseudo-polynomial</strong>; brute force would be O(2ⁿ)."),
            ("Viva Q&amp;A", "<em>Q: Why does greedy work for Fractional Knapsack but not 0/1?</em><br>"
                             "A: In fractional knapsack you can take part of an item to fill the remaining capacity exactly. "
                             "In 0/1 you cannot, so the best-ratio item may waste space (e.g. 14 vs optimal 18)."),
        ],
    ),
    # ------------------------------------------------------------- 9
    dict(
        slug="exp09-divide-and-conquer", num="9", label="Experiment 9",
        title="Divide and Conquer (Merge Sort)", kind="Divide and Conquer",
        program="exp09_divide_and_conquer.py", blurb="D&C paradigm, implemented with Merge Sort.",
        keywords="divide and conquer merge sort master theorem recursion",
        manual_note="The manual asks for <em>any one</em> divide and conquer sorting algorithm and uses Merge Sort, so the "
                    "program is the same as Experiment 1 · Part A. This page focuses on the divide and conquer paradigm for the viva.",
        aim="Implement one <strong>divide and conquer</strong> algorithm to sort an array of n elements. This practical uses "
            "<strong>Merge Sort</strong>: write a Python program, display the original and sorted arrays, and state the time complexity.",
        theory="""
<p><strong>Divide and Conquer</strong> is an algorithm design technique that solves a problem by breaking it into
smaller <em>independent</em> subproblems of the same type, solving them recursively, and combining their answers.
General recurrence: <code>T(n) = a·T(n/b) + f(n)</code>, solved with the <strong>Master Theorem</strong>.</p>
<p>Examples: Merge Sort, Quick Sort, Binary Search, Strassen's matrix multiplication.</p>
""" + MERGE_THEORY,
        example=MERGE_EXAMPLE,
        complexity=dict(MERGE_COMPLEXITY, note=MERGE_COMPLEXITY["note"]
                        + "<br><strong>Master Theorem</strong> for <code>T(n) = aT(n/b) + Θ(n<sup>q</sup>)</code>, p = log<sub>b</sub>a: "
                          "q &lt; p → Θ(n<sup>p</sup>); q = p → Θ(n<sup>p</sup> log n); q &gt; p → Θ(n<sup>q</sup>). "
                          "Merge Sort: a = 2, b = 2, p = 1, q = 1 → Θ(n log n)."),
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Paradigm", "<strong>Divide</strong> the problem → <strong>Conquer</strong> subproblems recursively → <strong>Combine</strong> results."),
            ("Algorithm used", "Merge Sort — the work is done in the <em>combine</em> (merge) step."),
            ("Data structure", "Recursion stack + temporary lists for merging."),
            ("Recurrence", "<code>T(n) = 2T(n/2) + O(n)</code> → Master Theorem case 2 → Θ(n log n)."),
            ("Other D&amp;C examples", "Quick Sort (work in <em>divide</em>/partition step), Binary Search O(log n), Strassen O(n<sup>2.81</sup>)."),
            ("Viva Q&amp;A", "<em>Q: Difference between Divide and Conquer and Dynamic Programming?</em><br>"
                             "A: In D&amp;C the subproblems are independent, so each is solved once. In DP the subproblems overlap, "
                             "so answers are stored in a table to avoid recomputing them."),
        ],
    ),
    # ------------------------------------------------------------- 10
    dict(
        slug="exp10-quick-sort", num="10", label="Experiment 10",
        title="Quick Sort", kind="Divide and Conquer",
        program="exp10_quick_sort.py", blurb="Lomuto partition around the last element.",
        keywords="quick sort quicksort partition pivot lomuto divide conquer in-place",
        aim="Write a Python program to implement <strong>Quick Sort</strong> to sort an array in ascending order, and display "
            "the original and the sorted array.",
        theory="""
<p><strong>Quick Sort</strong> is a <strong>Divide and Conquer</strong> sorting algorithm that picks a <strong>pivot</strong>
and partitions the array around it.</p>
<p><strong>Why it is used:</strong> it is in-place and usually the fastest sort in practice (good cache use, small constants).</p>
<p><strong>Working principle:</strong></p>
""" + steps([
            "<strong>Divide</strong>: choose a pivot (here the <strong>last element</strong>) and <strong>partition</strong> so that smaller-or-equal "
            "elements come before it and larger ones after it. The pivot is now in its final position <code>p</code>.",
            "<strong>Conquer</strong>: recursively sort <code>arr[low..p-1]</code> and <code>arr[p+1..high]</code>.",
            "<strong>Combine</strong>: nothing to do — the array is already sorted.",
        ]) + """<p><strong>Lomuto partition:</strong> <code>i</code> marks the end of the “≤ pivot” region. For each j from low to
high−1, if <code>arr[j] &lt;= pivot</code>, increment i and swap <code>arr[i]</code>, <code>arr[j]</code>. Finally swap the pivot
into <code>arr[i+1]</code>.</p>""",
        example=(
            "<p>Input: <code>[45, 12, 89, 23, 56, 10]</code>. "
            "<span class='legend'><span class='cell pivot'>&nbsp;</span> = pivot, "
            "<span class='cell done'>&nbsp;</span> = final position</span></p>"
            + table(["Call", "Pivot", "What happens", "Array after partition"], [
                ["quick_sort(0, 5)", "10", "No element ≤ 10, so i stays −1; swap pivot to index 0", arr([10, 12, 89, 23, 56, 45], pivot={0})],
                ["quick_sort(1, 5)", "45", "12 ≤ 45 (i=1), 23 ≤ 45 → swap 89 ↔ 23 (i=2); pivot to index 3",
                 arr([10, 12, 23, 45, 56, 89], pivot={3}, done={0})],
                ["quick_sort(1, 2)", "23", "12 ≤ 23 (i=1); pivot stays at index 2", arr([10, 12, 23, 45, 56, 89], pivot={2}, done={0, 3})],
                ["quick_sort(4, 5)", "89", "56 ≤ 89 (i=4); pivot stays at index 5", arr([10, 12, 23, 45, 56, 89], pivot={5}, done={0, 1, 2, 3})],
            ], cls="steps-table")
            + "<p><strong>Partition with pivot 45, in detail</strong> (sub-array index 1..5):</p>"
            + table(["j", "arr[j]", "arr[j] ≤ 45?", "i", "Array"], [
                ["1", "12", "yes → swap arr[1], arr[1]", "1", "<code>[10, 12, 89, 23, 56, 45]</code>"],
                ["2", "89", "no", "1", "<code>[10, 12, 89, 23, 56, 45]</code>"],
                ["3", "23", "yes → swap arr[2], arr[3]", "2", "<code>[10, 12, 23, 89, 56, 45]</code>"],
                ["4", "56", "no", "2", "<code>[10, 12, 23, 89, 56, 45]</code>"],
                ["end", "—", "swap arr[3] ↔ pivot", "p = 3", "<code>[10, 12, 23, <b>45</b>, 56, 89]</code>"],
            ])
            + "<p><strong>Final output:</strong> <code>[10, 12, 23, 45, 56, 89]</code></p>"
        ),
        complexity=dict(
            best="O(n log n)", avg="O(n log n)", worst="O(n²)", space="O(log n) avg, O(n) worst",
            note="<code>T(n) = T(k) + T(n−1−k) + O(n)</code>. <strong>Best/average</strong> (balanced split): "
                 "<code>2T(n/2) + O(n) = O(n log n)</code>. <strong>Worst</strong> (pivot always smallest/largest, e.g. already "
                 "sorted input with last-element pivot): <code>T(n−1) + O(n) = O(n²)</code>. Partitioning is in place; space is "
                 "only the recursion stack.",
        ),
        expected="Original array: [45, 12, 89, 23, 56, 10]\nSorted array:   [10, 12, 23, 45, 56, 89]",
        viva=[
            ("Algorithm type", "Divide and Conquer — the work is done in the <em>divide</em> (partition) step."),
            ("Data structure", "Array sorted <strong>in place</strong> + recursion stack."),
            ("Partition scheme", "<strong>Lomuto</strong>, pivot = last element; returns the pivot's final index."),
            ("Limitation", "Worst case O(n²) for sorted / reverse-sorted input; <strong>not stable</strong>."),
            ("Key property", "After one partition the pivot is in its <strong>final sorted position</strong>."),
            ("Viva Q&amp;A", "<em>Q: How do you avoid Quick Sort's worst case?</em><br>"
                             "A: Choose a random pivot or use median-of-three, so the split is balanced on average."),
        ],
    ),
]

SITE = dict(
    title="Advanced Algorithms Lab",
    subtitle="Practical Code &amp; Viva Revision",
)
