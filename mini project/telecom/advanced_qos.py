"""
Advanced QoS mechanisms including DiffServ, RSVP, and sophisticated queuing.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import random

@dataclass
class QoSMarking:
    dscp: int  # DiffServ Code Point
    ecn: int   # Explicit Congestion Notification
    
    @property
    def tos(self) -> int:
        """Get Type of Service byte."""
        return (self.dscp << 2) | self.ecn

class DiffServPHB:
    # Per-Hop Behaviors
    DEFAULT = 0x00   # Best Effort
    EF = 0x2E        # Expedited Forwarding
    AF41 = 0x22      # Assured Forwarding Class 4, Low Drop
    AF42 = 0x24      # Assured Forwarding Class 4, Medium Drop
    AF43 = 0x26      # Assured Forwarding Class 4, High Drop
    CS7 = 0x38       # Class Selector 7 (Network Control)

class AdvancedQoS:
    def __init__(self):
        self.bandwidth_reservations = {}  # RSVP reservations
        self.policy_map = {}  # QoS policy mappings
        self.queue_stats = {}  # Queue statistics
        
        # Initialize sophisticated queuing
        self.queues = {
            'priority': [],      # Strict priority queue
            'bandwidth': [],     # Guaranteed bandwidth queue
            'fair': [],          # Fair queue
            'best_effort': []    # Best effort queue
        }
        
        # Queue weights and limits
        self.queue_weights = {
            'priority': 0,       # Strict priority gets processed first
            'bandwidth': 4,
            'fair': 2,
            'best_effort': 1
        }
        
        self.queue_limits = {
            'priority': 100,
            'bandwidth': 200,
            'fair': 300,
            'best_effort': 500
        }
        
        # NEW: Store configured policies
        self.policies: Dict[str, Dict] = {}

    def mark_packet(self, packet_type: str, priority: int) -> QoSMarking:
        """Mark packet with appropriate DiffServ codepoint."""
        if packet_type == "VOIP": # Changed from VOICE to match demo.py
            return QoSMarking(dscp=DiffServPHB.EF, ecn=0)
        elif packet_type == "VIDEO":
            return QoSMarking(dscp=DiffServPHB.AF41, ecn=0)
        elif packet_type == "CRITICAL_DATA":
            return QoSMarking(dscp=DiffServPHB.AF42, ecn=0)
        else:
            return QoSMarking(dscp=DiffServPHB.DEFAULT, ecn=0)

    # NEW METHODS ADDED BELOW to support demo.py
    def configure_llq(self, router_id: str, traffic_class: str, priority_queue: bool = True, min_bandwidth: int = 0):
        """
        Configures a Low Latency Queuing (LLQ) policy.
        
        This method is a placeholder to demonstrate the configuration step.
        The actual queuing logic is handled by other methods like apply_llq.
        """
        if router_id not in self.policies:
            self.policies[router_id] = {}
        
        policy_name = f"LLQ_{traffic_class}"
        self.policies[router_id][policy_name] = {
            "type": "LLQ",
            "traffic_class": traffic_class,
            "priority_queue": priority_queue,
            "min_bandwidth": min_bandwidth
        }
        print(f"✅ QoS: LLQ configured on router {router_id} for {traffic_class} traffic.")

    def configure_cbwfq(self, router_id: str, traffic_class: str, min_bandwidth: int, max_queue_depth: int = 50):
        """
        Configures a Class-Based Weighted Fair Queuing (CBWFQ) policy.
        
        This method is a placeholder to demonstrate the configuration step.
        The actual queuing logic is handled by other methods like apply_cbwfq.
        """
        if router_id not in self.policies:
            self.policies[router_id] = {}
            
        policy_name = f"CBWFQ_{traffic_class}"
        self.policies[router_id][policy_name] = {
            "type": "CBWFQ",
            "traffic_class": traffic_class,
            "min_bandwidth": min_bandwidth,
            "max_queue_depth": max_queue_depth
        }
        print(f"✅ QoS: CBWFQ configured on router {router_id} for {traffic_class} with min_bandwidth {min_bandwidth}kbps.")
        
    def apply_qos(self, router_id: str, packet_qos_class: str) -> bool:
        """
        Simulates the application of a QoS policy to a packet based on the configured policies.
        """
        if router_id not in self.policies:
            return False

        for policy in self.policies[router_id].values():
            if policy["traffic_class"] == packet_qos_class:
                print(f"  ➡️ QoS: Applied {policy['type']} policy to a {packet_qos_class} packet on {router_id}.")
                return True
        return False
    # END OF NEW METHODS

    def setup_rsvp_reservation(self, path: List[str], bandwidth: int, burst: int, peak: Optional[int] = None) -> bool:
        """Setup RSVP bandwidth reservation."""
        reservation_id = random.randint(1, 1000000)
        
        # Check bandwidth availability on path
        for node in path:
            if self.bandwidth_reservations.get(node, 0) + bandwidth > 1000:  # Max BW
                return False
                
        # Make reservation
        for node in path:
            self.bandwidth_reservations[node] = \
                self.bandwidth_reservations.get(node, 0) + bandwidth
                
        return True

    def apply_cbwfq(self, packets: List, link_capacity: int) -> List:
        """Apply Class-Based Weighted Fair Queuing."""
        scheduled_packets = []
        bandwidth_allocation = {}
        
        # Calculate bandwidth allocation based on weights
        total_weight = sum(self.queue_weights.values())
        for queue, weight in self.queue_weights.items():
            bandwidth_allocation[queue] = (weight / total_weight) * link_capacity
            
        # Process queues based on allocation
        while any(len(q) > 0 for q in self.queues.values()):
            # Process priority queue first
            while self.queues['priority']:
                scheduled_packets.append(self.queues['priority'].pop(0))
                
            # Process other queues based on weights
            for queue in ['bandwidth', 'fair', 'best_effort']:
                quota = bandwidth_allocation[queue]
                while self.queues[queue] and quota > 0:
                    packet = self.queues[queue].pop(0)
                    scheduled_packets.append(packet)
                    quota -= packet.size
                    
        return scheduled_packets

    def apply_llq(self, packets: List) -> List:
        """Apply Low Latency Queuing."""
        scheduled_packets = []
        
        # Process strict priority queue first
        while self.queues['priority']:
            scheduled_packets.append(self.queues['priority'].pop(0))
            
        # Apply CBWFQ to remaining queues
        other_packets = self.apply_cbwfq([p for p in packets if p not in scheduled_packets], link_capacity=1000)
        scheduled_packets.extend(other_packets)
        
        return scheduled_packets

    def handle_congestion(self, queue: str) -> bool:
        """Handle congestion using WRED."""
        queue_size = len(self.queues[queue])
        queue_limit = self.queue_limits[queue]
        
        if queue_size >= queue_limit:
            return False  # Drop packet
            
        # Apply WRED
        if queue_size > queue_limit * 0.6:  # 60% threshold
            drop_probability = (queue_size - queue_limit * 0.6) / (queue_limit * 0.4)
            if random.random() < drop_probability:
                return False  # Random early drop
                
        return True  # Accept packet

    def update_stats(self, queue: str, packet, dropped: bool = False, latency: float = 0.0):
        """Update queue statistics."""
        if queue not in self.queue_stats:
            self.queue_stats[queue] = {
                'packets_processed': 0,
                'bytes_processed': 0,
                'drops': 0,
                'avg_latency': 0.0
            }
            
        stats = self.queue_stats[queue]
        stats['packets_processed'] += 1
        stats['bytes_processed'] += getattr(packet, 'size', 0)
        if dropped:
            stats['drops'] += 1
        # Incremental average latency calculation
        stats['avg_latency'] = ((stats['avg_latency'] * (stats['packets_processed'] - 1)) + latency) / stats['packets_processed']

class WFQQueue:
    def __init__(self, weight: float):
        self.weight = weight
        self.packets = []
        self.finish_number = 0
        self.virtual_time = 0
        
    def enqueue(self, packet, current_time: float):
        start = max(self.virtual_time, self.finish_number)
        self.finish_number = start + (packet.size / self.weight)
        packet.finish_number = self.finish_number
        self.packets.append(packet)
        self.packets.sort(key=lambda p: p.finish_number)
        
    def dequeue(self):
        if self.packets:
            return self.packets.pop(0)
        return None

class REDQueue:
    def __init__(self, max_threshold: int, min_threshold: int, max_probability: float):
        self.max_threshold = max_threshold
        self.min_threshold = min_threshold
        self.max_probability = max_probability
        self.avg_queue_size = 0
        self.queue = []
        self.count = 0
        self.weight = 0.002  # Queue weight for averaging
        
    def calculate_drop_probability(self):
        if self.avg_queue_size < self.min_threshold:
            return 0.0
        if self.avg_queue_size > self.max_threshold:
            return 1.0
        
        # Linear increase in drop probability
        pb = (self.avg_queue_size - self.min_threshold) / (self.max_threshold - self.min_threshold)
        return min(pb * self.max_probability, 1.0)
        
    def should_drop(self, packet_size: int) -> bool:
        self.avg_queue_size = (1 - self.weight) * self.avg_queue_size + self.weight * len(self.queue)
        
        if self.avg_queue_size < self.min_threshold:
            self.count = 0
            return False
            
        if self.avg_queue_size > self.max_threshold:
            self.count = 0
            return True
            
        self.count += 1
        drop_prob = self.calculate_drop_probability()
        random_value = random.random()
        
        # Early random drop
        if random_value < drop_prob:
            self.count = 0
            return True
            
        return False