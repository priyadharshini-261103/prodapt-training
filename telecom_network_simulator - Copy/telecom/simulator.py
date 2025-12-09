# Updated telecom/simulator.py

import asyncio
import random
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
                path = self.routing.find_path(flow["src"], flow["dst"], qos_class=flow.get("app_type"))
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
                packet_result = {
                    "path": r[0],
                    "status": r[1],
                    "reason": r[2],
                    "latency": r[3],
                    "jitter": r[4],
                    "used_links": r[5],
                    "qos": int(pkt.qos),
                    "transport": pkt.transport,
                    "flow_id": pkt.flow_id
                }
                
                if pkt.flow_id not in self.network._flow_stats:
                    self.network._flow_stats[pkt.flow_id] = []
                self.network._flow_stats[pkt.flow_id].append(packet_result)
                
                self.flow_animation_steps.append({
                    "path": r[0],
                    "status": r[1],
                    "qos": int(pkt.qos),
                    "flow_id": pkt.flow_id,
                    "timestamp": time.time()
                })
                
                if r[1] == 'DELIVERED':
                    self._last_paths[pkt.flow_id] = r[0]

        # Log each flow individually
        for flow in self.flows:
            flow_packets = self.network._flow_stats.get(flow["flow_id"], [])
            delivered = sum(1 for p in flow_packets if p["status"] == "DELIVERED")
            dropped = sum(1 for p in flow_packets if p["status"] == "DROPPED")
            avg_latency = sum(p["latency"] for p in flow_packets if p["status"] == "DELIVERED") / max(1, delivered)
            jitter = sum(random.uniform(0, 0.5) for _ in range(delivered)) / max(1, delivered)

            # Store summary in history for the dashboard
            self.flow_history.append({
                'flow_id': flow['flow_id'],
                'delivered_packets': delivered,
                'dropped_packets': dropped,
                'avg_latency': avg_latency
            })
            
            # Assuming db.log_flow exists
            if hasattr(self.network, 'db'):
                self.network.db.log_flow(
                    flow_id=flow["flow_id"],
                    src=flow["src"],
                    dst=flow["dst"],
                    count=flow["count"],
                    delivered=delivered,
                    dropped=dropped,
                    avg_latency=avg_latency,
                    jitter=jitter,
                    app_type=flow["app_type"],
                    transport=flow["transport"]
                )
            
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
        plt.show()

    def show_performance_dashboard(self):
        nodes = self.network.get_nodes()
        links = self.network.get_links()
        metrics = self.network.metrics()
        health_metrics = self.network.get_link_health_metrics()
        fig = Visualizer.create_performance_dashboard(nodes, links, metrics, health_metrics)
        plt.show()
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
        xs, lat, loss = await self.poll_metrics_async(interval=interval, duration=duration)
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
        plt.show()
        return fig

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
            print("No flow statistics available.")
            return

        print("\n📊 Flow Performance Summary:")
        print("-" * 80)
        print(f"{'Flow ID':<20} {'Type':<8} {'Delivered':<10} {'Dropped':<10} {'Ratio':<10} {'Latency':<10} {'Paths':<10}")
        print("-" * 80)

        for flow_id, summary in stats.items():
            print(f"{flow_id:<20} "
                  f"{summary['transport']:<8} "
                  f"{summary['delivered']:<10} "
                  f"{summary['dropped']:<10} "
                  f"{summary['delivery_ratio']:>6.1f}% "
                  f"{summary['avg_latency']:>8.2f}ms "
                  f"{summary['path_diversity']:<10}")
        print("-" * 80)

    def reset_flows(self):
        """Clear all flows and their statistics."""
        self.flows.clear()
        self.network._flow_stats.clear()
        self._last_paths.clear()
        self.flow_history.clear()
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
            
        for node in self.network.get_nodes():
            if not any(link.src == node.node_id or link.dst == node.node_id for link in self.network.get_links()):
                raise ValueError(f"Node {node.node_id} is isolated")
                
        for link in self.network.get_links():
            if link.src not in [n.node_id for n in self.network.get_nodes()] or link.dst not in [n.node_id for n in self.network.get_nodes()]:
                raise ValueError(f"Link {link.node_id} references non-existent nodes")
                
        for node in self.network.get_nodes():
            if not node.routing_table:
                raise ValueError(f"Node {node.node_id} has no routing table")
                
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