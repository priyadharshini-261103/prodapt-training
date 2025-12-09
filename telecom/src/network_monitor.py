"""
Network monitoring and analysis module.
"""
import time
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich import box

class NetworkMonitor:
    def __init__(self, database_manager):
        self.db = database_manager
        self.console = Console()
        self.devices = {}
        self.metrics_history = {}

    def add_device_to_monitor(self, device):
        """Add a device to the monitoring system."""
        self.devices[device.device_id] = device
        self.metrics_history[device.device_id] = []

    def collect_metrics(self, device):
        """Collect performance metrics from a device."""
        metrics = device.get_metrics()
        metrics['timestamp'] = datetime.now()
        self.metrics_history[device.device_id].append(metrics)
        
        # Store metrics in database
        query = """
        INSERT INTO performance_metrics 
        (metric_id, device_id, cpu_usage, memory_usage, bandwidth_usage, packet_loss, latency)
        VALUES (UUID(), %s, %s, %s, %s, %s, %s)
        """
        params = (device.device_id, metrics['cpu_usage'], metrics['memory_usage'],
                 metrics['bandwidth_usage'], metrics['packet_loss'], metrics['latency'])
        self.db.execute_query(query, params)
        
        return metrics

    def display_live_metrics(self, update_interval=1):
        """Display live network metrics in the console."""
        with Live(self.generate_metrics_table(), refresh_per_second=1) as live:
            while True:
                try:
                    for device in self.devices.values():
                        self.collect_metrics(device)
                    live.update(self.generate_metrics_table())
                    time.sleep(update_interval)
                except KeyboardInterrupt:
                    break

    def generate_metrics_table(self):
        """Generate a rich table with current metrics."""
        table = Table(title="Network Device Metrics", box=box.DOUBLE_EDGE)
        
        # Add columns
        table.add_column("Hostname", style="cyan")
        table.add_column("IP Address", style="magenta")
        table.add_column("CPU Usage", justify="right", style="green")
        table.add_column("Memory Usage", justify="right", style="yellow")
        table.add_column("Bandwidth", justify="right", style="blue")
        table.add_column("Packet Loss", justify="right", style="red")
        table.add_column("Latency", justify="right", style="purple")
        
        # Add rows
        for device in self.devices.values():
            if device.device_id in self.metrics_history and self.metrics_history[device.device_id]:
                metrics = self.metrics_history[device.device_id][-1]
                table.add_row(
                    device.hostname,
                    device.ip_address,
                    f"{metrics['cpu_usage']:.1f}%",
                    f"{metrics['memory_usage']:.1f}%",
                    f"{metrics['bandwidth_usage']:.1f} Mbps",
                    f"{metrics['packet_loss']:.2f}%",
                    f"{metrics['latency']:.1f} ms"
                )
        
        return table

    def analyze_device_health(self, device_id):
        """Analyze the health status of a device based on its metrics."""
        if device_id not in self.metrics_history:
            return None
        
        metrics = self.metrics_history[device_id][-1]
        health_status = {
            'status': 'healthy',
            'warnings': [],
            'critical': []
        }
        
        # CPU Usage analysis
        if metrics['cpu_usage'] > 90:
            health_status['critical'].append('CPU usage critically high')
            health_status['status'] = 'critical'
        elif metrics['cpu_usage'] > 75:
            health_status['warnings'].append('CPU usage high')
            health_status['status'] = 'warning'
            
        # Memory Usage analysis
        if metrics['memory_usage'] > 90:
            health_status['critical'].append('Memory usage critically high')
            health_status['status'] = 'critical'
        elif metrics['memory_usage'] > 75:
            health_status['warnings'].append('Memory usage high')
            health_status['status'] = 'warning'
            
        # Network performance analysis
        if metrics['packet_loss'] > 5:
            health_status['critical'].append('High packet loss')
            health_status['status'] = 'critical'
        elif metrics['packet_loss'] > 2:
            health_status['warnings'].append('Moderate packet loss')
            health_status['status'] = 'warning'
            
        if metrics['latency'] > 200:
            health_status['critical'].append('High latency')
            health_status['status'] = 'critical'
        elif metrics['latency'] > 100:
            health_status['warnings'].append('Moderate latency')
            health_status['status'] = 'warning'
            
        return health_status

    def log_event(self, device_id, event_type, severity, message):
        """Log a network event to the database."""
        query = """
        INSERT INTO network_events 
        (event_id, device_id, event_type, severity, message)
        VALUES (UUID(), %s, %s, %s, %s)
        """
        params = (device_id, event_type, severity, message)
        self.db.execute_query(query, params)
