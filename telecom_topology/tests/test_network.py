import pytest
from telecom.network_v2 import NetworkSimulator
from telecom.models import Protocol, QoSLevel, PacketHeader

def test_basic_network():
    """Test basic network setup and connectivity"""
    sim = NetworkSimulator()
    
    # Add devices
    sim.add_device("R1", "router")
    sim.add_device("R2", "router")
    sim.add_device("PC1", "host")
    sim.add_device("PC2", "host")
    
    # Add links
    sim.add_link("PC1", "R1", "eth0", "eth0", 100)
    sim.add_link("R1", "R2", "eth1", "eth0", 100)
    sim.add_link("R2", "PC2", "eth1", "eth0", 100)
    
    # Configure devices
    r1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.1/24"},
            "eth1": {"ip": "10.0.0.1/24"}
        },
        "routing": {
            "ospf": [{"area": "0"}]
        }
    }
    sim.configure_device("R1", r1_config)
    
    r2_config = {
        "interfaces": {
            "eth0": {"ip": "10.0.0.2/24"},
            "eth1": {"ip": "192.168.2.1/24"}
        },
        "routing": {
            "ospf": [{"area": "0"}]
        }
    }
    sim.configure_device("R2", r2_config)
    
    pc1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.10/24"}
        }
    }
    sim.configure_device("PC1", pc1_config)
    
    pc2_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.2.10/24"}
        }
    }
    sim.configure_device("PC2", pc2_config)
    
    # Start simulation
    sim.start_simulation()
    
    # Test TCP connection
    header = PacketHeader(
        protocol=Protocol.TCP,
        source_ip="192.168.1.10",
        dest_ip="192.168.2.10",
        source_port=12345,
        dest_port=80,
        qos=QoSLevel.INTERACTIVE
    )
    
    # Send some test packets
    success = sim.send_packet("PC1", "PC2", Protocol.TCP, 1500, QoSLevel.INTERACTIVE)
    assert success
    
    # Check stats
    stats = sim.stats
    assert stats["packets_sent"] > 0
    assert stats["packets_delivered"] > 0
    assert stats["average_latency"] > 0

def test_qos_levels():
    """Test different QoS levels"""
    sim = NetworkSimulator()
    
    # Create a simple network
    sim.add_device("R1", "router")
    sim.add_device("PC1", "host")
    sim.add_device("PC2", "host")
    
    sim.add_link("PC1", "R1", "eth0", "eth0", 100)
    sim.add_link("R1", "PC2", "eth1", "eth0", 100)
    
    # Configure devices
    r1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.1/24"},
            "eth1": {"ip": "192.168.2.1/24"}
        }
    }
    sim.configure_device("R1", r1_config)
    
    pc1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.10/24"}
        }
    }
    sim.configure_device("PC1", pc1_config)
    
    pc2_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.2.10/24"}
        }
    }
    sim.configure_device("PC2", pc2_config)
    
    sim.start_simulation()
    
    # Test different QoS levels
    qos_levels = [
        QoSLevel.BEST_EFFORT,
        QoSLevel.BULK,
        QoSLevel.INTERACTIVE,
        QoSLevel.REALTIME
    ]
    
    latencies = {}
    for qos in qos_levels:
        # Send test packets with different QoS
        sim.send_packet("PC1", "PC2", Protocol.UDP, 1500, qos)
        stats = sim.stats
        latencies[qos] = stats["average_latency"]
    
    # Verify QoS priorities
    assert latencies[QoSLevel.REALTIME] < latencies[QoSLevel.INTERACTIVE]
    assert latencies[QoSLevel.INTERACTIVE] < latencies[QoSLevel.BULK]
    assert latencies[QoSLevel.BULK] < latencies[QoSLevel.BEST_EFFORT]

def test_error_handling():
    """Test network error handling"""
    sim = NetworkSimulator()
    
    # Create a simple network
    sim.add_device("R1", "router")
    sim.add_device("PC1", "host")
    
    sim.add_link("PC1", "R1", "eth0", "eth0", 100)
    
    # Configure devices
    r1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.1/24"}
        }
    }
    sim.configure_device("R1", r1_config)
    
    pc1_config = {
        "interfaces": {
            "eth0": {"ip": "192.168.1.10/24"}
        }
    }
    sim.configure_device("PC1", pc1_config)
    
    sim.start_simulation()
    
    # Test unreachable destination
    success = sim.send_packet("PC1", "10.0.0.1", Protocol.ICMP, 1500, QoSLevel.BEST_EFFORT)
    assert not success
    
    stats = sim.stats
    assert stats["packets_dropped"] > 0
