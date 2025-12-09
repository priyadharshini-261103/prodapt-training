"""
This script performs stress testing of the network simulator with high load scenarios.
Tests multiple concurrent flows, congestion handling, and QoS mechanisms under heavy load.
"""

import asyncio
import time
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.traffic_patterns import (
    TrafficGenerator, HTTP_TRAFFIC, HTTPS_TRAFFIC, HD_VIDEO_STREAM,
    VOIP_TRAFFIC, IOT_SENSOR_TRAFFIC, DATABASE_TRAFFIC
)
from telecom.advanced_qos import AdvancedQoS
from telecom.analytics import NetworkAnalytics

async def run_stress_test():
    print("🔥 Starting Network Stress Test...")
    
    # Initialize components
    net = Network(host="localhost", user="root", password="root", database="telecom")
    sim = Simulator(net)
    qos = AdvancedQoS()
    analytics = NetworkAnalytics()
    
    print("\n=== Setting up test topology ===")
    net.reset_database()
    
    # Create a more complex topology for stress testing
    nodes = ["R1", "R2", "R3", "R4", "S1", "S2", "WEB1", "WEB2", "DB1", "CLIENT1", "CLIENT2"]
    for n in nodes:
        if "R" in n:
            node_type = "router"
        elif "S" in n:
            node_type = "switch"
        else:
            node_type = "host"
        net.add_node(n, node_type)

# Add links (node_a, node_b, capacity, latency)
    # Add links with varying capacities to test congestion handling
    links = [
        # Core network links (high capacity)
        ("R1", "R2", 10000, 2),  # 10 Gbps, 2ms
        ("R2", "R3", 10000, 2),
        ("R3", "R4", 10000, 2),
        
        # Distribution links (medium capacity)
        ("R1", "S1", 1000, 1),   # 1 Gbps, 1ms
        ("R2", "S1", 1000, 1),
        ("R3", "S2", 1000, 1),
        ("R4", "S2", 1000, 1),
        
        # Access links (varying capacities to create bottlenecks)
        ("S1", "WEB1", 1000, 0.5),  # Web servers get 1 Gbps
        ("S1", "WEB2", 1000, 0.5),
        ("S2", "DB1", 1000, 0.5),   # Database gets 1 Gbps
        ("S1", "CLIENT1", 100, 1),   # Clients get 100 Mbps
        ("S2", "CLIENT2", 100, 1),
    ]
    
    print("\n=== Adding Links ===")
    for a, b, cap, lat in links:
        net.add_link(a, b, cap, lat)
        print(f"Added link {a} <-> {b} ({cap} Mbps, {lat}ms)")
        
    print("\n=== Starting Traffic Generation ===")
    
    # Create multiple concurrent flows to stress test the network
    flows = [
        # Heavy web traffic
        (TrafficGenerator.generate_tcp_traffic_with_congestion_control, 
         "CLIENT1", "WEB1", HTTP_TRAFFIC, 60),
        (TrafficGenerator.generate_tcp_traffic_with_congestion_control, 
         "CLIENT2", "WEB2", HTTPS_TRAFFIC, 60),
         
        # Database backups (heavy traffic)
        (TrafficGenerator.generate_tcp_traffic_with_congestion_control, 
         "DB1", "CLIENT1", DATABASE_TRAFFIC, 60),
         
        # Video streaming
        (TrafficGenerator.generate_vbr_traffic, 
         "WEB2", "CLIENT2", HD_VIDEO_STREAM, 60),
         
        # Real-time VoIP
        (TrafficGenerator.generate_cbr_traffic, 
         "CLIENT1", "CLIENT2", VOIP_TRAFFIC, 60),
    ]
    
    # Start all flows concurrently
    tasks = []
    for generator, src, dst, profile, duration in flows:
        task = generator(net, src, dst, profile, duration)
        tasks.append(task)
    
    print("\n🔄 Starting stress test - Running all flows...")
    results = await asyncio.gather(*tasks)
    
    # Analyze results
    print("\n=== Stress Test Results ===")
    flow_stats = net.summarize_flow_stats()
    
    for flow_id, stats in flow_stats.items():
        print(f"\nFlow {flow_id}:")
        print(f"  Packets delivered: {stats['delivered']}")
        print(f"  Packets dropped: {stats['dropped']}")
        print(f"  Average latency: {stats['avg_latency']:.2f} ms")
        print(f"  Drop rate: {stats['drop_rate']*100:.2f}%")
    
    # Get link health metrics
    print("\n=== Link Health Metrics ===")
    health_metrics = net.get_link_health_metrics()
    
    congested_links = [m for m in health_metrics if m['utilization'] > 80]
    if congested_links:
        print("\n⚠️ Congested Links:")
        for link in congested_links:
            print(f"  {link['link_id']}: {link['utilization']:.1f}% utilization")
    
    # Generate analytics
    analytics.visualize_network(net, "stress_test_topology.png")
    analytics.plot_historical_trends("network_load", "stress_test_load.png")
    
    print("\n✅ Stress test completed!")

if __name__ == "__main__":
    asyncio.run(run_stress_test())
    net.add_link(a, b, cap, lat)

# Visualize initial topology
net.show_network()

# -------------------------------
# 2️⃣ Stress-test flows
# -------------------------------
sim = Simulator(net)

# Add multiple concurrent flows with mixed QoS
flows = [
    ("R1", "R4", 10, 2),  # high-priority (QoS max 2)
    ("R2", "R4", 15, 1),  # medium-priority
    ("R3", "R1", 8, 0),   # low-priority
    ("S1", "S2", 12, 1),  # medium QoS
    ("S2", "R4", 20, 0),  # low QoS
]

for src, dst, count, qos in flows:
    sim.add_flow(src, dst, count, qos)

# -------------------------------
# 3️⃣ Introduce failures during flows
# -------------------------------
def simulate_failures():
    time.sleep(0.2)
    print("\n⚠️ Failing link R2-R3 to test rerouting under congestion/failure")
    net.fail_link("R2", "R3")
    time.sleep(0.3)
    print("\n⚠️ Failing node S2 to test node failure handling")
    net.fail_node("S2")
    time.sleep(0.3)
    print("\n✅ Recovering link R2-R3 and node S2")
    net.recover_link("R2", "R3")
    net.recover_node("S2")

# -------------------------------
# 4️⃣ Run simulation with failures
# -------------------------------
import threading
failure_thread = threading.Thread(target=simulate_failures, daemon=True)
failure_thread.start()

results = sim.run(speed=0.05)

# -------------------------------
# 5️⃣ Metrics and summary
# -------------------------------
metrics = sim.metrics()
print("\n===== STRESS TEST METRICS =====")
print(f"Total packets sent: {metrics['total_packets']}")
print(f"Delivered: {metrics['delivered']}, Dropped: {metrics['dropped']}")
print(f"Avg latency: {metrics['avg_latency']:.2f} ms")
loss_pct = (metrics['dropped'] / metrics['total_packets']*100) if metrics['total_packets']>0 else 0
print(f"Packet loss ratio: {loss_pct:.2f}%")

# Show final network topology
sim.show_network()
