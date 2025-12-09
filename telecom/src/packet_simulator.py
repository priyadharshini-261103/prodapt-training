"""
Advanced packet and flow simulation module.
"""
from enum import Enum
import random
import time
import queue
import threading
from dataclasses import dataclass
from typing import List, Dict, Any
import uuid

class PacketType(Enum):
    VOICE = 1
    VIDEO = 2
    DATA = 3

class QoSLevel(Enum):
    HIGH = 1    # Voice/Video calls
    MEDIUM = 2  # Streaming video
    LOW = 3     # Bulk data transfer

@dataclass
class Packet:
    packet_id: str
    source_id: str
    destination_id: str
    packet_type: PacketType
    qos_level: QoSLevel
    size: int  # in bytes
    created_time: float
    sequence_number: int
    flow_id: str
    payload: Any = None

class Flow:
    def __init__(self, source_id: str, destination_id: str, packet_type: PacketType, 
                 total_size: int, packet_size: int = 1500):
        self.flow_id = str(uuid.uuid4())
        self.source_id = source_id
        self.destination_id = destination_id
        self.packet_type = packet_type
        self.total_size = total_size
        self.packet_size = packet_size
        self.sent_packets = 0
        self.received_packets = 0
        self.start_time = time.time()
        self.end_time = None
        self.qos_level = self._determine_qos_level()
        self.paths = []  # Multiple paths for ECMP
        self.active = True
        self.packets_in_flight = {}
        self.sequence_number = 0

    def _determine_qos_level(self) -> QoSLevel:
        if self.packet_type == PacketType.VOICE:
            return QoSLevel.HIGH
        elif self.packet_type == PacketType.VIDEO:
            return QoSLevel.MEDIUM
        return QoSLevel.LOW

    def create_packet(self) -> Packet:
        if self.sent_packets * self.packet_size >= self.total_size:
            return None
        
        packet = Packet(
            packet_id=str(uuid.uuid4()),
            source_id=self.source_id,
            destination_id=self.destination_id,
            packet_type=self.packet_type,
            qos_level=self.qos_level,
            size=min(self.packet_size, self.total_size - (self.sent_packets * self.packet_size)),
            created_time=time.time(),
            sequence_number=self.sequence_number,
            flow_id=self.flow_id
        )
        self.sequence_number += 1
        self.sent_packets += 1
        self.packets_in_flight[packet.packet_id] = packet
        return packet

    def packet_received(self, packet_id: str) -> None:
        if packet_id in self.packets_in_flight:
            self.received_packets += 1
            del self.packets_in_flight[packet_id]
        
        if self.received_packets * self.packet_size >= self.total_size:
            self.end_time = time.time()
            self.active = False

    def get_completion_percentage(self) -> float:
        return (self.received_packets * self.packet_size / self.total_size) * 100

    def get_current_throughput(self) -> float:
        current_time = self.end_time or time.time()
        duration = current_time - self.start_time
        bytes_received = self.received_packets * self.packet_size
        return (bytes_received * 8) / (duration * 1000000)  # Mbps

class NetworkInterface:
    def __init__(self, capacity_mbps: float):
        self.capacity_mbps = capacity_mbps
        self.current_load_mbps = 0
        self.queue = queue.PriorityQueue()  # (priority, packet)
        self.processing_delay = 0.0001  # 100 microseconds
        self.buffer_size = 1000  # packets
        self.dropped_packets = 0
        self.queuing_delay = 0

    def can_accept_packet(self, packet: Packet) -> bool:
        return self.queue.qsize() < self.buffer_size

    def enqueue_packet(self, packet: Packet) -> bool:
        if not self.can_accept_packet(packet):
            self.dropped_packets += 1
            return False
        
        # Priority based on QoS level (lower number = higher priority)
        priority = packet.qos_level.value
        self.queue.put((priority, packet))
        
        # Update queuing delay
        self.queuing_delay = (self.queue.qsize() * packet.size * 8) / (self.capacity_mbps * 1000000)
        return True

    def dequeue_packet(self) -> Packet:
        if not self.queue.empty():
            _, packet = self.queue.get()
            self.current_load_mbps = (packet.size * 8) / (self.processing_delay * 1000000)
            return packet
        return None

class Link:
    def __init__(self, source_id: str, target_id: str, capacity_mbps: float, 
                 length_km: float, propagation_speed_kmps: float = 200000):
        self.source_id = source_id
        self.target_id = target_id
        self.capacity_mbps = capacity_mbps
        self.length_km = length_km
        self.propagation_speed_kmps = propagation_speed_kmps
        self.propagation_delay = length_km / propagation_speed_kmps  # seconds
        self.interfaces = {
            source_id: NetworkInterface(capacity_mbps),
            target_id: NetworkInterface(capacity_mbps)
        }
        self.active_flows = set()
        self.packet_counter = 0
        self.start_time = time.time()

    def calculate_latency(self, packet: Packet, source_id: str) -> float:
        interface = self.interfaces[source_id]
        # Total latency = propagation delay + queuing delay + processing delay
        return self.propagation_delay + interface.queuing_delay + interface.processing_delay

    def get_utilization(self) -> float:
        total_packets = sum(interface.queue.qsize() for interface in self.interfaces.values())
        elapsed_time = time.time() - self.start_time
        return (total_packets / elapsed_time) / self.capacity_mbps if elapsed_time > 0 else 0

    def get_metrics(self) -> Dict:
        return {
            'utilization': self.get_utilization(),
            'queuing_delay': max(interface.queuing_delay for interface in self.interfaces.values()),
            'dropped_packets': sum(interface.dropped_packets for interface in self.interfaces.values()),
            'active_flows': len(self.active_flows)
        }
