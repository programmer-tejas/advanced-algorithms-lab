INF = float("inf")


def dijkstra(graph, src):
    n = len(graph)
    dist = [INF] * n
    visited = [False] * n
    dist[src] = 0
    for _ in range(n):
        # pick the unvisited vertex with the smallest distance
        u = min((v for v in range(n) if not visited[v]), key=lambda v: dist[v])
        if dist[u] == INF:
            break                    # rest are unreachable
        visited[u] = True
        for v in range(n):           # relax edges of u
            w = graph[u][v]
            if w and not visited[v] and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


# adjacency matrix, 0 means "no edge"
graph = [
    [0, 2, 0, 6, 0],
    [2, 0, 3, 8, 5],
    [0, 3, 0, 0, 7],
    [6, 8, 0, 0, 9],
    [0, 5, 7, 9, 0],
]

source = 0
dist = dijkstra(graph, source)
print(f"Shortest distances from vertex {source}:")
for v, d in enumerate(dist):
    print(f"  to {v} : {d}")
