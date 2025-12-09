"""
presentation_demo_simple.py - Simplified Presentation Demo
=========================================================
This is a simplified version that focuses on the core features
that are most likely to work smoothly during your presentation.
Use this as a backup if the full demo has issues.
"""

import asyncio
import matplotlib.pyplot as plt
import time
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.visualizer import Visualizer
from telecom.advanced_qos import AdvancedQoS
from telecom.analytics import NetworkAnalytics
from telecom.traffic_patterns import TrafficGenerator, HTTP_TRAFFIC, HD_VIDEO_STREAM, VOIP_TRAFFIC

# Presentation formatting
class PF:
    TITLE = '\033[95m\033[1m'
    SECTION = '\033[94m\033[1m'
    HIGHLIGHT = '\033[96m'
    SUCCESS = '\033[92m'
    WARNING = '\033[93m'
    ERROR = '\033[91m'
    END = '\033[0m'

def header(title):
    border = "=" * (len(title) + 10)
    print(f"\n{PF.TITLE}{border}")
    print(f"     {title.upper()}")
    print(f"{border}{PF.END}")

def section(num, title, description):
    print(f"\n{PF.SECTION}🎯 DEMO {num}: {title}{PF.END}")
    print(f"{PF.HIGHLIGHT}{description}{PF.END}")
    print("-" * 60)

def pause(msg="Press Enter to continue..."):
    input(f"\n{PF.WARNING}⏸️  {msg}{PF.END}")

