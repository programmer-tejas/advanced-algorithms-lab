def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]   # path compression
        x = parent[x]
    return x


def kruskal(n, edges):
    edges = sorted(edges, key=lambda e: e[2])   # sort edges by weight
    parent = list(range(n))                      # each vertex is its own set
    mst = []
    for u, v, w in edges:
        ru, rv = find(parent, u), find(parent, v)
        if ru != rv:                 # different sets -> no cycle
            parent[rv] = ru          # union
            mst.append((u, v, w))
    return mst


n = 5
edges = [(0, 1, 2), (0, 3, 6), (1, 2, 3),
         (1, 3, 8), (1, 4, 5), (2, 4, 7), (3, 4, 9)]

mst = kruskal(n, edges)
print("Edges selected by Kruskal's algorithm:")
total = 0
for u, v, w in mst:
    print(f"  {u} - {v}   weight = {w}")
    total += w
print("Minimum total cost:", total)
