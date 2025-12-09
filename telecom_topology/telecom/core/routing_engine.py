from typing import Dict, List, Set, Tuple, Optional
import ipaddress
import time
import heapq
from dataclasses import dataclass
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class RoutingProtocol(Enum):
    STATIC = "STATIC"
    RIP = "RIP"
    OSPF = "OSPF"
    BGP = "BGP"

class OSPFArea:
    def __init__(self, area_id: str):
        self.area_id = area_id
        self.routers: Set[str] = set()
        self.networks: Set[str] = set()
        self.lsdb = {}  # Link State Database

class BGPPeer:
    def __init__(self, peer_as: int, peer_ip: str):
        self.peer_as = peer_as
        self.peer_ip = peer_ip
        self.state = "IDLE"
        self.keepalive_interval = 60
        self.hold_time = 180
        self.last_keepalive = time.time()
        self.routes: List[Dict] = []

@dataclass
class Route:
    network: str
    next_hop: str
    metric: int
    protocol: RoutingProtocol
    as_path: List[int] = None
    local_pref: int = 100
    timestamp: float = time.time()

class RoutingEngine:
    def __init__(self, router_id: str):
        self.router_id = router_id
        self.routing_table: List[Route] = []
        self.ospf_areas: Dict[str, OSPFArea] = {}
        self.bgp_peers: Dict[str, BGPPeer] = {}
        self.as_number: Optional[int] = None
        
        # Protocol specific data structures
        self.ospf_neighbors: Dict[str, float] = {}  # neighbor_id -> last_hello
        self.rip_routes: Dict[str, Tuple[int, float]] = {}  # network -> (metric, timestamp)
        
        # Start protocol threads
        self.stop_threads = False
        self.protocol_threads = []
        
    def start(self):
        """Start all routing protocol threads"""
        threads = [
            threading.Thread(target=self._run_ospf_process),
            threading.Thread(target=self._run_bgp_process),
            threading.Thread(target=self._run_rip_process)
        ]
        for thread in threads:
            thread.daemon = True
            thread.start()
            self.protocol_threads.append(thread)

    def stop(self):
        """Stop all routing protocol threads"""
        self.stop_threads = True
        for thread in self.protocol_threads:
            thread.join()

    def _run_ospf_process(self):
        """OSPF protocol main process"""
        while not self.stop_threads:
            try:
                # Send OSPF Hello packets
                self._send_ospf_hellos()
                
                # Update OSPF LSDB
                self._update_ospf_lsdb()
                
                # Run SPF algorithm
                self._run_spf_algorithm()
                
                # Clean up old neighbors
                self._cleanup_ospf_neighbors()
                
                time.sleep(10)  # OSPF Hello interval
            except Exception as e:
                logger.error(f"OSPF process error: {e}")

    def _run_bgp_process(self):
        """BGP protocol main process"""
        while not self.stop_threads:
            try:
                for peer in self.bgp_peers.values():
                    if peer.state == "ESTABLISHED":
                        # Send keepalive
                        if time.time() - peer.last_keepalive > peer.keepalive_interval:
                            self._send_bgp_keepalive(peer)
                        
                        # Check hold timer
                        if time.time() - peer.last_keepalive > peer.hold_time:
                            self._handle_bgp_timeout(peer)
                    
                time.sleep(1)
            except Exception as e:
                logger.error(f"BGP process error: {e}")

    def _run_rip_process(self):
        """RIP protocol main process"""
        while not self.stop_threads:
            try:
                # Send RIP updates
                self._send_rip_updates()
                
                # Clean up expired routes
                self._cleanup_rip_routes()
                
                time.sleep(30)  # RIP update interval
            except Exception as e:
                logger.error(f"RIP process error: {e}")

    def add_ospf_area(self, area_id: str):
        """Configure a new OSPF area"""
        if area_id not in self.ospf_areas:
            self.ospf_areas[area_id] = OSPFArea(area_id)
            logger.info(f"Added OSPF area {area_id}")

    def add_bgp_peer(self, peer_as: int, peer_ip: str):
        """Configure a new BGP peer"""
        if peer_ip not in self.bgp_peers:
            self.bgp_peers[peer_ip] = BGPPeer(peer_as, peer_ip)
            logger.info(f"Added BGP peer AS{peer_as} at {peer_ip}")

    def add_static_route(self, network: str, next_hop: str, metric: int = 1):
        """Add a static route"""
        route = Route(network=network, 
                     next_hop=next_hop, 
                     metric=metric, 
                     protocol=RoutingProtocol.STATIC)
        self._add_route(route)
        logger.info(f"Added static route to {network} via {next_hop}")

    def _add_route(self, route: Route):
        """Add or update a route in the routing table"""
        # Remove any existing routes to the same network
        self.routing_table = [r for r in self.routing_table 
                            if r.network != route.network or r.protocol != route.protocol]
        
        # Add the new route
        self.routing_table.append(route)
        
        # Sort routes by preference
        self.routing_table.sort(key=lambda r: (
            self._get_admin_distance(r.protocol),
            r.metric,
            -r.local_pref if r.local_pref else 0
        ))

    def _get_admin_distance(self, protocol: RoutingProtocol) -> int:
        """Get administrative distance for routing protocol"""
        distances = {
            RoutingProtocol.STATIC: 1,
            RoutingProtocol.BGP: 20,
            RoutingProtocol.OSPF: 110,
            RoutingProtocol.RIP: 120
        }
        return distances.get(protocol, 255)

    def _run_spf_algorithm(self):
        """Run Shortest Path First (Dijkstra's) algorithm for OSPF"""
        for area in self.ospf_areas.values():
            distances = {self.router_id: 0}
            previous = {}
            nodes = set(area.routers)
            
            while nodes:
                current = min(nodes, key=lambda n: distances.get(n, float('inf')))
                nodes.remove(current)
                
                if current not in area.lsdb:
                    continue
                
                for neighbor, cost in area.lsdb[current].items():
                    if neighbor in nodes:
                        new_distance = distances[current] + cost
                        if new_distance < distances.get(neighbor, float('inf')):
                            distances[neighbor] = new_distance
                            previous[neighbor] = current
            
            # Update routing table with SPF results
            for dest in distances:
                if dest != self.router_id:
                    path = self._get_path(previous, dest)
                    if path:
                        next_hop = path[1]  # First hop after source
                        route = Route(
                            network=dest,
                            next_hop=next_hop,
                            metric=distances[dest],
                            protocol=RoutingProtocol.OSPF
                        )
                        self._add_route(route)

    def _get_path(self, previous: Dict[str, str], dest: str) -> List[str]:
        """Get path from source to destination using previous node mapping"""
        path = [dest]
        while dest in previous:
            dest = previous[dest]
            path.append(dest)
        return list(reversed(path)) if path[-1] == self.router_id else None

    def get_best_route(self, destination_ip: str) -> Optional[Route]:
        """Find the best route for a destination IP"""
        best_match = None
        best_prefix_len = -1
        
        for route in self.routing_table:
            network = ipaddress.ip_network(route.network)
            dest_ip = ipaddress.ip_address(destination_ip)
            
            if dest_ip in network and network.prefixlen > best_prefix_len:
                best_match = route
                best_prefix_len = network.prefixlen
                
        return best_match
