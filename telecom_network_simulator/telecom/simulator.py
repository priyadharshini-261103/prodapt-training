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

DEFAULT_TTL = 5
TCP_RETRY_DELAY = 0.2  # seconds
class Simulator:
    def __init__(self, network: Network):
        """
        Initialize the simulator with a network instance
        
        Args:
            network: Network instance to simulate on
        """
        self.network = network
        self.flows = []
        self._active_tasks = []
        self._cleanup_lock = asyncio.Lock()
        self._flow_semaphore = asyncio.Semaphore(100)  # Limit concurrent flows

    def add_flow(self, src: str, dst: str, count: int, qos: int = 0, transport: str = "TCP",
                 flow_id: str = None, app_type: str = None, duration: float = None) -> None:
        if not isinstance(src, str) or not isinstance(dst, str):
            raise ValueError("Source and destination must be strings")
        if not isinstance(count, int) or count <= 0:
            raise ValueError("Packet count must be a positive integer")
        if not isinstance(qos, int) or qos < 0 or qos > 2:
            raise ValueError("QoS must be 0 (best effort), 1 (medium), or 2 (high)")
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
            "duration": duration
        })

    async def run_async(self, speed=0.1):
        tasks = []
        try:
            self.network.reset_semaphores()
            async with self._cleanup_lock:
                for task in self._active_tasks:
                    if not task.done():
                        try:
                            task.cancel()
                            await task
                        except asyncio.CancelledError:
                            pass
                self._active_tasks.clear()

                packet_tasks = []
                
            # Process flows with QoS and application type differentiation
            chunk_size = 1000
            for flow in self.flows:
                flow_packets = []
                # Set packet size and TTL based on application type
                packet_size = {
                    "VoIP": 200,    # VoIP uses smaller packets
                    "Video": 1400,  # Video streams use larger packets
                    "Bulk": 1500,   # Bulk transfer uses max packet size
                    "Test": 512     # Test packets are medium sized
                }.get(flow["app_type"], 1500)

                # Set TTL based on application type
                packet_ttl = {
                    "VoIP": 3,      # VoIP needs quick delivery
                    "Video": 4,     # Video can take slightly longer path
                    "Bulk": DEFAULT_TTL,  # Bulk transfer can take any path
                    "Test": DEFAULT_TTL
                }.get(flow["app_type"], DEFAULT_TTL)

                for i in range(0, flow["count"], chunk_size):
                    batch_size = min(chunk_size, flow["count"] - i)
                    flow_packets.extend([
                        Packet(
                            src=flow["src"],
                            dst=flow["dst"],
                            qos=flow["qos"],
                            transport=flow["transport"],
                            flow_id=flow["flow_id"],
                            retry_count=0,
                            ttl=packet_ttl,
                            size=packet_size,
                            app_type=flow["app_type"]
                        ) for _ in range(batch_size)
                    ])
                packet_tasks.extend(flow_packets)

            # Shuffle packets for realistic simulation
            random.shuffle(packet_tasks)

            # Process packets with controlled concurrency
            async with asyncio.TaskGroup() as tg:
                for pkt in packet_tasks:
                    async with self._flow_semaphore:
                        task = tg.create_task(
                            self.network.send_single_packet_async(pkt)
                        )
                        tasks.append(task)
                        self._active_tasks.append(task)

            # Gather results
            results = await asyncio.gather(*tasks)

            # Process results
            animation_steps = []
            for r, pkt in zip(results, packet_tasks):
                if r[0] is not None:
                    # Add to animation steps
                    animation_steps.append({
                        "path": r[0],
                        "status": r[2],
                        "qos": pkt.qos,
                        "app_type": pkt.app_type,
                        "flow_id": pkt.flow_id,
                        "transport": pkt.transport
                    })
                    
                    # Update flow statistics
                    if pkt.flow_id not in self.network._flow_stats:
                        self.network._flow_stats[pkt.flow_id] = []
                    
                    # Process packet results with proper latency handling
                    latency = r[3] if len(r) > 3 and r[3] is not None else 0.0
                    self.network._flow_stats[pkt.flow_id].append({
                        "status": r[2],
                        "latency": latency,
                        "retry": pkt.retry_count,
                        "src": pkt.src,
                        "dst": pkt.dst,
                        "timestamp": time.time()  # Add timestamp for jitter calculation
                    })

            # Visualize network flows
            if animation_steps:
                nodes = self.network.get_nodes()
                links = self.network.get_links()
                failed_links = [f"{l.node_a}-{l.node_b}" for l in links if l.status != 'UP']
                await Visualizer.animate_flows(
                    nodes, links, animation_steps,
                    speed=speed,
                    drop_links=failed_links
                )

            # Log flow statistics
            for flow in self.flows:
                flow_packets = self.network._flow_stats.get(flow["flow_id"], [])
                delivered = sum(1 for p in flow_packets if p["status"] == "DELIVERED")
                dropped = sum(1 for p in flow_packets if p["status"] == "DROPPED")
                # Calculate average latency, handling None values
                latencies = [p["latency"] for p in flow_packets 
                           if p["status"] == "DELIVERED" and p["latency"] is not None]
                avg_latency = sum(latencies) / max(1, len(latencies)) if latencies else 0.0
                # Calculate real jitter based on packet timing
                delivered_packets = [p for p in flow_packets if p["status"] == "DELIVERED"]
                if len(delivered_packets) > 1:
                    # Calculate jitter as variance in inter-packet arrival times
                    packet_times = [p["timestamp"] for p in delivered_packets]
                    intervals = [j - i for i, j in zip(packet_times[:-1], packet_times[1:])]
                    if intervals:
                        avg_interval = sum(intervals) / len(intervals)
                        jitter = sum(abs(i - avg_interval) for i in intervals) / len(intervals)
                    else:
                        jitter = 0.0
                else:
                    jitter = 0.0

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

        except* asyncio.CancelledError:
            print("Simulation cancelled")
            await self.cleanup()
            raise
        except* Exception as e:
            print(f"Error during simulation: {str(e)}")
            await self.cleanup()
            raise

        return results

    def run(self, speed=0.1):
        return asyncio.run(self.run_async(speed=speed))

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
        Visualizer.create_performance_dashboard(nodes, links, metrics, health_metrics)
        plt.show()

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
        summaries = self.network.summarize_flow_stats()
        if not summaries:
            print("\n⚠️ No flow statistics available")
            return

        print("\n📊 Flow Performance Summary:")
        for flow_id, stats in summaries.items():
            flow_info = next((f for f in self.flows if f["flow_id"] == flow_id), None)
            app_type = flow_info["app_type"] if flow_info else "Unknown"
            transport = flow_info["transport"] if flow_info else "Unknown"
            
            print(f"\nFlow {flow_id} ({app_type} - {transport}):")
            print(f"  Source → Destination: {stats.get('src', 'N/A')} → {stats.get('dst', 'N/A')}")
            print(f"  Delivered: {stats['delivered']} packets")
            print(f"  Dropped: {stats['dropped']} packets")
            print(f"  Success Rate: {100 - stats['drop_rate']*100:.1f}%")
            print(f"  Performance Metrics:")
            print(f"    Avg Latency: {stats['avg_latency']:.2f}ms")
            print(f"    Min Latency: {stats['min_latency']:.2f}ms" if stats['min_latency'] is not None else "    Min Latency: N/A")
            print(f"    Max Latency: {stats['max_latency']:.2f}ms" if stats['max_latency'] is not None else "    Max Latency: N/A")
            
            retry_counts = [p.get("retry", 0) for p in self.network._flow_stats.get(flow_id, [])]
            avg_retries = sum(retry_counts) / max(1, len(retry_counts))
            max_retries = max(retry_counts) if retry_counts else 0
            
            if transport == "TCP":
                print(f"  TCP Retransmission Stats:")
                print(f"    Avg Retries: {avg_retries:.1f}")
                print(f"    Max Retries: {max_retries}")
                retried_packets = sum(1 for r in retry_counts if r > 0)
                print(f"    Retransmitted Packets: {retried_packets}")

            # Application-specific metrics
            if app_type == "VoIP":
                jitter = stats.get('jitter', 0)
                print(f"  VoIP Quality Metrics:")
                print(f"    Jitter: {jitter:.2f}ms")
                print(f"    MOS Score: {self._calculate_mos(stats['avg_latency'], jitter, stats['drop_rate']):.1f}/5.0")
            elif app_type == "Video":
                print(f"  Video Quality Metrics:")
                print(f"    Frame Loss: {stats['drop_rate']*100:.1f}%")
                print(f"    Estimated Quality: {self._estimate_video_quality(stats['drop_rate'], stats['avg_latency'])}")
            
    def _calculate_mos(self, latency, jitter, loss_rate):
        # Simplified E-model MOS calculation
        R = 93.2 - (0.024 * latency + 0.11 * (latency - 177.3) * int(latency - 177.3 > 0))
        R -= 30 * loss_rate
        R -= 0.03 * jitter
        R = max(0, min(100, R))
        if R < 0:
            return 1
        elif R > 100:
            return 4.5
        else:
            return 1 + 0.035 * R + R * (R - 60) * (100 - R) * 7e-6

    def _estimate_video_quality(self, loss_rate, latency):
        if loss_rate < 0.01 and latency < 100:
            return "Excellent"
        elif loss_rate < 0.05 and latency < 150:
            return "Good"
        elif loss_rate < 0.10 and latency < 200:
            return "Fair"
        else:
            return "Poor"

    async def cleanup(self):
        async with self._cleanup_lock:
            for task in self._active_tasks:
                if not task.done():
                    try:
                        task.cancel()
                        await task
                    except asyncio.CancelledError:
                        pass
            self._active_tasks.clear()
        
        # Ensure proper cleanup of matplotlib resources
        for fig in plt.get_fignums():
            plt.close(fig)
        plt.close('all')  # Backup closure
        import gc
        gc.collect()  # Force garbage collection

    def reset(self):
        asyncio.run(self.cleanup())
        self.flows = []  # Only clear flows, don't reset database
        plt.close('all')