"""
demo.py - Fixed Demonstration Script for Telecom Network Topology Simulator

This script showcases all key features of the project in a presentation-friendly manner:
- Database setup, topology creation (using complex topology from test_all.py)
- Failures/recoveries
- Routing (shortest path, ECMP, OSPF, BGP, MPLS)
- QoS (LLQ, CBWFQ, RSVP, DiffServ)
- Traffic patterns (bursty, CBR, VBR)
- Analytics (flow records, patterns, reports)
- Visualizations (topology, flows, health, dashboard)
- CLI interaction

Features detailed logging, error handling, and on-screen visualizations (no saving).
"""

import asyncio
import time
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.protocols import Protocols
from telecom.advanced_routing import AdvancedRouting
from telecom.advanced_qos import AdvancedQoS
from telecom.traffic_patterns import TrafficGenerator, HTTP_TRAFFIC, HD_VIDEO_STREAM, VOIP_TRAFFIC, IOT_SENSOR_TRAFFIC
from telecom.analytics import NetworkAnalytics
from telecom.visualizer import Visualizer
from telecom.cli import start_cli
import matplotlib.pyplot as plt

# Helper for pauses
def pause_for_demo(message="Press Enter to continue..."):
    print(f"\n=== {message} ===")
    input()

# Helper for error-handling
def safe_execute(func, *args, **kwargs):
    try:
        result = func(*args, **kwargs)
        return result
    except Exception as e:
        print(f"❌ Error: {e}. Skipping this step.")
        return None

# Helper to validate nodes and links
def validate_nodes_links(net, nodes, links):
    existing_nodes = {n['node_id'] for n in net.get_nodes()}
    existing_links = {(l['node_a'], l['node_b']) for l in net.get_links()} | {(l['node_b'], l['node_a']) for l in net.get_links()}
    for node in nodes:
        if node not in existing_nodes:
            print(f"❌ Node {node} not found.")
            return False
    for node_a, node_b in links:
        if (node_a, node_b) not in existing_links:
            print(f"❌ Link {node_a}-{node_b} not found.")
            return False
    return True

# Start demo
print("\n=== Telecom Network Topology Simulator Demo ===")
print("This simulator helps network engineers design, test, and monitor networks, simulating real-world scenarios with detailed analytics.")

# Phase 1: Setup
print("\n=== Phase 1: Database and Topology Setup ===")
print("Logic: Uses schema.sql, init_db.py, db.py, mysql_storage.py for persistence.")
print("Benefit: Enables historical analysis for troubleshooting.")
net = Network()
sim = Simulator(net)
advanced_routing = AdvancedRouting(net)
advanced_qos = AdvancedQoS()
analytics = NetworkAnalytics(sim)

safe_execute(net.reset_database)
print("✅ Database reset attempted.")

# Build complex topology from test_all.py
nodes = [
    ("CORE1", "ROUTER"), ("CORE2", "ROUTER"),
    ("DIST1", "ROUTER"), ("DIST2", "ROUTER"),
    ("ACC1", "SWITCH"), ("ACC2", "SWITCH"), ("ACC3", "SWITCH"),
    ("WEB1", "HOST"), ("DB1", "HOST"),
    ("CLIENT1", "HOST"), ("CLIENT2", "HOST")
]
for n, t in nodes:
    safe_execute(net.add_node, n, t)
print("✅ Added nodes: 4 routers, 3 switches, 4 hosts.")

links = [
    ("CORE1", "DIST1", 10000, 2), ("CORE1", "DIST2", 10000, 2),
    ("CORE2", "DIST1", 10000, 2), ("CORE2", "DIST2", 10000, 2),
    ("DIST1", "ACC1", 1000, 5), ("DIST1", "ACC2", 1000, 5),
    ("DIST2", "ACC2", 1000, 5), ("DIST2", "ACC3", 1000, 5),
    ("ACC1", "WEB1", 100, 1), ("ACC2", "DB1", 100, 1),
    ("ACC2", "CLIENT1", 100, 1), ("ACC3", "CLIENT2", 100, 1)
]
for a, b, cap, lat in links:
    safe_execute(net.add_link, a, b, cap, lat)
print("✅ Added 12 links. Real-world: Models multi-layer enterprise network with core, distribution, access layers.")

# Visualize topology
if validate_nodes_links(net, [n[0] for n in nodes], [(l[0], l[1]) for l in links]):
    safe_execute(net.show_network)
    plt.pause(3.0)
    pause_for_demo("Observe complex topology visualization.")

# Phase 2: Failures
print("\n=== Phase 2: Simulating Failures ===")
print("Logic: network.py, simulator.py for failure handling.")
print("Benefit: Tests resilience for outage planning.")
safe_execute(net.fail_link, "DIST1", "ACC2")
print("✅ Link DIST1-ACC2 failed.")
safe_execute(net.show_network)
plt.pause(3.0)
pause_for_demo("Observe topology with failed link.")

safe_execute(net.recover_link, "DIST1", "ACC2")
print("✅ Link recovered.")

safe_execute(sim.start_failure_generator, node_mtbf=30, link_mtbf=20, mttr=10)
print("✅ Failure generator running.")
time.sleep(5)
safe_execute(sim.show_network_health)
plt.pause(3.0)
pause_for_demo("Observe health during failures.")
asyncio.run(sim.stop_failure_generator())
print("✅ Failure generator stopped.")

