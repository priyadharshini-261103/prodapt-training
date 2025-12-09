"""
This module provides realistic traffic pattern generators for network simulation.
It includes common patterns like:
- Bursty traffic (common in web applications)
- Constant bit rate (streaming)
- Variable bit rate (video)
- Periodic traffic (monitoring/heartbeat)
"""

import random
import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class TrafficProfile:
    """Defines characteristics of a traffic flow"""
    packet_size: int  # bytes
    rate: float  # packets per second
    burst_size: Optional[int] = None  # packets in burst
    jitter: float = 0.1  # random timing variation
    priority: int = 0  # QoS level
    tcp_window_size: int = 65535  # TCP window size in bytes
    tcp_mss: int = 1460  # TCP Maximum Segment Size
    retransmission_timeout: float = 0.2  # RTO in seconds
    congestion_window: int = 1  # Initial congestion window size in MSS units

    def validate_pattern(self):
        """Validate traffic pattern parameters"""
        if self.packet_size <= 0:
            raise ValueError("Packet size must be positive")
        if self.rate <= 0:
            raise ValueError("Rate must be positive")
        if self.burst_size is not None and self.burst_size <= 0:
            raise ValueError("Burst size must be positive if specified")
        if not 0 <= self.jitter <= 1:
            raise ValueError("Jitter must be between 0 and 1 second")
        if not 0 <= self.priority <= 2:
            raise ValueError("Priority (QoS) must be 0, 1, or 2")
        if self.tcp_window_size <= 0:
            raise ValueError("TCP window size must be positive")
        if self.tcp_mss <= 0:
            raise ValueError("TCP MSS must be positive")
        if self.retransmission_timeout <= 0:
            raise ValueError("Retransmission timeout must be positive")
        if self.congestion_window <= 0:
            raise ValueError("Congestion window must be positive")
        return True

