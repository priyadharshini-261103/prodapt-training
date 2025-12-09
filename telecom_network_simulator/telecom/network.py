import asyncio
import random
import time
from typing import List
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
    def __init__(self, host="localhost", user="root", password="", database="telecom"):
        self.db = MySQLStorage(host, user, password, database)
        self._ecmp_counters = {}
        self._lock = asyncio.Lock()
        self._link_semaphores = {}
        self._flow_stats = {}
        self._init_database()

    def _init_database(self):
        """Initialize database tables if they don't exist"""
        self.db.execute("""
        CREATE TABLE IF NOT EXISTS nodes (
            node_id VARCHAR(64) PRIMARY KEY,
            node_type ENUM('router','switch') NOT NULL,
            status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP'
        )""", commit=True)

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS links (
            link_id INT AUTO_INCREMENT PRIMARY KEY,
            node_a VARCHAR(64) NOT NULL,
            node_b VARCHAR(64) NOT NULL,
            capacity INT NOT NULL,
            latency FLOAT NOT NULL,
            status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP',
            current_load INT NOT NULL DEFAULT 0,
            INDEX(node_a),
            INDEX(node_b)
        )""", commit=True)

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS packets (
            packet_id INT AUTO_INCREMENT PRIMARY KEY,
            src VARCHAR(64),
            dst VARCHAR(64),
            qos INT,
            status ENUM('DELIVERED','DROPPED') NOT NULL,
            reason VARCHAR(255),
            latency FLOAT DEFAULT 0,
            path TEXT,
            used_links TEXT,
            jitter FLOAT DEFAULT 0,
            flow_id VARCHAR(128),
            transport ENUM('TCP','UDP') DEFAULT 'TCP',
            retry_count INT DEFAULT 0,
            size INT DEFAULT 1500,
            ttl INT DEFAULT 16,
            app_type VARCHAR(64) DEFAULT 'Generic',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX(status),
            INDEX(timestamp),
            INDEX(flow_id)
        )""", commit=True)

        self.db.execute("""
        CREATE TABLE IF NOT EXISTS flows (
            flow_id VARCHAR(128) PRIMARY KEY,
            src VARCHAR(64),
            dst VARCHAR(64),
            count INT,
            delivered INT,
            dropped INT,
            avg_latency FLOAT,
            jitter FLOAT,
            app_type VARCHAR(64),
            transport ENUM('TCP','UDP') DEFAULT 'TCP',
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP NULL
        )""", commit=True)

    # --- Node & Link Management ---
    def add_node(self, node_id, node_type="router"): return self.db.insert_node(node_id, node_type)
    def delete_node(self, node_id): self.db.delete_node(node_id)
    def fail_node(self, node_id):
        self.db.update_node_status(node_id, "DOWN")
        self.db.execute("UPDATE links SET status='DOWN' WHERE node_a=%s OR node_b=%s", (node_id, node_id), commit=True)
        self.db.log_failure("NODE", node_id, "DOWN")
    def recover_node(self, node_id):
        self.db.update_node_status(node_id, "UP")
        self.db.log_failure("NODE", node_id, "UP")
    def add_link(self, node_a, node_b, capacity, latency): return self.db.insert_link(node_a, node_b, int(capacity), float(latency))
    def delete_link(self, node_a, node_b): return self.db.delete_link(node_a, node_b)
    def fail_link(self, node_a, node_b):
        self.db.update_link_status(node_a, node_b, "DOWN")
        self.db.log_failure("LINK", f"{node_a}-{node_b}", "DOWN")
    def recover_link(self, node_a, node_b):
        self.db.update_link_status(node_a, node_b, "UP")
        self.db.log_failure("LINK", f"{node_a}-{node_b}", "UP")
    def reset_loads(self): self.db.reset_all_loads()

    # --- Topology & Routing ---
    def get_nodes(self) -> List[Node]: return [Node(**n) for n in self.db.get_nodes()]
    def get_links(self) -> List[Link]: return [Link(**l) for l in self.db.get_links()]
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
            lk = f"{a}-{b}"
            if lk in exclude_links: continue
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

    async def _simulate_packet_over_path(self, path: List[str], qos: int = 0, ttl: int = DEFAULT_TTL):
        used_links = []
        latency = 0.0
        for a, b in zip(path[:-1], path[1:]):
            if ttl <= 0:
                return False, latency, used_links, "TTL EXPIRED"

            lk = self.db.get_link(a, b)
            if not lk or lk['status'] != "UP":
                return False, latency, used_links, f"Link {a}-{b} DOWN"

            lk_key = f"{a}-{b}"
            if lk_key not in self._link_semaphores:
                self._link_semaphores[lk_key] = asyncio.Semaphore(lk['capacity'])
            sem = self._link_semaphores[lk_key]

            current_utilization = lk['current_load'] / max(1, lk['capacity'])
            threshold = 0.85 + (qos * 0.05)

            if qos == 0 and current_utilization > threshold:
                return False, latency, used_links, f"EARLY DROP: Link {a}-{b} utilization {current_utilization*100:.1f}%"

            async with sem:
                base = float(lk['latency']) * PROP_MULT
                queuing = QUEUE_ALPHA * current_utilization * base
                jitter = random.uniform(0, JITTER_MAX)

                if current_utilization > 0.5:
                    congestion_factor = pow(2, (current_utilization - 0.5) * 10)
                    queuing *= congestion_factor

                link_latency = base + queuing + jitter
                latency += link_latency

                self.db.bump_load_on_pair(a, b, 1)
                used_links.append(lk_key)
                await asyncio.sleep(link_latency / 1000.0)
                self.db.bump_load_on_pair(a, b, -1)
                ttl -= 1

        return True, latency, used_links, None

    async def send_single_packet_async(self, packet):
        path, status, reason, latency, jitter = await self.route_packet(packet)

        packet.path = path
        packet.status = status
        packet.reason = reason
        packet.latency = latency
        packet.jitter = jitter

        self.db.log_packet(packet)

        if status == "DELIVERED" or packet.transport == "UDP":
            return packet.path, packet.latency, status, reason, packet.qos

        if status == "DROPPED" and packet.transport == "TCP" and packet.ttl > 0:
            packet.retry_count += 1
            packet.ttl -= 1
            await asyncio.sleep(TCP_RETRY_DELAY)
            return await self.send_single_packet_async(packet)
        self._flow_stats.setdefault(packet.flow_id, []).append({
        "latency": packet.latency,
        "status": packet.status,
        "reason": packet.reason,
        "timestamp": time.time(),
        "retry": packet.retry_count,
        "transport": packet.transport
    })


        return packet.path, packet.latency, status, reason, packet.qos
    # --- Flow Summary ---
    def summarize_flow_stats(self):
        summaries = {}
        for flow_id, packets in self._flow_stats.items():
            latencies = [p["latency"] for p in packets if p["status"] == "DELIVERED"]
            drops = sum(1 for p in packets if p["status"] == "DROPPED")
            delivered = len(latencies)
            total = len(packets)
            summaries[flow_id] = {
                "delivered": delivered,
                "dropped": drops,
                "avg_latency": sum(latencies) / max(1, delivered),
                "min_latency": min(latencies) if latencies else None,
                "max_latency": max(latencies) if latencies else None,
                "drop_rate": drops / total if total else 0.0
            }
        return summaries

    # --- Utilities ---
    def reset_database(self):
        self.db.clear_database()

    def show_network(self):
        nodes = self.get_nodes()
        links = self.get_links()
        Visualizer.draw_topology(nodes, links, show=True)

    def metrics(self):
        return self.db.get_metrics()

    def reset_semaphores(self):
        self._link_semaphores = {}

    def _calculate_link_health(self, status, utilization, failures, mttr, latency):
        score = 100.0
        if status != "UP":
            score -= 50
        score -= utilization * 0.5
        score -= latency * 0.2
        score -= failures * 2
        score -= mttr * 0.1
        return max(0, min(100, score))

    def get_link_health_metrics(self):
        metrics = []
        for link in self.get_links():
            utilization = link.current_load / link.capacity if link.capacity > 0 else 0
            health_score = self._calculate_link_health(
                link.status,
                utilization * 100,
                failures=0,  # Placeholder: can be replaced with real failure count
                mttr=0,      # Placeholder: can be replaced with real MTTR
                latency=link.latency
            )
            metrics.append({
                "link_id": f"{link.node_a}-{link.node_b}",
                "health_score": round(health_score, 2),
                "utilization": round(utilization * 100, 2),
                "latency": link.latency,
                "status": link.status
            })
        return metrics
    def clear_flows(self):
        self.flows = []

    async def route_packet(self, packet):
    # Choose path based on QoS or ECMP
        if packet.qos > 0:
            path, _ = await self.choose_ecmp_path(packet.src, packet.dst, packet.qos)
        else:
            path, _ = self.compute_shortest(packet.src, packet.dst)

        if not path:
            return None, "DROPPED", "NO PATH", 0.0, 0.0

        # Simulate packet over path
        delivered, latency, used_links, reason = await self._simulate_packet_over_path(
            path, packet.qos, ttl=packet.ttl
        )

        status = "DELIVERED" if delivered else "DROPPED"
        jitter = random.uniform(0.1, 0.5) if delivered else 0.0

        return path, status, reason, latency, jitter