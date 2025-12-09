# Updated telecom/simulator.py

import asyncio
import random
import sys
import time
from telecom.network import Network
from telecom.visualizer import Visualizer
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from telecom.models import Packet
from collections import defaultdict, deque
from typing import List, Dict, Tuple
from dataclasses import dataclass, field

DEFAULT_TTL = 10
TCP_RETRY_DELAY = 0.2  # seconds

class Simulator:
    def __init__(self, network: Network, qos=None, routing=None):
        self.network = network
        self.flows = []
        self._active_tasks = []
        self._cleanup_lock = asyncio.Lock()
        self._last_paths = {}  # Store the last successful path for each flow
        
        # ADDED for demo.py compatibility
        self.qos = qos
        # If no routing object provided, create a reasonable default
        if routing is None:
            try:
                from telecom.advanced_routing import AdvancedRouting
                self.routing = AdvancedRouting(self.network)
            except Exception:
                # fallback to None; callers should handle missing routing
                self.routing = None
        else:
            self.routing = routing
        self.flow_history = []
        self.flow_animation_steps = []
        self.link_metrics = defaultdict(lambda: {'packets_sent': 0, 'packets_dropped': 0})
        self.simulation_time = 0.0
        # Retransmission tracking per flow
        from collections import defaultdict as _dd
        self.retransmissions = _dd(int)
        # Recent metrics history for plotting (timestamped)
        self._metrics_history = deque(maxlen=1000)

    # Pretty-print helpers for terminal output
    def _format_row(self, cols, widths):
        return "│ " + " │ ".join(str(cols[i]).ljust(widths[i]) for i in range(len(cols))) + " │"

    def _print_table(self, headers, rows, title: str = None):
        # determine column widths
        widths = [max(len(str(h)), max((len(str(r[i])) for r in rows), default=0)) for i, h in enumerate(headers)]
        if title:
            print(f"\n{title}", flush=True)
        # top border
        print("┌" + "┬".join("─" * (w + 2) for w in widths) + "┐", flush=True)
        # header
        print("│ " + " │ ".join(headers[i].center(widths[i]) for i in range(len(headers))) + " │", flush=True)
        # separator
        print("├" + "┼".join("─" * (w + 2) for w in widths) + "┤", flush=True)
        # rows
        for r in rows:
            print(self._format_row([str(x) for x in r], widths), flush=True)
        # bottom border
        print("└" + "┴".join("─" * (w + 2) for w in widths) + "┘", flush=True)

    def add_flow(self, src: str, dst: str, count: int, qos: int = 0, transport: str = "TCP",
                 flow_id: str = None, app_type: str = None, duration: float = None, ttl: int = DEFAULT_TTL) -> None:
        if not isinstance(src, str) or not isinstance(dst, str):
            raise ValueError("Source and destination must be strings")
        if not isinstance(count, int) or count <= 0:
            raise ValueError("Packet count must be a positive integer")
        if not isinstance(qos, int) or qos < 0 or qos > 2:
            raise ValueError("QoS must be 0 (best effort), 1 (medium), or 2 (high)")
        if not isinstance(ttl, int) or ttl <= 0:
            raise ValueError("TTL must be a positive integer")
        transport = transport.upper()
        if transport not in ["TCP", "UDP"]:
            raise ValueError("Transport must be 'TCP' or 'UDP'")

        nodes = {n.node_id for n in self.network.get_nodes()}
        if src not in nodes:
            raise ValueError(f"Source node '{src}' does not exist")
        if dst not in nodes:
            raise ValueError(f"Destination node '{dst}' does not exist")

        self.flows.append({
            "src": src,
            "dst": dst,
            "count": count,
            "qos": qos,
            "transport": transport,
            "flow_id": flow_id or f"{src}->{dst}-{random.randint(1000,9999)}",
            "app_type": app_type or "Generic",
            "duration": duration,
            "ttl": ttl
        })

    def get_last_path(self, flow_id: str) -> list:
        """Get the last successful path used by a flow"""
        if flow_id not in self.network._flow_stats:
            return []
        
        successful_packets = [
            p for p in self.network._flow_stats[flow_id]
            if p["status"] == "DELIVERED" and "path" in p
        ]
        
        if not successful_packets:
            return []
            
        return successful_packets[-1]["path"]

    async def run_async(self, speed=0.1):
        self.network.reset_semaphores()
        self.network._flow_stats = {}
        async with self._cleanup_lock:
            for task in self._active_tasks:
                if not task.done():
                    task.cancel()
            self._active_tasks.clear()

            packet_tasks = []
            for flow in self.flows:
                # Use the advanced routing module to find a path for the flow.
                path = None
                if self.routing:
                    try:
                        path = self.routing.find_path(flow["src"], flow["dst"], qos_class=flow.get("app_type"))
                    except Exception:
                        path = None
                # Fall back to network shortest path
                if not path:
                    path, _ = self.network.compute_shortest(flow["src"], flow["dst"]) or (None, None)

                if not path:
                    print(f"❌ No path found for flow {flow['flow_id']} from {flow['src']} to {flow['dst']}.")
                    continue

                for i in range(flow["count"]):
                    # Create Packet using telecom.models.Packet signature
                    pkt = Packet(
                        src=flow["src"],
                        dst=flow["dst"],
                        qos=flow["qos"],
                        transport=flow["transport"],
                        flow_id=flow["flow_id"],
                        retry_count=0,
                        ttl=flow.get("ttl", DEFAULT_TTL),
                        path=path,
                        app_type=flow.get("app_type", "Generic")
                    )
                    packet_tasks.append(pkt)
            random.shuffle(packet_tasks)

            tasks = []
            for pkt in packet_tasks:
                task = asyncio.create_task(
                    self.network.send_single_packet_async(pkt)
                )
                tasks.append(task)
                self._active_tasks.append(task)

        results = await asyncio.gather(*tasks)
        
        self.flow_animation_steps = []
        self.flow_history = []
        
        for pkt, r in zip(packet_tasks, results):
            if r is not None and r[0] is not None:
                # Simulate RED-like behavior: force drop for low-QoS (0) on heavily loaded links
                forced_drop = False
                if pkt.qos == 0 and r[5]:
                    # check last link utilization via DB
                    try:
                        last_link = r[5][-1]
                        a, b = last_link.split('-')
                        lk = self.network.db.get_link(a, b) or {}
                        if lk and float(lk.get('current_load', 0)) / max(1.0, float(lk.get('capacity', 1))) > 0.85:
                            # Force a drop for best-effort traffic to demonstrate congestion
                            forced_drop = True
                    except Exception:
                        forced_drop = False

                status = r[1]
                reason = r[2]
                if forced_drop:
                    status = 'DROPPED'
                    reason = f'FORCED CONGESTION DROP on {r[5][-1]}'

                packet_result = {
                    "path": r[0],
                    "status": status,
                    "reason": reason,
                    "latency": float(r[3] or 0.0),
                    "jitter": float(r[4] or 0.0),
                    "used_links": r[5] or [],
                    "qos": int(pkt.qos),
                    "transport": pkt.transport,
                    "flow_id": pkt.flow_id,
                    'app_type': pkt.app_type or 'Generic'
                }
                # Record retransmissions observed on the Packet object (network may have incremented pkt.retry_count)
                retrans = int(getattr(pkt, 'retry_count', 0) or 0)
                packet_result['retransmissions'] = retrans
                if retrans:
                    self.retransmissions[pkt.flow_id] += retrans

                if pkt.flow_id not in self.network._flow_stats:
                    self.network._flow_stats[pkt.flow_id] = []
                self.network._flow_stats[pkt.flow_id].append(packet_result)

                # Persist packet log but tolerate DB failures
                try:
                    if hasattr(self.network, 'db') and hasattr(self.network.db, 'log_packet'):
                        self.network.db.log_packet(packet_result)
                except Exception:
                    pass

                self.flow_animation_steps.append({
                    "path": r[0],
                    "status": packet_result['status'],
                    "qos": int(pkt.qos),
                    "flow_id": pkt.flow_id,
                    "timestamp": time.time()
                })

                if packet_result['status'] == 'DELIVERED':
                    self._last_paths[pkt.flow_id] = r[0]

        # Debug: print a sample of flow stats to help trace missing stats
        try:
            stats = self.network._flow_stats or {}
            if stats:
                rows = []
                for fid, pkts in stats.items():
                    delivered = sum(1 for p in pkts if p.get('status') == 'DELIVERED')
                    dropped = sum(1 for p in pkts if p.get('status') == 'DROPPED')
                    avg_latency = (sum(p.get('latency', 0.0) for p in pkts if p.get('status') == 'DELIVERED') / delivered) if delivered else 0.0
                    retrans = int(self.retransmissions.get(fid, 0))
                    rows.append([fid, delivered, dropped, f"{avg_latency:.2f}ms", retrans])
                # Sort rows by dropped desc then delivered desc
                rows.sort(key=lambda x: (-x[2], -x[1]))
                self._print_table(['Flow ID', 'Delivered', 'Dropped', 'Avg Latency', 'Retrans'], rows, title='DEBUG: flow_stats summary')
            else:
                print('DEBUG: no flow stats collected', flush=True)
        except Exception:
            pass

        # Log each flow individually
        for flow in self.flows:
            flow_packets = self.network._flow_stats.get(flow["flow_id"], [])
            delivered = sum(1 for p in flow_packets if p["status"] == "DELIVERED")
            dropped = sum(1 for p in flow_packets if p["status"] == "DROPPED")
            avg_latency = (sum(p["latency"] for p in flow_packets if p["status"] == "DELIVERED") / max(1, delivered)) if delivered else 0.0
            jitter = sum(random.uniform(0, 0.5) for _ in range(delivered)) / max(1, delivered) if delivered else 0.0

            # Store summary in history for the dashboard
            self.flow_history.append({
                'flow_id': flow['flow_id'],
                'delivered_packets': delivered,
                'dropped_packets': dropped,
                'avg_latency': avg_latency,
                'app_type': flow.get('app_type', 'Generic'),
                'qos_class': {0: 'Best-Effort', 1: 'Video', 2: 'VoIP'}.get(flow.get('qos', 0), 'Best-Effort'),
                'retransmissions': int(self.retransmissions.get(flow['flow_id'], 0))
            })

            # Assuming db.log_flow exists
            if hasattr(self.network, 'db'):
                try:
                    self.network.db.log_flow(
                        flow_id=flow["flow_id"],
                        src=flow["src"],
                        dst=flow["dst"],
                        count=flow["count"],
                        delivered=delivered,
                        dropped=dropped,
                        avg_latency=avg_latency,
                        jitter=jitter,
                        app_type=flow.get('app_type', 'Generic'),
                        transport=flow.get('transport', 'TCP')
                    )
                except Exception:
                    pass

        # Capture a snapshot of network metrics for trend plotting
        try:
            m = (self.network.metrics() or {})
            snap = {
                't': time.time(),
                'total': int(m.get('total_packets', 0) or 0),
                'delivered': int(m.get('delivered', 0) or 0),
                'dropped': int(m.get('dropped', 0) or 0),
                'avg_latency': float(m.get('avg_latency', 0.0) or 0.0)
            }
            self._metrics_history.append(snap)
        except Exception:
            pass

        return results

    async def run(self, speed=0.1):
        """Run the simulation with the given speed."""
        return await self.run_async(speed=speed)

    def show_network(self):
        self.network.show_network()

    def show_network_health(self):
        nodes = self.network.get_nodes()
        links = self.network.get_links()
        health_metrics = self.network.get_link_health_metrics()
        Visualizer.draw_network_health(nodes, links, health_metrics)
        # Block until user closes the health window for presentation
        plt.show(block=True)

    def show_performance_dashboard(self):
        nodes = self.network.get_nodes()
        links = self.network.get_links()
        metrics = self.network.metrics()
        health_metrics = self.network.get_link_health_metrics()
        fig = Visualizer.create_performance_dashboard(nodes, links, self.get_flow_summaries(), health_metrics)
        # Block so presenter can explain the dashboard
        plt.show(block=True)
        return fig

    async def poll_metrics_async(self, interval=1.0, duration=10.0):
        xs = []
        lat = []
        loss = []
        remaining = duration
        while remaining > 0:
            m = self.network.metrics()
            xs.append(len(xs))
            lat.append(m.get('avg_latency', 0.0))
            total = m.get('total_packets', 0) or 0
            dropped = m.get('dropped', 0) or 0
            loss.append((dropped / total * 100.0) if total else 0.0)
            await asyncio.sleep(interval)
            remaining -= interval
        return xs, lat, loss

    async def _failure_generator_loop(self, node_mtbf=60.0, link_mtbf=45.0, mttr=15.0):
        try:
            while True:
                try:
                    nodes = [n.node_id for n in self.network.get_nodes()]
                    links = [(l.node_a, l.node_b) for l in self.network.get_links()]
                except Exception:
                    await asyncio.sleep(1.0)
                    continue
                if random.random() < 0.5 and nodes:
                    target = random.choice(nodes)
                    await asyncio.sleep(random.expovariate(1.0 / max(1e-3, node_mtbf)))
                    try:
                        self.network.fail_node(target)
                        await asyncio.sleep(mttr)
                        self.network.recover_node(target)
                    except Exception:
                        await asyncio.sleep(1.0)
                elif links:
                    a, b = random.choice(links)
                    await asyncio.sleep(random.expovariate(1.0 / max(1e-3, link_mtbf)))
                    try:
                        self.network.fail_link(a, b)
                        await asyncio.sleep(mttr)
                        self.network.recover_link(a, b)
                    except Exception:
                        await asyncio.sleep(1.0)
        except asyncio.CancelledError:
            return

    def start_failure_generator(self, node_mtbf=60.0, link_mtbf=45.0, mttr=15.0):
        if hasattr(self, '_failure_task') and self._failure_task and not self._failure_task.done():
            return self._failure_task
        self._failure_task = asyncio.create_task(self._failure_generator_loop(node_mtbf, link_mtbf, mttr))
        return self._failure_task

    async def stop_failure_generator(self):
        if hasattr(self, '_failure_task') and self._failure_task and not self._failure_task.done():
            self._failure_task.cancel()
            try:
                await self._failure_task
            except asyncio.CancelledError:
                pass
            self._failure_task = None

    async def plot_time_series_metrics(self, interval=1.0, duration=10.0):
        import datetime
        import matplotlib.dates as mdates

        # Prefer using collected metrics history if available
        if self._metrics_history:
            times = [datetime.datetime.fromtimestamp(s['t']) for s in self._metrics_history]
            avg_lat = [s.get('avg_latency', 0.0) for s in self._metrics_history]
            loss = [ (s['dropped'] / s['total'] * 100.0) if s['total'] else 0.0 for s in self._metrics_history ]

            fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
            axes[0].plot(times, avg_lat, '-o', color='tab:blue', label='Avg Latency (ms)')
            axes[0].set_ylabel('Latency (ms)')
            axes[0].grid(True)
            axes[0].legend(loc='upper left')

            axes[1].plot(times, loss, '-o', color='tab:red', label='Packet Loss (%)')
            axes[1].set_ylabel('Loss %')
            axes[1].grid(True)
            axes[1].legend(loc='upper left')

            axes[1].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
            fig.autofmt_xdate()
            plt.tight_layout()
            plt.show(block=True)
            return fig

        # Fallback: poll live metrics if no history is available
        xs = []
        lat = []
        loss = []
        remaining = duration
        while remaining > 0:
            m = self.network.metrics()
            xs.append(len(xs))
            lat.append(m.get('avg_latency', 0.0))
            total = m.get('total_packets', 0) or 0
            dropped = m.get('dropped', 0) or 0
            loss.append((dropped / total * 100.0) if total else 0.0)
            await asyncio.sleep(interval)
            remaining -= interval

        fig, ax = plt.subplots(1, 2, figsize=(12, 4))
        ax[0].plot(xs, lat, marker='o')
        ax[0].set_title('Average Latency over Time')
        ax[0].set_xlabel('Sample')
        ax[0].set_ylabel('Latency (ms)')
        ax[0].grid(True)
        ax[1].plot(xs, loss, color='red', marker='x')
        ax[1].set_title('Packet Loss % over Time')
        ax[1].set_xlabel('Sample')
        ax[1].set_ylabel('Loss (%)')
        ax[1].grid(True)
        plt.tight_layout()
        plt.show(block=True)
        return fig

    def display_cli_dashboard(self, top_links: int = 8):
        """Print a compact CLI dashboard: top links by utilization and recent flow history."""
        # Links
        try:
            health = self.network.get_link_health_metrics() or []
            rows = []
            for h in sorted(health, key=lambda x: -float(x.get('utilization', 0) or 0))[:top_links]:
                lid = h.get('link_id') or f"{h.get('node_a', '')}-{h.get('node_b', '')}"
                rows.append([lid, f"{float(h.get('utilization',0)):5.1f}%", h.get('status', 'UNKNOWN')])
            if rows:
                self._print_table(['Link', 'Utilization', 'Status'], rows, title='Top Links by Utilization')
            else:
                print('No link health metrics available', flush=True)
        except Exception:
            print('Error retrieving link metrics', flush=True)

        # Flow history
        try:
            if self.flow_history:
                rows = []
                for f in self.flow_history:
                    rows.append([f.get('flow_id'), f.get('app_type', 'Generic'), f.get('delivered_packets',0), f.get('dropped_packets',0), f.get('avg_latency',0.0), f.get('retransmissions',0)])
                self._print_table(['Flow ID','App','Delivered','Dropped','Avg Latency','Retrans'], rows, title='Recent Flow History')
            else:
                print('No flow history available', flush=True)
        except Exception:
            print('Error retrieving flow history', flush=True)

    def generate_report(self, filename='network_report.pdf'):
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("Network Status Report", styles['Title']))
        metrics = self.network.metrics()
        health_metrics = self.network.get_link_health_metrics()

        summary_data = [
            ['Metric', 'Value'],
            ['Total Packets', metrics.get('total_packets', 0)],
            ['Delivered Packets', metrics.get('delivered', 0)],
            ['Dropped Packets', metrics.get('dropped', 0)],
            ['Average Latency', f"{metrics.get('avg_latency', 0):.2f}ms"]
        ]

        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(summary_table)

        elements.append(Paragraph("\nLink Health Status", styles['Heading1']))
        health_data = [['Link', 'Health Score', 'Utilization', 'Status']]
        for health in sorted(health_metrics, key=lambda x: x['health_score']):
            status = '🟢' if health['health_score'] >= 90 else '🟡' if health['health_score'] >= 70 else '🔴'
            health_data.append([
                health['link_id'],
                f"{health['health_score']}%",
                f"{health['utilization']:.1f}%",
                status
            ])

        health_table = Table(health_data)
        health_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(health_table)

        doc.build(elements)
        print(f"📄 Report generated: {filename}")

    def metrics(self):
        return self.network.metrics()

    def summarize_flows(self):
        """Display summary statistics for all flows."""
        stats = self.network.summarize_flow_stats()
        if not stats:
            print("No flow statistics available.", flush=True)
            return

        rows = []
        total_delivered = total_dropped = 0
        for flow_id, summary in stats.items():
            delivered = int(summary.get('delivered', 0))
            dropped = int(summary.get('dropped', 0))
            ratio = summary.get('delivery_ratio', 0.0)
            avg_latency = float(summary.get('avg_latency', 0.0))
            paths = summary.get('path_diversity', 0)
            transport = summary.get('transport', 'UNK')
            retrans = int(self.retransmissions.get(flow_id, 0))
            rows.append([flow_id, transport, delivered, dropped, f"{ratio:>5.1f}%", f"{avg_latency:>7.2f}ms", paths, retrans])
            total_delivered += delivered
            total_dropped += dropped

        # Sort flows by dropped desc then delivered
        rows.sort(key=lambda r: (-int(r[3]), -int(r[2])))
        self._print_table(['Flow ID', 'Type', 'Delivered', 'Dropped', 'Ratio', 'Latency', 'Paths', 'Retrans'], rows, title='📊 Flow Performance Summary')
        print(f"Total Delivered: {total_delivered}    Total Dropped: {total_dropped}", flush=True)

    def reset_flows(self):
        """Clear all flows and their statistics."""
        self.flows.clear()
        # Keep flow history for the dashboard but clear flow_stats used by analytics
        self.network._flow_stats.clear()
        self._last_paths.clear()
        self.flow_animation_steps.clear()

    async def cleanup(self):
        async with self._cleanup_lock:
            for task in self._active_tasks:
                if not task.done():
                    task.cancel()
            self._active_tasks.clear()
        plt.close('all')

    def reset(self):
        asyncio.run(self.cleanup())
        self.network.reset_database()
        self.flows = []

    def validate_network_state(self):
        """Validate the current network state"""
        if not self.network.get_nodes():
            raise ValueError("No nodes in network")
        if not self.network.get_links():
            raise ValueError("No links in network")
            
        # Nodes/links in models use node_id, node_a/node_b attributes
        node_ids = [n.node_id for n in self.network.get_nodes()]
        for node in self.network.get_nodes():
            if not any((getattr(link, 'node_a', None) == node.node_id) or (getattr(link, 'node_b', None) == node.node_id) for link in self.network.get_links()):
                raise ValueError(f"Node {node.node_id} is isolated")

        for link in self.network.get_links():
            a = getattr(link, 'node_a', None)
            b = getattr(link, 'node_b', None)
            if a not in node_ids or b not in node_ids:
                raise ValueError(f"Link {getattr(link, 'link_id', 'unknown')} references non-existent nodes")

        # routing_table is optional; don't fail if not present, but warn
        for node in self.network.get_nodes():
            if not getattr(node, 'routing_table', None):
                # Not fatal; just ensure system can compute routes via central Routing
                continue
                 
        return True

    def get_flow_summaries(self):
        """Returns a summary of all completed flows for the dashboard."""
        return self.flow_history

    def get_health_metrics(self):
        """Returns health metrics for the network for the dashboard."""
        return self.network.get_link_health_metrics()

    def log_flow_results(self, results: List[Tuple]):
        """Logs a summary of flow simulation results."""
        delivered_count = sum(1 for r in results if r[1] == "DELIVERED")
        dropped_count = sum(1 for r in results if r[1] == "DROPPED")
        
        delivered_latencies = [r[3] for r in results if r[1] == "DELIVERED"]
        avg_latency = sum(delivered_latencies) / max(1, len(delivered_latencies))

        print(f"\n✨ Flow Summary: Delivered={delivered_count}, Dropped={dropped_count}, Avg Latency={avg_latency:.2f}ms")
        if dropped_count > 0:
            print(f"❌ {dropped_count} packets were dropped.")
        print("-" * 30)