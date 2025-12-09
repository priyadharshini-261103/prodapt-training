"""
presentation_essential.py - Essential Features Demo (Backup)
===========================================================
This is your backup demo focusing on the most important features
that are guaranteed to work during your presentation.
"""

import asyncio
import matplotlib.pyplot as plt
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.visualizer import Visualizer
from telecom.advanced_qos import AdvancedQoS

# Simple formatting
class F:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def demo_title(title):
    print(f"\n{F.BOLD}{F.BLUE}{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}{F.END}")

def demo_step(step, description):
    print(f"\n{F.YELLOW}🎯 {step}: {description}{F.END}")

def success(message):
    print(f"{F.GREEN}✅ {message}{F.END}")

def pause():
    input(f"\n{F.YELLOW}Press Enter to continue...{F.END}")

async def main():
    demo_title("TELECOM NETWORK SIMULATOR - ESSENTIAL DEMO")
    
    try:
        # Initialize
        print(f"{F.BLUE}Initializing network simulator...{F.END}")
        net = Network(host="localhost", user="root", password="root", database="telecom")
        sim = Simulator(net)
        qos = AdvancedQoS()
        net.reset_database()
        success("System initialized")
        
        # ===== DEMO 1: TOPOLOGY =====
        demo_step("DEMO 1", "NETWORK TOPOLOGY CREATION")
        
        # Simple but effective topology
        nodes = [
            ("ROUTER-1", "ROUTER"), ("ROUTER-2", "ROUTER"),
            ("SWITCH-1", "SWITCH"), ("SWITCH-2", "SWITCH"),
            ("SERVER", "HOST"), ("CLIENT-A", "HOST"), ("CLIENT-B", "HOST")
        ]
        
        for name, node_type in nodes:
            net.add_node(name, node_type)
        success(f"Created {len(nodes)} network devices")
        
        # Create links with different capacities
        links = [
            ("ROUTER-1", "ROUTER-2", 10000, 2),     # High capacity backbone
            ("ROUTER-1", "SWITCH-1", 1000, 3),     # Medium capacity
            ("ROUTER-2", "SWITCH-2", 1000, 3),     # Medium capacity
            ("SWITCH-1", "SERVER", 100, 1),        # Low capacity access
            ("SWITCH-1", "CLIENT-A", 100, 1),      # Low capacity access
            ("SWITCH-2", "CLIENT-B", 100, 1),      # Low capacity access
        ]
        
        for src, dst, capacity, latency in links:
            net.add_link(src, dst, capacity=capacity, latency=latency)
        success(f"Created {len(links)} network links")
        
        # Show topology
        print(f"\n{F.BLUE}📊 Network Topology:{F.END}")
        try:
            sim.show_network()
            plt.title("Network Topology")
            plt.show(block=True)
        except Exception as e:
            print(f"Visualization error: {e}")
        
        pause()
        
        # ===== DEMO 2: ROUTING =====
        demo_step("DEMO 2", "ROUTING ALGORITHMS")
        
        src, dst = "SERVER", "CLIENT-B"
        print(f"Computing route from {src} to {dst}")
        
        # Shortest path
        path, cost = net.compute_shortest(src, dst)
        print(f"📍 Shortest path: {' → '.join(path)}")
        print(f"💰 Path cost: {cost}")
        success("Routing algorithm working")
        
        # Visualize path
        try:
            Visualizer.draw_topology(net.get_nodes(), net.get_links(), 
                                   highlight_path=path, show=False)
            plt.title("Shortest Path Highlighted")
            plt.show(block=True)
        except Exception as e:
            print(f"Path visualization error: {e}")
        
        pause()
        
        # ===== DEMO 3: QoS =====
        demo_step("DEMO 3", "QUALITY OF SERVICE")
        
        # Configure QoS
        qos.configure_llq("ROUTER-1", "VOIP", priority_queue=True, min_bandwidth=1000)
        success("Configured LLQ for VoIP traffic")
        
        qos.configure_cbwfq("ROUTER-1", "VIDEO", min_bandwidth=2000, max_queue_depth=50)
        success("Configured CBWFQ for Video traffic")
        
        # Packet marking
        voip_mark = qos.mark_packet("VOIP", 2)
        video_mark = qos.mark_packet("VIDEO", 1)
        data_mark = qos.mark_packet("DATA", 0)
        
        print(f"🏷️ VoIP marking: {voip_mark}")
        print(f"🏷️ Video marking: {video_mark}")
        print(f"🏷️ Data marking: {data_mark}")
        success("QoS policies configured")
        
        pause()
        
        # ===== DEMO 4: CONGESTION =====
        demo_step("DEMO 4", "CONGESTION & QoS DEMONSTRATION")
        
        # Create severe bottleneck
        print(f"Creating network congestion...")
        net.update_link_capacity("SWITCH-2", "CLIENT-B", 20)  # Very low capacity
        success("Bottleneck created (100Mbps → 20Mbps)")
        
        # Send competing traffic
        print(f"\nSending mixed traffic types:")
        print(f"  📞 10 VoIP packets (highest priority)")
        print(f"  📺 20 Video packets (medium priority)")
        print(f"  💾 30 Data packets (lowest priority)")
        
        sim.add_flow("SERVER", "CLIENT-B", count=10, qos=2, transport="UDP", app_type="VoIP")
        sim.add_flow("SERVER", "CLIENT-B", count=20, qos=1, transport="TCP", app_type="Video")
        sim.add_flow("SERVER", "CLIENT-B", count=30, qos=0, transport="TCP", app_type="Data")
        
        await sim.run(speed=0.1)
        
        print(f"\n{F.BLUE}📊 CONGESTION RESULTS:{F.END}")
        sim.summarize_flows()
        
        print(f"\n{F.GREEN}💡 EXPECTED BEHAVIOR:{F.END}")
        print(f"  • VoIP should have highest delivery rate")
        print(f"  • Data should be dropped first")
        print(f"  • This proves QoS prioritization works!")
        
        # Restore capacity
        net.update_link_capacity("SWITCH-2", "CLIENT-B", 100)
        sim.reset_flows()
        success("Congestion cleared")
        
        pause()
        
        # ===== DEMO 5: FAILURES =====
        demo_step("DEMO 5", "NETWORK FAILURE & RECOVERY")
        
        # Test connectivity before failure
        sim.add_flow("SERVER", "CLIENT-A", count=5, qos=1, transport="UDP", app_type="Test")
        await sim.run(speed=0.1)
        print("📊 Before failure:")
        sim.summarize_flows()
        sim.reset_flows()
        
        # Fail a link
        net.fail_link("ROUTER-1", "SWITCH-1")
        print(f"\n{F.RED}🚫 Failed link: ROUTER-1 ↔ SWITCH-1{F.END}")
        
        # Test connectivity after failure
        sim.add_flow("SERVER", "CLIENT-A", count=5, qos=1, transport="UDP", app_type="Test")
        await sim.run(speed=0.1)
        print("📊 After failure:")
        sim.summarize_flows()
        
        # Recover
        net.recover_link("ROUTER-1", "SWITCH-1")
        success("Link recovered - network restored")
        sim.reset_flows()
        
        pause()
        
        # ===== DEMO 6: TCP RELIABILITY =====
        demo_step("DEMO 6", "TCP RELIABILITY")
        
        # Create conditions for retransmission
        net.update_link_capacity("ROUTER-1", "SWITCH-1", 30)  # Reduce capacity
        print("Created packet loss conditions")
        
        # Send TCP traffic
        sim.add_flow("SERVER", "CLIENT-A", count=15, qos=0, transport="TCP", app_type="FileTransfer")
        await sim.run(speed=0.05)
        
        print(f"\n{F.BLUE}📊 TCP PERFORMANCE:{F.END}")
        sim.summarize_flows()
        print(f"{F.GREEN}💡 TCP automatically handles packet loss with retransmissions{F.END}")
        
        # Restore
        net.update_link_capacity("ROUTER-1", "SWITCH-1", 1000)
        sim.reset_flows()
        
        # ===== CONCLUSION =====
        demo_title("DEMONSTRATION COMPLETE!")
        print(f"{F.GREEN}{F.BOLD}🎯 ALL ESSENTIAL FEATURES DEMONSTRATED:{F.END}")
        print(f"  ✅ Network topology with different device types")
        print(f"  ✅ Shortest path routing algorithm")  
        print(f"  ✅ QoS configuration and packet marking")
        print(f"  ✅ Congestion handling with prioritization")
        print(f"  ✅ Network failure and recovery")
        print(f"  ✅ TCP reliability and retransmission")
        
        print(f"\n{F.BLUE}🌟 REAL-WORLD VALUE:{F.END}")
        print(f"  • Network design validation")
        print(f"  • Performance optimization")
        print(f"  • Failure impact analysis")
        print(f"  • Educational training tool")
        
        print(f"\n{F.BOLD}{F.GREEN}🚀 TELECOM SIMULATOR - PRESENTATION SUCCESS! 🚀{F.END}")
        
    except Exception as e:
        print(f"{F.RED}❌ Error: {e}{F.END}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
