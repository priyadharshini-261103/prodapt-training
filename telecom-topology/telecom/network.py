# telecom/network.py
from telecom.mysql_storage import MySQLStorage
from telecom.models import Node, Link
from .routing import Router
import matplotlib.pyplot as plt

class Network:
    def __init__(self, db_password="root"):
        self.db = MySQLStorage(password=db_password)

    # -------------------------------
    # Node Management
    # -------------------------------
    def add_node(self, node_id, node_type="router"):
        try:
            self.db.execute(
                "INSERT INTO nodes (node_id, node_type, status) VALUES (%s, %s, 'UP')",
                (node_id, node_type.lower()), commit=True
            )
            print(f"✅ Node {node_id} ({node_type}) added.")
        except Exception as e:
            print(f"⚠️ Could not add node: {e}")

    def fail_node(self, node_id):
        self.db.execute("UPDATE nodes SET status='DOWN' WHERE node_id=%s", (node_id,), commit=True)
        self.db.execute(
        "UPDATE links SET status='DOWN' WHERE node_a=%s OR node_b=%s",
        (node_id, node_id), commit=True)
        print(f"⚠️ Node {node_id} marked as DOWN and its links also set to DOWN.")

    def recover_node(self, node_id):
        self.db.execute("UPDATE nodes SET status='UP' WHERE node_id=%s", (node_id,), commit=True)
        print(f"✅ Node {node_id} is back UP.")

    def get_nodes(self):
        rows = self.db.execute("SELECT * FROM nodes", fetch="all")
        return [Node(**row) for row in rows]

    # -------------------------------
    # Link Management
    # -------------------------------
    def delete_node(self, node_id):
        """Delete a node and all associated links."""
        # Delete links connected to this node
        self.db.execute(
            "DELETE FROM links WHERE node_a=%s OR node_b=%s",
            (node_id, node_id),
            commit=True
        )
        # Delete the node itself
        self.db.execute(
            "DELETE FROM nodes WHERE node_id=%s",
            (node_id,),
            commit=True
        )
        print(f"🗑️ Node {node_id} and all its links have been deleted.")

    def delete_link(self, node_a, node_b):
        """Delete a link between two nodes."""
        self.db.execute(
            "DELETE FROM links WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (node_a, node_b, node_b, node_a),
            commit=True
        )
        print(f"🗑️ Link {node_a} <-> {node_b} has been deleted.")
    def add_link(self, node_a, node_b, capacity, latency):
        self.db.execute(
            "INSERT INTO links (node_a, node_b, capacity, latency, current_load, status) VALUES (%s,%s,%s,%s,0,'UP')",
        (node_a, node_b, capacity, latency), commit=True
        )
        print(f"🔗 Link {node_a} <-> {node_b} added (cap={capacity}, lat={latency}).")

    def fail_link(self, node_a, node_b):
        self.db.execute(
            "UPDATE links SET status='DOWN' WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (node_a, node_b, node_b, node_a), commit=True
        )
        print(f"⚠️ Link {node_a} <-> {node_b} marked as DOWN.")

    def recover_link(self, node_a, node_b):
        self.db.execute(
            "UPDATE links SET status='UP' WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (node_a, node_b, node_b, node_a), commit=True
        )
        print(f"✅ Link between {node_a} and {node_b} is back UP.")

    def reset_loads(self):
        self.db.execute("UPDATE links SET current_load=0", commit=True)
        print("♻️ All link loads reset to 0.")

    def get_links(self):
        rows = self.db.execute("SELECT * FROM links", fetch="all")
        return [Link(**row) for row in rows]

    # -------------------------------
    # Routing
    # -------------------------------
    def find_path(self, src, dst, max_alternatives=3):
        """
        Find shortest path from src to dst ignoring load, and optionally show alternative paths.
        - max_alternatives: number of alternative paths to display if the shortest fails
        """
        # First, get the primary shortest path
        path, latency = self._compute_path(src, dst, ignore_load=True)
        if not path:
            print(f"❌ No path found from {src} to {dst} (maybe node/link DOWN)")
            return

        print(f"🔹 Shortest path from {src} to {dst}: {' -> '.join(path)} | latency={latency}")

        # Check if the primary path is currently usable
        path_ok = True
        failed_links = []
        for i in range(len(path)-1):
            link = self.db.get_link(path[i], path[i+1])
            if not link or link["status"] != "UP":
                path_ok = False
                failed_links.append(f"{path[i]}-{path[i+1]}")

        if path_ok:
            print("✅ This path is currently usable (all links UP).")
            return

        print(f"⚠️ Primary path has failed links: {', '.join(failed_links)}")

        # Show alternative paths avoiding failed links
        alternatives_found = 0
        exclude_links = set(failed_links)
        while alternatives_found < max_alternatives:
            alt_path, alt_latency = self._compute_path(src, dst, exclude_links=exclude_links, ignore_load=True)
            if not alt_path or alt_path == path:
                break
            print(f"🔄 Alternative path {alternatives_found+1}: {' -> '.join(alt_path)} | latency={alt_latency}")
            # Avoid reusing the same links in next iteration
            exclude_links.update({f"{alt_path[i]}-{alt_path[i+1]}" for i in range(len(alt_path)-1)})
            alternatives_found += 1

        if alternatives_found == 0:
            print("❌ No alternative paths available at the moment.")

    def _compute_path(self, src, dst, exclude_links=None, ignore_load=False):
        exclude_links = exclude_links or set()
        nodes_up = {n.node_id for n in self.get_nodes() if n.status=="UP"}
        if src not in nodes_up or dst not in nodes_up:
            return None, None

        graph = {}
        for l in self.get_links():
            link_key = f"{l.node_a}-{l.node_b}"
            if l.status=="UP" and l.node_a in nodes_up and l.node_b in nodes_up and link_key not in exclude_links:
                if ignore_load or l.current_load < l.capacity:
                    graph.setdefault(l.node_a, []).append((l.node_b, l.latency))
                    graph.setdefault(l.node_b, []).append((l.node_a, l.latency))

        path, latency = Router.dijkstra(graph, src, dst)
        if path is None:
            return None, None
        return path, latency

    # -------------------------------
    # Packet Simulation
    # -------------------------------
    def send_single_packet(self, src, dst, qos=0, visualize=True):
        packet_steps = []
        attempted = None
        rerouted = False
        failed_links = set()

        path, latency = self._compute_path(src, dst)
        if path is None:
            print(f"❌ No path from {src} to {dst}. Packet dropped.")

            # Determine affected links for the drop
            affected_links = []
            nodes = self.get_nodes()
            node_ids = {n.node_id for n in nodes}
            if src in node_ids:
                links = self.db.execute(
                    "SELECT node_a,node_b FROM links WHERE node_a=%s OR node_b=%s",
                    (src, src), fetch="all"
                )
                affected_links = [f"{l['node_a']}-{l['node_b']}" for l in links]
            else:
                affected_links = [f"{src}-{dst}"]

            self.db.log_packet(
                src, dst, qos, "DROPPED", "No path / Node DOWN", 0, None, affected_links
            )
            packet_steps.append(([src,dst],"DROPPED",affected_links))
            self._animate(packet_steps, visualize)
            return None, 0, "DROPPED", "No path / Node DOWN", attempted, rerouted, affected_links

        attempted = path[:]
        print(f"📌 Attempting path: {' -> '.join(path)} | latency={latency}")
        used_links = []
        i=0

        while i < len(path)-1:
            link_key = f"{path[i]}-{path[i+1]}"
            link = self.db.get_link(path[i], path[i+1])

            if not link or link["status"]!="UP" or link["current_load"]>=link["capacity"]:
                reason = "Link DOWN" if not link or link["status"]!="UP" else "Congestion"
                if link_key in failed_links:
                    print(f"⚠️ Already tried rerouting around {link_key}. Giving up.")
                    self.db.log_packet(src,dst,qos,"DROPPED",reason,0,path,[link_key])
                    packet_steps.append((path or [src,dst],"DROPPED",[link_key]))
                    self._animate(packet_steps, visualize)
                    return path,0,"DROPPED",reason,attempted,rerouted,[link_key]

                print(f"⚠️ Link {link_key} failed ({reason}). Trying reroute...")
                failed_links.add(link_key)

                new_path, new_latency = self._compute_path(path[i], dst, exclude_links=failed_links)
                if new_path and len(new_path)>1 and new_path != path[i:]:
                    rerouted = True
                    print(f"🔄 Rerouted via: {' -> '.join(new_path)} | extra latency={new_latency}")
                    path = path[:i+1]+new_path[1:]
                    latency += new_latency
                    packet_steps.append((path,"REROUTED",[link_key]))
                    continue
                else:
                    print(f"❌ No alternative path. Packet dropped at {link_key}")
                    self.db.log_packet(src,dst,qos,"DROPPED",reason,0,path,[link_key])
                    packet_steps.append((path or [src,dst],"DROPPED",[link_key]))
                    self._animate(packet_steps, visualize)
                    return path,0,"DROPPED",reason,attempted,rerouted,[link_key]

            self.db.bump_load_on_pair(path[i], path[i+1])
            used_links.append(link_key)
            i+=1

        print(f"✅ Delivered via: {' -> '.join(path)} | total latency={latency}")
        self.db.log_packet(src,dst,qos,"DELIVERED",None,latency,path,used_links)
        packet_steps.append((path,"DELIVERED",None))
        self._animate(packet_steps, visualize)
        return path, latency, "DELIVERED", None, attempted, rerouted, None

    def send_packets(self, src, dst, count=1, qos=0, visualize=True):
        delivered = 0
        dropped = 0
        total_latency = 0
        details = []

        for _ in range(count):
            path, latency, status, reason, *_ = self.send_single_packet(src,dst,qos,visualize)
            details.append((path, latency, status, reason))
            if status=="DELIVERED":
                delivered += 1
                total_latency += latency
            else:
                dropped += 1

        avg_latency = total_latency/delivered if delivered>0 else 0
        loss_ratio = (dropped/count)*100
        return {
            "sent": count,
            "delivered": delivered,
            "dropped": dropped,
            "loss_ratio": loss_ratio,
            "avg_latency": avg_latency,
            "details": details
        }

    # -------------------------------
    # Metrics
    # -------------------------------
    def metrics(self):
        m = self.db.get_metrics()
        delivered = m['delivered']
        dropped = m['dropped']
        total = m['total_packets']
        print("\n📊 Network Metrics:")
        print(f"  - Total packets: {total}")
        print(f"  - Delivered: {delivered}")
        print(f"  - Dropped: {dropped} ({(dropped/total*100) if total>0 else 0:.1f}%)")
        print("  - Link utilization:")
        for l in m['links']:
            load_percent = l['current_load']/l['capacity']*100 if l['capacity']>0 else 0
            print(f"    - {l['node_a']}<->{l['node_b']} | load={l['current_load']}/{l['capacity']} ({load_percent:.1f}%)")
        print()

    # -------------------------------
    # Visualization helpers
    # -------------------------------
    def get_topology(self):
        return self.get_nodes(), self.get_links()

    def reset_database(self):
        self.db.clear_database()

    def show_network(self):
        nodes = self.db.execute("SELECT * FROM nodes", fetch="all")
        links = self.db.execute("SELECT * FROM links", fetch="all")
        packets = self.db.execute("SELECT status, used_links FROM packets", fetch="all")

        print("\n🟢 Nodes:")
        for n in nodes:
            print(f"  - {n['node_id']} ({n['node_type']}) | Status: {n['status']}")

        print("\n🔗 Links:")
        for l in links:
            load_percent = (l['current_load'] / l['capacity'] * 100) if l['capacity']>0 else 0
            delivered_count = sum(
                1 for p in packets
                if p['status']=="DELIVERED" and p['used_links'] and f"{l['node_a']}-{l['node_b']}" in p['used_links']
            )
            dropped_count = sum(
                1 for p in packets
                if p['status']=="DROPPED" and p['used_links'] and f"{l['node_a']}-{l['node_b']}" in p['used_links']
            )
            print(f"  - {l['node_a']} <-> {l['node_b']} | Status: {l['status']} | "
                f"Capacity: {l['capacity']} | Load: {l['current_load']} ({load_percent:.1f}%) | "
                f"Latency: {l['latency']} | Packets: Delivered={delivered_count}, Dropped={dropped_count}")

        failures = self.db.execute("SELECT * FROM failures ORDER BY happened_at DESC LIMIT 5", fetch="all")
        if failures:
            print("\n⚠️ Recent Failures:")
            for f in failures:
                print(f"  - {f['entity_type']} {f['entity_id']} went {f['event']} at {f['happened_at']}")

    # -------------------------------
    # Animation
    # -------------------------------
    def _animate(self, steps, visualize=True):
        if not visualize:
            return
        try:
            from telecom.visualizer import Visualizer
            nodes, links = self.get_topology()
            plt.ion()
            fig = plt.gcf()
            Visualizer.animate_packet_flow(nodes, links, steps, fig=fig)
            plt.ioff()
            plt.show(block=False)
        except Exception as e:
            print(f"[WARN] Animation skipped: {e}")
