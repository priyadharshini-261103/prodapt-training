"""
This demo showcases realistic network behavior with:
- Multiple concurrent traffic flows
- Different QoS levels
- Congestion handling
- Path diversity with ECMP
- Dynamic traffic patterns
"""

import asyncio
import time
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.traffic_patterns import TrafficGenerator, HTTP_TRAFFIC, HD_VIDEO_STREAM, VOIP_TRAFFIC, IOT_SENSOR_TRAFFIC

async def run_realistic_demo():
    print("🌐 Initializing Network Simulator...")
    net = Network(host="localhost", user="root", password="root", database="telecom")
    sim = Simulator(net)

    # Reset and setup initial topology
    print("\n=== SETTING UP NETWORK TOPOLOGY ===")
    net.reset_database()
    
    # Create a realistic datacenter topology with multiple paths
    # Core layer
    for i in range(1, 3):
        net.add_node(f"CORE{i}", "router")
    
    # Distribution layer
    for i in range(1, 5):
        net.add_node(f"DIST{i}", "router")
    
    # Access layer
    for i in range(1, 7):
        net.add_node(f"ACC{i}", "router")
    
    # End hosts
    servers = ["WEB1", "WEB2", "DB1", "STREAM1"]
    clients = ["CLIENT1", "CLIENT2", "CLIENT3", "IOT1", "IOT2"]
    
    for server in servers:
        net.add_node(server, "host")
    for client in clients:
        net.add_node(client, "host")

    # Add links with realistic capacities (in Mbps) and latencies (in ms)
    print("\n=== ADDING LINKS WITH REALISTIC CAPACITIES ===")
    
    # Core to distribution links (high capacity)
    for i in range(1, 3):
        for j in range(1, 5):
            net.add_link(f"CORE{i}", f"DIST{j}", capacity=10000, latency=2)  # 10 Gbps, 2ms
    
    # Distribution to access links
    for i in range(1, 5):
        for j in range(1, 7):
            net.add_link(f"DIST{i}", f"ACC{j}", capacity=1000, latency=1)  # 1 Gbps, 1ms
    
    # Access to end hosts
    server_connections = {
        "WEB1": "ACC1",
        "WEB2": "ACC2",
        "DB1": "ACC3",
        "STREAM1": "ACC4"
    }
    
    client_connections = {
        "CLIENT1": "ACC5",
        "CLIENT2": "ACC5",
        "CLIENT3": "ACC6",
        "IOT1": "ACC6",
        "IOT2": "ACC6"
    }
    
    for server, acc in server_connections.items():
        net.add_link(acc, server, capacity=1000, latency=0.5)  # 1 Gbps, 0.5ms
    
    for client, acc in client_connections.items():
        net.add_link(acc, client, capacity=100, latency=1)  # 100 Mbps, 1ms

    print("\n=== STARTING TRAFFIC GENERATION ===")
    
    # Create different types of traffic flows
    flows = [
    # Web traffic (bursty)
    (TrafficGenerator.generate_bursty_traffic, "CLIENT1", "WEB1", HTTP_TRAFFIC, 30),
    (TrafficGenerator.generate_bursty_traffic, "CLIENT2", "WEB2", HTTP_TRAFFIC, 30),
    
    # Streaming video
    (TrafficGenerator.generate_vbr_traffic, "STREAM1", "CLIENT3", HD_VIDEO_STREAM, 30),
    
    # VoIP traffic
    (TrafficGenerator.generate_cbr_traffic, "CLIENT1", "CLIENT2", VOIP_TRAFFIC, 30),
    
    # IoT sensor data
    (TrafficGenerator.generate_cbr_traffic, "IOT1", "DB1", IOT_SENSOR_TRAFFIC, 30),
    (TrafficGenerator.generate_cbr_traffic, "IOT2", "DB1", IOT_SENSOR_TRAFFIC, 30),
]

    
    # Start all flows concurrently
    tasks = []
    for generator, src, dst, profile, duration in flows:
        task = generator(net, src, dst, profile, duration)
        tasks.append(task)
    
    print("\n🔄 Traffic flows started - Running simulation...")
    results = await asyncio.gather(*tasks)
    
    # Analyze and display results
    print("\n=== SIMULATION RESULTS ===")
    flow_stats = net.summarize_flow_stats()
    
    for flow_id, stats in flow_stats.items():
        print(f"\nFlow {flow_id}:")
        print(f"  Packets delivered: {stats['delivered']}")
        print(f"  Packets dropped: {stats['dropped']}")
        print(f"  Average latency: {stats['avg_latency']:.2f} ms")
        print(f"  Drop rate: {stats['drop_rate']*100:.2f}%")
    
    # Display link health metrics
    print("\n=== LINK HEALTH METRICS ===")
    health_metrics = net.get_link_health_metrics()
    
    congested_links = [m for m in health_metrics if m['utilization'] > 80]
    if congested_links:
        print("\n⚠️ Congested Links:")
        for link in congested_links:
            print(f"  {link['link_id']}: {link['utilization']:.1f}% utilization")

    print("\n✅ Simulation completed!")

if __name__ == "__main__":
    asyncio.run(run_realistic_demo())
