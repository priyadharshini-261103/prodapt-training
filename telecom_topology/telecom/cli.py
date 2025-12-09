# telecom/cli.py
import cmd
import json
import time
from enum import Enum
import logging

from .network_v2 import NetworkSimulator
from .models import Protocol, QoSLevel

logger = logging.getLogger(__name__)

class CLI(cmd.Cmd):
    intro = """
📡 Advanced Network Topology Simulator
Type 'help' or '?' to list commands.
Type 'tutorial' for a guided introduction.
Type 'exit' to quit.
"""
    prompt = "network> "

    def __init__(self):
        super().__init__()
        self.simulator = NetworkSimulator()
        self._load_example_topology()

    def _load_example_topology(self):
        """Load an example network topology"""
        # Add devices
        self.simulator.add_device("R1", "router")
        self.simulator.add_device("R2", "router")
        self.simulator.add_device("R3", "router")
        self.simulator.add_device("S1", "switch")
        self.simulator.add_device("S2", "switch")
        
        # Add links
        self.simulator.add_link("R1", "S1", "eth0", "eth0", 100)  # 100 Mbps links
        self.simulator.add_link("S1", "R3", "eth1", "eth0", 100)
        self.simulator.add_link("R1", "R2", "eth1", "eth0", 100)
        self.simulator.add_link("R2", "R3", "eth1", "eth1", 100)
        
        # Configure devices
        r1_config = {
            "interfaces": {
                "eth0": {"ip": "192.168.1.1/24"},
                "eth1": {"ip": "192.168.2.1/24"}
            },
            "routing": {
                "ospf": [{"area": "0"}],
                "bgp": [{"as": 65001, "peers": ["192.168.2.2"]}]
            }
        }
        self.simulator.configure_device("R1", r1_config)
        
        # Start simulation
        self.simulator.start_simulation()
        logger.info("Loaded example topology")

    def do_show(self, arg):
        """
        Show various network information
        Usage: show <type> [details]
        Types: topology, device <name>, interfaces, routes, stats
        Example: show device R1
        """
        args = arg.split()
        if not args:
            print("Error: Missing show type. Use 'help show' for usage.")
            return

        show_type = args[0]
        if show_type == "topology":
            self._show_topology()
        elif show_type == "device" and len(args) > 1:
            self._show_device(args[1])
        elif show_type == "interfaces":
            self._show_interfaces()
        elif show_type == "routes":
            self._show_routes()
        elif show_type == "stats":
            self._show_stats()
        else:
            print("Invalid show command. Use 'help show' for usage.")

    def do_send(self, arg):
        """
        Send packets through the network
        Usage: send <src> <dst> <protocol> <size> [qos] [count]
        Example: send R1 192.168.3.1 TCP 1500 2 10
        """
        args = arg.split()
        if len(args) < 4:
            print("Error: Missing arguments. Use 'help send' for usage.")
            return

        src = args[0]
        dst = args[1]
        protocol = Protocol[args[2]]
        size = int(args[3])
        qos = QoSLevel(int(args[4])) if len(args) > 4 else QoSLevel.BEST_EFFORT
        count = int(args[5]) if len(args) > 5 else 1

        print(f"📤 Sending {count} {protocol.value} packet(s) from {src} to {dst}")
        print(f"Size: {size} bytes, QoS: {qos.name}")

        start_time = time.time()
        for _ in range(count):
            self.simulator.send_packet(src, dst, protocol, size, qos)
            time.sleep(0.01)  # Small delay between packets

        # Wait for processing
        time.sleep(0.5)
        
        # Show results
        stats = self.simulator.stats
        delivered = stats["packets_delivered"]
        dropped = stats["packets_dropped"]
        avg_latency = stats["average_latency"] * 1000  # Convert to ms
        
        print("\n📊 Results:")
        print(f"  Delivered: {delivered}/{count} ({delivered/count*100:.1f}%)")
        print(f"  Dropped: {dropped}")
        print(f"  Average Latency: {avg_latency:.2f}ms")

    def do_trace(self, arg):
        """
        Trace the path between two points
        Usage: trace <src> <dst>
        Example: trace R1 192.168.3.1
        """
        args = arg.split()
        if len(args) != 2:
            print("Error: Invalid arguments. Use 'help trace' for usage.")
            return

        src, dst = args
        path = self.simulator.get_path(src, dst)
        
        if path:
            print(f"🛣️ Path from {src} to {dst}:")
            print(" -> ".join(path))
        else:
            print(f"❌ No path found from {src} to {dst}")

    def do_configure(self, arg):
        """
        Configure a network device
        Usage: configure <device> <config_file>
        Example: configure R1 router1_config.json
        """
        args = arg.split()
        if len(args) != 2:
            print("Error: Invalid arguments. Use 'help configure' for usage.")
            return

        device, config_file = args
        try:
            with open(config_file) as f:
                config = json.load(f)
            self.simulator.configure_device(device, config)
            print(f"✅ Configuration applied to {device}")
        except Exception as e:
            print(f"❌ Configuration failed: {e}")

    def do_monitor(self, arg):
        """
        Monitor network statistics in real-time
        Usage: monitor [device]
        Example: monitor R1
        """
        try:
            device = arg.strip() if arg else None
            print("Press Ctrl+C to stop monitoring")
            while True:
                if device:
                    stats = self.simulator.get_device_stats(device)
                    self._print_device_stats(stats)
                else:
                    self._show_stats()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nMonitoring stopped")

    def do_exit(self, arg):
        """Exit the simulator"""
        print("Stopping simulation...")
        self.simulator.stop_simulation()
        return True

    def _show_topology(self):
        """Show current network topology"""
        print("\n🌐 Network Topology")
        print("Devices:")
        for name, device in self.simulator.devices.items():
            print(f"  - {name} ({device.device_type})")
            for iface_name, iface in device.interfaces.items():
                print(f"    └─ {iface_name}: {iface.ip}")

        print("\nLinks:")
        for link in self.simulator.links:
            status = "🟢" if link["status"] == "UP" else "🔴"
            print(f"  {status} {link['device1']}:{link['interface1']} <-> "
                  f"{link['device2']}:{link['interface2']} ({link['bandwidth']} Mbps)")

    def _show_device(self, device_name):
        """Show detailed device information"""
        try:
            stats = self.simulator.get_device_stats(device_name)
            self._print_device_stats(stats)
        except KeyError:
            print(f"❌ Device {device_name} not found")

    def _print_device_stats(self, stats):
        """Print detailed device statistics"""
        print(f"\n📱 Device: {stats['name']} ({stats['type']})")
        print(f"CPU: {stats['cpu']:.1f}%")
        print(f"Memory: {stats['memory']:.1f}%")
        
        print("\nInterfaces:")
        for name, iface in stats['interfaces'].items():
            print(f"  {name}:")
            print(f"    Bandwidth: {iface['bandwidth']} Mbps")
            print(f"    Load: {iface['current_load']/iface['bandwidth']*100:.1f}%")
            print(f"    Packets: {iface['packets_in']} in, {iface['packets_out']} out")
            print(f"    Errors: {iface['errors']}")
            print(f"    Dropped: {iface['dropped']}")

    def _show_interfaces(self):
        """Show all interface statistics"""
        print("\n🔌 Interface Statistics")
        for device_name, device in self.simulator.devices.items():
            print(f"\n{device_name}:")
            for iface_name, iface in device.interfaces.items():
                status = "🟢" if iface.is_up else "🔴"
                print(f"  {status} {iface_name}:")
                print(f"    IP: {iface.ip}")
                print(f"    Load: {iface.current_load}/{iface.bandwidth} Mbps")
                print(f"    Packets: {iface.stats['packets_in']}/{iface.stats['packets_out']}")

    def _show_routes(self):
        """Show routing tables"""
        print("\n🛣️ Routing Tables")
        for device_name, device in self.simulator.devices.items():
            if device.device_type == "router":
                print(f"\n{device_name}:")
                for route in device.routing_table:
                    print(f"  {route.network} via {route.next_hop} "
                          f"[{route.protocol.value}, metric {route.metric}]")

    def _show_stats(self):
        """Show global network statistics"""
        stats = self.simulator.stats
        print("\n📊 Network Statistics")
        print(f"Packets Sent: {stats['packets_sent']}")
        print(f"Packets Delivered: {stats['packets_delivered']}")
        print(f"Packets Dropped: {stats['packets_dropped']}")
        print(f"Average Latency: {stats['average_latency']*1000:.2f}ms")
