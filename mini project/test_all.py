"""
🚀 TELECOM NETWORK SIMULATOR - PRESENTATION DEMO 🚀
===============================================
Professional demonstration of enterprise-grade network simulation features:

📋 PRESENTATION AGENDA:
1. 🏗️  NETWORK TOPOLOGY - Multi-tier enterprise architecture
2. 🛤️  ROUTING PROTOCOLS - Dijkstra, ECMP, OSPF, BGP, MPLS comparison
3. ⚡ QOS MECHANISMS - LLQ, CBWFQ, RSVP, DiffServ marking
4. 📊 TRAFFIC PATTERNS - Bursty HTTP, CBR Video, VBR VoIP simulation
5. 🔄 TCP RELIABILITY - Retransmission and congestion control
6. 🌐 MULTIPATH ROUTING - Load balancing and redundancy
7. ⚠️  CONGESTION MANAGEMENT - Intelligent packet dropping with QoS
8. 🔧 FAILURE RECOVERY - Link/node failures with automatic rerouting
9. 🎯 EDGE CASES - TTL expiry, loops, overload conditions
10. 📈 ANALYTICS - Real-time monitoring, dashboards, reports

Each section demonstrates distinct functionality with clear real-world applications.
No repetition - each demo shows unique capabilities for maximum presentation impact.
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

# ANSI color codes for professional presentation UI
class C:
    HEADER = '\033[95m'    # Purple headers
    BLUE = '\033[94m'      # Blue for real-world scenarios
    CYAN = '\033[96m'      # Cyan for technical details
    GREEN = '\033[92m'     # Green for success
    YELLOW = '\033[93m'    # Yellow for demonstrations
    RED = '\033[91m'       # Red for failures/alerts
    END = '\033[0m'        # Reset color
    BOLD = '\033[1m'       # Bold text
    UNDERLINE = '\033[4m'  # Underlined text

def print_demo_section(step_num, title, technical_focus, business_value, pause=True):
    """Prints a professional demo section header for presentations."""
    print(f"\n{C.HEADER}{C.BOLD}{'='*80}{C.END}")
    print(f"{C.HEADER}{C.BOLD}📋 DEMO {step_num}: {title.upper()}{C.END}")
    print(f"{C.HEADER}{C.BOLD}{'='*80}{C.END}")
    print(f"{C.CYAN}🔧 Technical Implementation:{C.END} {technical_focus}")
    print(f"{C.BLUE}💼 Business Value:{C.END} {business_value}")
    print(f"{C.HEADER}{'='*80}{C.END}\n")
    
    if pause:
        input(f"{C.YELLOW}▶️  Press ENTER to start demonstration...{C.END}")

def print_result(message, status="info"):
    """Print formatted results with status indicators."""
    icons = {"success": "✅", "error": "❌", "warning": "⚠️", "info": "ℹ️"}
    colors = {"success": C.GREEN, "error": C.RED, "warning": C.YELLOW, "info": C.CYAN}
    print(f"{colors.get(status, C.CYAN)}{icons.get(status, 'ℹ️')} {message}{C.END}")

async def wait_for_demo():
    """Add presentation pause between demonstrations."""
    input(f"\n{C.YELLOW}⏸️  Press ENTER to continue to next demonstration...{C.END}\n")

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

    async def maybe_animate():
        """If the simulator produced animation steps, run the animator."""
        try:
            steps = getattr(sim, 'flow_animation_steps', None)
            if steps:
                await Visualizer.animate_flows(net.get_nodes(), net.get_links(), steps, speed=0.08)
        except Exception as e:
            print(f"⚠️ Animation failed: {e}")

    # Reset DB
    print_step("STEP 1: DATABASE SETUP",
               "Resets database for clean testing.",
               "Engineers reset data for reproducible tests or troubleshooting.")
    net.reset_database()
    print(f"{C.GREEN}✅ Database reset complete{C.END}\n")

    # Add nodes for complex topology
    print_step("STEP 2: BUILDING NETWORK TOPOLOGY",
               "Adds routers, switches, hosts with types.",
               "Models hierarchical enterprise network (core, distribution, access layers).")
    nodes = [
        ("CORE1", "ROUTER"), ("CORE2", "ROUTER"),
        ("DIST1", "ROUTER"), ("DIST2", "ROUTER"),
        ("ACC1", "SWITCH"), ("ACC2", "SWITCH"), ("ACC3", "SWITCH"),
        ("WEB1", "HOST"), ("DB1", "HOST"),
        ("CLIENT1", "HOST"), ("CLIENT2", "HOST")
    ]
    for n, t in nodes:
        net.add_node(n, t)
    print(f"{C.GREEN}✅ Added all nodes (4 routers, 3 switches, 4 hosts){C.END}")

    # Quick topology visualization before links
    print(f"\n{C.YELLOW}Visualizing nodes only (visualizer.py):{C.END}")
    Visualizer.draw_topology(net.get_nodes(), [], show=False)
    plt.title("Nodes Only")
    # show until closed by user for presentation
    plt.show(block=True)

    # Add links
    print(f"\n{C.CYAN}Logic:{C.END} Adds links with capacity/latency constraints.")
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
    print(f"{C.GREEN}✅ Added all links (12 links with varying capacities){C.END}")

    # Full network visualization
    print(f"\n{C.YELLOW}Visualizing complete topology:{C.END}")
    sim.show_network()
    plt.title("Complete Network Topology")
    plt.show(block=True)
    print(f"{C.BLUE}Real-world:{C.END} Visualizes network design for planning and documentation.\n")

    # STEP 3: ROUTING DEMONSTRATION (routing.py, protocols.py, advanced_routing.py)
    print_step("STEP 3: ROUTING DEMONSTRATION",
               "Computes paths using Dijkstra, Yen’s k-shortest, ECMP, OSPF-like, BGP, MPLS.",
               "Engineers use these for traffic engineering, load balancing, and inter-domain routing in ISPs.")

    # Shortest Path
    print(f"\n{C.YELLOW}Shortest Path (routing.py - dijkstra):{C.END}")
    path, cost = net.compute_shortest("WEB1", "CLIENT2")
    print(f"Path WEB1->CLIENT2: {path}, Cost: {cost}")
    Visualizer.draw_topology(net.get_nodes(), net.get_links(), highlight_path=path, show=False)
    plt.title("Shortest Path Highlighted")
    plt.show(block=True)

    # ECMP
    print(f"\n{C.YELLOW}ECMP (routing.py - equal_cost_multi_path):{C.END}")
    ecmp = net.compute_ecmp("WEB1", "CLIENT2")
    print(f"ECMP paths: {ecmp}. {C.BLUE}Real-world:{C.END} Distributes traffic for high availability.")

    # OSPF-like
    print(f"\n{C.YELLOW}OSPF-like (protocols.py - ospf_routing):{C.END}")
    ospf_path, ospf_cost = Protocols.ospf_routing(net, "WEB1", "CLIENT2")
    print(f"OSPF Path: {ospf_path}, Cost: {ospf_cost}. {C.BLUE}Real-world:{C.END} Link-state routing for fast convergence.")

    # BGP
    print(f"\n{C.YELLOW}BGP (advanced_routing.py - advertise_route, get_best_path):{C.END}")
    advanced_routing.setup_bgp_session(100, 200, "peer")
    advanced_routing.advertise_route("10.0.0.0/24", [100, 200], "DIST2", local_pref=150)
    route = advanced_routing.get_best_path("10.0.0.0/24")
    print(f"BGP route: {route}. {C.BLUE}Real-world:{C.END} Policy-based routing for AS peering.")

    # MPLS
    print(f"\n{C.YELLOW}MPLS LSP (advanced_routing.py - configure_mpls_lsp):{C.END}")
    advanced_routing.configure_mpls_lsp("CORE1", "CORE2", ["CORE1", "DIST1", "CORE2"], "LSP_VOIP", "VOIP")
    print(f"{C.GREEN}✅ MPLS LSP configured.{C.END} {C.BLUE}Real-world:{C.END} Label switching for VPNs and traffic engineering.")
    print("\n")

    # STEP 4: QOS DEMONSTRATION (advanced_qos.py)
    print_step("STEP 4: QOS DEMONSTRATION",
               "Configures LLQ, CBWFQ, RSVP, and packet marking.",
               "Ensures priority for VoIP/video in mixed traffic, preventing jitter/loss in congested networks.")

    # Configure LLQ and CBWFQ
    qos.configure_llq("DIST1", "VOIP", priority_queue=True, min_bandwidth=1000)
    qos.configure_cbwfq("DIST1", "VIDEO", min_bandwidth=5000, max_queue_depth=100)
    print(f"{C.GREEN}✅ LLQ for VOIP and CBWFQ for VIDEO configured on DIST1.{C.END} {C.BLUE}Real-world:{C.END} Strict priority for voice, weighted fairness for video.")

    # RSVP reservation
    path = ["CORE1", "DIST1", "ACC1"]
    qos.setup_rsvp_reservation(path, bandwidth=2000, burst=10000)
    print(f"{C.GREEN}✅ RSVP reservation on path.{C.END} {C.BLUE}Real-world:{C.END} Reserves bandwidth end-to-end for streams.")

    # Packet marking
    marking = qos.mark_packet("VOIP", 2)
    print(f"VoIP packet marked: {marking}. {C.BLUE}Real-world:{C.END} DiffServ for class-based forwarding.")
    print("\n")

    # STEP 5: TRAFFIC PATTERNS (traffic_patterns.py)
    print_step("STEP 5: TRAFFIC PATTERNS DEMONSTRATION",
               "Generates bursty, CBR, VBR patterns with profiles.",
               "Simulates web, video, voice traffic for load testing and capacity planning.")

    # Bursty (HTTP)
    print(f"\n{C.YELLOW}Bursty Traffic (e.g., web browsing):{C.END}")
    bursty_results = await TrafficGenerator.generate_bursty_traffic(net, "CLIENT1", "WEB1", HTTP_TRAFFIC, duration=2.0)
    print(f"Results: {len(bursty_results)} packets sent. {C.BLUE}Real-world:{C.END} Models page loads with bursts.")

    # CBR (Video)
    print(f"\n{C.YELLOW}CBR Traffic (e.g., constant streaming):{C.END}")
    cbr_results = await TrafficGenerator.generate_cbr_traffic(net, "CLIENT1", "DB1", HD_VIDEO_STREAM, duration=2.0)
    print(f"Results: {len(cbr_results)} packets. {C.BLUE}Real-world:{C.END} Ensures steady bandwidth for video calls.")

    # VBR (VoIP)
    print(f"\n{C.YELLOW}VBR Traffic (e.g., voice with varying rates):{C.END}")
    vbr_results = await TrafficGenerator.generate_vbr_traffic(net, "CLIENT1", "CLIENT2", VOIP_TRAFFIC, duration=2.0)
    print(f"Results: {len(vbr_results)} packets. {C.BLUE}Real-world:{C.END} Simulates speech patterns with low jitter requirements.")
    print("\n")

    # STEP 6: TCP RETRY DEMONSTRATION (protocols.py, simulator.py)
    print_step("STEP 6: TCP RETRY FOR RETRANSMISSION",
               "protocols.py handles TCP retries with backoff after failure/congestion.",
               "Demonstrates reliability in unreliable networks, e.g., during outages.")

    # Simulate failure during TCP flow
    print(f"\n{C.YELLOW}Sending TCP flow and inducing failure:{C.END}")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Initial flow summary:{C.END}")
    sim.summarize_flows()

    # Fail link and retry
    net.fail_link("DIST1", "ACC1")
    print(f"\n{C.RED}❌ Failed link DIST1-ACC1. Now retrying TCP flow.{C.END}")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after failure (drops/retries):{C.END}")
    sim.summarize_flows()

    # Recover and retry
    net.recover_link("DIST1", "ACC1")
    print(f"\n{C.GREEN}✅ Recovered link. Retrying TCP flow.{C.END}")
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after recovery (successful retransmission):{C.END}")
    sim.summarize_flows()
    sim.reset_flows()
    print(f"{C.BLUE}Real-world:{C.END} Shows TCP resilience in WAN links with intermittent failures.")
    print("\n")

    # STEP 7: MULTIPATH ROUTING (routing.py)
    print_step("STEP 7: MULTIPATH ROUTING DEMONSTRATION",
               "routing.py computes k-shortest paths and ECMP for distribution.",
               "Load balances traffic in redundant networks like data centers.")

    # Send flow and analyze paths
    sim.add_flow("WEB1", "CLIENT2", count=20, qos=2, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    await maybe_animate()
    paths_used = {}
    if sim.flows:
        flow_id_to_check = sim.flows[0].get("flow_id")
        if flow_id_to_check and net._flow_stats.get(flow_id_to_check):
            for stat in net._flow_stats.get(flow_id_to_check, []):
                if "path" in stat:
                    path_key = "->".join(stat["path"])
                    paths_used[path_key] = paths_used.get(path_key, 0) + 1
    print(f"Path distribution: {paths_used}. {C.BLUE}Real-world:{C.END} Even distribution prevents hotspots.")
    sim.summarize_flows()
    sim.reset_flows()
    print("\n")

    # STEP 8: CONGESTION WITH SELECTIVE DROPS (advanced_qos.py, simulator.py)
    print_step("STEP 8: CONGESTION SCENARIOS WITH DROPS",
               "advanced_qos.py uses WRED, LLQ, CBWFQ to drop low-priority packets first.",
               "Protects critical traffic (VoIP) during congestion in oversubscribed links.")

    # Create bottleneck
    net.update_link_capacity("DIST1", "ACC2", 50)  # Severe congestion
    print(f"\n{C.YELLOW}✅ Created bottleneck on DIST1-ACC2 (capacity=50).{C.END}")

    # Send mixed QoS traffic
    print(f"\n{C.YELLOW}Sending mixed traffic (high: VoIP, medium: Video, low: Bulk):{C.END}")
    sim.add_flow("WEB1", "CLIENT1", count=20, qos=2, transport="TCP", app_type="VoIP")
    sim.add_flow("DB1", "CLIENT1", count=30, qos=1, transport="UDP", app_type="Video")
    sim.add_flow("WEB1", "CLIENT1", count=50, qos=0, transport="TCP", app_type="Bulk")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow performance under congestion (low QoS drops more):{C.END}")
    sim.summarize_flows()
    print(f"Queue stats (drops): {qos.queue_stats}. {C.BLUE}Real-world:{C.END} Shows VoIP protected, bulk dropped.")
    sim.reset_flows()

    # Restore capacity
    net.update_link_capacity("DIST1", "ACC2", 1000)
    print(f"{C.GREEN}✅ Restored capacity.{C.END}")
    print("\n")

    # STEP 9: FAILURES AND RECOVERY (network.py, simulator.py)
    print_step("STEP 9: FAILURES AND RECOVERY DEMONSTRATION",
               "Fail/recover nodes/links, test rerouting.",
               "Simulates outages for MTTR analysis in production networks.")

    # Fail node and test
    net.fail_node("DIST1")
    print(f"\n{C.RED}❌ Failed node DIST1.{C.END}")
    sim.show_network_health() # Show health immediately after failure
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=2, transport="TCP", app_type="VoIP")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after node failure:{C.END}")
    sim.summarize_flows()

    # Recover and test
    net.recover_node("DIST1")
    print(f"\n{C.GREEN}✅ Recovered node DIST1.{C.END}")
    sim.show_network_health() # Show health after recovery
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=2, transport="TCP", app_type="VoIP")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after recovery:{C.END}")
    sim.summarize_flows()
    sim.reset_flows()

    # Fail multiple links
    net.fail_link("DIST1", "ACC1")
    net.fail_link("DIST2", "ACC3")
    print(f"\n{C.RED}❌ Failed multiple links.{C.END}")
    sim.show_network_health()
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=1, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after link failures:{C.END}")
    sim.summarize_flows()

    # Recover
    net.recover_link("DIST1", "ACC1")
    net.recover_link("DIST2", "ACC3")
    print(f"\n{C.GREEN}✅ Recovered links.{C.END}")
    sim.show_network_health()
    sim.add_flow("WEB1", "CLIENT1", count=5, qos=1, transport="UDP", app_type="Video")
    await sim.run(speed=0.1)
    await maybe_animate()
    print(f"{C.CYAN}Flow after recovery:{C.END}")
    sim.summarize_flows()
    sim.reset_flows()
    print(f"{C.BLUE}Real-world:{C.END} Tests failover in redundant designs.")
    print("\n")

    # STEP 10: EDGE CASES (simulator.py, models.py)
    print_step("STEP 10: EDGE CASES DEMONSTRATION",
               "Tests TTL expiry, mixed loads.",
               "Ensures robustness in extreme conditions like loops or overloads.")

    # TTL expiry
    print(f"\n{C.YELLOW}TTL Expiry (models.py - Packet.ttl):{C.END}")
    sim.add_flow("WEB1", "CLIENT2", count=3, qos=2, transport="TCP", app_type="Test", ttl=2)  # Low TTL: drops
    sim.add_flow("WEB1", "CLIENT2", count=3, qos=2, transport="TCP", app_type="Test", ttl=16)  # Normal: succeeds
    await sim.run(speed=0.1)
    print(f"{C.CYAN}TTL Test Results (low TTL drops):{C.END}")
    sim.summarize_flows()
    sim.reset_flows()

    # Mixed load
    print(f"\n{C.YELLOW}Mixed Load (different QoS/transports):{C.END}")
    for i in range(3):
        sim.add_flow("WEB1", "CLIENT1", count=3, qos=i, transport="TCP", app_type="Test")
        sim.add_flow("WEB1", "CLIENT1", count=3, qos=i, transport="UDP", app_type="Test")
    await sim.run(speed=0.1)
    print(f"{C.CYAN}Mixed Load Results:{C.END}")
    sim.summarize_flows()
    sim.reset_flows()
    print(f"{C.BLUE}Real-world:{C.END} Validates handling of diverse traffic in heterogeneous networks.")
    print("\n")

    # STEP 11: ANALYTICS & VISUALIZATIONS (analytics.py, visualizer.py)
    print_step("STEP 11: ANALYTICS & VISUALIZATIONS",
               "Generates flow records, patterns, reports, and dashboards.",
               "Monitors and analyzes for performance tuning and anomaly detection.")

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
    print(f"\n{C.YELLOW}Visualizing Network Utilization:{C.END}")
    analytics.visualize_network(net)
    plt.title("Network Utilization")
    plt.show(block=True) # Block for presentation

    print(f"\n{C.YELLOW}Visualizing Health:{C.END}")
    sim.show_network_health() # Already blocks

    print(f"\n{C.YELLOW}Performance Dashboard:{C.END}")
    sim.show_performance_dashboard() # Already blocks

    print(f"\n{C.YELLOW}Time Series Metrics:{C.END}")
    await sim.plot_time_series_metrics() # Already blocks

    print(f"\n{C.BLUE}Real-world:{C.END} Dashboards for NOC monitoring and reports for audits.")
    print(f"\n{C.GREEN}{C.BOLD}✅ Test Run Complete! All features demonstrated with real-world scenarios.{C.END}")

if __name__ == "__main__":
    asyncio.run(main())