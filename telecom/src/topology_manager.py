"""
Network topology management and visualization module with advanced routing and simulation.
"""
import networkx as nx
from pyvis.network import Network
import matplotlib.pyplot as plt
import heapq
from typing import Dict, List, Set, Tuple
import random
import threading
import time
from src.packet_simulator import Flow, Packet, PacketType, QoSLevel, Link

class TopologyManager:
    def __init__(self):
        self.graph = nx.Graph()
        self.devices = {}
        self.links: Dict[Tuple[str, str], Link] = {}
        self.flows: Dict[str, Flow] = {}
        self.routing_table = {}
        self.simulation_active = False
        self.simulation_thread = None
        self.lock = threading.Lock()

    def add_device(self, device):
        """Add a device to the topology."""
        self.devices[device.device_id] = device
        self.graph.add_node(device.device_id, 
                           title=device.hostname,
                           label=f"{device.hostname}\n{device.ip_address}",
                           device_type=device.device_type)

    def add_link(self, source_device, target_device, link_type='ethernet', bandwidth='1Gbps'):
        """Add a link between devices in the topology."""
        # Convert bandwidth string to Mbps numeric value
        bandwidth_value = self._parse_bandwidth(bandwidth)
        # Default length of 1km for local networks
        length_km = 1.0
        
        link = Link(source_device.device_id, target_device.device_id, 
                   capacity_mbps=bandwidth_value, length_km=length_km)
        link_key = tuple(sorted([source_device.device_id, target_device.device_id]))
        self.links[link_key] = link
        
        # Add edge to graph with capacity and length attributes
        self.graph.add_edge(source_device.device_id, 
                           target_device.device_id,
                           capacity=bandwidth_value,
                           length=length_km,
                           type=link_type)

    def _parse_bandwidth(self, bandwidth_str):
        """Convert bandwidth string (e.g., '10Gbps', '100Mbps') to Mbps value."""
        try:
            value = float(''.join(filter(str.isdigit, bandwidth_str)))
            unit = ''.join(filter(str.isalpha, bandwidth_str.lower()))
            
            if unit == 'gbps':
                return value * 1000  # Convert Gbps to Mbps
            elif unit == 'mbps':
                return value
            elif unit == 'kbps':
                return value / 1000
            else:
                return 1000  # Default to 1Gbps = 1000Mbps
        except ValueError:
            return 1000  # Default to 1Gbps = 1000Mbps

    def get_link(self, source_id: str, target_id: str) -> Link:
        """Get the link between two devices."""
        link_key = tuple(sorted([source_id, target_id]))
        return self.links.get(link_key)

    def create_flow(self, source_device_id: str, target_device_id: str, 
                   packet_type: PacketType, total_size: int) -> Flow:
        """Create a new flow between two devices."""
        flow = Flow(source_device_id, target_device_id, packet_type, total_size)
        flow.paths = self.calculate_multiple_paths(source_device_id, target_device_id)
        self.flows[flow.flow_id] = flow
        return flow

    def calculate_multiple_paths(self, source: str, target: str, max_paths: int = 3) -> List[List[str]]:
        """Calculate multiple paths between source and target using Yen's algorithm."""
        try:
            paths = list(nx.shortest_simple_paths(self.graph, source, target, weight='length'))
            return paths[:max_paths]
        except nx.NetworkXNoPath:
            return []

    def calculate_path_metrics(self, path: List[str]) -> Dict:
        """Calculate various metrics for a given path."""
        total_latency = 0
        total_capacity = float('inf')
        total_length = 0
        
        for i in range(len(path) - 1):
            link = self.get_link(path[i], path[i + 1])
            if link:
                total_latency += link.propagation_delay
                total_capacity = min(total_capacity, link.capacity_mbps)
                total_length += link.length_km
        
        return {
            'latency': total_latency,
            'capacity': total_capacity,
            'length': total_length
        }

    def route_packet(self, packet: Packet) -> List[str]:
        """Route a packet through the network using QoS-aware routing."""
        flow = self.flows.get(packet.flow_id)
        if not flow or not flow.paths:
            return None

        # Choose path based on QoS requirements and current network conditions
        best_path = None
        min_metric = float('inf')

        for path in flow.paths:
            path_metrics = self.calculate_path_metrics(path)
            
            # Calculate composite metric based on QoS level
            if packet.qos_level == QoSLevel.HIGH:
                metric = path_metrics['latency'] * 2 + (1 / path_metrics['capacity'])
            elif packet.qos_level == QoSLevel.MEDIUM:
                metric = path_metrics['latency'] + (1 / path_metrics['capacity'])
            else:
                metric = (1 / path_metrics['capacity'])

            if metric < min_metric:
                min_metric = metric
                best_path = path

        return best_path

    def start_simulation(self):
        """Start the network simulation."""
        self.simulation_active = True
        self.simulation_thread = threading.Thread(target=self._simulation_loop)
        self.simulation_thread.start()

    def stop_simulation(self):
        """Stop the network simulation."""
        self.simulation_active = False
        if self.simulation_thread:
            self.simulation_thread.join()

    def _simulation_loop(self):
        """Main simulation loop."""
        while self.simulation_active:
            with self.lock:
                # Process active flows
                for flow in list(self.flows.values()):
                    if not flow.active:
                        continue

                    # Create and route new packets
                    packet = flow.create_packet()
                    if packet:
                        path = self.route_packet(packet)
                        if path:
                            self._simulate_packet_transmission(packet, path)

            time.sleep(0.001)  # 1ms simulation tick

    def _simulate_packet_transmission(self, packet: Packet, path: List[str]):
        """Simulate packet transmission along a path."""
        for i in range(len(path) - 1):
            current_node = path[i]
            next_node = path[i + 1]
            
            link = self.get_link(current_node, next_node)
            if not link:
                continue

            # Try to enqueue packet
            if not link.interfaces[current_node].enqueue_packet(packet):
                # Packet dropped
                return

            # Calculate and add latency
            latency = link.calculate_latency(packet, current_node)
            packet.created_time += latency

        # Packet reached destination
        flow = self.flows.get(packet.flow_id)
        if flow:
            flow.packet_received(packet.packet_id)

    def get_network_metrics(self) -> Dict:
        """Get comprehensive network metrics."""
        metrics = {
            'active_flows': len([f for f in self.flows.values() if f.active]),
            'total_flows': len(self.flows),
            'link_utilization': {},
            'dropped_packets': 0,
            'average_latency': 0,
            'throughput': 0
        }

        # Calculate link metrics
        for link_key, link in self.links.items():
            link_metrics = link.get_metrics()
            metrics['link_utilization'][str(link_key)] = link_metrics
            metrics['dropped_packets'] += link_metrics['dropped_packets']

        # Calculate flow metrics
        active_flows = [f for f in self.flows.values() if f.active]
        if active_flows:
            metrics['throughput'] = sum(f.get_current_throughput() for f in active_flows)
            
        return metrics

    def visualize_interactive(self, output_file='network_topology.html'):
        """Generate an interactive visualization of the network topology."""
        net = Network(height='750px', width='100%', bgcolor='#ffffff')
        
        # Define node colors based on device type
        colors = {
            'router': '#ff0000',
            'switch': '#00ff00',
            'firewall': '#0000ff',
            'server': '#ffff00',
            'workstation': '#ff00ff'
        }

        # Add nodes with specific colors and shapes
        for node in self.graph.nodes(data=True):
            device = self.devices[node[0]]
            net.add_node(node[0],
                        label=device.hostname,
                        title=f"{device.hostname}\n{device.ip_address}",
                        color=colors.get(device.device_type, '#gray'))

        # Add edges
        for link_key, link in self.links.items():
            source_id, target_id = link_key
            source_device = self.devices[source_id]
            target_device = self.devices[target_id]
            
            # Calculate link properties for visualization
            bandwidth = f"{link.capacity_mbps} Mbps"
            if link.capacity_mbps >= 1000:
                bandwidth = f"{link.capacity_mbps/1000:.0f} Gbps"
            
            title = f"Link: {source_device.hostname} ↔ {target_device.hostname}\n"
            title += f"Bandwidth: {bandwidth}\n"
            title += f"Length: {link.length_km:.1f} km\n"
            title += f"Latency: {link.propagation_delay*1000:.2f} ms"
            
            # Add the edge to the visualization
            net.add_edge(source_id, 
                        target_id, 
                        title=title,
                        width=2,
                        color='gray')

        # Configure visualization options
        net.set_options("""
        const options = {
            "physics": {
                "forceAtlas2Based": {
                    "gravitationalConstant": -50,
                    "centralGravity": 0.01,
                    "springLength": 100,
                    "springConstant": 0.08
                },
                "maxVelocity": 50,
                "solver": "forceAtlas2Based",
                "timestep": 0.35
            },
            "interaction": {
                "navigationButtons": true,
                "hover": true
            }
        }
        """)

        # Generate the HTML file
        net.show(output_file)

    def generate_topology_report(self):
        """Generate a detailed report of the network topology."""
        report = []
        report.append("Network Topology Report")
        report.append("=====================")
        
        report.append("\nDevices:")
        report.append("--------")
        for device in self.devices.values():
            report.append(f"- {device.hostname} ({device.device_type})")
            report.append(f"  IP: {device.ip_address}")
            report.append(f"  Status: {device.status}")
            
        report.append("\nConnections:")
        report.append("------------")
        for link in self.links:
            source = self.devices[link['source']].hostname
            target = self.devices[link['target']].hostname
            report.append(f"- {source} <-> {target} ({link['type']})")
            if link['bandwidth']:
                report.append(f"  Bandwidth: {link['bandwidth']}")
                
        return '\n'.join(report)

    def analyze_network(self):
        """Perform network analysis and return metrics."""
        analysis = {
            'num_devices': len(self.devices),
            'num_links': len(self.links),
            'avg_degree': sum(dict(self.graph.degree()).values()) / len(self.graph),
            'diameter': nx.diameter(self.graph) if nx.is_connected(self.graph) else float('inf'),
            'density': nx.density(self.graph),
            'clustering_coefficient': nx.average_clustering(self.graph),
            'connected_components': list(nx.connected_components(self.graph))
        }
        return analysis

    def find_shortest_path(self, source_device, target_device):
        """Find the shortest path between two devices."""
        try:
            path = nx.shortest_path(self.graph, source_device.device_id, target_device.device_id)
            return [self.devices[device_id].hostname for device_id in path]
        except nx.NetworkXNoPath:
            return None
