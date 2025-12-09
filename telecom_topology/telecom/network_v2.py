import time
import logging
import threading
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

from .models import (
    Protocol, QoSLevel, NetworkError, NETWORK_ERRORS,
    PacketHeader, NetworkInterface, RoutingEntry, NetworkStats
)

logger = logging.getLogger(__name__)

class NetworkDevice:
    def __init__(self, name: str, device_type: str):
        self.name = name
        self.device_type = device_type
        self.interfaces: Dict[str, NetworkInterface] = {}
        self.routing_table: List[RoutingEntry] = []
        self.arp_table: Dict[str, str] = {}  # IP to MAC mapping
        self.nat_table: Dict[str, Tuple[str, int]] = {}  # Internal to external IP:port mapping
        self.connection_table: Dict[str, Dict] = {}  # Active connections
        self.packet_queues: Dict[str, List[Tuple[PacketHeader, bytes]]] = defaultdict(list)
        self.stats = NetworkStats()
        self.config = {}
        
        # Resource monitoring
        self.cpu_usage = 0.0
        self.memory_usage = 0.0
        self.last_update = time.time()
        
        # Protocol handlers
        self.protocol_handlers = {
            Protocol.TCP: self._handle_tcp,
            Protocol.UDP: self._handle_udp,
            Protocol.ICMP: self._handle_icmp,
            Protocol.BGP: self._handle_bgp,
            Protocol.OSPF: self._handle_ospf,
            Protocol.RIP: self._handle_rip
        }
        
        # Start background tasks
        self._start_background_tasks()

    def _start_background_tasks(self):
        """Start background maintenance tasks"""
        threading.Thread(target=self._monitor_resources, daemon=True).start()
        threading.Thread(target=self._cleanup_connections, daemon=True).start()
        threading.Thread(target=self._process_queues, daemon=True).start()

    def _monitor_resources(self):
        """Monitor CPU and memory usage"""
        while True:
            # Simulate resource usage based on packet processing and active connections
            packet_load = len(sum(self.packet_queues.values(), []))
            connection_load = len(self.connection_table)
            
            self.cpu_usage = min(100, packet_load * 0.1 + connection_load * 0.5)
            self.memory_usage = min(100, packet_load * 0.2 + connection_load * 1.0)
            
            time.sleep(1)

    def _cleanup_connections(self):
        """Clean up stale connections"""
        while True:
            current_time = time.time()
            stale_connections = []
            
            for conn_id, conn in self.connection_table.items():
                if current_time - conn['last_activity'] > conn['timeout']:
                    stale_connections.append(conn_id)
            
            for conn_id in stale_connections:
                del self.connection_table[conn_id]
            
            time.sleep(10)

    def _process_queues(self):
        """Process packet queues based on QoS"""
        while True:
            for qos in QoSLevel:
                queue = self.packet_queues.get(qos.name, [])
                if queue:
                    # Process packets according to QoS properties
                    props = qos.properties
                    max_packets = int(props['bandwidth'] * 1000 / props['latency'])
                    
                    for _ in range(min(len(queue), max_packets)):
                        header, payload = queue.pop(0)
                        self._process_packet(header, payload)
                
            time.sleep(0.001)  # 1ms processing interval

    def _process_packet(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Process an incoming packet with advanced features"""
        if self._is_overloaded():
            self.stats.packets_dropped += 1
            return None

        # Validate packet
        if not self._validate_packet(header, payload):
            return None

        # Check TTL
        if header.ttl <= 0:
            self._handle_error(NETWORK_ERRORS['TTL_EXPIRED'], header)
            return None

        # Handle NAT if enabled
        if self.config.get('nat_enabled'):
            self._handle_nat(header)

        # Protocol-specific handling
        handler = self.protocol_handlers.get(header.protocol)
        if handler:
            return handler(header, payload)
        
        return self._route_packet(header)

    def _validate_packet(self, header: PacketHeader, payload: bytes) -> bool:
        """Validate incoming packet"""
        # Check packet size
        total_size = len(payload) + header.protocol.properties['header_size']
        if total_size > header.protocol.properties['mtu']:
            self._handle_error(NETWORK_ERRORS['MTU_EXCEEDED'], header)
            return False

        # Verify checksum
        if not self._verify_checksum(header, payload):
            self.stats.errors += 1
            return False

        return True

    def _handle_nat(self, header: PacketHeader):
        """Handle Network Address Translation"""
        if header.source_ip in self.nat_table:
            # Outgoing packet - replace source IP/port
            ext_ip, ext_port = self.nat_table[header.source_ip]
            header.source_ip = ext_ip
            header.source_port = ext_port
        else:
            # Incoming packet - create NAT entry if needed
            int_ip = self._get_internal_ip()
            int_port = self._get_next_port()
            self.nat_table[header.dest_ip] = (int_ip, int_port)
            header.dest_ip = int_ip
            header.dest_port = int_port

    def _handle_tcp(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle TCP packets with connection tracking"""
        conn_id = f"{header.source_ip}:{header.source_port}-{header.dest_ip}:{header.dest_port}"
        
        if header.flags['SYN'] and not header.flags['ACK']:
            # New connection request
            if conn_id not in self.connection_table:
                self.connection_table[conn_id] = {
                    'state': 'SYN_RECEIVED',
                    'seq': header.sequence_number,
                    'ack': header.sequence_number + 1,
                    'last_activity': time.time(),
                    'timeout': 120  # 2 minutes timeout
                }
                return self._send_syn_ack(header)
        
        elif header.flags['FIN']:
            # Connection termination
            if conn_id in self.connection_table:
                del self.connection_table[conn_id]
                return self._send_fin_ack(header)
        
        elif conn_id in self.connection_table:
            # Existing connection
            conn = self.connection_table[conn_id]
            conn['last_activity'] = time.time()
            
            if header.sequence_number == conn['ack']:
                # In-sequence packet
                self._process_tcp_payload(header, payload)
                conn['ack'] = header.sequence_number + len(payload)
                return self._send_ack(header)
            else:
                # Out-of-sequence packet - request retransmission
                return self._send_ack(header, conn['ack'])
        
        return None

    def _handle_udp(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle UDP packets"""
        # UDP is connectionless - just validate and forward
        if self._validate_packet(header, payload):
            return self._route_packet(header)
        return None

    def _handle_icmp(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle ICMP packets"""
        icmp_type = payload[0]
        if icmp_type == 8:  # Echo request
            return self._send_icmp_reply(header)
        return None

    def _handle_bgp(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle BGP packets"""
        if not self.config.get('bgp_enabled'):
            return None
            
        bgp_type = payload[0]
        if bgp_type == 1:  # OPEN message
            return self._handle_bgp_open(header, payload)
        elif bgp_type == 2:  # UPDATE message
            return self._handle_bgp_update(header, payload)
        elif bgp_type == 3:  # NOTIFICATION message
            return self._handle_bgp_notification(header, payload)
        elif bgp_type == 4:  # KEEPALIVE message
            return self._handle_bgp_keepalive(header)
            
        return None

    def _handle_ospf(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle OSPF packets"""
        if not self.config.get('ospf_enabled'):
            return None
            
        ospf_type = payload[0]
        if ospf_type == 1:  # Hello packet
            return self._handle_ospf_hello(header, payload)
        elif ospf_type == 2:  # Database Description
            return self._handle_ospf_dd(header, payload)
        elif ospf_type == 3:  # Link State Request
            return self._handle_ospf_lsr(header, payload)
        elif ospf_type == 4:  # Link State Update
            return self._handle_ospf_lsu(header, payload)
        elif ospf_type == 5:  # Link State Acknowledgment
            return self._handle_ospf_lsa(header, payload)
            
        return None

    def _handle_rip(self, header: PacketHeader, payload: bytes) -> Optional[str]:
        """Handle RIP packets"""
        if not self.config.get('rip_enabled'):
            return None
            
        rip_command = payload[0]
        if rip_command == 1:  # Request
            return self._handle_rip_request(header, payload)
        elif rip_command == 2:  # Response
            return self._handle_rip_response(header, payload)
            
        return None

    def _route_packet(self, header: PacketHeader) -> Optional[str]:
        """Find next hop for packet"""
        if header.dest_ip in self.arp_table:
            # Direct delivery
            return self.arp_table[header.dest_ip]
            
        # Find matching route
        for route in sorted(self.routing_table, key=lambda r: r.admin_distance):
            if self._ip_in_network(header.dest_ip, route.destination):
                return route.next_hop
                
        self._handle_error(NETWORK_ERRORS['ROUTE_UNREACHABLE'], header)
        return None

    def _handle_error(self, error: NetworkError, header: PacketHeader):
        """Handle network errors"""
        self.stats.errors += 1
        
        if error.recoverable and error.retry_count > 0:
            # Queue for retry
            self.packet_queues[header.qos.name].append((header, b''))
        else:
            self.stats.packets_dropped += 1
            
        # Log error
        logger.error(f"{self.name}: {error.description} for packet {header}")

    def _verify_checksum(self, header: PacketHeader, payload: bytes) -> bool:
        """Verify packet checksum"""
        # Implement checksum verification logic
        return True  # Placeholder

    def _ip_in_network(self, ip: str, network: str) -> bool:
        """Check if IP address is in network"""
        # Implement IP network check logic
        return network in ip  # Placeholder

    def get_stats(self) -> dict:
        """Get comprehensive device statistics"""
        return {
            "name": self.name,
            "type": self.device_type,
            "cpu": self.cpu_usage,
            "memory": self.memory_usage,
            "interfaces": {
                name: {
                    "bandwidth": iface.speed,
                    "current_load": self._calculate_interface_load(iface),
                    "packets_in": iface.stats.packets_received,
                    "packets_out": iface.stats.packets_sent,
                    "errors": iface.stats.errors,
                    "dropped": iface.stats.packets_dropped
                }
                for name, iface in self.interfaces.items()
            },
            "connections": len(self.connection_table),
            "routes": len(self.routing_table),
            "nat_entries": len(self.nat_table),
            "uptime": time.time() - self.last_update
        }

    def _calculate_interface_load(self, iface: NetworkInterface) -> float:
        """Calculate current interface load"""
        # Implement interface load calculation
        return 50.0  # Placeholder
