from typing import Dict, List, Optional, Set, Union
import time
import threading
import random
import logging
import networkx as nx
import matplotlib.pyplot as plt
from .core import (
    NetworkDevice, NetworkPacket, Interface, Protocol, QoSLevel,
    RoutingEngine, Route, RoutingProtocol, QoSManager, QoSPolicy
)

logger = logging.getLogger(__name__)

class NetworkSimulator:
    def __init__(self):
        self.devices: Dict[str, NetworkDevice] = {}
        self.links: List[Dict] = []
        self.packet_id_counter = 0
        self.visualization_interval = 1.0  # seconds
        
        # Simulation control
        self.is_running = False
        self.simulation_thread = None
        self.visualization_thread = None
        
        # Statistics
        self.stats = {
            "packets_sent": 0,
            "packets_delivered": 0,
            "packets_dropped": 0,
            "average_latency": 0.0
        }

    def add_device(self, name: str, device_type: str) -> NetworkDevice:
        """Add a new network device to the simulation"""
        device = NetworkDevice(name, device_type)
        self.devices[name] = device
        logger.info(f"Added device: {name} ({device_type})")
        return device

    def add_link(self, device1: str, device2: str, 
                interface1: str, interface2: str,
                bandwidth: float) -> None:
        """Add a network link between two devices"""
        # Create interfaces on both devices
        self.devices[device1].add_interface(interface1, bandwidth)
        self.devices[device2].add_interface(interface2, bandwidth)
        
        # Record the link
        self.links.append({
            "device1": device1,
            "device2": device2,
            "interface1": interface1,
            "interface2": interface2,
            "bandwidth": bandwidth,
            "status": "UP"
        })
        logger.info(f"Added link: {device1}:{interface1} <-> {device2}:{interface2}")

    def configure_device(self, device_name: str, config: Dict) -> None:
        """Apply configuration to a device"""
        device = self.devices[device_name]
        
        # Configure IP addresses
        for interface, ip_config in config.get("interfaces", {}).items():
            if interface in device.interfaces:
                device.interfaces[interface].ip = ip_config["ip"]
                
        # Configure VLANs
        for vlan_id, vlan_config in config.get("vlans", {}).items():
            device.configure_vlan(vlan_id, vlan_config["name"])
            for interface in vlan_config.get("interfaces", []):
                device.interfaces[interface].add_to_vlan(vlan_id)
                
        # Configure routing
        if "routing" in config:
            routing_config = config["routing"]
            if "ospf" in routing_config:
                for area in routing_config["ospf"]:
                    device.enable_routing_protocol("OSPF")
                    
            if "bgp" in routing_config:
                device.enable_routing_protocol("BGP")
                for peer in routing_config["bgp"]:
                    device.routing_protocols.add(f"BGP-{peer['as']}")

    def start_simulation(self) -> None:
        """Start the network simulation"""
        if self.is_running:
            return
            
        self.is_running = True
        self.simulation_thread = threading.Thread(target=self._run_simulation)
        self.visualization_thread = threading.Thread(target=self._update_visualization)
        
        self.simulation_thread.start()
        self.visualization_thread.start()
        logger.info("Network simulation started")

    def stop_simulation(self) -> None:
        """Stop the network simulation"""
        self.is_running = False
        if self.simulation_thread:
            self.simulation_thread.join()
        if self.visualization_thread:
            self.visualization_thread.join()
        logger.info("Network simulation stopped")

    def send_packet(self, src_device: str, dst_ip: str, 
                   protocol: Protocol, size: int,
                   qos: QoSLevel = QoSLevel.BEST_EFFORT,
                   data: bytes = b'') -> None:
        """Send a packet through the network"""
        self.packet_id_counter += 1
        packet = NetworkPacket(
            id=self.packet_id_counter,
            src_ip=self.devices[src_device].interfaces[0].ip,
            dst_ip=dst_ip,
            protocol=protocol,
            size=size,
            qos=qos,
            data=data
        )
        
        # Start packet transmission
        self._process_packet(packet, src_device)
        self.stats["packets_sent"] += 1

    def _process_packet(self, packet: NetworkPacket, current_device: str) -> None:
        """Process a packet at the current device"""
        device = self.devices[current_device]
        
        # Find the appropriate interface for the packet
        interface = device.process_packet(packet, device.interfaces[0].name)
        if not interface:
            self.stats["packets_dropped"] += 1
            logger.warning(f"Packet {packet.id} dropped at {current_device}")
            return
            
        # Check if we've reached the destination
        if device.interfaces[interface].ip == packet.dst_ip:
            self.stats["packets_delivered"] += 1
            latency = time.time() - packet.creation_time
            self._update_average_latency(latency)
            logger.info(f"Packet {packet.id} delivered at {current_device}")
            return
            
        # Forward the packet
        next_hop = device.get_next_hop(packet.dst_ip)
        if next_hop:
            self._process_packet(packet, next_hop)
        else:
            self.stats["packets_dropped"] += 1
            logger.warning(f"No route to {packet.dst_ip} from {current_device}")

    def _run_simulation(self) -> None:
        """Main simulation loop"""
        while self.is_running:
            # Process device queues
            for device in self.devices.values():
                for interface in device.interfaces.values():
                    # Process interface queues
                    while not interface.queue.empty():
                        packet = interface.queue.get()
                        self._process_packet(packet, device.name)
            
            # Simulate network conditions
            self._simulate_network_conditions()
            
            time.sleep(0.01)  # 10ms simulation tick

    def _simulate_network_conditions(self) -> None:
        """Simulate various network conditions"""
        for link in self.links:
            # Random packet loss (0.1% chance)
            if random.random() < 0.001:
                link["status"] = "DOWN"
                logger.warning(f"Link {link['device1']}:{link['interface1']} -> "
                             f"{link['device2']}:{link['interface2']} DOWN")
                
            # Recovery (5% chance if link is down)
            elif link["status"] == "DOWN" and random.random() < 0.05:
                link["status"] = "UP"
                logger.info(f"Link {link['device1']}:{link['interface1']} -> "
                          f"{link['device2']}:{link['interface2']} recovered")

    def _update_visualization(self) -> None:
        """Update network visualization"""
        while self.is_running:
            self._draw_network()
            time.sleep(self.visualization_interval)

    def _draw_network(self) -> None:
        """Draw the current network state"""
        G = nx.Graph()
        
        # Add nodes
        for name, device in self.devices.items():
            G.add_node(name, 
                      type=device.device_type,
                      cpu=device.stats["cpu_utilization"],
                      memory=device.stats["memory_utilization"])
        
        # Add edges
        for link in self.links:
            G.add_edge(link["device1"], 
                      link["device2"],
                      status=link["status"],
                      bandwidth=link["bandwidth"])
        
        # Create the visualization
        plt.clf()
        pos = nx.spring_layout(G)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos,
                             node_color=[G.nodes[n]["cpu"]/100 for n in G.nodes],
                             node_size=1000,
                             cmap=plt.cm.YlOrRd)
        
        # Draw edges
        edges = [(u, v) for (u, v, d) in G.edges(data=True) if d["status"] == "UP"]
        nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color='g')
        
        down_edges = [(u, v) for (u, v, d) in G.edges(data=True) if d["status"] == "DOWN"]
        nx.draw_networkx_edges(G, pos, edgelist=down_edges, edge_color='r', style='dashed')
        
        # Add labels
        nx.draw_networkx_labels(G, pos)
        
        plt.title("Network Topology")
        plt.axis('off')
        plt.draw()
        plt.pause(0.001)

    def _update_average_latency(self, new_latency: float) -> None:
        """Update the running average latency"""
        current_avg = self.stats["average_latency"]
        total_delivered = self.stats["packets_delivered"]
        
        self.stats["average_latency"] = (
            (current_avg * (total_delivered - 1) + new_latency) / total_delivered
        )

    def get_device_stats(self, device_name: str) -> Dict:
        """Get detailed statistics for a device"""
        device = self.devices[device_name]
        stats = {
            "name": device_name,
            "type": device.device_type,
            "cpu": device.stats["cpu_utilization"],
            "memory": device.stats["memory_utilization"],
            "interfaces": {}
        }
        
        for name, interface in device.interfaces.items():
            stats["interfaces"][name] = {
                "bandwidth": interface.bandwidth,
                "current_load": interface.current_load,
                "packets_in": interface.stats["packets_in"],
                "packets_out": interface.stats["packets_out"],
                "errors": interface.stats["errors_in"] + interface.stats["errors_out"],
                "dropped": interface.stats["dropped"]
            }
            
        return stats

    def get_path(self, src_device: str, dst_ip: str) -> List[str]:
        """Get the path a packet would take from source to destination"""
        path = [src_device]
        current = src_device
        
        while current in self.devices:
            device = self.devices[current]
            next_hop = device.get_next_hop(dst_ip)
            
            if not next_hop:
                break
                
            if next_hop in path:  # Loop detection
                break
                
            path.append(next_hop)
            if self.devices[next_hop].interfaces[0].ip == dst_ip:
                return path
                
            current = next_hop
            
        return path
