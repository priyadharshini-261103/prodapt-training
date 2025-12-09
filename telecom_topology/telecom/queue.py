from collections import deque
from dataclasses import dataclass
from typing import Optional, List
import time
import heapq

@dataclass
class Packet:
    id: int
    src: str
    dst: str
    qos: int
    size: int
    arrival_time: float
    deadline: Optional[float] = None
    path: Optional[List[str]] = None
    current_node: Optional[str] = None
    next_hop: Optional[str] = None
    queuing_delay: float = 0.0
    processing_delay: float = 0.0
    total_delay: float = 0.0
    status: str = "QUEUED"  # QUEUED, IN_TRANSIT, DELIVERED, DROPPED

class NodeQueue:
    def __init__(self, node_id: str, processing_rate: float = 1000):  # processing_rate in packets/sec
        self.node_id = node_id
        self.processing_rate = processing_rate
        self.high_priority = []  # heap queue for QoS 2 (high priority)
        self.medium_priority = deque()  # FIFO queue for QoS 1
        self.low_priority = deque()  # FIFO queue for QoS 0
        self.current_packet: Optional[Packet] = None
        self.processing_start_time: Optional[float] = None
        self.packet_counter = 0

    def enqueue(self, packet: Packet) -> None:
        packet.arrival_time = time.time()
        if packet.qos == 2:
            # For high priority, use deadline-based scheduling
            deadline = packet.arrival_time + (0.1 if packet.size < 1500 else 0.2)  # 100ms or 200ms deadline
            packet.deadline = deadline
            heapq.heappush(self.high_priority, (deadline, self.packet_counter, packet))
        elif packet.qos == 1:
            self.medium_priority.append(packet)
        else:
            self.low_priority.append(packet)
        self.packet_counter += 1

    def dequeue(self) -> Optional[Packet]:
        current_time = time.time()

        # Check high priority queue first
        while self.high_priority:
            deadline, _, packet = self.high_priority[0]
            if deadline < current_time:  # Packet missed deadline
                heapq.heappop(self.high_priority)
                packet.status = "DROPPED"
                continue
            return heapq.heappop(self.high_priority)[2]

        # Then check medium priority
        if self.medium_priority:
            return self.medium_priority.popleft()

        # Finally check low priority
        if self.low_priority:
            return self.low_priority.popleft()

        return None

    def process_next_packet(self) -> Optional[Packet]:
        if self.current_packet is None:
            packet = self.dequeue()
            if packet:
                self.current_packet = packet
                self.processing_start_time = time.time()
                packet.status = "IN_TRANSIT"
            return None

        current_time = time.time()
        processing_time = 1.0 / self.processing_rate  # Time to process one packet
        
        if current_time - self.processing_start_time >= processing_time:
            completed_packet = self.current_packet
            completed_packet.processing_delay = current_time - self.processing_start_time
            completed_packet.queuing_delay = self.processing_start_time - completed_packet.arrival_time
            completed_packet.total_delay = completed_packet.processing_delay + completed_packet.queuing_delay
            
            self.current_packet = None
            self.processing_start_time = None
            
            return completed_packet

        return None

    @property
    def queue_length(self) -> int:
        return (len(self.high_priority) + len(self.medium_priority) + 
                len(self.low_priority) + (1 if self.current_packet else 0))

    @property
    def average_queuing_delay(self) -> float:
        all_packets = (
            [p for _, _, p in self.high_priority] +
            list(self.medium_priority) +
            list(self.low_priority)
        )
        if not all_packets:
            return 0.0
        current_time = time.time()
        return sum(current_time - p.arrival_time for p in all_packets) / len(all_packets)
