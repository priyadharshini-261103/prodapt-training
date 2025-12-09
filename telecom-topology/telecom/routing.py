# telecom/routing.py
import heapq

class Router:
    @staticmethod
    def dijkstra(graph, start, end):
        """Return shortest path and total latency."""
        queue = [(0, start, [])]
        visited = set()

        while queue:
            (cost, node, path) = heapq.heappop(queue)
            if node in visited:
                continue

            path = path + [node]
            if node == end:
                return path, cost

            visited.add(node)
            for neighbor, weight in graph.get(node, []):
                if neighbor not in visited:
                    heapq.heappush(queue, (cost + weight, neighbor, path))

        return None, float("inf")
