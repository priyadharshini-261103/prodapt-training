"""
test_all.py - Updated Comprehensive Test Runner for Telecom Network Simulator
-------------------------------------------------------
This script walks through the full functionality of the simulator, demonstrating:
1. Database setup
2. Topology creation (complex multi-layer network)
3. Routing demonstrations (Shortest Path, ECMP, OSPF, BGP, MPLS)
4. QoS configurations (LLQ, CBWFQ, RSVP, marking)
5. Traffic patterns (bursty, CBR, VBR)
6. TCP retry for retransmission after failure/congestion
7. Multipath routing demonstration
8. Congestion scenarios with selective packet drops (mixed QoS to show prioritization)
9. Failures and recovery
10. Edge cases (TTL expiry, mixed loads)
11. Analytics & visualizations (flow records, reports, topology, health, dashboard)

Console shows detailed explanations and real-world scenarios, while plots show visualizations.
"""

import asyncio
import matplotlib.pyplot as plt
import time
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.visualizer import Visualizer
from telecom.advanced_qos import AdvancedQoS
from telecom.analytics import NetworkAnalytics
from telecom.mysql_storage import MySQLStorage
from telecom.protocols import Protocols
from telecom.advanced_routing import AdvancedRouting
from telecom.traffic_patterns import TrafficGenerator, HTTP_TRAFFIC, HD_VIDEO_STREAM, VOIP_TRAFFIC
import random

