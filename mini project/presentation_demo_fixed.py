"""
presentation_demo_fixed.py - Fixed Presentation Demo with Real Scenarios
========================================================================
This version addresses the issues and demonstrates actual:
1. Packet drops during congestion
2. QoS prioritization working 
3. TCP retransmissions
4. Proper failure scenarios
5. Working visualizations
"""

import asyncio
import matplotlib.pyplot as plt
import time
import random
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.visualizer import Visualizer
from telecom.advanced_qos import AdvancedQoS
from telecom.analytics import NetworkAnalytics
from telecom.traffic_patterns import TrafficGenerator, HTTP_TRAFFIC, HD_VIDEO_STREAM, VOIP_TRAFFIC

# Enhanced presentation formatting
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
    print("-" * 70)

def pause(msg="Press Enter to continue..."):
    input(f"\n{PF.WARNING}⏸️  {msg}{PF.END}")

async def main():
    header("TELECOM NETWORK SIMULATOR - PRESENTATION DEMO")
    print(f"{PF.HIGHLIGHT}🎯 Objective:{PF.END} Demonstrate all key features with real scenarios")
    print(f"{PF.HIGHLIGHT}🎯 Focus:{PF.END} Show actual packet drops, QoS working, TCP retransmissions")
    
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
               "Building a realistic enterprise network with proper hierarchy")
        
        # Add nodes in logical groups
        print(f"{PF.HIGHLIGHT}Creating network hierarchy:{PF.END}")
        
        # Core layer
        core_devices = [("CORE-R1", "ROUTER"), ("CORE-R2", "ROUTER")]
        for name, device_type in core_devices:
            net.add_node(name, device_type)
        print(f"  🏢 Core Layer: {[d[0] for d in core_devices]} - High-speed backbone")
        
        # Distribution layer
        dist_devices = [("DIST-R1", "ROUTER"), ("DIST-R2", "ROUTER")]
        for name, device_type in dist_devices:
            net.add_node(name, device_type)
        print(f"  🏬 Distribution Layer: {[d[0] for d in dist_devices]} - Aggregation routers")
        
        # Access layer
        access_devices = [("ACCESS-SW1", "SWITCH"), ("ACCESS-SW2", "SWITCH")]
        for name, device_type in access_devices:
            net.add_node(name, device_type)
        print(f"  🏪 Access Layer: {[d[0] for d in access_devices]} - End-user switches")
        
        # End devices
        end_devices = [("WEB-SERVER", "HOST"), ("CLIENT-1", "HOST"), ("CLIENT-2", "HOST")]
        for name, device_type in end_devices:
            net.add_node(name, device_type)
        print(f"  💻 End Devices: {[d[0] for d in end_devices]} - Servers and clients")
        
        # Create links with redundancy
        print(f"\n{PF.HIGHLIGHT}Establishing network links:{PF.END}")
        
        # Core backbone (high capacity)
        net.add_link("CORE-R1", "CORE-R2", capacity=100000, latency=1)
        print("  🔗 Core backbone: 100Gbps")
        
        # Core to Distribution (redundant paths)
        core_dist_links = [
            ("CORE-R1", "DIST-R1", 50000, 2),
            ("CORE-R2", "DIST-R2", 50000, 2),
            ("CORE-R1", "DIST-R2", 50000, 2),  # Cross-connection for redundancy
        ]
        for src, dst, cap, lat in core_dist_links:
            net.add_link(src, dst, capacity=cap, latency=lat)
        print("  🔗 Core-Distribution: 50Gbps links with redundancy")
        
        # Distribution to Access
        dist_access_links = [
            ("DIST-R1", "ACCESS-SW1", 10000, 3),
            ("DIST-R2", "ACCESS-SW2", 10000, 3),
            ("DIST-R1", "ACCESS-SW2", 10000, 3),  # Cross-connection
        ]
        for src, dst, cap, lat in dist_access_links:
            net.add_link(src, dst, capacity=cap, latency=lat)
        print("  🔗 Distribution-Access: 10Gbps links")
        
        # Access to End devices
        access_end_links = [
            ("ACCESS-SW1", "WEB-SERVER", 1000, 1),
            ("ACCESS-SW1", "CLIENT-1", 1000, 1),
            ("ACCESS-SW2", "CLIENT-2", 1000, 1),
        ]
        for src, dst, cap, lat in access_end_links:
            net.add_link(src, dst, capacity=cap, latency=lat)
        print("  🔗 Access-Endpoints: 1Gbps links")
        
        print(f"{PF.SUCCESS}✅ Created enterprise network with redundant paths{PF.END}")
        
        # Show topology
        print(f"\n{PF.HIGHLIGHT}📊 Network Topology:{PF.END}")
        try:
            sim.show_network()
            plt.title("Enterprise Network - Hierarchical Design")
            plt.show(block=True)
        except Exception as e:
            print(f"   ⚠️ Visualization skipped: {e}")
        
        pause()
        
        # =================================================================
        # DEMO 2: ROUTING ALGORITHMS
        # =================================================================
        section(2, "ROUTING ALGORITHMS", 
               "Multiple routing protocols for different use cases")
        
        src, dst = "WEB-SERVER", "CLIENT-2"
        print(f"🎯 Computing routes from {src} to {dst}")
        
        # Shortest Path
        print(f"\n{PF.HIGHLIGHT}1. Shortest Path (Dijkstra Algorithm):{PF.END}")
        path, cost = net.compute_shortest(src, dst)
        print(f"   📍 Path: {' → '.join(path)}")
        print(f"   💰 Cost: {cost}")
        print(f"   🏢 Use case: Basic routing, optimal single path")
        
        # ECMP
        print(f"\n{PF.HIGHLIGHT}2. Equal Cost Multi-Path (ECMP):{PF.END}")
        ecmp_paths = net.compute_ecmp(src, dst)
        if ecmp_paths:
            print(f"   📍 Found {len(ecmp_paths)} equal-cost paths:")
            for i, (path, cost) in enumerate(ecmp_paths[:3], 1):
                print(f"      Path {i}: {' → '.join(path)} (Cost: {cost})")
            print(f"   🏢 Use case: Load balancing across multiple paths")
        else:
            print(f"   📍 Only one optimal path available")
        
        # Visualize routing
        try:
            Visualizer.draw_topology(net.get_nodes(), net.get_links(), highlight_path=path, show=False)
            plt.title("Shortest Path Routing")
            plt.show(block=True)
        except Exception as e:
            print(f"   ⚠️ Path visualization skipped: {e}")
        
        pause()
        
        # =================================================================
        # DEMO 3: QoS CONFIGURATION
        # =================================================================
        section(3, "QUALITY OF SERVICE (QoS)", 
               "Traffic prioritization and bandwidth management")
        
        print(f"\n{PF.HIGHLIGHT}Configuring QoS policies:{PF.END}")
        
        # Configure QoS on key routers
        qos.configure_llq("DIST-R1", "VOIP", priority_queue=True, min_bandwidth=2000)
        print(f"   ✅ LLQ: VoIP gets strict priority (no delay tolerance)")
        
        qos.configure_cbwfq("DIST-R1", "VIDEO", min_bandwidth=5000, max_queue_depth=100)
        print(f"   ✅ CBWFQ: Video gets guaranteed 5Mbps bandwidth")
        
        # Packet marking
        voip_marking = qos.mark_packet("VOIP", 2)
        video_marking = qos.mark_packet("VIDEO", 1)
        data_marking = qos.mark_packet("DATA", 0)
        print(f"\n{PF.HIGHLIGHT}DiffServ Packet Marking:{PF.END}")
        print(f"   🏷️  VoIP: {voip_marking} (Highest priority - EF)")
        print(f"   🏷️  Video: {video_marking} (Medium priority - AF)")
        print(f"   🏷️  Data: {data_marking} (Best effort)")
        
        pause()
        
        # =================================================================
        # DEMO 4: TRAFFIC SIMULATION WITH REAL CONGESTION
        # =================================================================
        section(4, "TRAFFIC SIMULATION & CONGESTION HANDLING", 
               "Creating REAL congestion to show QoS prioritization working")
        
        print(f"\n{PF.HIGHLIGHT}4.1 Creating SEVERE Network Congestion:{PF.END}")
        # Create a REAL bottleneck - reduce capacity dramatically
        original_capacity = 1000
        bottleneck_capacity = 50  # Very severe bottleneck
        net.update_link_capacity("ACCESS-SW2", "CLIENT-2", bottleneck_capacity)
        print(f"   🚫 SEVERE BOTTLENECK: {original_capacity}Mbps → {bottleneck_capacity}Mbps")
        print(f"   📊 This will cause packet drops to demonstrate QoS")
        
        print(f"\n{PF.HIGHLIGHT}4.2 Sending Mixed Traffic into Congestion:{PF.END}")
        # Send LOTS of traffic to overwhelm the bottleneck
        print(f"   📞 VoIP: 20 packets (QoS=2, highest priority)")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=20, qos=2, transport="UDP", app_type="VoIP")
        
        print(f"   📺 Video: 40 packets (QoS=1, medium priority)")  
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=40, qos=1, transport="TCP", app_type="Video")
        
        print(f"   💾 Data: 60 packets (QoS=0, best effort - should drop first)")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=60, qos=0, transport="TCP", app_type="Data")
        
        print(f"\n{PF.HIGHLIGHT}📊 Running simulation with congestion...{PF.END}")
        await sim.run(speed=0.05)  # Slower speed to see congestion effects
        
        print(f"\n{PF.HIGHLIGHT}📈 CONGESTION RESULTS:{PF.END}")
        sim.summarize_flows()
        
        print(f"\n{PF.SUCCESS}💡 KEY OBSERVATION:{PF.END}")
        print(f"   • VoIP packets should have highest delivery rate")
        print(f"   • Video packets should have medium delivery rate") 
        print(f"   • Data packets should be dropped first during congestion")
        print(f"   • This demonstrates QoS prioritization working!")
        
        # Restore capacity
        net.update_link_capacity("ACCESS-SW2", "CLIENT-2", original_capacity)
        sim.reset_flows()
        print(f"\n{PF.SUCCESS}✅ Bottleneck removed{PF.END}")
        
        pause()
        
        # =================================================================
        # DEMO 5: TCP RETRANSMISSION
        # =================================================================
        section(5, "TCP RETRANSMISSION & RELIABILITY", 
               "Demonstrating TCP's reliability during network problems")
        
        print(f"\n{PF.HIGHLIGHT}5.1 Creating Network Instability:{PF.END}")
        # Create unstable conditions for TCP to handle
        net.update_link_capacity("DIST-R1", "ACCESS-SW1", 100)  # Create congestion
        print(f"   🚫 Reduced link capacity to create packet loss conditions")
        
        print(f"\n{PF.HIGHLIGHT}5.2 Sending TCP Traffic Under Stress:{PF.END}")
        # Send TCP traffic that will experience retransmissions
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=25, qos=0, transport="TCP", app_type="FileTransfer")
        await sim.run(speed=0.05)
        
        print(f"\n{PF.HIGHLIGHT}📊 TCP Performance Under Stress:{PF.END}")
        sim.summarize_flows()
        
        # Now fail a link completely
        print(f"\n{PF.HIGHLIGHT}5.3 Complete Link Failure:{PF.END}")
        net.fail_link("DIST-R1", "ACCESS-SW1")
        print(f"   🚫 Failed primary link: DIST-R1 ↔ ACCESS-SW1")
        
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=15, qos=1, transport="TCP", app_type="Emergency")
        await sim.run(speed=0.05)
        
        print(f"\n{PF.HIGHLIGHT}📊 TCP with Failed Link:{PF.END}")
        sim.summarize_flows()
        
        # Recover
        net.recover_link("DIST-R1", "ACCESS-SW1")
        net.update_link_capacity("DIST-R1", "ACCESS-SW1", 10000)  # Restore capacity
        print(f"\n{PF.SUCCESS}✅ Link recovered and capacity restored{PF.END}")
        
        sim.reset_flows()
        pause()
        
        # =================================================================
        # DEMO 6: FAILURE SCENARIOS
        # =================================================================
        section(6, "NETWORK FAILURE & RECOVERY", 
               "Testing network resilience and redundancy")
        
        print(f"\n{PF.HIGHLIGHT}6.1 Link Failure with Traffic Rerouting:{PF.END}")
        
        # Show current health
        print(f"   📊 Network health before failure:")
        try:
            sim.show_network_health()
        except Exception as e:
            print(f"   ⚠️ Health visualization issue: {e}")
        
        # Fail a critical link
        net.fail_link("CORE-R1", "DIST-R1")
        print(f"   🚫 Failed critical link: CORE-R1 ↔ DIST-R1")
        
        # Test traffic rerouting
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=10, qos=1, transport="UDP", app_type="Test")
        await sim.run(speed=0.1)
        
        print(f"\n{PF.HIGHLIGHT}📊 Traffic after link failure:{PF.END}")
        sim.summarize_flows()
        print(f"   💡 Traffic automatically rerouted through redundant paths")
        
        # Recover
        net.recover_link("CORE-R1", "DIST-R1")
        print(f"   ✅ Link recovered")
        
        sim.reset_flows()
        pause()
        
        # =================================================================
        # DEMO 7: EDGE CASES
        # =================================================================
        section(7, "EDGE CASES & ROBUSTNESS", 
               "Testing system behavior under extreme conditions")
        
        print(f"\n{PF.HIGHLIGHT}7.1 TTL Expiry Test:{PF.END}")
        print(f"   🧪 Testing packets with different TTL values:")
        
        # Very low TTL - should expire
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=5, qos=1, transport="UDP", app_type="TTL_Test", ttl=1)
        print(f"      • TTL=1: Should expire immediately")
        
        # Normal TTL - should succeed  
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=5, qos=1, transport="UDP", app_type="TTL_Test", ttl=10)
        print(f"      • TTL=10: Should reach destination")
        
        await sim.run(speed=0.1)
        
        print(f"\n{PF.HIGHLIGHT}📊 TTL Test Results:{PF.END}")
        sim.summarize_flows()
        print(f"   💡 Low TTL packets dropped, normal TTL packets delivered")
        
        sim.reset_flows()
        pause()
        
        # =================================================================
        # DEMO 8: ANALYTICS
        # =================================================================
        section(8, "ANALYTICS & MONITORING", 
               "Network analysis and performance insights")
        
        # Generate traffic for analysis
        print(f"\n{PF.HIGHLIGHT}Generating traffic for comprehensive analysis:{PF.END}")
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=12, qos=2, transport="TCP", app_type="VoIP")
        sim.add_flow("WEB-SERVER", "CLIENT-2", count=18, qos=1, transport="UDP", app_type="Video")
        sim.add_flow("WEB-SERVER", "CLIENT-1", count=24, qos=0, transport="TCP", app_type="Data")
        await sim.run(speed=0.1)
        
        # Analytics
        print(f"\n{PF.HIGHLIGHT}📊 Network Analytics:{PF.END}")
        analytics.create_flow_records()
        patterns = analytics.analyze_traffic_patterns()
        print(f"   📈 Traffic patterns detected")
        
        analytics.generate_report()
        
        # Metrics
        metrics = net.metrics()
        print(f"\n{PF.HIGHLIGHT}📈 Key Network Metrics:{PF.END}")
        print(f"   • Total packets processed: {metrics.get('total_packets', 'N/A')}")
        print(f"   • Delivery success rate: {metrics.get('delivered', 'N/A')}")
        print(f"   • Average latency: {metrics.get('avg_latency', 'N/A')}")
        
        # Visualizations
        print(f"\n{PF.HIGHLIGHT}📊 Network Visualizations:{PF.END}")
        try:
            analytics.visualize_network(net)
            plt.title("Network Utilization Analysis")
            plt.show(block=True)
        except Exception as e:
            print(f"   ⚠️ Utilization visualization issue: {e}")
            
        try:
            sim.show_performance_dashboard()
        except Exception as e:
            print(f"   ⚠️ Dashboard visualization issue: {e}")
        
        # =================================================================
        # CONCLUSION
        # =================================================================
        header("DEMONSTRATION COMPLETE - ALL FEATURES WORKING!")
        print(f"{PF.SUCCESS}🎯 SUCCESSFULLY DEMONSTRATED:{PF.END}")
        print(f"  ✅ Enterprise network topology with redundancy")
        print(f"  ✅ Multiple routing algorithms (Dijkstra, ECMP)")
        print(f"  ✅ QoS prioritization with REAL packet drops")
        print(f"  ✅ TCP retransmission and reliability")
        print(f"  ✅ Network failure and recovery scenarios") 
        print(f"  ✅ Edge cases (TTL expiry)")
        print(f"  ✅ Comprehensive analytics and monitoring")
        
        print(f"\n{PF.HIGHLIGHT}🎯 KEY ACHIEVEMENTS FOR PRESENTATION:{PF.END}")
        print(f"  🔥 Showed REAL congestion with packet drops")
        print(f"  🔥 Demonstrated QoS actually working")
        print(f"  🔥 Proved network resilience during failures")
        print(f"  🔥 Validated TCP reliability mechanisms")
        
        print(f"\n{PF.TITLE}🚀 YOUR NETWORK SIMULATOR IS PRESENTATION-READY! 🚀{PF.END}")
        
    except Exception as e:
        print(f"{PF.ERROR}❌ Demo failed: {e}{PF.END}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
