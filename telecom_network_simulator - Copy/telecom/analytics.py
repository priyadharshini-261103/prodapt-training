"""
Advanced network analytics and visualization.
Implements NetFlow-style traffic analysis and real-time visualization.
"""

import time
from typing import Dict, List
from dataclasses import dataclass
import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict

@dataclass
class FlowRecord:
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    packets: int
    bytes: int
    start_time: float
    end_time: float
    flags: str = ""
    tos: int = 0
    app_type: str = "Unknown" # Added to match simulator data
    qos_class: str = "Best-Effort" # Added to match simulator data

class NetworkAnalytics:
    def __init__(self, simulator):  # CHANGED: Added 'simulator' argument
        self.simulator = simulator
        self.flow_cache: Dict[tuple, FlowRecord] = {}
        self.flow_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            'packets': 0,
            'bytes': 0,
            'flows': 0
        })
        self.interface_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            'in_bytes': 0,
            'out_bytes': 0,
            'drops': 0
        })
        self.historical_data: Dict[str, List[float]] = defaultdict(list)
        
    def create_flow_records(self):
        """
        Creates a list of detailed flow records from the simulation history.
        
        This method is now a simplified version that fetches flow summaries from the simulator,
        as that is what the demo script expects.
        """
        self.flow_records = self.simulator.get_flow_summaries()
        print("✅ Analytics: Flow records created successfully.")
        
    def analyze_traffic_patterns(self) -> Dict:
        """Analyze traffic patterns from the flow records."""
        analysis = {
            'top_talkers': [],
            'protocols': defaultdict(int),
            'conversation_matrix': defaultdict(lambda: defaultdict(int)),
            'application_stats': defaultdict(int)
        }

        for flow in self.flow_records: # CHANGED: Now using self.flow_records
            # Update top talkers
            analysis['top_talkers'].append({'ip': flow.get('src_ip'), 'bytes': flow.get('bytes', 0)})

            # Update protocol statistics
            analysis['protocols'][flow.get('protocol', 'Unknown')] += flow.get('bytes', 0)

            # Update conversation matrix
            src_ip = flow.get('src_ip')
            dst_ip = flow.get('dst_ip')
            if src_ip and dst_ip:
                analysis['conversation_matrix'][src_ip][dst_ip] += flow.get('bytes', 0)

            # Update application stats
            analysis['application_stats'][flow.get('app_type', 'Unknown')] += flow.get('bytes', 0)

        # Sort top talkers
        analysis['top_talkers'].sort(key=lambda x: x['bytes'], reverse=True)
        analysis['top_talkers'] = analysis['top_talkers'][:10]

        return analysis

    def visualize_network(self, network, filename: str = None):
        """Visualize network topology with link utilization."""
        G = nx.Graph()

        # Add nodes
        for node in network.get_nodes():
            G.add_node(node.node_id, type=getattr(node, 'node_type', 'unknown'))

        # Add edges with utilization
        for link in network.get_links():
            capacity = getattr(link, 'capacity', 1)
            current_load = getattr(link, 'current_load', 0)
            G.add_edge(
                getattr(link, 'node_a', 'A'),
                getattr(link, 'node_b', 'B'),
                capacity=capacity,
                utilization=current_load / capacity if capacity else 0
            )

        pos = nx.spring_layout(G)
        plt.figure(figsize=(12, 8))
        nx.draw_networkx_nodes(G, pos, node_color='lightblue', node_size=500)
        nx.draw_networkx_labels(G, pos)

        edges = G.edges()
        edge_colors = [G[u][v]['utilization'] for u, v in edges]
        nx.draw_networkx_edges(G, pos, edge_color=edge_colors, edge_cmap=plt.cm.RdYlGn_r, width=2)

        plt.title("Network Topology with Link Utilization")
        if filename:
            plt.savefig(filename)
        plt.close()

    def generate_traffic_report(self) -> Dict:
        """Generate comprehensive traffic report."""
        # Now uses the flow records populated by create_flow_records
        report = {
            'flow_statistics': self.flow_records,
            'traffic_patterns': self.analyze_traffic_patterns(),
        }
        return report

    def plot_historical_trends(self, metric: str, filename: str = None):
        """Plot historical trends for a specific metric."""
        if metric not in self.historical_data:
            print(f"No historical data for metric: {metric}")
            return

        plt.figure(figsize=(10, 6))
        plt.plot(self.historical_data[metric])
        plt.title(f"{metric} Over Time")
        plt.xlabel("Time")
        plt.ylabel(metric)

        if filename:
            plt.savefig(filename)
        plt.close()

    # Insert this method into your existing NetworkAnalytics class

    def generate_report(self):
        """
        Generates a comprehensive report summarizing key network metrics.
        """
        if not self.flow_records:
            print("⚠️ No flow records to analyze. Run a simulation first.")
            return

        print("\n=== Comprehensive Network Analytics Report ===")
        
        # Traffic summary
        analysis = self.analyze_traffic_patterns()
        print("\n📊 Traffic Patterns by Application:")
        for app, total_bytes in analysis.get('application_stats', {}).items():
            print(f"  - {app}: {total_bytes} bytes")
            
        print("\n📈 QoS Performance Summary:")
        for record in self.flow_records:
            qos_class = record.get('qos_class', 'Best-Effort')
            delivered = record.get('delivered_packets', 0)
            dropped = record.get('dropped_packets', 0)
            avg_latency = record.get('avg_latency', 0)
            
            total_packets = delivered + dropped
            drop_rate = (dropped / total_packets) * 100 if total_packets > 0 else 0
            
            print(f"  - Flow ID: {record.get('flow_id')}")
            print(f"    Type: {record.get('app_type')}, QoS Class: {qos_class}")
            print(f"    Packets: Delivered={delivered}, Dropped={dropped}, Drop Rate={drop_rate:.2f}%")
            print(f"    Average Latency: {avg_latency:.2f}ms")

        print("\n✅ Report generation complete.")