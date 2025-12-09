from datetime import datetime
from collections import defaultdict

class Node:
    def __init__(self, node_id, node_type, status="UP"):
        self.node_id = node_id
        self.node_type = node_type.upper()
        self.status = status

    def __repr__(self):
        return f"Node(id={self.node_id}, type={self.node_type}, status={self.status})"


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
        self.load_by_flow = defaultdict(int)  # Track load per flow ID

    def is_congested(self):
        return self.current_load >= self.capacity

    def get_utilization(self):
        if self.capacity <= 0:
            return 100.0
        return (self.current_load / self.capacity) * 100.0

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
        return (f"Link(id={self.link_id}, {self.node_a}<->{self.node_b}, "
                f"cap={self.capacity}, lat={self.latency}, load={self.current_load}, status={self.status})")


class Packet:
    DEFAULT_SIZE = 1500  # bytes
    DEFAULT_TTL = 16

    def __init__(self, src, dst, qos=0, status=None, reason=None, latency=0.0, path=None,
                 transport="TCP", jitter=0.0, created_at=None, flow_id=None, app_type="Generic",
                 retry_count=0, size=None, ttl=None):
        self.src = src
        self.dst = dst
        self.qos = qos
        self.status = status  # e.g., DELIVERED, DROPPED, RETRIED, QUEUED
        self.reason = reason
        self.latency = latency
        self.path = path or []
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
        return (f"Packet(flow={self.flow_id}, src={self.src}, dst={self.dst}, qos={self.qos}, "
                f"status={self.status}, latency={self.latency}, retries={self.retry_count}, "
                f"path={self.path}, transport={self.transport}, ttl={self.ttl})")