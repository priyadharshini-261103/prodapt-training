from typing import Dict, List, Tuple
import heapq
from copy import deepcopy

GraphType = Dict[str, List[Tuple[str, float]]]
PathType = Tuple[List[str], float]

class Routing:
    @staticmethod
    def dijkstra(graph: GraphType, start: str, end: str) -> PathType:
        """Compute shortest path using Dijkstra's algorithm."""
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
        """Compute up to k shortest paths using Yen's algorithm."""
        graph = deepcopy(graph)
        first_path, first_cost = Routing.dijkstra(graph, source, target)
        if not first_path:
            return []
        A = [(first_path, first_cost)]
        B = []

        for k_i in range(1, k):
            for i in range(len(A[-1][0]) - 1):
                spur_node = A[-1][0][i]
                root_path = A[-1][0][:i + 1]
                removed_edges = []
                removed_nodes = {}

                # Remove edges that would create previously found paths
                for p, _ in A:
                    if p[:i + 1] == root_path and i + 1 < len(p):
                        u, v = p[i], p[i + 1]
                        if u in graph:
                            for idx, (nbr, w) in enumerate(graph[u]):
                                if nbr == v:
                                    removed_edges.append((u, v, w))
                                    graph[u].pop(idx)
                                    break

                # Remove nodes in root_path except spur node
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

                # Restore removed edges and nodes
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
        """Return all paths whose cost is equal (within tolerance) to the shortest path."""
        path, cost = Routing.dijkstra(graph, src, dst)
        if not path:
            return []
        candidates = Routing.k_shortest_paths(deepcopy(graph), src, dst, k=10)
        ecmp = [(p, c) for p, c in candidates if abs(c - cost) <= tolerance]
        return ecmp

    @staticmethod
    def validate_routing_table(routing_table: Dict[str, str], neighbors: List[str]):
        """Validate a routing table for correctness and loops."""
        if not routing_table:
            raise ValueError("Empty routing table")

        for dst, next_hop in routing_table.items():
            if next_hop not in neighbors:
                raise ValueError(f"Next hop {next_hop} not in neighbors for destination {dst}")

        # Verify no routing loops
        def check_path(node, target, visited):
            if node in visited:
                return False
            visited.add(node)
            if node == target:
                return True
            next_hop = routing_table.get(target)
            if not next_hop:
                return False
            return check_path(next_hop, target, visited)

        for dst in routing_table:
            if not check_path(list(routing_table.keys())[0], dst, set()):
                raise ValueError(f"Invalid or looping path detected to {dst}")

        return True

    @staticmethod
    def calculate_path_cost(path: List[str], graph: GraphType, link_loads: Dict[str, float], qos_level: int) -> float:
        """Calculate path cost considering QoS requirements and current load."""
        cost = 0
        qos_weight = {0: 1.0, 1: 0.8, 2: 0.5}  # Lower weight for higher QoS
        
        for i in range(len(path) - 1):
            link_key = f"{path[i]}-{path[i+1]}"
            base_cost = 0
            for _, w in graph[path[i]]:
                if w > base_cost:
                    base_cost = w
                    
            # Factor in current link load
            load_factor = 1.0
            if link_key in link_loads:
                load = link_loads[link_key]
                if load > 80:  # High load threshold
                    load_factor = 2.0
                elif load > 50:  # Medium load threshold
                    load_factor = 1.5
            
            # Calculate final cost with QoS consideration
            cost += base_cost * load_factor * qos_weight[qos_level]
            
        return cost

    @staticmethod
    def find_qos_path(graph: GraphType, start: str, end: str, qos_level: int, link_loads: Dict[str, float]) -> PathType:
        """Find the best path considering QoS requirements and network load."""
        paths = Routing.k_shortest_paths(graph, start, end, k=5)
        if not paths:
            return None, float("inf")
            
        best_path = None
        best_cost = float("inf")
        
        for path, _ in paths:
            cost = Routing.calculate_path_cost(path, graph, link_loads, qos_level)
            if cost < best_cost:
                best_path = path
                best_cost = cost
                
        return best_path, best_cost

    @staticmethod
    def select_optimal_path(paths: List[PathType], link_loads: Dict[str, float], 
                          capacities: Dict[str, float], qos: int) -> PathType:
        """Select the optimal path considering load balancing and QoS requirements."""
        if not paths:
            return None, float('inf')
            
        best_path = None
        best_score = float('inf')
        
        # QoS weight factors
        delay_weight = 1.0 if qos == 2 else 0.7 if qos == 1 else 0.3
        load_weight = 0.3 if qos == 2 else 0.7 if qos == 1 else 1.0
        
        for path, base_cost in paths:
            path_score = 0
            max_utilization = 0
            
            # Calculate path score based on link utilization and delay
            for i in range(len(path) - 1):
                link_id = f"{path[i]}-{path[i+1]}"
                utilization = link_loads.get(link_id, 0) / max(capacities.get(link_id, 1), 1)
                max_utilization = max(max_utilization, utilization)
                
                # Penalize highly utilized links
                if utilization > 0.8:
                    path_score += 100 * load_weight
                elif utilization > 0.6:
                    path_score += 50 * load_weight
                
            # Final score combines base cost (delay) and utilization
            final_score = (base_cost * delay_weight) + (path_score * load_weight)
            
            if final_score < best_score:
                best_score = final_score
                best_path = (path, base_cost)
                
        return best_path