class TrafficGenerator:
    @staticmethod
    async def generate_bursty_traffic(network, src: str, dst: str, profile: TrafficProfile,
                                    duration: float, transport: str = "TCP") -> List[Dict[str, Any]]:
        """Generates bursty traffic typical of web applications."""
        results = []
        start_time = asyncio.get_event_loop().time()
        burst_size = profile.burst_size or random.randint(5, 15)
        
        while asyncio.get_event_loop().time() - start_time < duration:
            # Generate burst
            burst_tasks = []
            for _ in range(burst_size):
                task = network.send_single_packet_async(
                    network.create_packet(
                        src=src,
                        dst=dst,
                        size=profile.packet_size,
                        qos=profile.priority,
                        transport=transport
                    )
                )
                burst_tasks.append(task)
            
            # Wait for burst completion
            burst_results = await asyncio.gather(*burst_tasks)
            results.extend(burst_results)
            
            # Inter-burst delay with jitter
            await asyncio.sleep(1.0/profile.rate + random.uniform(-profile.jitter, profile.jitter))
            
        return results

    @staticmethod
    async def generate_cbr_traffic(network, src: str, dst: str, profile: TrafficProfile,
                                 duration: float, transport: str = "UDP") -> List[Dict[str, Any]]:
        """Generates Constant Bit Rate traffic typical of streaming applications."""
        results = []
        start_time = asyncio.get_event_loop().time()
        interval = 1.0 / profile.rate
        
        while asyncio.get_event_loop().time() - start_time < duration:
            result = await network.send_single_packet_async(
                network.create_packet(
                    src=src,
                    dst=dst,
                    size=profile.packet_size,
                    qos=profile.priority,
                    transport=transport
                )
            )
            results.append(result)
            
            # Add small jitter to prevent perfect synchronization
            await asyncio.sleep(interval + random.uniform(-profile.jitter, profile.jitter))
            
        return results

    @staticmethod
    async def generate_vbr_traffic(network, src: str, dst: str, profile: TrafficProfile,
                                 duration: float, transport: str = "UDP") -> List[Dict[str, Any]]:
        """Generates Variable Bit Rate traffic typical of video applications."""
        results = []
        start_time = asyncio.get_event_loop().time()
        base_interval = 1.0 / profile.rate
        
        while asyncio.get_event_loop().time() - start_time < duration:
            # Simulate varying bitrate
            current_size = int(profile.packet_size * random.uniform(0.5, 1.5))
            current_interval = base_interval * random.uniform(0.8, 1.2)
            
            result = await network.send_single_packet_async(
                network.create_packet(
                    src=src,
                    dst=dst,
                    size=current_size,
                    qos=profile.priority,
                    transport=transport
                )
            )
            results.append(result)
            
            await asyncio.sleep(current_interval + random.uniform(-profile.jitter, profile.jitter))
            
        return results

    @staticmethod
    async def generate_tcp_traffic_with_congestion_control(network, src: str, dst: str, profile: TrafficProfile,
                                                         duration: float) -> List[Dict[str, Any]]:
        """Generates TCP traffic with realistic congestion control behavior."""
        results = []
        start_time = asyncio.get_event_loop().time()
        
        # TCP state
        cwnd = profile.congestion_window  # Congestion window in MSS units
        ssthresh = 65535  # Slow start threshold
        dupacks = 0  # Duplicate ACK counter
        rtt_samples = []  # For RTT calculation
        
        while asyncio.get_event_loop().time() - start_time < duration:
            # Calculate current window size
            window_bytes = min(cwnd * profile.tcp_mss, profile.tcp_window_size)
            packets_in_flight = window_bytes // profile.packet_size
            
            # Send window of packets
            window_tasks = []
            for _ in range(packets_in_flight):
                task = network.send_single_packet_async(
                    network.create_packet(
                        src=src,
                        dst=dst,
                        size=profile.packet_size,
                        qos=profile.priority,
                        transport="TCP",
                        metadata={
                            "cwnd": cwnd,
                            "ssthresh": ssthresh,
                            "window_size": window_bytes
                        }
                    )
                )
                window_tasks.append(task)
            
            # Wait for ACKs
            send_time = asyncio.get_event_loop().time()
            window_results = await asyncio.gather(*window_tasks)
            rtt = asyncio.get_event_loop().time() - send_time
            rtt_samples.append(rtt)
            
            # Update congestion window based on results
            lost_packets = sum(1 for r in window_results if r.get("status") != "DELIVERED")
            
            if lost_packets == 0:
                # Success - increase window
                if cwnd < ssthresh:
                    # Slow start - exponential growth
                    cwnd = min(cwnd * 2, ssthresh)
                else:
                    # Congestion avoidance - linear growth
                    cwnd += 1
            else:
                # Packet loss detected - reduce window
                ssthresh = max(2, cwnd // 2)
                cwnd = max(1, cwnd // 2)
                dupacks += 1
                
                if dupacks >= 3:
                    # Fast retransmit/recovery
                    cwnd = ssthresh
                    dupacks = 0
            
            results.extend(window_results)
            
            # Calculate RTO based on RTT samples
            if rtt_samples:
                srtt = sum(rtt_samples) / len(rtt_samples)
                rto = max(0.2, min(60, srtt * 2))  # RTO between 200ms and 60s
                await asyncio.sleep(rto)
            else:
                await asyncio.sleep(profile.retransmission_timeout)
        
        return results

# Real-world inspired traffic profiles
HTTP_TRAFFIC = TrafficProfile(
    packet_size=1460,  # Common MSS size
    rate=100,  # Higher rate for web traffic
    burst_size=15,  # Larger bursts for HTTP/2 multiplexing
    priority=1,
    tcp_window_size=65535,
    tcp_mss=1460,
    retransmission_timeout=0.2,
    jitter=0.05
)

HTTPS_TRAFFIC = TrafficProfile(
    packet_size=1400,  # Slightly smaller due to TLS overhead
    rate=80,
    burst_size=12,
    priority=1,
    tcp_window_size=65535,
    tcp_mss=1400,
    retransmission_timeout=0.2,
    jitter=0.05
)

HD_VIDEO_STREAM = TrafficProfile(
    packet_size=8000,
    rate=60,  # 60fps video
    priority=2,
    jitter=0.016,  # 16ms for smooth video
    tcp_window_size=131072,  # Larger window for high bandwidth
    tcp_mss=1460
)

VOIP_TRAFFIC = TrafficProfile(
    packet_size=160,  # G.711 codec packet size
    rate=50,  # 20ms packets
    priority=2,
    jitter=0.02,  # Strict jitter requirements
    tcp_window_size=16384,  # Smaller window for real-time
    tcp_mss=576  # Conservative MSS for VoIP
)

IOT_SENSOR_TRAFFIC = TrafficProfile(
    packet_size=200,
    rate=1,
    priority=0,
    jitter=0.5,  # IoT can handle more jitter
    tcp_window_size=8192,  # Small window for IoT
    tcp_mss=536
)

DATABASE_TRAFFIC = TrafficProfile(
    packet_size=4096,  # Larger packets for DB operations
    rate=40,
    burst_size=20,  # Bursty database queries
    priority=2,
    tcp_window_size=262144,  # Very large window for DB
    tcp_mss=1460
)

BACKUP_TRAFFIC = TrafficProfile(
    packet_size=8192,  # Large packets for efficiency
    rate=20,
    priority=0,  # Low priority
    tcp_window_size=524288,  # Maximum window size
    tcp_mss=1460
)
