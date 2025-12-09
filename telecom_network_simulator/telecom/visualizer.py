import asyncio
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Patch
import random

class Visualizer:
    @staticmethod
    def draw_topology(nodes, links, pos=None, highlight_path=None, highlight_edge=None, drop_links=None, ax=None, show=True):
        G = nx.Graph()
        for n in nodes:
            G.add_node(n.node_id, type=n.node_type, status=n.status)
        for l in links:
            G.add_edge(l.node_a, l.node_b,
                       capacity=l.capacity,
                       latency=l.latency,
                       load=l.current_load,
                       status=l.status)

        if pos is None:
            pos = nx.spring_layout(G, seed=42)

        node_colors = ["green" if G.nodes[n]["status"] == "UP" else "red" for n in G.nodes]

        path_edges = []
        if highlight_path:
            path_edges = [(highlight_path[i], highlight_path[i + 1]) for i in range(len(highlight_path) - 1)]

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
            elif G[u][v]["status"] == "DOWN":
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
            plt.pause(0.001)

        return pos

    @staticmethod
    def _get_packet_style(qos, app_type):
        # Color scheme for different application types
        app_colors = {
            "VoIP": "#FF1744",     # Red for real-time voice
            "Video": "#2979FF",    # Blue for video streams
            "Bulk": "#00E676",     # Green for bulk data
            "Test": "#FF9100",     # Orange for test packets
            "Generic": "#757575"   # Gray for generic packets
        }
        
        # Marker styles for different QoS levels
        qos_markers = {
            2: "o",  # Circle for high priority
            1: "s",  # Square for medium priority
            0: "^"   # Triangle for low priority
        }
        
        # Size based on QoS
        size = {
            2: 150,  # Larger for high priority
            1: 100,  # Medium for normal priority
            0: 75    # Smaller for low priority
        }
        
        return {
            "color": app_colors.get(app_type, app_colors["Generic"]),
            "marker": qos_markers.get(qos, "o"),
            "size": size.get(qos, 100),
            "alpha": 0.8
        }

    @staticmethod
    async def animate_flows(nodes, links, flow_steps, speed=0.1, drop_links=None):
        plt.ion()
        # Create a figure with two subplots: network on left, queues on right
        fig = plt.figure(figsize=(15, 8))
        gs = fig.add_gridspec(1, 2, width_ratios=[2, 1])
        ax_network = fig.add_subplot(gs[0])  # Network visualization
        ax_queues = fig.add_subplot(gs[1])   # Queue visualization
        
        # Configure queue visualization
        ax_queues.set_title("Packet Scheduling Queues")
        ax_queues.set_xlim(-1, 1)
        ax_queues.set_ylim(0, 10)
        ax_queues.set_xticks([])
        
        # Queue positions for different QoS levels
        queue_positions = {
            2: -0.6,  # High priority (VoIP)
            1: 0,     # Medium priority (Video)
            0: 0.6    # Low priority (Bulk)
        }
        
        # Create legend elements
        legend_elements = [
            Patch(facecolor="#FF1744", label="VoIP (High QoS)"),
            Patch(facecolor="#2979FF", label="Video (Med QoS)"),
            Patch(facecolor="#00E676", label="Bulk (Low QoS)")
        ]
        ax_network.legend(handles=legend_elements, loc='upper right')

        # Initialize network graph
        G = nx.Graph()
        for n in nodes:
            G.add_node(n.node_id, status=n.status)
        for l in links:
            G.add_edge(l.node_a, l.node_b)

        pos = nx.spring_layout(G, seed=42)

        # Draw initial network state
        for l in links:
            pos_a = pos[l.node_a]
            pos_b = pos[l.node_b]
            width = l.capacity / 5  # Normalize link width
            ax_network.plot([pos_a[0], pos_b[0]], [pos_a[1], pos_b[1]],
                          'gray', zorder=1, alpha=0.5, linewidth=width)

        # Draw nodes
        for n in nodes:
            position = pos[n.node_id]
            if n.status == 'UP':
                color = '#4CAF50' if 'R' in n.node_id else '#2196F3'
                alpha = 1.0
            else:
                color = '#F44336'
                alpha = 0.7
            
            ax_network.scatter(position[0], position[1], s=700, c='white',
                             zorder=2, edgecolor='gray')
            ax_network.scatter(position[0], position[1], s=500, c=color,
                             zorder=3, edgecolor='white', alpha=alpha)
            ax_network.text(position[0], position[1], n.node_id,
                          ha='center', va='center', color='white',
                          fontweight='bold', zorder=4)

        # Draw failed links
        if drop_links:
            for d in drop_links:
                a, b = d.split("-")
                if a in pos and b in pos:
                    pos_a = pos[a]
                    pos_b = pos[b]
                    ax_network.plot([pos_a[0], pos_b[0]], [pos_a[1], pos_b[1]],
                                  'red', zorder=1, alpha=0.7, linewidth=3, 
                                  linestyle='--')

        # Initialize packet queues for visualization
        queues = {
            2: [],  # High priority queue
            1: [],  # Medium priority queue
            0: []   # Low priority queue
        }
        dots = []  # Active packets in network
        
        # Queue labels
        ax_queues.text(-0.6, 9.5, "High Priority (VoIP)", ha='center')
        ax_queues.text(0, 9.5, "Medium Priority (Video)", ha='center')
        ax_queues.text(0.6, 9.5, "Low Priority (Bulk)", ha='center')

        for step in flow_steps:
            path = step["path"]
            if len(path) < 2:
                continue

            qos = step.get("qos", 0)
            app_type = step.get("app_type", "Generic")
            
            # Get packet style
            style = Visualizer._get_packet_style(qos, app_type)
            
            # Update queue visualization
            queue_x = queue_positions[qos]
            queue_y = len(queues[qos])
            queues[qos].append({
                "color": style["color"],
                "marker": style["marker"],
                "size": style["size"]
            })
            
            # Update queue display
            ax_queues.clear()
            ax_queues.set_title("Packet Scheduling Queues")
            ax_queues.set_xlim(-1, 1)
            ax_queues.set_ylim(0, 10)
            ax_queues.set_xticks([])
            
            # Draw queues
            for priority, queue in queues.items():
                x = queue_positions[priority]
                for i, packet in enumerate(queue[-10:]):  # Show last 10 packets
                    ax_queues.scatter(x, i, c=packet["color"], 
                                    marker=packet["marker"],
                                    s=packet["size"])

            # Draw packets in network
            for i in range(len(path) - 1):
                node_a, node_b = path[i], path[i + 1]
                pos_a = pos[node_a]
                pos_b = pos[node_b]

                # Add some randomness to packet positions
                rand_offset = 0.1 * (random.random() - 0.5)
                x = pos_a[0] + (pos_b[0] - pos_a[0]) * 0.5 + rand_offset
                y = pos_a[1] + (pos_b[1] - pos_a[1]) * 0.5 + rand_offset

                if step["status"] == "DROPPED":
                    style["color"] = "#FF0000"
                    style["alpha"] = 0.5

                dot = ax_network.scatter(x, y, c=style["color"], 
                                       s=style["size"],
                                       marker=style["marker"], 
                                       alpha=style["alpha"],
                                       edgecolor='white', linewidth=1, 
                                       zorder=4)
                dots.append(dot)

            # Cleanup old packets
            while len(dots) > 30:
                old_dot = dots.pop(0)
                old_dot.remove()

            # Remove processed packet from queue
            if queues[qos]:
                queues[qos].pop(0)

            plt.draw()
            await asyncio.sleep(speed)

        # Final cleanup
        for dot in dots:
            dot.remove()
        plt.close(fig)

    @staticmethod
    def draw_network_health(nodes, links, health_metrics, ax=None):
        if ax is None:
            fig, ax = plt.subplots(figsize=(12, 8))

        G = nx.Graph()
        edge_health = {}

        for node in nodes:
            G.add_node(node.node_id, type=node.node_type, status=node.status)

        for link in links:
            link_id = f"{link.node_a}-{link.node_b}"
            health = next((h for h in health_metrics if h['link_id'] == link_id), None)
            if health:
                edge_health[link_id] = health
            G.add_edge(link.node_a, link.node_b,
                       capacity=link.capacity,
                       load=link.current_load,
                       health=health)

        pos = nx.spring_layout(G, seed=42)

        node_colors = ['green' if G.nodes[node]['status'] == 'UP' else 'red' for node in G.nodes()]
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=700)

        edge_colors = []
        edge_widths = []
        for (u, v) in G.edges():
            link_id = f"{u}-{v}"
            health = edge_health.get(link_id)
            if health:
                score = health['health_score']
                color = 'green' if score >= 90 else 'yellow' if score >= 70 else 'orange' if score >= 50 else 'red'
                width = 1 + 3 * (health['utilization'] / 100)
            else:
                color = 'gray'
                width = 1
            edge_colors.append(color)
            edge_widths.append(width)

        nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths)
        nx.draw_networkx_labels(G, pos)

        edge_labels = {}
        for (u, v) in G.edges():
            link_id = f"{u}-{v}"
            if link_id in edge_health:
                h = edge_health[link_id]
                edge_labels[(u, v)] = f"Health: {h['health_score']}%\nUtil: {h['utilization']}%"
        nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8)

        # Add legend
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
    def create_performance_dashboard(nodes, links, metrics, health_metrics):
        fig = plt.figure(figsize=(15, 10))
        gs = plt.GridSpec(2, 2, figure=fig)

        # Network topology with health
        ax1 = fig.add_subplot(gs[0, :])
        Visualizer.draw_network_health(nodes, links, health_metrics, ax=ax1)

        # Link utilization histogram
        ax2 = fig.add_subplot(gs[1, 0])
        utilizations = [h['utilization'] for h in health_metrics]
        ax2.hist(utilizations, bins=10, range=(0, 100), color='blue', alpha=0.7)
        ax2.set_title('Link Utilization Distribution')
        ax2.set_xlabel('Utilization %')
        ax2.set_ylabel('Number of Links')

        # Health scores scatter plot
        ax3 = fig.add_subplot(gs[1, 1])
        health_scores = [h['health_score'] for h in health_metrics]
        link_ids = [h['link_id'] for h in health_metrics]
        colors = ['green' if s >= 90 else 'yellow' if s >= 70
                  else 'orange' if s >= 50 else 'red' for s in health_scores]
        ax3.scatter(range(len(health_scores)), health_scores, c=colors)
        ax3.set_title('Link Health Scores')
        ax3.set_xlabel('Link Index')
        ax3.set_ylabel('Health Score')
        ax3.grid(True)

        plt.tight_layout()
        return fig