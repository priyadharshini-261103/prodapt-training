from typing import Dict, List, Tuple
import heapq
from copy import deepcopy

GraphType = Dict[str, List[Tuple[str, float]]]
PathType = Tuple[List[str], float]

class Routing:
    @staticmethod
    def dijkstra(graph: GraphType, start: str, end: str) -> PathType:
        queue = [(0.0, start, [])]
        visited = {}
        while queue:
            cost, node, path = heapq.heappop(queue)
            if node in visited and visited[node] <= cost:
                continue
            path = path + [node]
            visited[node] = cost
            if node == end:
                return path, cost
            for nbr, w in graph.get(node, []):
                nc = cost + float(w)
                if nbr not in visited or nc < visited.get(nbr, float("inf")):
                    heapq.heappush(queue, (nc, nbr, path))
        return None, float("inf")

    @staticmethod
    def k_shortest_paths(graph: GraphType, source: str, target: str, k: int = 10) -> List[PathType]:
        graph = deepcopy(graph)
        first_path, first_cost = Routing.dijkstra(graph, source, target)
        if not first_path:
            return []
        A = [(first_path, first_cost)]
        B = []
        for k_i in range(1, k):
            for i in range(len(A[-1][0]) - 1):
                spur_node = A[-1][0][i]
                root_path = A[-1][0][:i+1]
                removed_edges = []
                removed_nodes = {}

                for p, _ in A:
                    if p[:i+1] == root_path and i+1 < len(p):
                        u, v = p[i], p[i+1]
                        if u in graph:
                            for idx, (nbr, w) in enumerate(graph[u]):
                                if nbr == v:
                                    removed_edges.append((u, v, w))
                                    graph[u].pop(idx)
                                    break

                for rn in root_path[:-1]:
                    if rn in graph:
                        removed_nodes[rn] = graph.pop(rn)

                spur_path, _ = Routing.dijkstra(graph, spur_node, target)
                if spur_path:
                    total_path = root_path[:-1] + spur_path
                    total_cost = 0.0
                    for a, b in zip(total_path[:-1], total_path[1:]):
                        found = False
                        for nbr, w in graph.get(a, []):
                            if nbr == b:
                                total_cost += float(w)
                                found = True
                                break
                        if not found:
                            for u, v, w in removed_edges:
                                if u == a and v == b:
                                    total_cost += float(w)
                                    break
                    candidate = (total_path, total_cost)
                    if candidate not in B:
                        B.append(candidate)

                for u, v, w in removed_edges:
                    graph.setdefault(u, []).append((v, w))
                graph.update(removed_nodes)

            if not B:
                break
            B.sort(key=lambda x: x[1])
            A.append(B.pop(0))
        return A

    @staticmethod
    def equal_cost_multi_path(graph: GraphType, src: str, dst: str, tolerance: float = 1e-6) -> List[PathType]:
        path, cost = Routing.dijkstra(graph, src, dst)
        if not path:
            return []
        candidates = Routing.k_shortest_paths(deepcopy(graph), src, dst, k=10)
        ecmp = [(p, c) for p, c in candidates if abs(c - cost) <= tolerance]
        return ecmp