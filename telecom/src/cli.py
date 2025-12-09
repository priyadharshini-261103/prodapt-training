"""
Command Line Interface for Network Simulator
"""
import cmd
import json
from network_device import NetworkDevice
from topology_manager import TopologyManager
from packet_simulator import PacketSimulator
from rich.console import Console

class NetworkSimulatorCLI(cmd.Cmd):
    intro = 'Welcome to Network Simulator. Type help or ? to list commands.'
    prompt = 'netsim> '

    def __init__(self):
        super().__init__()
        self.topology = TopologyManager()
        self.simulator = PacketSimulator(self.topology)
        self.console = Console()

    def do_add_node(self, arg):
        """Add a network node: add_node hostname type ip_address
        Example: add_node router1 router 192.168.1.1"""
        try:
            hostname, device_type, ip = arg.split()
            device = NetworkDevice(hostname, device_type, ip)
            self.topology.add_device(device)
            self.console.print(f"[green]Added {device_type} {hostname} with IP {ip}[/green]")
        except ValueError:
            self.console.print("[red]Error: Invalid arguments. Use: add_node hostname type ip_address[/red]")

    def do_add_link(self, arg):
        """Add a link between nodes: add_link source_hostname dest_hostname bandwidth delay
        Example: add_link router1 router2 1000 10"""
        try:
            src, dst, bandwidth, delay = arg.split()
            self.topology.add_link(src, dst, float(bandwidth), float(delay))
            self.console.print(f"[green]Added link between {src} and {dst}[/green]")
        except ValueError:
            self.console.print("[red]Error: Invalid arguments. Use: add_link source dest bandwidth delay[/red]")

    def do_fail_node(self, arg):
        """Simulate node failure: fail_node hostname"""
        try:
            self.topology.fail_node(arg)
            self.console.print(f"[yellow]Node {arg} failed[/yellow]")
        except KeyError:
            self.console.print(f"[red]Error: Node {arg} not found[/red]")

    def do_recover_node(self, arg):
        """Recover a failed node: recover_node hostname"""
        try:
            self.topology.recover_node(arg)
            self.console.print(f"[green]Node {arg} recovered[/green]")
        except KeyError:
            self.console.print(f"[red]Error: Node {arg} not found[/red]")

    def do_fail_link(self, arg):
        """Simulate link failure: fail_link source_hostname dest_hostname"""
        try:
            src, dst = arg.split()
            self.topology.fail_link(src, dst)
            self.console.print(f"[yellow]Link between {src} and {dst} failed[/yellow]")
        except ValueError:
            self.console.print("[red]Error: Invalid arguments. Use: fail_link source dest[/red]")

    def do_recover_link(self, arg):
        """Recover a failed link: recover_link source_hostname dest_hostname"""
        try:
            src, dst = arg.split()
            self.topology.recover_link(src, dst)
            self.console.print(f"[green]Link between {src} and {dst} recovered[/green]")
        except ValueError:
            self.console.print("[red]Error: Invalid arguments. Use: recover_link source dest[/red]")

    def do_send_packet(self, arg):
        """Send packet with QoS: send_packet source dest size priority qos_class
        Example: send_packet router1 router2 1500 1 voice"""
        try:
            src, dst, size, priority, qos = arg.split()
            result = self.simulator.send_packet(src, dst, int(size), int(priority), qos)
            self.console.print(result)
        except ValueError:
            self.console.print("[red]Error: Invalid arguments. Use: send_packet source dest size priority qos_class[/red]")

    def do_show_topology(self, arg):
        """Display current network topology"""
        self.topology.display_topology()

    def do_show_routes(self, arg):
        """Display routing tables for all nodes"""
        self.topology.display_routes()

    def do_show_metrics(self, arg):
        """Display network metrics (latency, congestion, etc.)"""
        metrics = self.topology.get_network_metrics()
        self.console.print(json.dumps(metrics, indent=2))

    def do_exit(self, arg):
        """Exit the simulator"""
        return True

if __name__ == '__main__':
    NetworkSimulatorCLI().cmdloop()
