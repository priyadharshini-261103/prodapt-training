"""
Unit tests for network device simulation.
"""
import unittest
from unittest.mock import Mock, patch
from src.network_device import NetworkDevice
from src.packet_simulator import PacketType, QoSLevel, Packet, Flow
from src.topology_manager import TopologyManager

class TestNetworkDevice(unittest.TestCase):
    def setUp(self):
        self.device = NetworkDevice(
            hostname="test-router",
            device_type="router",
            ip_address="192.168.1.1"
        )

    def test_device_initialization(self):
        """Test device initialization with correct attributes."""
        self.assertEqual(self.device.hostname, "test-router")
        self.assertEqual(self.device.device_type, "router")
        self.assertEqual(self.device.ip_address, "192.168.1.1")
        self.assertEqual(self.device.status, "active")
        self.assertIsNotNone(self.device.device_id)

    def test_interface_configuration(self):
        """Test network interface configuration."""
        self.device.configure_interface("eth0", "192.168.1.1", "255.255.255.0")
        self.assertIn("eth0", self.device.interfaces)
        self.assertEqual(self.device.interfaces["eth0"]["ip_address"], "192.168.1.1")
        self.assertEqual(self.device.interfaces["eth0"]["subnet_mask"], "255.255.255.0")

    def test_route_addition(self):
        """Test route addition functionality."""
        self.device.add_route("192.168.2.0/24", "192.168.1.254")
        self.assertEqual(len(self.device.routes), 1)
        self.assertEqual(self.device.routes[0]["destination"], "192.168.2.0/24")
        self.assertEqual(self.device.routes[0]["next_hop"], "192.168.1.254")

    def test_device_metrics(self):
        """Test device metrics generation."""
        metrics = self.device.get_metrics()
        self.assertIn("cpu_usage", metrics)
        self.assertIn("memory_usage", metrics)
        self.assertIn("bandwidth_usage", metrics)
        self.assertIn("packet_loss", metrics)
        self.assertIn("latency", metrics)

class TestPacketSimulation(unittest.TestCase):
    def setUp(self):
        self.source = NetworkDevice("source", "workstation", "192.168.1.2")
        self.target = NetworkDevice("target", "server", "192.168.1.3")
        self.flow = Flow(
            self.source.device_id,
            self.target.device_id,
            PacketType.DATA,
            total_size=1024
        )

    def test_flow_creation(self):
        """Test flow initialization."""
        self.assertEqual(self.flow.source_id, self.source.device_id)
        self.assertEqual(self.flow.destination_id, self.target.device_id)
        self.assertEqual(self.flow.packet_type, PacketType.DATA)
        self.assertEqual(self.flow.total_size, 1024)
        self.assertTrue(self.flow.active)

    def test_packet_creation(self):
        """Test packet creation from flow."""
        packet = self.flow.create_packet()
        self.assertIsNotNone(packet)
        self.assertEqual(packet.source_id, self.source.device_id)
        self.assertEqual(packet.destination_id, self.target.device_id)
        self.assertEqual(packet.flow_id, self.flow.flow_id)

    def test_flow_completion(self):
        """Test flow completion tracking."""
        # Create and receive all packets
        while True:
            packet = self.flow.create_packet()
            if not packet:
                break
            self.flow.packet_received(packet.packet_id)

        self.assertFalse(self.flow.active)
        self.assertEqual(self.flow.get_completion_percentage(), 100.0)

class TestTopologyManager(unittest.TestCase):
    def setUp(self):
        self.topology = TopologyManager()
        self.device1 = NetworkDevice("router1", "router", "192.168.1.1")
        self.device2 = NetworkDevice("router2", "router", "192.168.1.2")

    def test_device_addition(self):
        """Test adding devices to topology."""
        self.topology.add_device(self.device1)
        self.assertIn(self.device1.device_id, self.topology.devices)
        self.assertIn(self.device1.device_id, self.topology.graph.nodes())

    def test_link_creation(self):
        """Test creating links between devices."""
        self.topology.add_device(self.device1)
        self.topology.add_device(self.device2)
        self.topology.add_link(self.device1, self.device2, capacity_mbps=1000)
        
        self.assertEqual(len(self.topology.links), 1)
        self.assertTrue(self.topology.graph.has_edge(self.device1.device_id, self.device2.device_id))

    def test_path_calculation(self):
        """Test path calculation between devices."""
        self.topology.add_device(self.device1)
        self.topology.add_device(self.device2)
        self.topology.add_link(self.device1, self.device2)
        
        paths = self.topology.calculate_multiple_paths(
            self.device1.device_id,
            self.device2.device_id
        )
        self.assertEqual(len(paths), 1)
        self.assertEqual(len(paths[0]), 2)

    def test_network_metrics(self):
        """Test network metrics calculation."""
        self.topology.add_device(self.device1)
        self.topology.add_device(self.device2)
        self.topology.add_link(self.device1, self.device2)
        
        metrics = self.topology.get_network_metrics()
        self.assertIn('active_flows', metrics)
        self.assertIn('total_flows', metrics)
        self.assertIn('link_utilization', metrics)
        self.assertIn('dropped_packets', metrics)

if __name__ == '__main__':
    unittest.main()
