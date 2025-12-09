import asyncio
import random
import time
from typing import List
import mysql.connector
from telecom.mysql_storage import MySQLStorage
from telecom.models import Node, Link, Packet
from telecom.routing import Routing
from telecom.visualizer import Visualizer

PROP_MULT = 1.0
QUEUE_ALPHA = 1.0
JITTER_MAX = 0.5  # ms
DEFAULT_TTL = 10
TCP_RETRY_LIMIT = 3
TCP_RETRY_DELAY = 0.05  # seconds

class Network:
    def __init__(self, host="localhost", user="root", password="root", database="telecom"):
        """Initialize Network with database connection and validation."""
        print("🔄 Initializing network simulator...")
        try:
            print("  ⏳ Connecting to database...")
            self.db = MySQLStorage(host=host, user=user, password=password, database=database)
            print("  ⏳ Validating database structure...")
            if not self.db.validate_connection():
                raise Exception("Database validation failed. Please run init_db.py first.")
            
            print("  ⏳ Setting up network components...")
            self._ecmp_counters = {}
            self._lock = asyncio.Lock()
            self._link_semaphores = {}
            self._flow_stats = {}
            self._tcp_state = {}
            # QoS queue weights (higher weight = more likely to be dropped)
            self._qos_queue_weight = {
                0: 3.0,  # Best effort (most likely to be dropped)
                1: 1.5,  # Video (medium priority)
                2: 0.5   # VoIP (least likely to be dropped)
            }
            self._node_types = {'ROUTER', 'SWITCH', 'HOST'}
            # QoS rate limits (adjusted for congestion testing)
            self._rate_limits = {
                0: 50,   # Best effort: 50 Mbps (reduced)
                1: 100,  # Video: 100 Mbps (reduced)
                2: 80    # VoIP: 80 Mbps (high priority)
            }
            self._traffic_shapers = {}
            print("✅ Network initialization successful!")
        except mysql.connector.Error as e:
            print(f"❌ Database connection failed: {e}")
            raise Exception("Failed to connect to database. Check MySQL settings.")
        except Exception as e:
            print(f"❌ Network initialization failed: {e}")
            raise

    # --- Node & Link Management ---
    def add_node(self, node_id: str, node_type: str) -> None:
        if not node_id or not isinstance(node_id, str):
            raise ValueError("Node ID must be a non-empty string")
        node_type = node_type.upper()
        if node_type not in self._node_types:
            raise ValueError(f"Invalid node type '{node_type}'. Must be one of: {', '.join(self._node_types)}")
        try:
            self.db.insert_node(node_id, node_type)
        except Exception as e:
            raise Exception(f"Failed to add node '{node_id}': {str(e)}")

    def delete_node(self, node_id):
        self.db.delete_node(node_id)

    def fail_node(self, node_id):
        self.db.update_node_status(node_id, "DOWN")
        self.db.execute("UPDATE links SET status='DOWN' WHERE node_a=%s OR node_b=%s", (node_id, node_id), commit=True)
        self.db.log_failure("NODE", node_id, "DOWN")

    def recover_node(self, node_id):
        """Recover a failed node and all its connected links."""
        self.db.recover_node_with_links(node_id)
        self.db.log_failure("NODE", node_id, "UP")

    def add_link(self, node_a: str, node_b: str, capacity: int, latency: float) -> None:
        if not node_a or not node_b:
            raise ValueError("Both node IDs must be non-empty strings")
        if node_a == node_b:
            raise ValueError("Cannot create a link from a node to itself")
        if capacity <= 0:
            raise ValueError("Link capacity must be positive")
        if latency < 0:
            raise ValueError("Link latency cannot be negative")
        try:
            self.db.insert_link(node_a, node_b, capacity, latency)
            sem_key = tuple(sorted([node_a, node_b]))
            self._link_semaphores[sem_key] = asyncio.Semaphore(capacity)
        except Exception as e:
            raise Exception(f"Failed to add link between '{node_a}' and '{node_b}': {str(e)}")

    def delete_link(self, node_a, node_b):
        return self.db.delete_link(node_a, node_b)

    def fail_link(self, node_a, node_b):
        self.db.update_link_status(node_a, node_b, "DOWN")
        self.db.log_failure("LINK", f"{node_a}-{node_b}", "DOWN")

    def recover_link(self, node_a, node_b):
        self.db.update_link_status(node_a, node_b, "UP")
        self.db.log_failure("LINK", f"{node_a}-{node_b}", "UP")

    def reset_loads(self):
        self.db.reset_all_loads()

    # --- Topology & Routing ---
    def get_nodes(self) -> List[Node]:
        return [Node(**n) for n in self.db.get_nodes()]

    def get_links(self) -> List[Link]:
        return [Link(**l) for l in self.db.get_links()]

    def get_links_status(self):
        return self.db.execute("""
            SELECT node_a, node_b, status, capacity, current_load, latency
            FROM links
        """, fetch="all") or []

    def _build_graph(self, ignore_load=False, exclude_links=set()):
        nodes_up = {n['node_id'] for n in self.db.get_nodes() if n['status'] == "UP"}
        graph = {}
        for l in self.db.get_links():
            if l['status'] != "UP": continue
            a, b = l['node_a'], l['node_b']
            if a not in nodes_up or b not in nodes_up: continue
            lk_key = f"{a}-{b}"
            if lk_key in exclude_links: continue
            base = float(l['latency']) * PROP_MULT
            queuing = 0.0
            if not ignore_load and l['capacity'] > 0:
                queuing = QUEUE_ALPHA * (l['current_load'] / l['capacity']) * base
            total_latency = base + queuing
            graph.setdefault(a, []).append((b, total_latency))
            graph.setdefault(b, []).append((a, total_latency))
        return graph

    def compute_shortest(self, src, dst, ignore_load=False, exclude_links=None):
        g = self._build_graph(ignore_load, exclude_links or set())
        return Routing.dijkstra(g, src, dst)

    def compute_ecmp(self, src, dst):
        g = self._build_graph()
        return Routing.equal_cost_multi_path(g, src, dst)

    async def choose_ecmp_path(self, src, dst, qos=0):
        ecmp = self.compute_ecmp(src, dst)
        if not ecmp: return None, None

        if qos == 2:
            best_path = None
            best_health = -1
            for path, cost in ecmp:
                path_health = float('inf')
                for i in range(len(path) - 1):
                    a, b = path[i], path[i + 1]
                    link = self.db.get_link(a, b)
                    if link:
                        health = self._calculate_link_health(
                            link['status'],
                            (link['current_load'] / link['capacity'] * 100) if link['capacity'] > 0 else 0,
                            0, 0, link['latency']
                        )
                        path_health = min(path_health, health)
                if path_health > best_health:
                    best_health = path_health
                    best_path = (path, cost)
            return best_path

        elif qos == 1:
            best_path = None
            min_load = float('inf')
            for path, cost in ecmp:
                max_load = 0
                for i in range(len(path) - 1):
                    a, b = path[i], path[i + 1]
                    link = self.db.get_link(a, b)
                    if link:
                        load = link['current_load'] / link['capacity'] if link['capacity'] > 0 else 0
                        max_load = max(max_load, load)
                if max_load < min_load:
                    min_load = max_load
                    best_path = (path, cost)
            return best_path

        else:
            key = f"{src}->{dst}"
            async with self._lock:
                idx = self._ecmp_counters.get(key, 0) % len(ecmp)
                self._ecmp_counters[key] = self._ecmp_counters.get(key, 0) + 1
            return ecmp[idx]

    async def _simulate_packet_over_path(self, packet, path: List[str], qos: int = 0, ttl: int = DEFAULT_TTL):
        used_links = []
        latency = 0.0
        for a, b in zip(path[:-1], path[1:]):
            if ttl <= 0:
                return False, latency, used_links, "TTL EXPIRED"
            lk = self.db.get_link(a, b)
            if not lk or lk['status'] != "UP":
                return False, latency, used_links, f"Link {a}-{b} DOWN"
            sem_key = tuple(sorted([a, b]))
            if sem_key not in self._link_semaphores:
                derived_concurrency = max(1, min(100, int(max(1, float(lk['capacity'])) / 10)))
                self._link_semaphores[sem_key] = asyncio.Semaphore(derived_concurrency)
            sem = self._link_semaphores[sem_key]

            current_utilization = lk['current_load'] / max(1, lk['capacity'])
            threshold = 0.85 + (qos * 0.05)
            if qos == 0 and current_utilization > threshold:
                return False, latency, used_links, f"EARLY DROP: Link {a}-{b} utilization {current_utilization*100:.1f}%"

            async with sem:
                base = float(lk['latency']) * PROP_MULT
                weight = self._qos_queue_weight.get(qos, 1.0)
                queuing = QUEUE_ALPHA * current_utilization * base * weight
                capacity_mbps = max(0.1, float(lk['capacity']))
                serialization_ms = (packet.size * 8.0) / (capacity_mbps * 1_000_000.0) * 1000.0
                jitter = random.uniform(0, JITTER_MAX + 3.0 * current_utilization)
                if current_utilization > 0.5:
                    congestion_factor = pow(2, (current_utilization - 0.5) * 10)
                    queuing *= congestion_factor
                link_latency = base + queuing + jitter + serialization_ms
                latency += link_latency
                self.db.bump_load_on_pair(a, b, 1)
                used_links.append(f"{a}-{b}")
                await asyncio.sleep(link_latency / 1000.0)
                self.db.bump_load_on_pair(a, b, -1)
                ttl -= 1

                drop_probability = 0.0
                if current_utilization > 0.9:
                    drop_probability = 0.15 if qos == 0 else 0.08 if qos == 1 else 0.03
                elif current_utilization > 0.75:
                    drop_probability = 0.07 if qos == 0 else 0.03 if qos == 1 else 0.01
                if packet.transport == "UDP" and random.random() < drop_probability:
                    return False, latency, used_links, f"CONGESTION DROP on {a}-{b} (p={drop_probability:.2f})"
        return True, latency, used_links, None

    async def _send_packet_on_path(self, packet: Packet, path: list, cost: float) -> tuple:
        """Send a packet along a specific path."""
        packet.path = path
        success, latency, used_links, reason = await self._try_path(path, packet, cost)
        # Return format: path, status, reason, latency, jitter, used_links
        status = "DELIVERED" if success else "DROPPED"
        jitter = random.uniform(0.1, 0.5) if success else 0.0
        return path, status, reason, latency, jitter, used_links

    async def _try_path(self, path: list, packet: Packet, cost: float) -> tuple:
        """Try sending a packet along a specific path."""
        if not path or len(path) < 2:
            return False, 0.0, [], "Invalid path"

        success, latency, used_links, reason = await self._simulate_packet_over_path(
            packet, path, packet.qos, packet.ttl
        )

        if not success and packet.transport == "TCP" and packet.retry_count < TCP_RETRY_LIMIT:
            success, reason = await self._handle_packet_failure(packet, reason or "Unknown failure")
            if success:
                return True, latency, used_links, None

        return success, latency, used_links, reason

    async def send_single_packet_async(self, packet: Packet):
        """Send a single packet with multi-path support."""
        # Get the network topology for routing
        graph = self._build_graph()
        router = Routing()
        
        # Get multiple paths within 10% of the shortest path's cost
        paths = router.k_shortest_paths(graph, packet.src, packet.dst, k=4)
        if not paths:
            # Return format: path, status, reason, latency, jitter, used_links
            return None, "DROPPED", "No path available", 0.0, 0.0, []

        # Filter paths by health and cost
        viable_paths = []
        base_cost = paths[0][1]  # Cost of the shortest path
        for path, cost in paths:
            # Check if path cost is within 10% of shortest path
            if cost > base_cost * 1.1:
                continue
            
            # Check path health
            path_health = min(self._calculate_path_health(path))
            if path_health >= 70:  # Only use paths with at least 70% health
                viable_paths.append((path, cost, path_health))

        if not viable_paths:
            # Fall back to single path if no viable alternatives
            path, cost = paths[0]  # Use the shortest path
            return await self._send_packet_on_path(packet, path, cost)

        # For TCP packets in the same flow, try to use consistent paths
        if packet.transport == "TCP" and packet.flow_id in self._tcp_state:
            state = self._tcp_state[packet.flow_id]
            if "paths" not in state:
                # Initialize path selection for this flow
                state["paths"] = [p for p, _, _ in viable_paths[:2]]
                state["path_index"] = 0
            
            # Round-robin between chosen paths
            path = state["paths"][state["path_index"]]
            state["path_index"] = (state["path_index"] + 1) % len(state["paths"])
            cost = next(c for p, c, _ in viable_paths if p == path)
            return await self._send_packet_on_path(packet, path, cost)

        # For UDP or new TCP flows, distribute across all viable paths
        chosen_path, cost, _ = random.choices(
            viable_paths,
            weights=[h for _, _, h in viable_paths],
            k=1
        )[0]
        
        return await self._send_packet_on_path(packet, chosen_path, cost)

    def _calculate_path_health(self, path: list) -> list:
        """Calculate health scores for each link in a path."""
        health_scores = []
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            link = self.db.get_link(a, b)
            if not link:
                health_scores.append(0)
                continue
            
            # Base health on current load vs capacity
            capacity = float(link['capacity'])
            current_load = float(link['current_load'])
            load_health = 100 * (1 - (current_load / capacity))
            
            # Consider recent failures
            recent_failures = self.db.get_recent_failures(hours=1)
            if recent_failures:
                failures = len([f for f in recent_failures
                            if f['entity_id'] in [a, b] or f['entity_id'] == f"{a}-{b}"])
                failure_penalty = failures * 10
            else:
                failure_penalty = 0
            
            health = max(0, min(100, load_health - failure_penalty))
            health_scores.append(health)
            
        return health_scores

    async def route_packet(self, packet):
        path = None
        cost = None
        if packet.qos > 0:
            choice = await self.choose_ecmp_path(packet.src, packet.dst, packet.qos)
            if choice is not None:
                path, cost = choice
        else:
            path, cost = self.compute_shortest(packet.src, packet.dst)

        if not path:
            return None, "DROPPED", "NO PATH", 0.0, 0.0, []

        delivered, latency, used_links, reason = await self._simulate_packet_over_path(
            packet, path, packet.qos, ttl=packet.ttl
        )

        if not delivered and reason:
            exclude = set()
            if "Link" in reason and "DOWN" in reason:
                try:
                    seg = reason.split("Link ")[-1].split(" ")[0]
                    exclude.add(seg)
                except Exception:
                    pass
            elif "EARLY DROP" in reason and used_links:
                exclude.add(used_links[-1])
            if exclude:
                alt_path, _ = self.compute_shortest(packet.src, packet.dst, ignore_load=True, exclude_links=exclude)
                if alt_path and alt_path != path:
                    delivered2, latency2, used_links2, reason2 = await self._simulate_packet_over_path(
                        packet, alt_path, packet.qos, ttl=packet.ttl
                    )
                    if delivered2:
                        status = "DELIVERED"
                        jitter = random.uniform(0.1, 0.5)
                        return alt_path, status, None, latency + latency2, jitter, used_links + used_links2

        status = "DELIVERED" if delivered else "DROPPED"
        jitter = random.uniform(0.1, 0.5) if delivered else 0.0
        return path, status, reason, latency, jitter, used_links

    async def _apply_traffic_shaping(self, packet, link):
        """Apply traffic shaping based on QoS class."""
        if link not in self._traffic_shapers:
            self._traffic_shapers[link] = {
                'token_bucket': self._rate_limits[packet.qos],
                'last_update': time.time()
            }
        
        shaper = self._traffic_shapers[link]
        now = time.time()
        tokens = shaper['token_bucket']
        
        # Replenish tokens based on time elapsed
        elapsed = now - shaper['last_update']
        tokens += elapsed * self._rate_limits[packet.qos]
        tokens = min(tokens, self._rate_limits[packet.qos])
        
        if tokens >= packet.size:
            tokens -= packet.size
            shaper['token_bucket'] = tokens
            shaper['last_update'] = now
            return True
        return False

    async def _handle_packet_failure(self, packet, reason):
        """Handle packet transmission failures with intelligent retry and rerouting."""
        if packet.transport != "TCP" or packet.retry_count >= TCP_RETRY_LIMIT:
            return False, "MAX_RETRIES_EXCEEDED" if packet.transport == "TCP" else reason
        
        packet.retry_count += 1
        
        # Calculate backoff time
        backoff = TCP_RETRY_DELAY * (2 ** (packet.retry_count - 1))
        
        # Update TCP congestion control state
        if packet.flow_id in self._tcp_state:
            state = self._tcp_state[packet.flow_id]
            state["ssthresh"] = max(2.0, state["cwnd"] / 2.0)
            state["cwnd"] = 1.0
        
        # Try alternative path if available
        original_path = packet.path
        exclude_links = set()
        
        if "Link" in reason and "DOWN" in reason:
            failed_link = reason.split("Link ")[1].split(" ")[0]
            exclude_links.add(failed_link)
        elif "CONGESTION" in reason and packet.used_links:
            exclude_links.add(packet.used_links[-1])
        
        new_path, _ = self.compute_shortest(packet.src, packet.dst, 
                                        ignore_load=False, 
                                        exclude_links=exclude_links)
        
        if new_path and new_path != original_path:
            await asyncio.sleep(backoff)
            success, latency, used_links, new_reason = await self._simulate_packet_over_path(
                packet, new_path, packet.qos, packet.ttl
            )
            return success, new_reason if not success else None
        
        # If rerouting failed or no alternative path, try original path after backoff
        await asyncio.sleep(backoff)
        success, latency, used_links, new_reason = await self._simulate_packet_over_path(
            packet, original_path, packet.qos, packet.ttl
        )
        return success, new_reason if not success else None
    def get_link_health_metrics(self):
        """Get health metrics for all links in the network."""
        health_metrics = []
        links = self.db.get_links()  # Changed from get_all_links to get_links
        
        for link in links:
            node_a, node_b = link['node_a'], link['node_b']
            link_id = f"{node_a}-{node_b}"
            
            # Calculate base health score from capacity utilization
            capacity = float(link['capacity'])
            current_load = float(link['current_load'])
            base_health = 100.0 * (1 - (current_load / max(capacity, 1.0)))
            
            # Get link status
            status = link['status']
            if status != 'UP':
                base_health = max(0.0, base_health - 50.0)
            
            # Consider recent failures (last hour)
            failures = len([f for f in self.db.get_recent_failures(hours=1)
                        if f['entity_id'] in [node_a, node_b] or f['entity_id'] == link_id])
            failure_penalty = float(failures) * 10.0
            
            # Final health score
            health_score = max(0.0, min(100.0, base_health - failure_penalty))
            
            health_metrics.append({
                'link_id': link_id,
                'health_score': round(health_score, 1),
                'status': status,
                'utilization': round((current_load / capacity) * 100, 1) if capacity > 0 else 100.0,
                'recent_failures': failures
            })
            
        return health_metrics

    def reset_semaphores(self):
        """Reset all link semaphores to their initial state."""
        self._link_semaphores.clear()

    # --- Convenience wrappers and utilities ---
    def reset_database(self):
        """Reset the underlying database (delegates to storage)."""
        if hasattr(self, 'db') and hasattr(self.db, 'reset_database'):
            return self.db.reset_database()
        raise NotImplementedError("Database reset not available")

    def update_link_capacity(self, node_a, node_b, capacity):
        """Update capacity of a link via storage layer."""
        if hasattr(self, 'db') and hasattr(self.db, 'update_link_capacity'):
            return self.db.update_link_capacity(node_a, node_b, capacity)
        raise NotImplementedError("update_link_capacity not implemented in DB layer")

    def metrics(self):
        """Return network metrics via storage layer (normalized)."""
        if hasattr(self, 'db') and hasattr(self.db, 'get_metrics'):
            return self.db.get_metrics()
        # best-effort fallback using internal stats
        total = 0
        delivered = 0
        dropped = 0
        for v in (self._flow_stats or {}).values():
            for p in v:
                total += 1
                if p.get('status') == 'DELIVERED':
                    delivered += 1
                elif p.get('status') == 'DROPPED':
                    dropped += 1
        avg_latency = 0.0
        return {
            'total_packets': total,
            'delivered': delivered,
            'dropped': dropped,
            'avg_latency': avg_latency
        }

    def get_networkx_graph(self):
        """Build and return a networkx Graph representing the current topology."""
        try:
            import networkx as nx
        except Exception:
            raise
        G = __import__('networkx').Graph()
        try:
            for n in self.db.get_nodes():
                G.add_node(n['node_id'], node_type=n.get('node_type', 'HOST'), status=n.get('status', 'UP'))
            for l in self.db.get_links():
                G.add_edge(
                    l['node_a'], l['node_b'],
                    capacity=l.get('capacity', 1),
                    latency=l.get('latency', 1),
                    current_load=l.get('current_load', 0),
                    status=l.get('status', 'UP')
                )
        except Exception:
            # If DB not reachable or no tables, return empty graph
            return __import__('networkx').Graph()
        return G

    def has_link(self, a, b):
        """Return True if a link exists between a and b."""
        try:
            return bool(self.db.get_link(a, b))
        except Exception:
            return False

    def summarize_flow_stats(self):
        """Aggregate internal _flow_stats into a summary dict used by Simulator.summarize_flows()."""
        summaries = {}
        for flow_id, pkts in (self._flow_stats or {}).items():
            delivered = sum(1 for p in pkts if p.get('status') == 'DELIVERED')
            dropped = sum(1 for p in pkts if p.get('status') == 'DROPPED')
            total = delivered + dropped
            avg_latency = 0.0
            if delivered:
                avg_latency = sum(p.get('latency', 0.0) for p in pkts if p.get('status') == 'DELIVERED') / delivered
            transports = {p.get('transport') for p in pkts if p.get('transport')}
            transport = transports.pop() if len(transports) == 1 else 'MIXED'
            path_diversity = len({tuple(p.get('path') or []) for p in pkts})
            delivery_ratio = (delivered / total * 100.0) if total else 0.0
            summaries[flow_id] = {
                'transport': transport,
                'delivered': delivered,
                'dropped': dropped,
                'delivery_ratio': delivery_ratio,
                'avg_latency': avg_latency,
                'path_diversity': path_diversity
            }
        return summaries

    def show_network(self):
        """Visualize current network state."""
        nodes = self.get_nodes()
        links = self.get_links()
        pos = Visualizer.draw_topology(nodes, links)
        return pos

    def recover_all_nodes(self):
        """Recover all failed nodes."""
        self.db.recover_all_nodes()
        self.db.recover_all_links()  # Also recover links since they might have been downed by node failures

    def recover_all_links(self):
        """Recover all failed links."""
        self.db.recover_all_links()

    def update_link_capacity(self, node_a: str, node_b: str, capacity: int) -> None:
        """Update the capacity of a link between two nodes."""
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("Capacity must be a positive integer")
        self.db.update_link_capacity(node_a, node_b, capacity)
        sem_key = tuple(sorted([node_a, node_b]))
        self._link_semaphores[sem_key] = asyncio.Semaphore(capacity)

    def reset_database(self):
        """Reset the database to its initial state."""
        self.db.reset_database()
        self._ecmp_counters.clear()
        self._flow_stats.clear()
        self._tcp_state.clear()
        self._traffic_shapers.clear()
        self._link_semaphores.clear()

    def _calculate_link_health(self, status, utilization, recent_failures, age_hours, latency):
        """Calculate health score for a link based on multiple factors."""
        base_score = 100.0
        
        # Status penalty
        if status != "UP":
            base_score -= 50.0
            
        # Utilization impact (non-linear penalty)
        if utilization > 90:
            base_score -= 30.0
        elif utilization > 75:
            base_score -= 15.0
        elif utilization > 50:
            base_score -= 5.0
            
        # Recent failures impact
        failure_penalty = float(recent_failures) * 10.0
        base_score = max(0.0, base_score - failure_penalty)
        
        # Age factor (older failures have less impact)
        if age_hours > 24:
            base_score = min(100.0, base_score + 5.0)
            
        # Latency consideration
        latency_score = max(0.0, 100.0 - (float(latency) / 2.0))
        final_score = (base_score * 0.8 + latency_score * 0.2)
        
        return max(0.0, min(100.0, final_score))

    # --- Utility helpers for other modules ---
    def get_networkx_graph(self, include_load: bool = True):
        """Return a networkx.Graph view of the current topology with edge attributes.

        Edges will have attributes: capacity, latency, status, current_load
        This helper is used by AdvancedRouting and other modules that expect an nx.Graph.
        """
        try:
            import networkx as nx
        except Exception:
            raise

        G = nx.Graph()
        # Add nodes
        for n in self.db.get_nodes():
            G.add_node(n['node_id'], node_type=n.get('node_type'), status=n.get('status'))

        # Add edges
        for l in self.db.get_links():
            # Only include links that reference existing nodes
            a, b = l['node_a'], l['node_b']
            G.add_edge(a, b,
                       capacity=float(l.get('capacity', 0)),
                       latency=float(l.get('latency', 0.0)),
                       status=l.get('status', 'UP'),
                       current_load=float(l.get('current_load', 0)))

        return G

    def has_link(self, node_a: str, node_b: str) -> bool:
        """Return True if a link exists between node_a and node_b."""
        return bool(self.db.get_link(node_a, node_b))

    def create_packet(self, src: str, dst: str, size: int = 1500, qos: int = 0, transport: str = "TCP",
                      flow_id: str = None, app_type: str = "Generic", ttl: int = DEFAULT_TTL):
        """Factory to create a Packet object compatible with telecom.models.Packet."""
        return Packet(src=src, dst=dst, qos=qos, transport=transport, flow_id=flow_id,
                      app_type=app_type, size=size, ttl=ttl)


