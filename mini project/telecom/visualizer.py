# Updated telecom/visualizer.py

import asyncio
import json
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Patch
import numpy as np
import time
from matplotlib.patches import FancyBboxPatch
from matplotlib.gridspec import GridSpec

class Visualizer:
    @staticmethod
    def draw_topology(nodes, links, pos=None, highlight_path=None, highlight_edge=None,
                      drop_links=None, ax=None, show=True):
        """Draw network topology with node/link status and optional highlighting."""
        G = nx.Graph()
        for n in nodes:
            G.add_node(n.node_id, type=getattr(n, 'node_type', 'unknown'), status=getattr(n, 'status', 'UP'))
        for l in links:
            G.add_edge(
                getattr(l, 'node_a', 'A'),
                getattr(l, 'node_b', 'B'),
                capacity=getattr(l, 'capacity', 1),
                latency=getattr(l, 'latency', 1),
                load=getattr(l, 'current_load', 0),
                status=getattr(l, 'status', 'UP')
            )

        if pos is None:
            pos = nx.spring_layout(G, seed=42)

        node_colors = ["green" if G.nodes[n].get("status", "UP") == "UP" else "red" for n in G.nodes]

        path_edges = [(highlight_path[i], highlight_path[i + 1])
                      for i in range(len(highlight_path) - 1)] if highlight_path else []

        drop_edges = set()
        if drop_links:
            for d in drop_links:
                a, b = d.split("-")
                drop_edges.add((a, b))
                drop_edges.add((b, a))

        edge_colors = []
        for u, v in G.edges():
            if highlight_edge and ((u, v) == highlight_edge or (v, u) == highlight_edge):
                edge_colors.append("gold")
            elif (u, v) in drop_edges or (v, u) in drop_edges:
                edge_colors.append("orange")
            elif str(G[u][v].get("status", "UP")).upper() == "DOWN":
                edge_colors.append("red")
            elif (u, v) in path_edges or (v, u) in path_edges:
                edge_colors.append("blue")
            elif G[u][v]["load"] >= G[u][v]["capacity"]:
                edge_colors.append("orange")
            else:
                edge_colors.append("green")

        if ax is None:
            fig = plt.gcf()
            ax = fig.gca()
        ax.clear()
        nx.draw(G, pos, with_labels=True, node_color=node_colors,
                edge_color=edge_colors, node_size=900, font_size=10, width=2)
        edge_labels = {(u, v): f"cap={d['capacity']},lat={d['latency']},load={d['load']}"
                       for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, ax=ax)
        ax.set_title("Telecom Network Topology")

        if show:
            plt.draw()
            # allow the figure to render and stay visible briefly for presentation
            plt.show(block=False)
            plt.pause(1.0)

        return pos

    @staticmethod
    async def animate_flows(nodes, links, flow_steps, speed=0.1, drop_links=None):
        """Animate network flows asynchronously with QoS highlighting."""
        if not flow_steps:
            print("⚠️ No animation steps to animate.")
            return
        plt.ion()
        fig, ax = plt.subplots(figsize=(12, 8))
        
        G = nx.Graph()
        for n in nodes:
            G.add_node(n.node_id, status=getattr(n, 'status', 'UP'))
        for l in links:
            G.add_edge(getattr(l, 'node_a', 'A'), getattr(l, 'node_b', 'B'))

        pos = nx.spring_layout(G, seed=42)

        # Draw base links
        for l in links:
            pos_a, pos_b = pos[l.node_a], pos[l.node_b]
            ax.plot([pos_a[0], pos_b[0]], [pos_a[1], pos_b[1]], 'gray', zorder=1, alpha=0.5)

        # Draw nodes
        for n in nodes:
            position = pos[n.node_id]
            color = 'lime' if n.status == 'UP' else 'red'
            ax.scatter(position[0], position[1], s=500, c=color, zorder=2, edgecolor='white')
            ax.text(position[0], position[1], n.node_id, ha='center', va='center',
                    color='black', fontweight='bold', zorder=3)

        # Highlight dropped links
        if drop_links:
            for d in drop_links:
                a, b = d.split("-")
                if a in pos and b in pos:
                    pos_a, pos_b = pos[a], pos[b]
                    ax.plot([pos_a[0], pos_b[0]], [pos_b[1], pos_a[1]], color='red', linewidth=2, zorder=1, alpha=0.7)

        ax.set_title("Network Flow Simulation", pad=20)
        plt.axis('off')
        plt.tight_layout()
        # show non-blocking so animation runs in the event loop and window remains available
        plt.show(block=False)

        # Map flow IDs to colors
        flow_ids = list({step.get("flow_id", f"flow-{i}") for i, step in enumerate(flow_steps)})
        cmap = plt.get_cmap('tab20')
        flow_color_map = {fid: cmap(i % 20) for i, fid in enumerate(flow_ids)}

        # Build legend
        legend_handles = [Patch(facecolor=color, edgecolor='black', label=str(fid))
                          for fid, color in flow_color_map.items()]
        if legend_handles:
            ax.legend(handles=legend_handles, title='Flows', loc='lower left', fontsize=8, framealpha=0.8)

        # Animate all flows concurrently
        tasks = [Visualizer._animate_single_flow(step.get("flow_id", f"flow-{idx}"),
                                                 step, ax, pos, speed, drop_links,
                                                 fixed_color=flow_color_map.get(step.get("flow_id")))
                 for idx, step in enumerate(flow_steps)]
        await asyncio.gather(*tasks)
        
        # leave interactive mode and keep the final animation on screen until user closes it
        plt.ioff()
        plt.pause(0.1)
        # Block so presenter can discuss the final state
        plt.show(block=True)
        plt.close()

    @staticmethod
    async def _animate_single_flow(flow_idx, flow, ax, pos, speed, drop_links=None, fixed_color=None):
        """Animate a single flow step-by-step."""
        path = flow.get("path")
        status = flow.get("status", "DELIVERED")
        qos = flow.get("qos", 0)
        fid = flow.get("flow_id")

        if not path or len(path) < 2:
            print(f"❌ Flow {flow_idx} has invalid path")
            return

        for hop_idx in range(len(path) - 1):
            current, next_hop = path[hop_idx], path[hop_idx + 1]
            if current in pos and next_hop in pos:
                n1, n2 = pos[current], pos[next_hop]
                
                # Check link for drop
                link_key = tuple(sorted((current, next_hop)))
                is_dropped_link = any(d.replace("-", "").upper() == f"{current}{next_hop}".upper() or
                                      d.replace("-", "").upper() == f"{next_hop}{current}".upper()
                                      for d in drop_links or [])

                qos_index = int(qos) if isinstance(qos, (int, float)) else 0
                
                # Set color based on status and QoS
                if status == 'DELIVERED':
                    color = fixed_color or ['#98FB98', '#90EE90', '#00FF00'][qos_index]
                else: # 'DROPPED'
                    color = ['#FFB3B3', '#FF6666', '#FF0000'][qos_index]
                
                if is_dropped_link:
                    color = '#FF4500' # Orange-red for dropped links

                width = [1.5, 2, 3][qos_index]
                alpha = [0.7, 0.8, 0.9][qos_index]

                ax.annotate('', xy=(n2[0], n2[1]), xytext=(n1[0], n1[1]),
                            arrowprops=dict(arrowstyle='->', color=color, lw=width, alpha=alpha), zorder=4)
                point = ax.scatter(n1[0], n1[1], s=300, color='yellow', zorder=5)
                plt.draw()
                plt.pause(speed)
                await asyncio.sleep(0)
                point.remove()

        label = f"Flow {fid}" if fid else f"Flow {flow_idx}"
        if status == "DROPPED":
            print(f"❌ {label} dropped at {path[-1]}")
        else:
            print(f"✅ {label} delivered successfully: {path}")

    @staticmethod
    def draw_network_health(nodes, links, health_metrics, ax=None):
        """Visualize network health and link utilization."""
        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))

        G = nx.Graph()
        edge_health = {}

        for node in nodes:
            G.add_node(node.node_id, type=getattr(node, 'node_type', 'unknown'), status=getattr(node, 'status', 'UP'))

        for link in links:
            link_id = f"{link.node_a}-{link.node_b}"
            health = next((h for h in health_metrics if h['link_id'] == link_id), None)
            if health:
                edge_health[link_id] = health
            G.add_edge(getattr(link, 'node_a', 'A'), getattr(link, 'node_b', 'B'),
                       capacity=getattr(link, 'capacity', 1),
                       load=getattr(link, 'current_load', 0),
                       health=health,
                       status=getattr(link, 'status', 'UP'))

        pos = nx.spring_layout(G, seed=42)

        node_colors = ['green' if G.nodes[node].get('status', 'UP') == 'UP' else 'red' for node in G.nodes()]
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=700)

        edge_colors, edge_widths = [], []
        for u, v in G.edges():
            link_id = f"{u}-{v}"
            health = edge_health.get(link_id)
            if health:
                score = health['health_score']
                color = 'green' if score >= 90 else 'yellow' if score >= 70 else 'orange' if score >= 50 else 'red'
                width = 1 + 3 * (health['utilization'] / 100)
            else:
                # If no health info, use link status
                status = G[u][v].get('status', 'UP')
                if str(status).upper() != 'UP':
                    color = 'red'
                else:
                    color = 'gray'
                width = 1
            edge_colors.append(color)
            edge_widths.append(width)

        nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths)
        nx.draw_networkx_labels(G, pos)

        edge_labels = {}
        for link_id, h in edge_health.items():
            if h:
                try:
                    u, v = link_id.split("-")
                    edge_labels[(u, v)] = f"Health: {h['health_score']}%\nUtil: {h['utilization']}%"
                except Exception as e:
                    print(f"⚠️ Failed to create edge label for {link_id}: {e}")

        nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8)
        
        legend_elements = [
            Patch(facecolor='green', label='Excellent (90-100%)'),
            Patch(facecolor='yellow', label='Good (70-89%)'),
            Patch(facecolor='orange', label='Warning (50-69%)'),
            Patch(facecolor='red', label='Critical (<50%)')
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        ax.set_title('Network Health Status')
        plt.axis('off')
        return pos

    @staticmethod
    def create_performance_dashboard(nodes, links, flow_summaries, health_metrics):
        """Create a comprehensive network performance dashboard with enhanced visualization."""
        
        # Parse string flows to dictionaries
        valid_flows = []
        if isinstance(flow_summaries, dict):
            # sometimes a dict of flow history may be returned, coerce into list
            flow_summaries = [flow_summaries]
        for flow in flow_summaries:
            if isinstance(flow, str):
                try:
                    flow = json.loads(flow)
                except (json.JSONDecodeError, TypeError):
                    print(f"Skipping invalid flow data: {flow}")
                    continue
            if isinstance(flow, dict):
                valid_flows.append(flow)
            else:
                print(f"Skipping non-dict flow: {flow}")
        
        # Create figure with dark theme
        plt.style.use('dark_background')
        fig = plt.figure(figsize=(16, 12))
        fig.patch.set_facecolor('#1C1C1C')
        fig.suptitle("Network Performance Analytics Dashboard", fontsize=20, color='white', y=0.95)
        
        # Layout setup with more panels
        gs = GridSpec(3, 3, figure=fig)
        
        # 1. Network Topology with Link Utilization (Enhanced)
        ax1 = fig.add_subplot(gs[0:2, 0:2])
        G = nx.Graph()
        
        # Add nodes with enhanced styling
        for node in nodes:
            G.add_node(node.node_id, type=node.node_type)
        
        # Add edges with enhanced styling
        for link in links:
            G.add_edge(link.node_a, link.node_b)
        
        pos = nx.spring_layout(G, k=1, iterations=50, seed=42)
        
        # Enhanced node styling
        node_colors = []
        node_sizes = []
        for n in nodes:
            if n.node_type == 'ROUTER':
                node_colors.append('#4A90E2')
                node_sizes.append(800)
            elif n.node_type == 'SWITCH':
                node_colors.append('#50E3C2')
                node_sizes.append(600)
            else:
                node_colors.append('#F5A623')
                node_sizes.append(400)
        
        # Enhanced edge styling
        edge_colors = []
        edge_widths = []
        edge_alphas = []
        for link in links:
            util = link.current_load / max(link.capacity, 1)
            if util > 0.8:
                edge_colors.append('#FF4444')
                edge_alphas.append(1.0)
            elif util > 0.6:
                edge_colors.append('#FFB347')
                edge_alphas.append(0.8)
            else:
                edge_colors.append('#90EE90')
                edge_alphas.append(0.6)
            edge_widths.append(2 + 3 * util)
        
        # Draw network with enhanced styling
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes)
        edges = nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths, alpha=0.6)
        labels = nx.draw_networkx_labels(G, pos, font_size=8, font_color='white')
        
        # Add node type legend
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', label='Router', markerfacecolor='#4A90E2', markersize=10),
            plt.Line2D([0], [0], marker='o', color='w', label='Switch', markerfacecolor='#50E3C2', markersize=10),
            plt.Line2D([0], [0], marker='o', color='w', label='Host', markerfacecolor='#F5A623', markersize=10)
        ]
        ax1.legend(handles=legend_elements, loc='upper right', facecolor='#2F2F2F', edgecolor='none')
        ax1.set_title("Network Topology & Link States", color='white', pad=20)
        ax1.set_facecolor('#1C1C1C')
        
        # 2. QoS Performance Chart (Enhanced)
        ax2 = fig.add_subplot(gs[0:2, 2])
        qos_data = {'High\nPriority': [], 'Medium\nPriority': [], 'Low\nPriority': []}
        drop_data = {'High\nPriority': [], 'Medium\nPriority': [], 'Low\nPriority': []}
        
        for flow in valid_flows:  # Use valid_flows instead of flow_summaries
            delivered = flow.get('delivered_packets', 0)
            dropped = flow.get('dropped_packets', 0)
            total_packets = delivered + dropped
            
            if total_packets > 0:
                delivered_ratio = (delivered / total_packets) * 100
                dropped_ratio = (dropped / total_packets) * 100
            else:
                delivered_ratio = 0
                dropped_ratio = 0
            
            qos_class = flow.get('qos_class', 'Low Priority')
            if qos_class.lower() in ['voice', 'video']:
                qos_data['High\nPriority'].append(delivered_ratio)
                drop_data['High\nPriority'].append(dropped_ratio)
            elif qos_class.lower() == 'file transfer':
                qos_data['Medium\nPriority'].append(delivered_ratio)
                drop_data['Medium\nPriority'].append(dropped_ratio)
            else:
                qos_data['Low\nPriority'].append(delivered_ratio)
                drop_data['Low\nPriority'].append(dropped_ratio)
        
        x = np.arange(len(qos_data))
        width = 0.35
        
        delivered_means = [np.mean(v) if v else 0 for v in qos_data.values()]
        dropped_means = [np.mean(v) if v else 0 for v in drop_data.values()]
        
        ax2.bar(x - width/2, delivered_means, width, label='Delivered', color='#4CAF50', alpha=0.7)
        ax2.bar(x + width/2, dropped_means, width, label='Dropped', color='#FF5252', alpha=0.7)
        
        ax2.set_xticks(x)
        ax2.set_xticklabels(qos_data.keys(), color='white')
        ax2.set_ylabel('Percentage (%)', color='white')
        ax2.set_title('QoS Performance Analysis', color='white', pad=20)
        ax2.grid(True, alpha=0.2)
        ax2.set_facecolor('#1C1C1C')
        ax2.tick_params(colors='white')
        ax2.legend(facecolor='#2F2F2F', edgecolor='none', loc='upper right')
        
        # 3. Link Health Distribution (Enhanced)
        ax3 = fig.add_subplot(gs[2, 0])
        health_scores = [h['health_score'] for h in health_metrics]
        bins = np.linspace(0, 100, 11)
        
        n, bins, patches = ax3.hist(health_scores, bins=bins, edgecolor='white', alpha=0.7)
        
        for i in range(len(patches)):
            if bins[i] >= 90:
                patches[i].set_facecolor('#4CAF50')
            elif bins[i] >= 70:
                patches[i].set_facecolor('#FFA726')
            else:
                patches[i].set_facecolor('#FF5252')
        
        ax3.set_title('Link Health Distribution', color='white', pad=20)
        ax3.set_xlabel('Health Score (%)', color='white')
        ax3.set_ylabel('Number of Links', color='white')
        ax3.set_facecolor('#1C1C1C')
        ax3.tick_params(colors='white')
        ax3.grid(True, alpha=0.2)
        
        # 4. Network Load Heatmap (Enhanced)
        ax4 = fig.add_subplot(gs[2, 1:])
        load_data = []
        load_labels = []
        
        for link in links:
            load = (link.current_load / max(link.capacity, 1)) * 100
            load_data.append(load)
            load_labels.append(f"{link.node_a}-{link.node_b}")
        
        im = ax4.imshow([load_data], aspect='auto', cmap='RdYlGn_r')
        ax4.set_xticks(range(len(load_labels)))
        ax4.set_xticklabels(load_labels, rotation=45, ha='right', color='white')
        ax4.set_yticks([])
        ax4.set_title('Link Load Heatmap', color='white', pad=20)
        
        cbar = plt.colorbar(im, ax=ax4)
        cbar.ax.set_ylabel('Link Load (%)', color='white')
        cbar.ax.tick_params(colors='white')
        ax4.set_facecolor('#1C1C1C')
        
        plt.tight_layout()
        fig.subplots_adjust(top=0.92)
        
        fig.text(0.99, 0.01, f'Generated: {time.strftime("%Y-%m-%d %H:%M:%S")}',
                ha='right', va='bottom', color='#888888', fontsize=8)
        
        return fig