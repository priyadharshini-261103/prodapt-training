from datetime import datetime
from collections import defaultdict
import random

class Node:
    def __init__(self, node_id, node_type, status="UP", cpu_capacity=100, memory=100):
        self.node_id = node_id
        self.node_type = node_type.upper()
        self.status = status
        self.cpu_usage = 0
        self.memory_usage = 0
        self.cpu_capacity = cpu_capacity
        self.memory_capacity = memory
        self.routing_table = {}      # {destination: next_hop}
        self.interfaces = {}         # {interface_name: Link}
        self.queues = {0: [], 1: [], 2: []}  # QoS queues
        self.queue_weights = {0: 1.0, 1: 2.0, 2: 4.0}
        self.stats = {'packets_processed': 0, 'packets_dropped': 0, 'avg_processing_time': 0.0}

    def process_packet(self, packet):
        """Process a packet with resource and queue constraints."""
        if self.status != "UP":
            self.stats['packets_dropped'] += 1
            return False

        # Simulate resource usage
        self.cpu_usage = min(100, self.cpu_usage + packet.size * 0.001)
        self.memory_usage = min(100, self.memory_usage + packet.size * 0.0005)

        if self.cpu_usage >= self.cpu_capacity or self.memory_usage >= self.memory_capacity:
            self.stats['packets_dropped'] += 1
            return False

        # Enqueue packet
        queue = self.queues[packet.qos]
        if len(queue) >= 1000:  # Max queue size
            self.stats['packets_dropped'] += 1
            return False

        queue.append(packet)
        self.stats['packets_processed'] += 1
        return True

    def get_health(self):
        if self.status != "UP":
            return "DOWN"
        cpu_pct = (self.cpu_usage / self.cpu_capacity) * 100
        mem_pct = (self.memory_usage / self.memory_capacity) * 100
        if cpu_pct > 90 or mem_pct > 90:
            return "CRITICAL"
        elif cpu_pct > 70 or mem_pct > 70:
            return "WARNING"
        return "HEALTHY"

    def __repr__(self):
        return f"Node({self.node_id}, {self.node_type}, status={self.status}, cpu={self.cpu_usage:.1f}%, mem={self.memory_usage:.1f}%)"


class Link:
    CRITICAL_THRESHOLD = 90
    WARNING_THRESHOLD = 70
    MODERATE_THRESHOLD = 50

    def __init__(self, node_a, node_b, capacity, latency, current_load=0, status="UP", link_id=None):
        self.link_id = link_id
        self.node_a = node_a
        self.node_b = node_b
        self.capacity = capacity
        self.latency = latency
        self.current_load = current_load
        self.status = status
        self.load_by_flow = defaultdict(int)

        self.queues = {0: [], 1: [], 2: []}
        self.queue_weights = {0: 1.0, 1: 2.0, 2: 4.0}
        self.queue_sizes = {0: 1000, 1: 2000, 2: 3000}

        self.packet_loss = 0
        self.retransmissions = 0
        self.avg_queue_delay = 0.0
        self.jitter = 0.0
        self.last_packet_time = 0.0
        self.congestion_level = 0.0
        self.ecn_marked_packets = 0
        self.red_min_thresh = self.capacity * 0.3
        self.red_max_thresh = self.capacity * 0.7

        self.utilization_history = []
        self.latency_history = []

    def is_congested(self):
        return self.current_load >= self.capacity

    def can_accept_packet(self, packet):
        """Check if link can accept packet with RED and queue limit."""
        if self.status != "UP":
            self.packet_loss += 1
            return False

        queue = self.queues[packet.qos]
        if len(queue) >= self.queue_sizes[packet.qos]:
            self.packet_loss += 1
            return False

        avg_queue_size = len(queue)
        if avg_queue_size > self.red_max_thresh:
            self.packet_loss += 1
            return False
        elif avg_queue_size > self.red_min_thresh:
            drop_prob = (avg_queue_size - self.red_min_thresh) / (self.red_max_thresh - self.red_min_thresh)
            if random.random() < drop_prob:
                self.packet_loss += 1
                return False

        return True

    def calculate_queuing_delay(self, packet_size):
        """Estimate queuing delay based on load and capacity."""
        if self.capacity == 0:
            return float('inf')
        queue_len = sum(len(q) for q in self.queues.values())
        tx_time = packet_size / (self.capacity * 1_000_000 / 8)
        return queue_len * tx_time * (self.current_load / self.capacity)

    def update_metrics(self, packet_time):
        if self.last_packet_time > 0:
            self.jitter = 0.95 * self.jitter + 0.05 * abs(packet_time - self.last_packet_time)
        self.last_packet_time = packet_time
        self.utilization_history.append(self.get_utilization())
        self.latency_history.append(self.latency * (1 + self.congestion_level))
        self.congestion_level = min(1.0, self.current_load / max(1, self.capacity))

    def get_utilization(self):
        return (self.current_load / max(1, self.capacity)) * 100

    def get_health_status(self):
        if self.status != "UP":
            return "DOWN"
        util = self.get_utilization()
        if util >= self.CRITICAL_THRESHOLD:
            return "CRITICAL"
        elif util >= self.WARNING_THRESHOLD:
            return "WARNING"
        elif util >= self.MODERATE_THRESHOLD:
            return "MODERATE"
        return "HEALTHY"

    def __repr__(self):
        return f"Link({self.link_id}, {self.node_a}<->{self.node_b}, cap={self.capacity}, lat={self.latency}, load={self.current_load}, status={self.status})"


class Packet:
    DEFAULT_SIZE = 1500
    DEFAULT_TTL = 16

    def __init__(self, src, dst, qos=0, status=None, reason=None, latency=0.0, path=None,
                 transport="TCP", jitter=0.0, created_at=None, flow_id=None, app_type="Generic",
                 retry_count=0, size=None, ttl=None, used_links=None):
        self.src = src
        self.dst = dst
        self.qos = qos
        self.status = status
        self.reason = reason
        self.latency = latency
        self.path = path or []
        self.used_links = used_links or []
        self.transport = transport.upper()
        self.jitter = jitter
        self.created_at = created_at or datetime.now()
        self.flow_id = flow_id
        self.app_type = app_type
        self.retry_count = retry_count
        self.size = size or self.DEFAULT_SIZE
        self.ttl = ttl or self.DEFAULT_TTL

    def to_dict(self):
        return {
            "src": self.src,
            "dst": self.dst,
            "qos": self.qos,
            "status": self.status,
            "reason": self.reason,
            "latency": self.latency,
            "path": "->".join(self.path),
            "used_links": ",".join(self.used_links),
            "transport": self.transport,
            "jitter": self.jitter,
            "created_at": self.created_at,
            "flow_id": self.flow_id,
            "app_type": self.app_type,
            "retry_count": self.retry_count,
            "size": self.size,
            "ttl": self.ttl
        }

    def __repr__(self):
        return f"Packet(flow={self.flow_id}, {self.src}->{self.dst}, qos={self.qos}, status={self.status}, latency={self.latency:.2f}, retries={self.retry_count}, ttl={self.ttl})"
