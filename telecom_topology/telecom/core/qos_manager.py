from typing import Dict, List, Optional
from dataclasses import dataclass
import time
import threading
from queue import PriorityQueue
import random
import logging

logger = logging.getLogger(__name__)

@dataclass
class QoSPolicy:
    name: str
    priority: int
    bandwidth_percent: float
    max_latency: float
    max_jitter: float
    max_packet_loss: float

class TrafficShaper:
    def __init__(self, interface_bandwidth: float):
        self.interface_bandwidth = interface_bandwidth  # in Mbps
        self.token_bucket_size = interface_bandwidth * 1000000 / 8  # Convert to bytes
        self.current_tokens = self.token_bucket_size
        self.last_update = time.time()
        self.token_rate = interface_bandwidth * 1000000 / 8  # bytes per second

    def can_transmit(self, packet_size: int) -> bool:
        self._update_tokens()
        if self.current_tokens >= packet_size:
            self.current_tokens -= packet_size
            return True
        return False

    def _update_tokens(self):
        now = time.time()
        time_passed = now - self.last_update
        new_tokens = time_passed * self.token_rate
        self.current_tokens = min(self.token_bucket_size,
                                self.current_tokens + new_tokens)
        self.last_update = now

class QoSQueue:
    def __init__(self, policy: QoSPolicy):
        self.policy = policy
        self.queue = PriorityQueue()
        self.bytes_in_queue = 0
        self.stats = {
            "packets_enqueued": 0,
            "packets_dropped": 0,
            "current_latency": 0.0,
            "current_jitter": 0.0
        }

    def enqueue(self, packet: 'NetworkPacket') -> bool:
        if self.bytes_in_queue + packet.size > self.policy.bandwidth_percent * 1000000:
            self.stats["packets_dropped"] += 1
            return False

        # Priority is based on creation time and policy priority
        priority = (self.policy.priority, packet.creation_time)
        self.queue.put((priority, packet))
        self.bytes_in_queue += packet.size
        self.stats["packets_enqueued"] += 1
        return True

    def dequeue(self) -> Optional['NetworkPacket']:
        if not self.queue.empty():
            _, packet = self.queue.get()
            self.bytes_in_queue -= packet.size
            
            # Calculate latency and jitter
            latency = time.time() - packet.creation_time
            self.stats["current_latency"] = latency
            
            # Exponential moving average for jitter
            if self.stats["current_jitter"] == 0:
                self.stats["current_jitter"] = latency
            else:
                self.stats["current_jitter"] = 0.8 * self.stats["current_jitter"] + 0.2 * abs(latency - self.stats["current_jitter"])
            
            return packet
        return None

class QoSManager:
    def __init__(self, interface_name: str, interface_bandwidth: float):
        self.interface_name = interface_name
        self.interface_bandwidth = interface_bandwidth
        self.queues: Dict[int, QoSQueue] = {}
        self.policies: Dict[str, QoSPolicy] = {}
        self.traffic_shaper = TrafficShaper(interface_bandwidth)
        
        # Start queue processing thread
        self.stop_thread = False
        self.process_thread = threading.Thread(target=self._process_queues)
        self.process_thread.daemon = True
        self.process_thread.start()
        
        # Initialize default policies
        self._setup_default_policies()

    def _setup_default_policies(self):
        self.add_policy(QoSPolicy(
            name="Network Control",
            priority=0,
            bandwidth_percent=0.1,
            max_latency=0.01,
            max_jitter=0.001,
            max_packet_loss=0.0001
        ))
        
        self.add_policy(QoSPolicy(
            name="Voice",
            priority=1,
            bandwidth_percent=0.3,
            max_latency=0.15,
            max_jitter=0.03,
            max_packet_loss=0.01
        ))
        
        self.add_policy(QoSPolicy(
            name="Video",
            priority=2,
            bandwidth_percent=0.3,
            max_latency=0.4,
            max_jitter=0.05,
            max_packet_loss=0.01
        ))
        
        self.add_policy(QoSPolicy(
            name="Best Effort",
            priority=3,
            bandwidth_percent=0.3,
            max_latency=1.0,
            max_jitter=0.1,
            max_packet_loss=0.05
        ))

    def add_policy(self, policy: QoSPolicy):
        """Add or update a QoS policy"""
        self.policies[policy.name] = policy
        self.queues[policy.priority] = QoSQueue(policy)
        logger.info(f"Added QoS policy: {policy.name}")

    def enqueue_packet(self, packet: 'NetworkPacket') -> bool:
        """Enqueue a packet according to its QoS level"""
        priority = packet.qos.value
        if priority in self.queues:
            return self.queues[priority].enqueue(packet)
        return False

    def _process_queues(self):
        """Main queue processing loop"""
        while not self.stop_thread:
            try:
                # Process queues in priority order
                for priority in sorted(self.queues.keys()):
                    queue = self.queues[priority]
                    packet = queue.dequeue()
                    
                    if packet and self.traffic_shaper.can_transmit(packet.size):
                        # Simulate packet transmission
                        self._transmit_packet(packet, queue.policy)
                    
                time.sleep(0.001)  # 1ms processing interval
            except Exception as e:
                logger.error(f"Error processing QoS queues: {e}")

    def _transmit_packet(self, packet: 'NetworkPacket', policy: QoSPolicy):
        """Simulate packet transmission with QoS constraints"""
        current_latency = time.time() - packet.creation_time
        
        if current_latency > policy.max_latency:
            logger.warning(f"Packet exceeded max latency for policy {policy.name}")
            return
            
        # Simulate transmission success/failure based on policy
        if random.random() > policy.max_packet_loss:
            # Successful transmission
            logger.debug(f"Transmitted packet with QoS policy {policy.name}")
        else:
            logger.warning(f"Packet dropped due to QoS policy {policy.name}")

    def get_stats(self) -> Dict:
        """Get statistics for all QoS queues"""
        stats = {}
        for priority, queue in self.queues.items():
            policy = queue.policy
            stats[policy.name] = {
                "queue_length": queue.queue.qsize(),
                "bytes_in_queue": queue.bytes_in_queue,
                "packets_enqueued": queue.stats["packets_enqueued"],
                "packets_dropped": queue.stats["packets_dropped"],
                "current_latency": queue.stats["current_latency"],
                "current_jitter": queue.stats["current_jitter"],
                "bandwidth_utilization": (queue.bytes_in_queue / 
                    (policy.bandwidth_percent * self.interface_bandwidth * 1000000 / 8))
            }
        return stats

    def stop(self):
        """Stop the QoS manager"""
        self.stop_thread = True
        self.process_thread.join()
