# Network Simulation System API Documentation

## Overview

This document provides detailed information about the Network Simulation System's API and components. The system is designed to simulate complex network environments with realistic behavior and provide comprehensive monitoring and analysis capabilities.

## Core Components

### 1. Network Device Simulation (`network_device.py`)

#### Class: NetworkDevice

```python
class NetworkDevice:
    def __init__(self, hostname: str, device_type: str, ip_address: str, 
                 mac_address: Optional[str] = None, location: Optional[str] = None)
```

Creates a new network device instance.

**Parameters:**
- `hostname`: Device hostname
- `device_type`: Type of device (router/switch/firewall/etc.)
- `ip_address`: Device IP address
- `mac_address`: Optional MAC address
- `location`: Optional physical location

**Methods:**

```python
def configure_interface(self, interface_name: str, ip_address: str, subnet_mask: str) -> None
```
Configures a network interface on the device.

```python
def add_route(self, destination: str, next_hop: str, metric: int = 1) -> None
```
Adds a routing table entry.

```python
def simulate_traffic(self, target_ip: str, packets: int = 10) -> str
```
Simulates network traffic to a target IP.

### 2. Packet Simulation (`packet_simulator.py`)

#### Class: Flow

```python
class Flow:
    def __init__(self, source_id: str, destination_id: str, 
                 packet_type: PacketType, total_size: int)
```

Creates a new network flow.

**Methods:**

```python
def create_packet(self) -> Optional[Packet]
```
Creates a new packet in the flow.

```python
def get_completion_percentage(self) -> float
```
Returns flow completion percentage.

#### Class: Link

```python
class Link:
    def __init__(self, source_id: str, target_id: str, 
                 capacity_mbps: float, length_km: float)
```

Represents a network link between devices.

### 3. Topology Management (`topology_manager.py`)

#### Class: TopologyManager

```python
class TopologyManager:
    def add_device(self, device: NetworkDevice) -> None
```
Adds a device to the topology.

```python
def add_link(self, source_device: NetworkDevice, target_device: NetworkDevice, 
             capacity_mbps: float = 1000, length_km: float = 1) -> None
```
Creates a link between devices.

```python
def calculate_multiple_paths(self, source: str, target: str, 
                           max_paths: int = 3) -> List[List[str]]
```
Calculates multiple paths between source and target.

### 4. Network Monitoring (`network_monitor.py`)

#### Class: NetworkMonitor

```python
class NetworkMonitor:
    def collect_metrics(self, device: NetworkDevice) -> Dict
```
Collects performance metrics from a device.

```python
def analyze_device_health(self, device_id: str) -> Dict
```
Analyzes device health status.

## Configuration

### Configuration Manager (`config_manager.py`)

```python
class ConfigManager:
    def __init__(self, config_file: str = "config.yaml")
```

Manages system configuration parameters.

**Configuration Parameters:**
- `simulation_tick_rate`: Simulation update frequency
- `max_packet_size`: Maximum packet size in bytes
- `buffer_size`: Device buffer size in packets
- `qos_priorities`: QoS priority levels
- `path_cost_weights`: Weights for path cost calculation

## Usage Examples

### Creating a Network Topology

```python
# Initialize topology
topology = TopologyManager()

# Create devices
router = NetworkDevice("Router1", "router", "192.168.1.1")
switch = NetworkDevice("Switch1", "switch", "192.168.1.2")

# Add to topology
topology.add_device(router)
topology.add_device(switch)

# Create link
topology.add_link(router, switch, capacity_mbps=1000)
```

### Simulating Network Traffic

```python
# Create a flow
flow = topology.create_flow(
    source_device_id=router.device_id,
    target_device_id=switch.device_id,
    packet_type=PacketType.DATA,
    total_size=1024*1024  # 1MB
)

# Start simulation
topology.start_simulation()
```

## Best Practices

1. **Error Handling:**
   - Always check return values from network operations
   - Handle timeout and connection errors gracefully

2. **Performance:**
   - Use appropriate buffer sizes
   - Monitor memory usage in large simulations
   - Consider using parallel processing for complex scenarios

3. **Configuration:**
   - Use the configuration manager for settings
   - Avoid hardcoding network parameters
   - Document any custom configurations

4. **Monitoring:**
   - Regularly check device health status
   - Monitor network metrics for anomalies
   - Log significant events and errors

## Error Codes and Troubleshooting

Common error codes and their solutions:

- `ERR_BUFFER_FULL`: Device buffer is full
  - Solution: Increase buffer size or reduce traffic
- `ERR_NO_PATH`: No path found between devices
  - Solution: Check network connectivity and routing
- `ERR_QOS_VIOLATION`: QoS requirements not met
  - Solution: Adjust QoS settings or network capacity
