"""
Main application entry point for the Network Simulation System.
"""
import sys
import uuid
import time
from rich.console import Console
from rich.prompt import Prompt
from src.database_manager import DatabaseManager
from src.network_device import NetworkDevice
from src.topology_manager import TopologyManager
from src.network_monitor import NetworkMonitor
from src.network_visualizer import NetworkVisualizer
from src.packet_simulator import PacketType, QoSLevel

class NetworkSimulator:
    def __init__(self):
        self.console = Console()
        self.db = DatabaseManager()
        self.topology = TopologyManager()
        self.monitor = None

    def initialize(self):
        """Initialize the simulation environment."""
        if not self.db.connect():
            self.console.print("[red]Failed to connect to database. Please check your configuration.[/red]")
            sys.exit(1)
        self.monitor = NetworkMonitor(self.db)
        self.console.print("[green]Network Simulation System initialized successfully![/green]")

    def create_sample_network(self):
        """Create a sample network topology for demonstration."""
        # Create core infrastructure
        core_router = NetworkDevice("CoreRouter01", "router", "192.168.1.1", location="Data Center Core")
        self.topology.add_device(core_router)
        self.monitor.add_device_to_monitor(core_router)

        # Create distribution layer
        firewall = NetworkDevice("Firewall01", "firewall", "192.168.1.4", location="Security Zone")
        self.topology.add_device(firewall)
        self.monitor.add_device_to_monitor(firewall)

        # Create access layer switches
        switch1 = NetworkDevice("Switch01", "switch", "192.168.1.2", location="Server Farm A")
        switch2 = NetworkDevice("Switch02", "switch", "192.168.1.3", location="Server Farm B")
        self.topology.add_device(switch1)
        self.topology.add_device(switch2)
        self.monitor.add_device_to_monitor(switch1)
        self.monitor.add_device_to_monitor(switch2)

        # Create application servers
        server1 = NetworkDevice("AppServer01", "server", "192.168.2.1", location="Server Farm A")
        server2 = NetworkDevice("DBServer01", "server", "192.168.2.2", location="Server Farm B")
        self.topology.add_device(server1)
        self.topology.add_device(server2)
        self.monitor.add_device_to_monitor(server1)
        self.monitor.add_device_to_monitor(server2)

        # Create client workstations in different departments
        departments = ["Engineering", "Sales", "Operations"]
        for i, dept in enumerate(departments, 1):
            ws = NetworkDevice(f"Workstation0{i}", "workstation", 
                             f"192.168.3.{i}", location=f"{dept} Department")
            self.topology.add_device(ws)
            self.monitor.add_device_to_monitor(ws)

        # Add high-speed core connections
        self.topology.add_link(core_router, firewall, link_type="fiber", bandwidth="10Gbps")
        
        # Add distribution layer connections
        self.topology.add_link(firewall, switch1, link_type="ethernet", bandwidth="1Gbps")
        self.topology.add_link(firewall, switch2, link_type="ethernet", bandwidth="1Gbps")
        
        # Add server connections
        self.topology.add_link(switch1, server1, link_type="ethernet", bandwidth="1Gbps")
        self.topology.add_link(switch2, server2, link_type="ethernet", bandwidth="1Gbps")

        # Add redundant paths for high availability
        self.topology.add_link(switch1, switch2, link_type="ethernet", bandwidth="1Gbps")

        self.console.print("[green]Sample network created successfully![/green]")
        self.console.print("\n[bold]Network Overview:[/bold]")
        self.console.print("- Core Layer: High-speed backbone with 10Gbps fiber links")
        self.console.print("- Distribution Layer: Redundant 1Gbps connections")
        self.console.print("- Access Layer: Separate server farms with redundant paths")
        self.console.print("- End Devices: Application servers and department workstations")

        self.console.print("[green]Sample network created successfully![/green]")

    def simulate_realistic_scenario(self):
        """Simulate a realistic network scenario with multiple types of traffic."""
        self.console.print("[yellow]Starting realistic network simulation...[/yellow]")
        
        # Start network simulation
        self.topology.start_simulation()
        
        # Create network visualizer
        visualizer = NetworkVisualizer(self.topology)
        visualizer.start()

        try:
            # Simulate VoIP call
            self.console.print("[green]Initiating VoIP call...[/green]")
            voip_flow = self.topology.create_flow(
                list(self.topology.devices.values())[0].device_id,  # First workstation
                list(self.topology.devices.values())[-1].device_id, # Last workstation
                PacketType.VOICE,
                total_size=1024 * 1024  # 1MB total for demonstration
            )

            # Simulate video streaming
            self.console.print("[blue]Starting video streaming...[/blue]")
            video_flow = self.topology.create_flow(
                list(self.topology.devices.values())[1].device_id,  # Second workstation
                list(self.topology.devices.values())[-2].device_id, # Second-to-last workstation
                PacketType.VIDEO,
                total_size=50 * 1024 * 1024  # 50MB total for demonstration
            )

            # Simulate bulk file transfer
            self.console.print("[magenta]Initiating bulk file transfer...[/magenta]")
            data_flow = self.topology.create_flow(
                list(self.topology.devices.values())[2].device_id,  # Third workstation
                list(self.topology.devices.values())[-3].device_id, # Third-to-last workstation
                PacketType.DATA,
                total_size=100 * 1024 * 1024  # 100MB total for demonstration
            )

            # Monitor flows until completion
            while any(flow.active for flow in [voip_flow, video_flow, data_flow]):
                time.sleep(1)

        except KeyboardInterrupt:
            self.console.print("\n[yellow]Stopping simulation...[/yellow]")
        finally:
            visualizer.stop()
            self.topology.stop_simulation()
            self.console.print("[green]Simulation completed![/green]")

    def display_simulation_menu(self):
        """Display simulation-specific menu options."""
        while True:
            self.console.print("\n[bold cyan]Network Simulation Menu[/bold cyan]")
            self.console.print("1. Start Realistic Network Scenario")
            self.console.print("2. View Current Network Status")
            self.console.print("3. View Network Metrics")
            self.console.print("4. Back to Main Menu")
            
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4"])
            
            if choice == "1":
                self.simulate_realistic_scenario()
            elif choice == "2":
                if hasattr(self, 'visualizer'):
                    self.console.print("[yellow]Network status is being displayed in the visualization window[/yellow]")
                else:
                    self.console.print("[red]No active simulation to display[/red]")
            elif choice == "3":
                if self.topology.flows:
                    metrics = self.topology.get_network_metrics()
                    self.console.print("\n[bold]Network Metrics[/bold]")
                    self.console.print(f"Active Flows: {metrics['active_flows']}")
                    self.console.print(f"Total Flows: {metrics['total_flows']}")
                    self.console.print(f"Dropped Packets: {metrics['dropped_packets']}")
                    self.console.print(f"Network Throughput: {metrics['throughput']:.2f} Mbps")
                else:
                    self.console.print("[red]No network metrics available[/red]")
            elif choice == "4":
                break

    def main_menu(self):
        """Display and handle the main menu."""
        while True:
            self.console.print("\n[bold cyan]Network Simulation System[/bold cyan]")
            self.console.print("1. View Network Topology")
            self.console.print("2. Monitor Network Devices")
            self.console.print("3. Analyze Network")
            self.console.print("4. Run Network Simulation")
            self.console.print("5. View Network Report")
            self.console.print("6. Exit")
            
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5", "6"])
            
            if choice == "1":
                self.topology.visualize_interactive()
                self.console.print("[green]Topology visualization has been generated![/green]")
            
            elif choice == "2":
                try:
                    self.console.print("[yellow]Press Ctrl+C to stop monitoring[/yellow]")
                    self.monitor.display_live_metrics()
                except KeyboardInterrupt:
                    self.console.print("\n[yellow]Monitoring stopped[/yellow]")
            
            elif choice == "3":
                analysis = self.topology.analyze_network()
                self.console.print("\n[bold]Network Analysis[/bold]")
                self.console.print(f"Number of devices: {analysis['num_devices']}")
                self.console.print(f"Number of links: {analysis['num_links']}")
                self.console.print(f"Average degree: {analysis['avg_degree']:.2f}")
                self.console.print(f"Network density: {analysis['density']:.2f}")
                self.console.print(f"Clustering coefficient: {analysis['clustering_coefficient']:.2f}")
            
            elif choice == "4":
                self.display_simulation_menu()
            
            elif choice == "5":
                report = self.topology.generate_topology_report()
                self.console.print("\n" + report)
            
            elif choice == "6":
                self.console.print("[yellow]Exiting simulation system...[/yellow]")
                break

if __name__ == "__main__":
    simulator = NetworkSimulator()
    simulator.initialize()
    simulator.create_sample_network()
    simulator.main_menu()
