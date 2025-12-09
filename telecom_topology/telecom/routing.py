# telecom/routing.py
from heapq import heappush, heappop
from collections import defaultdict
import random
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass

from typing import Dict, List, Tuple, Set, Optional
from dataclasses import dataclass
import heapq
import random
import time
from telecom.queue import NodeQueue, Packet

@dataclass
class LinkState:
    latency: float
    capacity: float
    current_load: float
    queuing_delay: float
    error_rate: float
    node_a: str
    node_b: str
    status: str

class Router:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.queue = NodeQueue(node_id)
        self.routing_table: Dict[str, Dict] = {}
        self.neighbors: Set[str] = set()
        self.link_states: Dict[str, LinkState] = {}
        self.last_update = time.time()
        
    def update_link_state(self, link: LinkState) -> None:
        key = f"{link.node_a}-{link.node_b}"
        self.link_states[key] = link
        self.last_update = time.time()
        
        # Update routing table if this is a direct neighbor
        if self.node_id in [link.node_a, link.node_b]:
            other_node = link.node_b if self.node_id == link.node_a else link.node_a
            self.neighbors.add(other_node)
    
    @staticmethod
    def find_paths(graph: Dict, start: str, end: str, qos: int, max_paths: int = 3) -> List[Tuple[List[str], float, List[str]]]:
        """Find multiple paths considering QoS requirements and current network state"""
        queue = [(0, start, [], [], set())]  # (cost, node, path, links, visited)
        paths = []
        
        while queue and len(paths) < max_paths:
            cost, node, path, links, visited = heapq.heappop(queue)
            
            if node == end:
                paths.append((path + [node], cost, links))
                continue
                
            if node in visited:
                continue
                
            visited.add(node)
            current_path = path + [node]
            
            for neighbor, edge in graph.get(node, []):
                if neighbor not in visited:
                    # Calculate effective cost based on multiple factors
                    base_latency = edge['latency']
                    load_factor = edge['current_load'] / edge['capacity']
                    queuing_delay = edge['queuing_delay']
                    error_rate = edge.get('error_rate', 0.0)
                    
                    # QoS-based adjustments
                    if qos == 2:  # High priority
                        # Prefer low latency, low error paths
                        effective_cost = (base_latency * 0.8 +  # Reduced latency impact
                                       queuing_delay * 0.5 +   # Reduced queuing impact
                                       error_rate * 100)       # High penalty for errors
                    elif qos == 1:  # Medium priority
                        # Balance between latency and reliability
                        effective_cost = (base_latency +
                                       queuing_delay * 0.8 +
                                       error_rate * 50)
                    else:  # Best effort
                        # Consider all factors equally
                        effective_cost = (base_latency +
                                       queuing_delay +
                                       error_rate * 25)
                    
                    # Add load balancing factor
                    if load_factor > 0.8:  # High load
                        effective_cost *= (1 + load_factor)
                    
                    new_cost = cost + effective_cost
                    new_links = links + [f"{node}-{neighbor}"]
                    heapq.heappush(queue, (new_cost, neighbor, current_path, new_links, visited.copy()))
        
        return paths

    def select_next_hop(self, packet: Packet, paths: List[Tuple[List[str], float, List[str]]]) -> Optional[str]:
        """Select next hop based on path availability and QoS requirements"""
        if not paths:
            return None
            
        # For high QoS, always take best available path
        if packet.qos == 2:
            path = paths[0][0]
            return path[1] if len(path) > 1 else path[0]
            
        # For medium QoS, consider top two paths
        if packet.qos == 1 and len(paths) >= 2:
            # Choose based on current queue lengths of next hops
            path1, cost1, _ = paths[0]
            path2, cost2, _ = paths[1]
            next1 = path1[1] if len(path1) > 1 else path1[0]
            next2 = path2[1] if len(path2) > 1 else path2[0]
            
            # Get queue lengths (if available)
            queue1 = self.routing_table.get(next1, {}).get('queue_length', float('inf'))
            queue2 = self.routing_table.get(next2, {}).get('queue_length', float('inf'))
            
            # Consider both cost and queue length
            score1 = cost1 * (1 + queue1 * 0.1)
            score2 = cost2 * (1 + queue2 * 0.1)
            
            return next1 if score1 <= score2 else next2
            
        # For best effort, use weighted random choice among all paths
        weights = [1.0/p[1] for p in paths]  # Inverse of costs
        total = sum(weights)
        weights = [w/total for w in weights]
        
        chosen_path = random.choices(paths, weights=weights, k=1)[0][0]
        return chosen_path[1] if len(chosen_path) > 1 else chosen_path[0]