# Phase 3: Routing
print("\n=== Phase 3: Routing Algorithms ===")
print("Logic: routing.py, protocols.py, advanced_routing.py.")
print("Benefit: Optimizes paths for ISPs/data centers.")
path, cost = safe_execute(net.compute_shortest, "WEB1", "CLIENT2") or (None, float('inf'))
print(f"Shortest path WEB1->CLIENT2: {path}, Cost: {cost}.")

ecmp = safe_execute(net.compute_ecmp, "WEB1", "CLIENT2") or []
print(f"ECMP paths: {ecmp}.")

ospf_path, ospf_cost = safe_execute(Protocols.ospf_routing, net, "WEB1", "CLIENT2") or (None, float('inf'))
print(f"OSPF path: {ospf_path}, Cost: {ospf_cost}.")

safe_execute(advanced_routing.advertise_route, "10.0.0.0/24", [100, 200], "CORE2", local_pref=150)
route = safe_execute(advanced_routing.get_best_path, "10.0.0.0/24")
print(f"BGP route: {route}.")

safe_execute(advanced_routing.configure_mpls_lsp, "CORE1", "CORE2", ["CORE1", "CORE2"], "LSP1", "VOIP")
print("✅ MPLS LSP configured.")
pause_for_demo()

# Phase 4: QoS
print("\n=== Phase 4: Quality of Service ===")
print("Logic: advanced_qos.py for LLQ, CBWFQ, RSVP, DiffServ.")
print("Benefit: Prioritizes traffic for SLA compliance.")
safe_execute(advanced_qos.configure_llq, "DIST1", "VOIP", priority_queue=True, min_bandwidth=1000)
safe_execute(advanced_qos.configure_cbwfq, "DIST1", "VIDEO", min_bandwidth=5000, max_queue_depth=100)
print("✅ LLQ and CBWFQ configured on DIST1.")
safe_execute(advanced_qos.setup_rsvp_reservation, ["CORE1", "DIST1", "ACC1"], bandwidth=2000, burst=10000)
print("✅ RSVP reservation set.")
marking = safe_execute(advanced_qos.mark_packet, "VOIP", 2)
print(f"VoIP marking: {marking}.")
pause_for_demo()

# Phase 5: Traffic Patterns
print("\n=== Phase 5: Traffic Patterns ===")
print("Logic: traffic_patterns.py for HTTP, video, VoIP traffic.")
print("Benefit: Models workloads for capacity planning.")
http_results = asyncio.run(safe_execute(TrafficGenerator.generate_bursty_traffic, net, "CLIENT1", "WEB1", HTTP_TRAFFIC, duration=1.5)) or []
print(f"HTTP traffic: {len(http_results)} packets.")

video_results = asyncio.run(safe_execute(TrafficGenerator.generate_cbr_traffic, net, "CLIENT1", "DB1", HD_VIDEO_STREAM, duration=1.5)) or []
print(f"Video traffic: {len(video_results)} packets.")

voip_results = asyncio.run(safe_execute(TrafficGenerator.generate_vbr_traffic, net, "CLIENT1", "CLIENT2", VOIP_TRAFFIC, duration=1.5)) or []
print(f"VoIP traffic: {len(voip_results)} packets.")

safe_execute(sim.add_flow, "CLIENT1", "WEB1", 5, qos=2, transport="UDP", app_type="VOIP")
safe_execute(sim.add_flow, "CLIENT1", "DB1", 5, qos=1, transport="UDP", app_type="VIDEO")
asyncio.run(sim.run())
print("✅ Mixed flows simulated.")
if sim.flow_animation_steps:
    asyncio.run(safe_execute(Visualizer.animate_flows, sim.network.get_nodes(), sim.network.get_links(), sim.flow_animation_steps, speed=0.3))
    plt.pause(3.0)
    pause_for_demo("Observe flow animation.")

# Phase 6: Analytics and Dashboard
print("\n=== Phase 6: Analytics and Reporting ===")
print("Logic: analytics.py, visualizer.py for analysis and visualizations.")
print("Benefit: Monitors performance for optimization.")
safe_execute(analytics.create_flow_records)
patterns = safe_execute(analytics.analyze_traffic_patterns) or {}
print(f"Traffic patterns: {patterns}.")

safe_execute(analytics.generate_report)
metrics = safe_execute(sim.metrics) or {}
print(f"Metrics: {metrics}.")
queue_stats = advanced_qos.queue_stats
print(f"Queue stats: {queue_stats}.")
safe_execute(sim.show_performance_dashboard)
plt.pause(4.0)
pause_for_demo("Observe dashboard.")

# Phase 7: CLI Demo
print("\n=== Phase 7: Interactive CLI Demo ===")
print("Logic: cli.py for interactive management.")
print("Benefit: Allows real-time testing.")
print("Simulating CLI commands:")
safe_execute(net.add_node, "R3", "ROUTER")
safe_execute(sim.add_flow, "CLIENT1", "WEB1", 5, qos=2, transport="UDP", flow_id="flow1", app_type="VOIP")
asyncio.run(sim.run())
delivered = len(sim.flow_history)  # Simplified count
print(f"CLI flow result: {delivered} flows processed.")
safe_execute(sim.show_performance_dashboard)
plt.pause(3.0)
pause_for_demo("Observe dashboard after CLI.")

# Phase 8: Wrap-up
print("\n=== Phase 8: Benefits for Network Engineers ===")
print("- Understand: Visualizes topologies/flows (visualizer.py).")
print("- Analyze: Metrics/reports for diagnosis (analytics.py).")
print("- Monitor: Simulates failures/QoS (simulator.py).")
print("- Real-world: Models networks for planning.")
print("\n✅ Demo complete!")
plt.close('all')
pause_for_demo("End of demo.")