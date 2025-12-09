import time
import matplotlib.pyplot as plt
from telecom.network import Network
from telecom.simulator import Simulator

def run_full_demo():
    print("🌐 Initializing Network Simulator...")
    net = Network(host="localhost", user="root", password="root", database="telecom")
    sim = Simulator(net)

    print("\n=== RESETTING DATABASE ===")
    net.reset_database()
    time.sleep(1)

    print("\n=== ADDING NODES ===")
    for node in ["R1", "R2", "R3", "S1", "S2", "S3"]:
        node_type = "router" if "R" in node else "switch"
        net.add_node(node, node_type)
        print(f"✅ Added {node_type} '{node}'")

    print("\n📊 Initial Network Topology:")
    sim.show_network()
    plt.pause(2)
    plt.close()

    print("\n=== ADDING LINKS ===")
    links_to_add = [
        ("R1", "S1", 5, 10),
        ("R1", "S2", 3, 15),
        ("R2", "S2", 5, 10),
        ("R2", "S3", 3, 12),
        ("R3", "S3", 5, 8),
        ("S1", "S2", 2, 20),
        ("S2", "S3", 2, 20),
    ]
    for a, b, cap, lat in links_to_add:
        net.add_link(a, b, capacity=cap, latency=lat)
        print(f"🔗 Added link {a}-{b} (capacity={cap}Gbps, latency={lat}ms)")

    print("\n📊 Network Topology with Links:")
    sim.show_network()
    plt.pause(2)
    plt.close()

    print("\n📊 Initial Network Metrics:")
    sim.metrics()

    print("\n=== SIMULATE NORMAL FLOWS ===")
    print("\n🔄 Phase 1: Testing QoS priorities with normal load...")
    sim.add_flow("R1", "R3", count=2, qos=2, transport="TCP", flow_id="F1", app_type="VoIP")
    sim.add_flow("R2", "R3", count=2, qos=1, transport="UDP", flow_id="F2", app_type="Video")
    sim.add_flow("S1", "R3", count=2, qos=0, transport="UDP", flow_id="F3", app_type="Bulk")
    sim.run(speed=0.3)
    sim.summarize_flows()
    sim.network.clear_flows()
    print("\n🔄 Phase 2: Testing congestion control...")
    sim.add_flow("R1", "R3", count=3, qos=2, transport="TCP", flow_id="F4", app_type="VoIP")
    sim.add_flow("R1", "R3", count=3, qos=1, transport="UDP", flow_id="F5", app_type="Video")
    sim.add_flow("R1", "R3", count=3, qos=0, transport="UDP", flow_id="F6", app_type="Bulk")
    sim.run(speed=0.3)
    sim.summarize_flows()

    print("\n📊 Network Health Status:")
    sim.show_network_health()
    plt.pause(3)
    plt.close()
    sim.network.clear_flows()
    print("\n🔄 Phase 3: Testing QoS-aware ECMP routing...")
    sim.add_flow("S1", "S3", count=3, qos=2, transport="TCP", flow_id="F7", app_type="VoIP")
    sim.add_flow("S1", "S3", count=3, qos=1, transport="UDP", flow_id="F8", app_type="Video")
    sim.add_flow("S1", "S3", count=3, qos=0, transport="UDP", flow_id="F9", app_type="Bulk")
    sim.run(speed=0.3)
    sim.summarize_flows()

    print("\n📊 Network Metrics After Flows:")
    sim.metrics()

    print("\n=== TESTING NETWORK RESILIENCE ===")
    print("Phase 4: Testing QoS behavior under failures...")
    sim.add_flow("R1", "R3", count=2, qos=2, transport="TCP", flow_id="F10", app_type="VoIP")
    sim.add_flow("R2", "R3", count=2, qos=1, transport="UDP", flow_id="F11", app_type="Video")
    sim.run(speed=0.3)
    sim.summarize_flows()

    print("\n⚠️ Inducing network failures...")
    net.fail_node("S2")
    net.fail_link("R1", "S2")
    print("Failures induced:")
    print("  - Node 'S2' is DOWN")
    print("  - Link 'R1-S2' is DOWN")

    print("\n📊 Network Performance Dashboard:")
    sim.show_performance_dashboard()
    plt.pause(3)
    plt.close()

    print("\n📊 Network Status After Failures:")
    sim.show_network()
    plt.pause(2)
    plt.close()

    print("\n📊 Network Metrics After Failures:")
    sim.metrics()

    print("=== SEND FLOWS UNDER FAILURES ===")
    sim.reset()
    sim.add_flow("R1", "R3", count=3, qos=1, transport="UDP", flow_id="F12", app_type="Video")
    sim.add_flow("R2", "R3", count=2, qos=2, transport="TCP", flow_id="F13", app_type="VoIP")
    sim.add_flow("S1", "S3", count=2, qos=0, transport="UDP", flow_id="F14", app_type="Bulk")
    sim.run(speed=0.3)
    sim.summarize_flows()

    print("\n=== NETWORK RECOVERY ===")
    net.recover_node("S2")
    net.recover_link("R1", "S2")
    print("✅ Recovered:")
    print("  - Node 'S2' is back UP")
    print("  - Link 'R1-S2' is back UP")

    print("\n📊 Network Status After Recovery:")
    sim.show_network()
    plt.pause(2)
    plt.close()

    print("\n📊 Final Network Metrics:")
    sim.metrics()

    print("=== TTL STRESS TEST ===")
    sim.add_flow("S1", "R3", count=1, qos=0, transport="UDP", flow_id="F_TTL", app_type="Test")
    sim.run(speed=0.3)
    sim.summarize_flows()

    print("=== DEMO COMPLETE ===")

if __name__ == "__main__":
    run_full_demo()