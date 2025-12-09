"""
Real-time network visualization and monitoring module.
"""
import time
from rich.live import Live
from rich.table import Table
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich import box
import threading
from datetime import datetime
from typing import Dict, List
from src.packet_simulator import Flow

class NetworkVisualizer:
    def __init__(self, topology_manager):
        self.topology = topology_manager
        self.console = Console()
        self.active = False
        self.visualization_thread = None
        self.update_interval = 0.5  # seconds

    def start(self):
        """Start the real-time visualization."""
        self.active = True
        self.visualization_thread = threading.Thread(target=self._visualization_loop)
        self.visualization_thread.start()

    def stop(self):
        """Stop the visualization."""
        self.active = False
        if self.visualization_thread:
            self.visualization_thread.join()

    def _visualization_loop(self):
        """Main visualization loop."""
        layout = self._create_layout()
        
        with Live(layout, refresh_per_second=2, screen=True) as live:
            while self.active:
                self._update_layout(layout)
                live.update(layout)
                time.sleep(self.update_interval)

    def _create_layout(self) -> Layout:
        """Create the initial layout structure."""
        layout = Layout(name="root")
        
        # Split the screen into top and bottom sections
        layout.split(
            Layout(name="top", ratio=2),
            Layout(name="bottom", ratio=3)
        )
        
        # Split the top section into network overview and active flows
        layout["top"].split_row(
            Layout(name="network_overview"),
            Layout(name="active_flows")
        )
        
        # Split the bottom section into links status and events
        layout["bottom"].split_row(
            Layout(name="links_status"),
            Layout(name="events")
        )
        
        return layout

    def _update_layout(self, layout: Layout):
        """Update all panels with current network information."""
        metrics = self.topology.get_network_metrics()
        
        # Update network overview
        layout["network_overview"].update(
            Panel(
                self._create_network_overview(metrics),
                title="Network Overview",
                border_style="blue",
                box=box.ROUNDED
            )
        )
        
        # Update active flows
        layout["active_flows"].update(
            Panel(
                self._create_active_flows_table(),
                title="Active Flows",
                border_style="green",
                box=box.ROUNDED
            )
        )
        
        # Update links status
        layout["links_status"].update(
            Panel(
                self._create_links_status_table(metrics),
                title="Link Status",
                border_style="yellow",
                box=box.ROUNDED
            )
        )
        
        # Update events panel
        layout["events"].update(
            Panel(
                self._create_events_log(),
                title="Network Events",
                border_style="red",
                box=box.ROUNDED
            )
        )

    def _create_network_overview(self, metrics: Dict) -> Text:
        """Create network overview text."""
        text = Text()
        text.append(f"Active Flows: {metrics['active_flows']}\n", style="bold green")
        text.append(f"Total Flows: {metrics['total_flows']}\n", style="blue")
        text.append(f"Total Dropped Packets: {metrics['dropped_packets']}\n", style="red")
        text.append(f"Network Throughput: {metrics['throughput']:.2f} Mbps\n", style="yellow")
        return text

    def _create_active_flows_table(self) -> Table:
        """Create table of active flows."""
        table = Table(show_header=True, header_style="bold")
        table.add_column("Flow ID", style="dim")
        table.add_column("Type", style="green")
        table.add_column("Progress", style="blue")
        table.add_column("Throughput", style="yellow")
        
        for flow in self.topology.flows.values():
            if flow.active:
                table.add_row(
                    flow.flow_id[:8],
                    flow.packet_type.name,
                    f"{flow.get_completion_percentage():.1f}%",
                    f"{flow.get_current_throughput():.2f} Mbps"
                )
        
        return table

    def _create_links_status_table(self, metrics: Dict) -> Table:
        """Create table of link status."""
        table = Table(show_header=True, header_style="bold")
        table.add_column("Link", style="dim")
        table.add_column("Utilization", style="green")
        table.add_column("Queuing Delay", style="yellow")
        table.add_column("Dropped Packets", style="red")
        
        for link_id, link_metrics in metrics['link_utilization'].items():
            table.add_row(
                link_id,
                f"{link_metrics['utilization']:.1f}%",
                f"{link_metrics['queuing_delay']*1000:.2f}ms",
                str(link_metrics['dropped_packets'])
            )
        
        return table

    def _create_events_log(self) -> Text:
        """Create event log text."""
        text = Text()
        # Add some sample events (you can replace this with actual event logging)
        current_time = datetime.now().strftime("%H:%M:%S")
        text.append(f"{current_time} ", style="dim")
        text.append("Network simulation running\n", style="green")
        
        # Add flow events
        for flow in self.topology.flows.values():
            if flow.active:
                text.append(f"{current_time} ", style="dim")
                text.append(f"Flow {flow.flow_id[:8]} - {flow.packet_type.name} - ", style="blue")
                text.append(f"Progress: {flow.get_completion_percentage():.1f}%\n", style="yellow")
        
        return text

    def generate_traffic_visualization(self, flow: 'Flow', path: List[str]):
        """Generate ASCII visualization of traffic flow."""
        text = Text()
        path_str = " -> ".join(
            self.topology.devices[device_id].hostname for device_id in path
        )
        text.append(f"Flow: {flow.flow_id[:8]}\n", style="bold blue")
        text.append(f"Path: {path_str}\n", style="yellow")
        text.append(f"Type: {flow.packet_type.name}\n", style="green")
        text.append(f"QoS: {flow.qos_level.name}\n", style="magenta")
        
        # Create ASCII animation frame
        frame = ""
        for i, device_id in enumerate(path):
            device = self.topology.devices[device_id]
            frame += f"[{device.hostname}]"
            if i < len(path) - 1:
                frame += "---->"
        
        text.append(frame + "\n", style="cyan")
        return text