async def main():
    print("\n🚀 TELECOM NETWORK SIMULATOR – COMPREHENSIVE TEST RUN 🚀\n")
    print("This test demonstrates all coded features with real-world scenarios.\n")
    print("Real-world: Network engineers use this to simulate enterprise/ISP environments for design, testing, and optimization.\n")

    # Initialize modules
    net = Network(host="localhost", user="root", password="root", database="telecom")
    sim = Simulator(net)
    qos = AdvancedQoS()
    advanced_routing = AdvancedRouting(net)
    analytics = NetworkAnalytics(sim)  # Fixed: Pass sim to analytics
    db = MySQLStorage()

    # Reset DB
    print("=== STEP 1: DATABASE SETUP (schema.sql, init_db.py, db.py, mysql_storage.py) ===")
    print("Logic: Resets database for clean testing.")
    print("Real-world: Engineers reset data for reproducible tests or troubleshooting.")
    net.reset_database()
    print("✅ Database reset complete\n")

    # Add nodes for complex topology
    print("=== STEP 2: BUILDING NETWORK TOPOLOGY (models.py, network.py) ===")
    print("Logic: Adds routers, switches, hosts with types.")
    print("Real-world: Models hierarchical enterprise network (core, distribution, access layers).")
    nodes = [
        ("CORE1", "ROUTER"), ("CORE2", "ROUTER"),
        ("DIST1", "ROUTER"), ("DIST2", "ROUTER"),
        ("ACC1", "SWITCH"), ("ACC2", "SWITCH"), ("ACC3", "SWITCH"),
        ("WEB1", "HOST"), ("DB1", "HOST"),
        ("CLIENT1", "HOST"), ("CLIENT2", "HOST")
    ]
    for n, t in nodes:
        net.add_node(n, t)
    print("✅ Added all nodes (4 routers, 3 switches, 4 hosts)")

    # Quick topology visualization before links
    print("\nVisualizing nodes only (visualizer.py):")
    Visualizer.draw_topology(net.get_nodes(), [], show=False)
    plt.title("Nodes Only")
    plt.pause(0.5)
    plt.close()

    # Add links
    print("\nLogic: Adds links with capacity/latency constraints.")
    links = [
        ("CORE1", "DIST1", 10000, 2), ("CORE1", "DIST2", 10000, 2),
        ("CORE2", "DIST1", 10000, 2), ("CORE2", "DIST2", 10000, 2),
        ("DIST1", "ACC1", 1000, 5), ("DIST1", "ACC2", 1000, 5),
        ("DIST2", "ACC2", 1000, 5), ("DIST2", "ACC3", 1000, 5),
        ("ACC1", "WEB1", 100, 1), ("ACC2", "DB1", 100, 1),
        ("ACC2", "CLIENT1", 100, 1), ("ACC3", "CLIENT2", 100, 1)
    ]
    for a, b, cap, lat in links:
        net.add_link(a, b, capacity=cap, latency=lat)
    print("✅ Added all links (12 links with varying capacities)")

    # Full network visualization
    print("\nVisualizing complete topology:")
    sim.show_network()
    plt.title("Complete Network Topology")
    plt.pause(1.0)
    plt.close()
    print("Real-world: Visualizes network design for planning and documentation.\n")

    # STEP 3: ROUTING DEMONSTRATION (routing.py, protocols.py, advanced_routing.py)
    print("=== STEP 3: ROUTING DEMONSTRATION ===")
    print("Logic: Computes paths using Dijkstra, Yen’s k-shortest, ECMP, OSPF-like, BGP, MPLS.")
    print("Real-world: Engineers use these for traffic engineering, load balancing, and inter-domain routing in ISPs.")

    # Shortest Path
    print("\nShortest Path (routing.py - dijkstra):")
    path, cost = net.compute_shortest("WEB1", "CLIENT2")
    print(f"Path WEB1->CLIENT2: {path}, Cost: {cost}")
    Visualizer.draw_topology(net.get_nodes(), net.get_links(), highlight_path=path, show=False)
    plt.title("Shortest Path Highlighted")
    plt.pause(1.0)
    plt.close()

    # ECMP
    print("\nECMP (routing.py - equal_cost_multi_path):")
    ecmp = net.compute_ecmp("WEB1", "CLIENT2")
    print(f"ECMP paths: {ecmp}. Real-world: Distributes traffic for high availability.")

    # OSPF-like
    print("\nOSPF-like (protocols.py - ospf_routing):")
    ospf_path, ospf_cost = Protocols.ospf_routing(net, "WEB1", "CLIENT2")
    print(f"OSPF Path: {ospf_path}, Cost: {ospf_cost}. Real-world: Link-state routing for fast convergence.")

    # BGP
    print("\nBGP (advanced_routing.py - advertise_route, get_best_path):")
    advanced_routing.setup_bgp_session(100, 200, "peer")
    advanced_routing.advertise_route("10.0.0.0/24", [100, 200], "DIST2", local_pref=150)
    route = advanced_routing.get_best_path("10.0.0.0/24")
    print(f"BGP route: {route}. Real-world: Policy-based routing for AS peering.")

    # MPLS
    print("\nMPLS LSP (advanced_routing.py - configure_mpls_lsp):")
    advanced_routing.configure_mpls_lsp("CORE1", "CORE2", ["CORE1", "DIST1", "CORE2"], "LSP_VOIP", "VOIP")
    print("✅ MPLS LSP configured. Real-world: Label switching for VPNs and traffic engineering.")
    print("\n")

    # STEP 4: QOS DEMONSTRATION (advanced_qos.py)
    print("=== STEP 4: QOS DEMONSTRATION ===")
    print("Logic: Configures LLQ, CBWFQ, RSVP, and packet marking.")
    print("Real-world: Ensures priority for VoIP/video in mixed traffic, preventing jitter/loss in congested networks.")

    # Configure LLQ and CBWFQ
    qos.configure_llq("DIST1", "VOIP", priority_queue=True, min_bandwidth=1000)
    qos.configure_cbwfq("DIST1", "VIDEO", min_bandwidth=5000, max_queue_depth=100)
    print("✅ LLQ for VOIP and CBWFQ for VIDEO configured on DIST1. Real-world: Strict priority for voice, weighted fairness for video.")

    # RSVP reservation
    path = ["CORE1", "DIST1", "ACC1"]
    qos.setup_rsvp_reservation(path, bandwidth=2000, burst=10000)
    print("✅ RSVP reservation on path. Real-world: Reserves bandwidth end-to-end for streams.")

    # Packet marking
    marking = qos.mark_packet("VOIP", 2)
    print(f"VoIP packet marked: {marking}. Real-world: DiffServ for class-based forwarding.")
    print("\n")

    # STEP 5: TRAFFIC PATTERNS (traffic_patterns.py)
    print("=== STEP 5: TRAFFIC PATTERNS DEMONSTRATION ===")
    print("Logic: Generates bursty, CBR, VBR patterns with profiles.")
    print("Real-world: Simulates web, video, voice traffic for load testing and capacity planning.")

    # Bursty (HTTP)
    print("\nBursty Traffic (e.g., web browsing):")
    bursty_results = await TrafficGenerator.generate_bursty_traffic(net, "CLIENT1", "WEB1", HTTP_TRAFFIC, duration=2.0)
    print(f"Results: {len(bursty_results)} packets sent. Real-world: Models page loads with bursts.")

    # CBR (Video)
    print("\nCBR Traffic (e.g., constant streaming):")
    cbr_results = await TrafficGenerator.generate_cbr_traffic(net, "CLIENT1", "DB1", HD_VIDEO_STREAM, duration=2.0)
    print(f"Results: {len(cbr_results)} packets. Real-world: Ensures steady bandwidth for video calls.")

    # VBR (VoIP)
    print("\nVBR Traffic (e.g., voice with varying rates):")
    vbr_results = await TrafficGenerator.generate_vbr_traffic(net, "CLIENT1", "CLIENT2", VOIP_TRAFFIC, duration=2.0)
    print(f"Results: {len(vbr_results)} packets. Real-world: Simulates speech patterns with low jitter requirements.")
    print("\n")

    # STEP 6: TCP RETRY DEMONSTRATION (protocols.py, simulator.py)
    print("=== STEP 6: TCP RETRY FOR RETRANSMISSION ===")
    print("Logic: protocols.py handles TCP retries with backoff after failure/congestion.")
    print("Real-world: Demonstrates reliability in unreliable networks, e.g., during outages.")

    # Simulate failure during TCP flow
    print("\nSending TCP flow and inducing failure:")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    print("Initial flow summary:")
    sim.summarize_flows()

    # Fail link and retry
    net.fail_link("DIST1", "ACC1")
    print("✅ Failed link DIST1-ACC1. Now retrying TCP flow.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    print("Flow after failure (drops/retries):")
    sim.summarize_flows()

    # Recover and retry
    net.recover_link("DIST1", "ACC1")
    print("✅ Recovered link. Retrying TCP flow.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    print("Flow after recovery (successful retransmission):")
    sim.summarize_flows()
    sim.reset_flows()
    print("Real-world: Shows TCP resilience in WAN links with intermittent failures.")
    print("\n")

    # STEP 7: MULTIPATH ROUTING (routing.py)
    print("=== STEP 7: MULTIPATH ROUTING DEMONSTRATION ===")
    print("Logic: routing.py computes k-shortest paths and ECMP for distribution.")
    print("Real-world: Load balances traffic in redundant networks like data centers.")

    # Send flow and analyze paths
    sim.add_flow("WEB1", "CLIENT2", count=20, qos=2, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    paths_used = {}
    for stat in net._flow_stats.get(sim.flows[0]["flow_id"], []):
        if "path" in stat:
            path_key = "->".join(stat["path"])
            paths_used[path_key] = paths_used.get(path_key, 0) + 1
    print(f"Path distribution: {paths_used}. Real-world: Even distribution prevents hotspots.")
    sim.summarize_flows()
    sim.reset_flows()
    print("\n")

    # STEP 8: CONGESTION WITH SELECTIVE DROPS (advanced_qos.py, simulator.py)
    print("=== STEP 8: CONGESTION SCENARIOS WITH DROPS ===")
    print("Logic: advanced_qos.py uses WRED, LLQ, CBWFQ to drop low-priority packets first.")
    print("Real-world: Protects critical traffic (VoIP) during congestion in oversubscribed links.")

    # Create bottleneck
    net.update_link_capacity("DIST1", "ACC2", 5)  # Severe congestion
    print("✅ Created bottleneck on DIST1-ACC2 (capacity=5).")

    # Send mixed QoS traffic
    print("\nSending mixed traffic (high: VoIP, medium: Video, low: Bulk):")
    sim.add_flow("WEB1", "CLIENT1", count=10, qos=2, transport="TCP", app_type="VoIP")
    sim.add_flow("DB1", "CLIENT1", count=20, qos=1, transport="UDP", app_type="Video")
    sim.add_flow("WEB1", "CLIENT1", count=30, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    print("Flow performance under congestion (low QoS drops more):")
    sim.summarize_flows()
    print(f"Queue stats (drops): {qos.queue_stats}. Real-world: Shows VoIP protected, bulk dropped.")
    sim.reset_flows()

    # Restore capacity
    net.update_link_capacity("DIST1", "ACC2", 1000)
    print("✅ Restored capacity.")
    print("\n")

    # STEP 9: FAILURES AND RECOVERY (network.py, simulator.py)
    print("=== STEP 9: FAILURES AND RECOVERY DEMONSTRATION ===")
    print("Logic: Fail/recover nodes/links, test rerouting.")
    print("Real-world: Simulates outages for MTTR analysis in production networks.")

    # Fail node and test
    net.fail_node("DIST1")
    print("✅ Failed node DIST1.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=2, transport="TCP", app_type="VoIP")
    await sim.run(speed=0.1)
    print("Flow after node failure:")
    sim.summarize_flows()

    # Recover and test
    net.recover_node("DIST1")
    print("✅ Recovered node DIST1.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=2, transport="TCP", app_type="VoIP")
    await sim.run(speed=0.1)
    print("Flow after recovery:")
    sim.summarize_flows()
    sim.reset_flows()

    # Fail multiple links
    net.fail_link("DIST1", "ACC1")
    net.fail_link("DIST2", "ACC3")
    print("✅ Failed multiple links.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=1, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    print("Flow after link failures:")
    sim.summarize_flows()

    # Recover
    net.recover_link("DIST1", "ACC1")
    net.recover_link("DIST2", "ACC3")
    print("✅ Recovered links.")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=1, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    print("Flow after recovery:")
    sim.summarize_flows()
    sim.reset_flows()
    print("Real-world: Tests failover in redundant designs.")
    print("\n")

    # STEP 10: EDGE CASES (simulator.py, models.py)
    print("=== STEP 10: EDGE CASES DEMONSTRATION ===")
    print("Logic: Tests TTL expiry, mixed loads.")
    print("Real-world: Ensures robustness in extreme conditions like loops or overloads.")

    # TTL expiry
    print("\nTTL Expiry (models.py - Packet.ttl):")
    sim.add_flow("WEB1", "CLIENT2", count=3, qos=2, transport="TCP", app_type="Test", ttl=1)  # Low TTL: drops
    sim.add_flow("WEB1", "CLIENT2", count=3, qos=2, transport="TCP", app_type="Test", ttl=16)  # Normal: succeeds
    await sim.run(speed=0.1)
    print("TTL Test Results (low TTL drops):")
    sim.summarize_flows()
    sim.reset_flows()

    # Mixed load
    print("\nMixed Load (different QoS/transports):")
    for i in range(3):
        sim.add_flow("WEB1", "CLIENT1", count=3, qos=i, transport="TCP", app_type="Test")
        sim.add_flow("WEB1", "CLIENT1", count=3, qos=i, transport="UDP", app_type="Test")
    await sim.run(speed=0.1)
    print("Mixed Load Results:")
    sim.summarize_flows()
    sim.reset_flows()
    print("Real-world: Validates handling of diverse traffic in heterogeneous networks.")
    print("\n")

    # STEP 11: ANALYTICS & VISUALIZATIONS (analytics.py, visualizer.py)
    print("=== STEP 11: ANALYTICS & VISUALIZATIONS ===")
    print("Logic: Generates flow records, patterns, reports, and dashboards.")
    print("Real-world: Monitors and analyzes for performance tuning and anomaly detection.")

    # Generate traffic for analytics
    sim.add_flow("WEB1", "CLIENT1", count=10, qos=2, transport="TCP", app_type="VoIP")
    sim.add_flow("DB1", "CLIENT2", count=10, qos=1, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)

    # Analytics
    analytics.create_flow_records()
    patterns = analytics.analyze_traffic_patterns()
    print(f"Traffic Patterns: {patterns}")
    analytics.generate_report()

    # Metrics
    metrics = net.metrics()
    print(f"Network Metrics: {metrics}")

    # Visualizations
    print("\nVisualizing Network:")
    analytics.visualize_network(net)
    plt.title("Network Utilization")
    plt.pause(1.0)
    plt.close()

    print("\nVisualizing Health:")
    sim.show_network_health()
    plt.pause(1.0)
    plt.close()

    print("\nPerformance Dashboard:")
    sim.show_performance_dashboard()
    plt.pause(2.0)
    plt.close()

    print("Real-world: Dashboards for NOC monitoring and reports for audits.")
    print("\n✅ Test Run Complete! All features demonstrated with real-world scenarios.")

if __name__ == "__main__":
    asyncio.run(main())