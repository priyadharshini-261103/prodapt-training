from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Union
from enum import Enum
import ipaddress
import time
import threading
from queue import PriorityQueue
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Protocol(Enum):
    TCP = "TCP"
    UDP = "UDP"
    ICMP = "ICMP"
    OSPF = "OSPF"
    BGP = "BGP"

class QoSLevel(Enum):
    BEST_EFFORT = 0
    ASSURED = 1
    EXPEDITED = 2
    NETWORK_CONTROL = 3

@dataclass
class IPAddress:
    address: str
    subnet_mask: str

    def __post_init__(self):
        self.network = ipaddress.ip_network(f"{self.address}/{self.subnet_mask}", strict=False)

    def is_in_network(self, ip: str) -> bool:
        return ipaddress.ip_address(ip) in self.network

class VLANConfig:
    def __init__(self, vlan_id: int, name: str):
        self.vlan_id = vlan_id
        self.name = name
        self.interfaces: Set[str] = set()

class Interface:
    def __init__(self, name: str, bandwidth: float, ip: Optional[IPAddress] = None):
        self.name = name
        self.bandwidth = bandwidth  # in Mbps
        self.ip = ip
        self.is_up = True
        self.current_load = 0
        self.vlans: Set[int] = set()
        self.queue = PriorityQueue()  # Priority queue for QoS
        self.stats = {
            "packets_in": 0,
            "packets_out": 0,
            "bytes_in": 0,
            "bytes_out": 0,
            "errors_in": 0,
            "errors_out": 0,
            "dropped": 0
        }

    def add_to_vlan(self, vlan_id: int):
        self.vlans.add(vlan_id)

    def remove_from_vlan(self, vlan_id: int):
        self.vlans.discard(vlan_id)

class NetworkDevice:
    def __init__(self, name: str, device_type: str):
        self.name = name
        self.device_type = device_type
        self.interfaces: Dict[str, Interface] = {}
        self.routing_table: List[Dict] = []
        self.mac_address_table: Dict[str, str] = {}  # MAC to interface mapping
        self.vlans: Dict[int, VLANConfig] = {}
        self.acls: List[Dict] = []  # Access Control Lists
        self.routing_protocols: Set[str] = set()
        
        # Statistics and monitoring
        self.stats = {
            "cpu_utilization": 0,
            "memory_utilization": 0,
            "uptime": time.time(),
            "last_error": None
        }
        
        # Start monitoring thread
        self.monitoring_thread = threading.Thread(target=self._monitor_device, daemon=True)
        self.monitoring_thread.start()

    def add_interface(self, name: str, bandwidth: float, ip: Optional[IPAddress] = None) -> Interface:
        interface = Interface(name, bandwidth, ip)
        self.interfaces[name] = interface
        return interface

    def configure_vlan(self, vlan_id: int, name: str) -> VLANConfig:
        vlan = VLANConfig(vlan_id, name)
        self.vlans[vlan_id] = vlan
        return vlan

    def add_acl_rule(self, rule: Dict):
        self.acls.append(rule)

    def enable_routing_protocol(self, protocol: str):
        self.routing_protocols.add(protocol)

    def update_routing_table(self, route: Dict):
        self.routing_table.append(route)

    def _monitor_device(self):
        while True:
            try:
                # Update device statistics
                self.stats["cpu_utilization"] = self._calculate_cpu_usage()
                self.stats["memory_utilization"] = self._calculate_memory_usage()
                
                # Check interface health
                for interface in self.interfaces.values():
                    if interface.current_load > interface.bandwidth * 0.9:
                        logger.warning(f"High load on interface {interface.name} of device {self.name}")
                
                time.sleep(1)  # Update every second
            except Exception as e:
                logger.error(f"Error monitoring device {self.name}: {e}")
                self.stats["last_error"] = str(e)

    def _calculate_cpu_usage(self) -> float:
        # Simulate CPU usage based on interface loads and routing operations
        base_load = 10  # Base CPU load
        interface_load = sum(i.current_load / i.bandwidth * 20 for i in self.interfaces.values())
        routing_load = len(self.routing_table) * 0.1
        return min(100, base_load + interface_load + routing_load + random.randint(-5, 5))

    def _calculate_memory_usage(self) -> float:
        # Simulate memory usage based on tables and configurations
        base_memory = 20  # Base memory usage
        table_memory = (len(self.routing_table) * 0.1 + 
                       len(self.mac_address_table) * 0.05 +
                       len(self.vlans) * 0.2)
        return min(100, base_memory + table_memory + random.randint(-3, 3))

    def process_packet(self, packet: 'NetworkPacket', input_interface: str) -> Optional[str]:
        # Update interface statistics
        interface = self.interfaces[input_interface]
        interface.stats["packets_in"] += 1
        interface.stats["bytes_in"] += packet.size

        # Check ACLs
        if not self._check_acls(packet):
            interface.stats["dropped"] += 1
            return None

        # VLAN processing
        if not self._process_vlan(packet, input_interface):
            interface.stats["dropped"] += 1
            return None

        # Determine next hop
        next_hop = self._get_next_hop(packet.dst_ip)
        if not next_hop:
            interface.stats["dropped"] += 1
            return None

        return next_hop

    def _check_acls(self, packet: 'NetworkPacket') -> bool:
        for acl in self.acls:
            if (acl["protocol"] == packet.protocol and
                ipaddress.ip_address(packet.src_ip) in ipaddress.ip_network(acl["source"]) and
                ipaddress.ip_address(packet.dst_ip) in ipaddress.ip_network(acl["destination"])):
                return acl["action"] == "permit"
        return True

    def _process_vlan(self, packet: 'NetworkPacket', interface_name: str) -> bool:
        if packet.vlan_id:
            if packet.vlan_id not in self.interfaces[interface_name].vlans:
                return False
            if self.device_type == "switch":
                self.mac_address_table[packet.src_mac] = interface_name
        return True

    def _get_next_hop(self, dst_ip: str) -> Optional[str]:
        best_match = None
        best_prefix_len = -1
        
        for route in self.routing_table:
            network = ipaddress.ip_network(route["network"])
            if (ipaddress.ip_address(dst_ip) in network and 
                network.prefixlen > best_prefix_len):
                best_match = route["next_hop_interface"]
                best_prefix_len = network.prefixlen
                
        return best_match

@dataclass
class NetworkPacket:
    id: int
    src_ip: str
    dst_ip: str
    protocol: Protocol
    size: int
    qos: QoSLevel
    data: bytes
    src_mac: Optional[str] = None
    dst_mac: Optional[str] = None
    vlan_id: Optional[int] = None
    creation_time: float = time.time()
    ttl: int = 64
