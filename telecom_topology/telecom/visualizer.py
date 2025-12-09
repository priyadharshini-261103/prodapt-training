import matplotlib.pyplot as plt
import networkx as nx
import time

class Visualizer:
    @staticmethod
    def draw_topology(nodes, links, highlight_path=None, drop_links=None, ax=None,show=True, save_as=None):
        G = nx.Graph()
        for node in nodes:
            G.add_node(node.node_id, type=node.node_type, status=node.status)
        for link in links:
            G.add_edge(
                link.node_a,
                link.node_b,
                capacity=link.capacity,
                latency=link.latency,
                status=link.status,
                load=link.current_load
            )

        pos = nx.spring_layout(G, seed=42)
        node_colors = ["green" if G.nodes[n]["status"]=="UP" else "red" for n in G.nodes]

        path_edges = []
        if highlight_path:
            path_edges = [(highlight_path[i], highlight_path[i+1]) for i in range(len(highlight_path)-1)]

        drop_edges = set()
        if drop_links:
            for d in drop_links:
                a, b = d.split("-")
                drop_edges.add((a, b))
                drop_edges.add((b, a))

        edge_colors = []
        for u, v in G.edges():
            if (u,v) in drop_edges or (v,u) in drop_edges:
                edge_colors.append("orange")
            elif G[u][v]["status"]=="DOWN":
                edge_colors.append("red")
            elif (u,v) in path_edges or (v,u) in path_edges:
                edge_colors.append("blue")
            elif G[u][v]["load"] >= G[u][v]["capacity"]:
                edge_colors.append("orange")
            else:
                edge_colors.append("green")

        if ax is None:
            ax = plt.gca()
        ax.clear()
        nx.draw(
            G, pos, with_labels=True, ax=ax,
            node_color=node_colors, edge_color=edge_colors,
            node_size=1200, font_size=10, font_weight="bold", width=2
        )

        edge_labels = {(u,v): f"cap={d['capacity']},lat={d['latency']},load={d['load']}" 
                       for u,v,d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, ax=ax)
        ax.set_title("🌐 Telecom Network Topology")
        if save_as:
            plt.savefig(save_as)
        if show:
            plt.draw()
            plt.pause(0.5)

    @staticmethod
    def animate_packet_flow(nodes, links, paths, fig=None):
        if fig is None:
            fig = plt.figure()
        plt.ion()
        for i, (path, status, drop_links) in enumerate(paths, start=1):
            plt.clf() 
            if status == "DELIVERED":
                Visualizer.draw_topology(nodes, links, highlight_path=path, show=False)
            elif status == "REROUTED":
                Visualizer.draw_topology(nodes, links, highlight_path=path, drop_links=drop_links, show=False)
            elif status == "DROPPED":
                Visualizer.draw_topology(nodes, links, highlight_path=path, drop_links=drop_links, show=False)
            plt.pause(0.5)
        plt.draw()
