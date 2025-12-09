# telecom/models.py

class Node:
    def __init__(self, node_id, node_type, status="UP"):
        self.node_id = node_id
        self.node_type = node_type.upper()
        self.status = status

    def __repr__(self):
        return f"Node({self.node_id}, {self.node_type}, {self.status})"


class Link:
    def __init__(self, node_a, node_b, capacity, latency, current_load=0, status="UP", **kwargs):
        self.node_a = node_a
        self.node_b = node_b
        self.capacity = capacity
        self.latency = latency
        self.current_load = current_load
        self.status = status

    def is_congested(self):
        return self.current_load >= self.capacity

    def __repr__(self):
        return (f"Link({self.node_a} <-> {self.node_b}, cap={self.capacity}, "
                f"lat={self.latency}, load={self.current_load}, {self.status})")


class Packet:
    def __init__(self, src, dst, qos=0, status=None, reason=None, latency=0, path=None):
        self.src = src
        self.dst = dst
        self.qos = qos
        self.status = status
        self.reason = reason
        self.latency = latency
        self.path = path or []

    def __repr__(self):
        return f"Packet(src={self.src}, dst={self.dst}, qos={self.qos}, status={self.status})"