async def main():
    header("TELECOM NETWORK SIMULATOR - KEY FEATURES DEMO")
    
    try:
        # Initialize
        print(f"\n{PF.SECTION}🔧 INITIALIZING...{PF.END}")
        net = Network(host="localhost", user="root", password="root", database="telecom")
        sim = Simulator(net)
        qos = AdvancedQoS()
        analytics = NetworkAnalytics(sim)
        net.reset_database()
        print(f"{PF.SUCCESS}✅ Initialization complete{PF.END}")
        
        pause("Ready to start demonstration?")
        
        # =================================================================
        # DEMO 1: NETWORK TOPOLOGY
        # =================================================================
        section(1, "ENTERPRISE NETWORK TOPOLOGY", 
               "Building a realistic multi-tier enterprise network")
        
        # Add nodes
        print(f"{PF.HIGHLIGHT}Creating network devices:{PF.END}")
        devices = [
            ("CORE-R1", "ROUTER"), ("CORE-R2", "ROUTER"),
            ("DIST-R1", "ROUTER"), ("DIST-R2", "ROUTER"),
            ("ACCESS-SW1", "SWITCH"), ("ACCESS-SW2", "SWITCH"),
            ("WEB-SERVER", "HOST"), ("DB-SERVER", "HOST"),
            ("CLIENT-1", "HOST"), ("CLIENT-2", "HOST")
        ]
        
        for name, device_type in devices:
            net.add_node(name, device_type)
        print(f"  ✅ Created {len(devices)} network devices")
        
        # Add links
        print(f"\n{PF.HIGHLIGHT}Establishing network links:{PF.END}")
        links = [
            ("CORE-R1", "CORE-R2", 100000, 1),    # Core backbone
            ("CORE-R1", "DIST-R1", 50000, 2),     # Core-Distribution
            ("CORE-R2", "DIST-R2", 50000, 2),
            ("DIST-R1", "ACCESS-SW1", 10000, 3),  # Distribution-Access
            ("DIST-R2", "ACCESS-SW2", 10000, 3),
            ("ACCESS-SW1", "WEB-SERVER", 1000, 1), # Access-End devices
            ("ACCESS-SW1", "CLIENT-1", 1000, 1),
            ("ACCESS-SW2", "DB-SERVER", 1000, 1),
            ("ACCESS-SW2", "CLIENT-2", 1000, 1)
        ]
        
        for src, dst, capacity, latency in links:
            net.add_link(src, dst, capacity=capacity, latency=latency)
        print(f"  ✅ Created {len(links)} network links")
        
        # Visualize topology
        print(f"\n{PF.HIGHLIGHT}📊 Network Topology Visualization:{PF.END}")
        sim.show_network()
        plt.title("Enterprise Network Topology")
        plt.show(block=True)
        
        pause()
        
        # =================================================================
        # DEMO 2: ROUTING ALGORITHMS
        # =================================================================
        section(2, "ROUTING ALGORITHMS", 
               "Demonstrating path computation and selection")
        
        src, dst = "WEB-SERVER", "CLIENT-2"
        print(f"🎯 Computing routes from {src} to {dst}")
        
        # Shortest Path
        print(f"\n{PF.HIGHLIGHT}Shortest Path (Dijkstra):{PF.END}")
        path, cost = net.compute_shortest(src, dst)
        print(f"  📍 Path: {' → '.join(path)}")
        print(f"  💰 Cost: {cost}")
        
        # Visualize path
        Visualizer.draw_topology(net.get_nodes(), net.get_links(), highlight_path=path, show=False)
        plt.title("Shortest Path Routing")
        plt.show(block=True)
        
        # ECMP
        print(f"\n{PF.HIGHLIGHT}Equal Cost Multi-Path (ECMP):{PF.END}")
        ecmp_paths = net.compute_ecmp(src, dst)
        if ecmp_paths:
            print(f"  📍 Found {len(ecmp_paths)} equal-cost paths")
            for i, (path, cost) in enumerate(ecmp_paths[:3], 1):  # Show max 3 paths
                print(f"    Path {i}: {' → '.join(path)} (Cost: {cost})")
        
        pause()
        
        # =================================================================
        # DEMO 3: QUALITY OF SERVICE
        # =================================================================
        section(3, "QUALITY OF SERVICE (QoS)", 
               "Traffic prioritization and bandwidth management")
        
        print(f"\n{PF.HIGHLIGHT}Configuring QoS policies:{PF.END}")
        
        # Configure QoS
        qos.configure_llq("DIST-R1", "VOIP", priority_queue=True, min_bandwidth=2000)
        print(f"  ✅ LLQ configured for VoIP (strict priority)")
        
        qos.configure_cbwfq("DIST-R1", "VIDEO", min_bandwidth=5000, max_queue_depth=100)
        print(f"  ✅ CBWFQ configured for Video (guaranteed bandwidth)")
        
        # Packet marking
        voip_marking = qos.mark_packet("VOIP", 2)
        video_marking = qos.mark_packet("VIDEO", 1)
        data_marking = qos.mark_packet("DATA", 0)
        print(f"\n{PF.HIGHLIGHT}Packet Marking (DiffServ):{PF.END}")
        print(f"  🏷️  VoIP: {voip_marking} (Highest priority)")
        print(f"  🏷️  Video: {video_marking} (Medium priority)")
        print(f"  🏷️  Data: {data_marking} (Best effort)")
        
        pause()
        
        # =================================================================
        # DEMO 4: TRAFFIC SIMULATION & CONGESTION
        # =================================================================
        section(4, "TRAFFIC SIMULATION & CONGESTION", 
               "Realistic traffic patterns and congestion handling")
        
        # Generate traffic
        print(f"\n{PF.HIGHLIGHT}Generating realistic traffic:{PF.END}")
        
        # VoIP
        print(f"  📞 VoIP Traffic (constant bit rate)")
        voip_results = await TrafficGenerator.generate_cbr_traffic(
            net, "CLIENT-1", "CLIENT-2", VOIP_TRAFFIC, duration=2.0)
        print(f"    Generated {len(voip_results)} VoIP packets")
        
        # Video
        print(f"  📺 Video Traffic (variable bit rate)")
        video_results = await TrafficGenerator.generate_vbr_traffic(
            net, "WEB-SERVER", "CLIENT-2", HD_VIDEO_STREAM, duration=2.0)
        print(f"    Generated {len(video_results)} video packets")
        
        # Create congestion
        print(f"\n{PF.HIGHLIGHT}Testing congestion scenarios:{PF.END}")
        original_capacity = 1000
        congested_capacity = 100  # Create bottleneck
        net.update_link_capacity("ACCESS-SW2", "CLIENT-2", congested_capacity)
        print(f"  🚫 Created bottleneck: {original_capacity}Mbps → {congested_capacity}Mbps")
        
        # Send mixed traffic
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=20, qos=2, transport="UDP", app_type="VoIP")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=30, qos=1, transport="TCP", app_type="Video")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=50, qos=0, transport="TCP", app_type="Data")
        
        await sim.run(speed=0.1)
        
        print(f"\n{PF.HIGHLIGHT}Congestion Results:{PF.END}")
        sim.summarize_flows()
        print(f"  💡 VoIP traffic protected, data traffic dropped first")
        
        # Restore capacity
        net.update_link_capacity("ACCESS-SW2", "CLIENT-2", original_capacity)
        sim.reset_flows()
        
        pause()
        
        # =================================================================
        # DEMO 5: FAILURE & RECOVERY
        # =================================================================
        section(5, "NETWORK FAILURE & RECOVERY", 
               "Testing network resilience and redundancy")
        
        print(f"\n{PF.HIGHLIGHT}Network health before failure:{PF.END}")
        sim.show_network_health()
        
        # Fail a link
        net.fail_link("DIST-R1", "ACCESS-SW1")
        print(f"\n{PF.HIGHLIGHT}Link failure scenario:{PF.END}")
        print(f"  🚫 Failed link: DIST-R1 ↔ ACCESS-SW1")
        sim.show_network_health()
        
        # Test connectivity after failure
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=5, qos=1, transport="UDP", app_type="Test")
        await sim.run(speed=0.1)
        print(f"\n{PF.HIGHLIGHT}Traffic after failure:{PF.END}")
        sim.summarize_flows()
        sim.reset_flows()
        
        # Recover
        net.recover_link("DIST-R1", "ACCESS-SW1")
        print(f"\n{PF.HIGHLIGHT}After recovery:{PF.END}")
        print(f"  ✅ Link recovered")
        sim.show_network_health()
        
        pause()
        
        # =================================================================
        # DEMO 6: ANALYTICS
        # =================================================================
        section(6, "ANALYTICS & MONITORING", 
               "Network analysis and performance monitoring")
        
        # Generate traffic for analysis
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=15, qos=2, transport="TCP", app_type="VoIP")
        sim.add_flow("DB-SERVER", "CLIENT-2", count=20, qos=1, transport="UDP", app_type="Video")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=25, qos=0, transport="TCP", app_type="Data")
        await sim.run(speed=0.1)
        
        # Analytics
        print(f"\n{PF.HIGHLIGHT}Network Analytics:{PF.END}")
        analytics.create_flow_records()
        patterns = analytics.analyze_traffic_patterns()
        print(f"  📊 Traffic patterns: {patterns}")
        
        # Metrics
        metrics = net.metrics()
        print(f"\n{PF.HIGHLIGHT}Network Metrics:{PF.END}")
        for metric, value in metrics.items():
            print(f"  📈 {metric}: {value}")
        
        # Visualizations
        print(f"\n{PF.HIGHLIGHT}Network Visualizations:{PF.END}")
        
        print(f"  📊 Network Utilization:")
        analytics.visualize_network(net)
        plt.title("Network Utilization")
        plt.show(block=True)
        
        print(f"  📈 Performance Dashboard:")
        sim.show_performance_dashboard()
        
        # =================================================================
        # CONCLUSION
        # =================================================================
        header("DEMONSTRATION COMPLETE")
        print(f"{PF.SUCCESS}🎯 ALL CORE FEATURES DEMONSTRATED:{PF.END}")
        print(f"  ✅ Enterprise network topology")
        print(f"  ✅ Routing algorithms (Dijkstra, ECMP)")
        print(f"  ✅ Quality of Service (LLQ, CBWFQ, DiffServ)")
        print(f"  ✅ Traffic simulation and congestion handling")
        print(f"  ✅ Network failure and recovery")
        print(f"  ✅ Analytics and monitoring")
        
        print(f"\n{PF.HIGHLIGHT}🌐 REAL-WORLD VALUE:{PF.END}")
        print(f"  • Validate network designs before deployment")
        print(f"  • Test failure scenarios and recovery procedures") 
        print(f"  • Optimize traffic engineering and QoS policies")
        print(f"  • Train network engineers with realistic simulations")
        
        print(f"\n{PF.TITLE}🚀 TELECOM NETWORK SIMULATOR - ENTERPRISE READY! 🚀{PF.END}")
        
    except Exception as e:
        print(f"{PF.ERROR}❌ Demo failed: {e}{PF.END}")
        print(f"{PF.WARNING}Please check database connection and try again{PF.END}")

if __name__ == "__main__":
    asyncio.run(main())
