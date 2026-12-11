import heapq


def prims(graph, start=0):
    n = len(graph)
    key = [float("inf")] * n     # cheapest edge joining v to the tree
    parent = [-1] * n
    visited = [False] * n
    key[start] = 0
    heap = [(0, start)]
    while heap:
        w, u = heapq.heappop(heap)
        if visited[u]:
            continue                 # old (stale) heap entry
        visited[u] = True
        for v, wt in graph[u]:
            if not visited[v] and wt < key[v]:
                key[v] = wt
                parent[v] = u
                heapq.heappush(heap, (wt, v))
    return [(parent[v], v, key[v]) for v in range(n) if parent[v] != -1]


# adjacency list: graph[u] = [(neighbour, weight), ...]
graph = [
    [(1, 2), (3, 6)],
    [(0, 2), (2, 3), (3, 8), (4, 5)],
    [(1, 3), (4, 7)],
    [(0, 6), (1, 8), (4, 9)],
    [(1, 5), (2, 7), (3, 9)],
]

mst = prims(graph)
print("Edges in the Minimum Spanning Tree:")
total = 0
for u, v, w in mst:
    print(f"  {u} - {v}   weight = {w}")
    total += w
print("Total cost of MST:", total)
