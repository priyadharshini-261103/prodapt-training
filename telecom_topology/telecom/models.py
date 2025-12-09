# telecom/models.py
from enum import Enum, auto
from dataclasses import dataclass
from typing import Dict, Any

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
    def __init__(self, src, dst, qos=0, flow_id=None, status=None, reason=None, latency=0, queuing_delay=0, path=None, used_links=None):
        self.src = src
        self.dst = dst
        self.qos = qos  # 0-3: Best Effort, Assured Forwarding, Expedited Forwarding
        self.flow_id = flow_id
        self.status = status
        self.reason = reason
        self.latency = latency
        self.queuing_delay = queuing_delay
        self.path = path or []
        self.used_links = used_links or []

    def __repr__(self):
        return f"Packet(src={self.src}, dst={self.dst}, qos={self.qos}, flow={self.flow_id}, status={self.status})"

    def get_total_delay(self):
        return self.latency + self.queuing_delay


class Flow:
    def __init__(self, src, dst, qos=0, rate=10, duration=60, pattern="CBR"):
        self.src = src
        self.dst = dst
        self.qos = qos
        self.rate = rate  # packets per second
        self.duration = duration  # seconds
        self.pattern = pattern  # CBR, BURST, RANDOM
        self.flow_id = f"flow_{src}_{dst}_{qos}"
        self.metrics = {
            'sent': 0,
            'delivered': 0,
            'dropped': 0,
            'latency_total': 0,
            'jitter_total': 0,
            'last_packet_time': 0
        }

    def get_throughput(self):
        """Return throughput in packets per second"""
        if self.metrics['sent'] == 0:
            return 0
        return self.metrics['delivered'] / (self.duration or 1)

    def get_loss_ratio(self):
        """Return packet loss ratio"""
        if self.metrics['sent'] == 0:
            return 0
        return self.metrics['dropped'] / self.metrics['sent']

    def get_avg_latency(self):
        """Return average latency in ms"""
        if self.metrics['delivered'] == 0:
            return 0
        return self.metrics['latency_total'] / self.metrics['delivered']

    def get_avg_jitter(self):
        """Return average jitter in ms"""
        if self.metrics['delivered'] <= 1:
            return 0
        return self.metrics['jitter_total'] / (self.metrics['delivered'] - 1)


class Protocol(Enum):
    """Network protocols supported by the simulator with their characteristics"""
    TCP = {
        'name': 'TCP',
        'reliable': True,
        'connection_oriented': True,
        'default_port': 0,
        'mtu': 1500,
        'header_size': 20
    }
    UDP = {
        'name': 'UDP',
        'reliable': False,
        'connection_oriented': False,
        'default_port': 0,
        'mtu': 1500,
        'header_size': 8
    }
    ICMP = {
        'name': 'ICMP',
        'reliable': False,
        'connection_oriented': False,
        'default_port': None,
        'mtu': 1500,
        'header_size': 8
    }
    BGP = {
        'name': 'BGP',
        'reliable': True,
        'connection_oriented': True,
        'default_port': 179,
        'mtu': 4096,
        'header_size': 19
    }
    OSPF = {
        'name': 'OSPF',
        'reliable': False,
        'connection_oriented': False,
        'default_port': None,
        'mtu': 1500,
        'header_size': 24
    }
    RIP = {
        'name': 'RIP',
        'reliable': False,
        'connection_oriented': False,
        'default_port': 520,
        'mtu': 1500,
        'header_size': 4
    }
    
    @property
    def properties(self) -> Dict[str, Any]:
        return self.value

class QoSLevel(Enum):
    """
    Quality of Service levels with detailed characteristics
    - priority: 0 (lowest) to 7 (highest)
    - bandwidth: guaranteed minimum bandwidth (Mbps)
    - latency: maximum allowed latency (ms)
    - jitter: maximum allowed jitter (ms)
    - drop_threshold: packet drop threshold under congestion (%)
    """
    BEST_EFFORT = {
        'priority': 0,
        'bandwidth': 0,
        'latency': None,
        'jitter': None,
        'drop_threshold': 80
    }
    BULK = {
        'priority': 2,
        'bandwidth': 1,
        'latency': 1000,
        'jitter': 100,
        'drop_threshold': 60
    }
    INTERACTIVE = {
        'priority': 4,
        'bandwidth': 10,
        'latency': 100,
        'jitter': 20,
        'drop_threshold': 40
    }
    REALTIME = {
        'priority': 6,
        'bandwidth': 50,
        'latency': 20,
        'jitter': 5,
        'drop_threshold': 20
    }
    NETWORK_CONTROL = {
        'priority': 7,
        'bandwidth': 1,
        'latency': 10,
        'jitter': 2,
        'drop_threshold': 5
    }

    @property
    def properties(self) -> Dict[str, Any]:
        return self.value

@dataclass
class NetworkError:
    """Network error types and their characteristics"""
    code: int
    name: str
    description: str
    recoverable: bool
    retry_count: int = 3

# Common network errors
NETWORK_ERRORS = {
    'TIMEOUT': NetworkError(1, 'TIMEOUT', 'Request timed out', True),
    'CONGESTION': NetworkError(2, 'CONGESTION', 'Network congestion detected', True),
    'LINK_DOWN': NetworkError(3, 'LINK_DOWN', 'Network link is down', False),
    'MTU_EXCEEDED': NetworkError(4, 'MTU_EXCEEDED', 'Packet size exceeds MTU', True),
    'TTL_EXPIRED': NetworkError(5, 'TTL_EXPIRED', 'Time to live expired', False),
    'ROUTE_UNREACHABLE': NetworkError(6, 'ROUTE_UNREACHABLE', 'No route to destination', False),
    'PROTOCOL_ERROR': NetworkError(7, 'PROTOCOL_ERROR', 'Protocol error occurred', True)
}

@dataclass
class PacketHeader:
    """Network packet header structure"""
    protocol: Protocol
    source_ip: str
    dest_ip: str
    source_port: int
    dest_port: int
    sequence_number: int = 0
    ack_number: int = 0
    flags: Dict[str, bool] = None
    qos: QoSLevel = QoSLevel.BEST_EFFORT
    ttl: int = 64
    checksum: int = 0

    def __post_init__(self):
        if self.flags is None:
            self.flags = {
                'SYN': False,
                'ACK': False,
                'FIN': False,
                'RST': False,
                'PSH': False,
                'URG': False
            }

@dataclass
class NetworkInterface:
    """Network interface configuration"""
    name: str
    mac_address: str
    ip_address: str
    subnet_mask: str
    mtu: int = 1500
    speed: int = 1000  # Mbps
    duplex: str = 'full'
    enabled: bool = True
    
    @property
    def network_address(self) -> str:
        # Calculate network address from IP and subnet mask
        ip_parts = [int(x) for x in self.ip_address.split('.')]
        mask_parts = [int(x) for x in self.subnet_mask.split('.')]
        network = [ip & mask for ip, mask in zip(ip_parts, mask_parts)]
        return '.'.join(str(x) for x in network)

@dataclass
class RoutingEntry:
    """Routing table entry"""
    destination: str
    next_hop: str
    interface: str
    metric: int
    protocol: Protocol
    admin_distance: int = 0
    timestamp: float = 0.0

@dataclass
class NetworkStats:
    """Network statistics"""
    packets_sent: int = 0
    packets_received: int = 0
    packets_dropped: int = 0
    bytes_sent: int = 0
    bytes_received: int = 0
    errors: int = 0
    collisions: int = 0
    avg_latency: float = 0.0
    max_latency: float = 0.0
    min_latency: float = float('inf')
