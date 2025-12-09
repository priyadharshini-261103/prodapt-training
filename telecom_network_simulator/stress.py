# stress.py
from telecom.network import Network
from telecom.simulator import Simulator
import time

# -------------------------------
# 1️⃣ Setup network topology
# -------------------------------
net = Network()

# Clear any previous database entries
net.reset_database()

# Add nodes
nodes = ["R1", "R2", "R3", "R4", "S1", "S2"]
for n in nodes:
    net.add_node(n, "router" if "R" in n else "switch")

# Add links (node_a, node_b, capacity, latency)
links = [
    ("R1", "S1", 5, 10),
    ("R2", "S1", 5, 12),
    ("R2", "S2", 5, 8),
    ("R3", "S2", 5, 10),
    ("R1", "R2", 3, 5),  # lower capacity
    ("R2", "R3", 3, 5),
    ("R3", "R4", 2, 7),  # tight link to force congestion
    ("S1", "S2", 4, 6),
]
for a, b, cap, lat in links:
    net.add_link(a, b, cap, lat)

# Visualize initial topology
net.show_network()

# -------------------------------
# 2️⃣ Stress-test flows
# -------------------------------
sim = Simulator(net)

# Add multiple concurrent flows with mixed QoS
flows = [
    ("R1", "R4", 10, 5),  # high-priority
    ("R2", "R4", 15, 3),  # medium-priority
    ("R3", "R1", 8, 2),   # low-priority
    ("S1", "S2", 12, 4),  # medium-high QoS
    ("S2", "R4", 20, 1),  # low QoS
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
