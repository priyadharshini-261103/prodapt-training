"""
Console-based network visualization using rich library.
"""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
from rich import box

class ConsoleVisualizer:
    def __init__(self):
        self.console = Console()

    def display_device_info(self, device):
        """Display detailed information about a network device."""
        panel = Panel(
            f"[bold blue]Device ID:[/] {device.device_id}\n"
            f"[bold blue]Hostname:[/] {device.hostname}\n"
            f"[bold blue]IP Address:[/] {device.ip_address}\n"
            f"[bold blue]Status:[/] {device.status}\n",
            title=f"[bold]{device.device_type}[/]",
            border_style="blue"
        )
        self.console.print(panel)

    def display_network_metrics(self, metrics):
        """Display network performance metrics in a table."""
        table = Table(title="Network Metrics", box=box.ROUNDED)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", justify="right", style="green")
        
        for metric, value in metrics.items():
            if isinstance(value, float):
                formatted_value = f"{value:.2f}"
            else:
                formatted_value = str(value)
            table.add_row(metric.replace('_', ' ').title(), formatted_value)
        
        self.console.print(table)

    def display_routing_table(self, routes):
        """Display routing table information."""
        table = Table(title="Routing Table", box=box.ROUNDED)
        table.add_column("Destination", style="cyan")
        table.add_column("Next Hop", style="green")
        table.add_column("Metric", justify="right")
        
        for route in routes:
            table.add_row(
                route['destination'],
                route['next_hop'],
                str(route['metric'])
            )
        
        self.console.print(table)

    def display_connections(self, connections):
        """Display network connections in a simple ASCII format."""
        table = Table(title="Network Connections", box=box.ROUNDED)
        table.add_column("Source", style="cyan")
        table.add_column("Link Type", style="yellow")
        table.add_column("Target", style="green")
        table.add_column("Status", style="blue")
        
        for conn in connections:
            table.add_row(
                conn['source'],
                conn['link_type'],
                conn['target'],
                conn['status']
            )
        
        self.console.print(table)
