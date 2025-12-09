# Network Simulation System

A sophisticated network simulation and monitoring system designed for network engineers. This application provides real-time visualization, monitoring, and analysis of network topologies, making it easier to understand and manage complex network infrastructures.

## Features

- **Advanced Network Simulation**
  - Concurrent multi-type traffic simulation (VoIP, Video, Data)
  - QoS-based packet prioritization
  - Realistic packet flow and queuing
  - Multi-path routing (ECMP)
  - Dynamic latency calculation
  - Congestion management and load balancing

- **Network Device Simulation**
  - Simulates various network devices (routers, switches, firewalls, servers, workstations)
  - Realistic device behavior and traffic simulation
  - Configuration management for network interfaces and routing
  - Buffer management and packet queuing
  - Interface bandwidth simulation

- **Real-time Monitoring and Visualization**
  - Live performance metrics display with rich console UI
  - Real-time network topology visualization
  - Traffic flow animation and path tracking
  - CPU, memory, bandwidth usage monitoring
  - Packet loss and latency tracking
  - QoS metrics and SLA monitoring
  - Event logging and alerting

- **Advanced Network Analysis**
  - Path cost calculation with multiple metrics
  - Network reliability metrics (MTTR)
  - Congestion analysis and bottleneck detection
  - QoS compliance monitoring
  - Historical performance analysis
  - Detailed topology reporting

- **Database Integration**
  - MySQL database for persistent storage
  - Comprehensive schema for network data
  - Historical data tracking and analysis
  - Performance metrics storage
  - Event and alert logging

- **Configuration Management**
  - YAML-based configuration system
  - QoS policy management
  - Bandwidth allocation configuration
  - Routing policy customization
  - Simulation parameters tuning

## Prerequisites

- Python 3.x
- MySQL Server
- Required Python packages (install using `pip install -r requirements.txt`):
  - mysql-connector-python
  - networkx
  - matplotlib
  - pyvis
  - scapy
  - python-dotenv
  - rich
  - netmiko
  - paramiko

## Setup

1. Clone the repository
2. Create a MySQL database using the schema in `database/schema.sql`
3. Copy `.env.example` to `.env` and update the database credentials
4. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the main application:
   ```bash
   python main.py
   ```

2. Use the interactive menu to:
   - View network topology
   - Monitor network devices
   - Analyze network performance
   - Simulate network traffic
   - Generate network reports

## Project Structure

```
network_simulation/
├── database/
│   └── schema.sql           # Database schema
├── src/
│   ├── database_manager.py  # Database connection management
│   ├── network_device.py    # Network device simulation
│   ├── topology_manager.py  # Topology visualization and analysis
│   ├── network_monitor.py   # Network monitoring and metrics
│   ├── packet_simulator.py  # Advanced packet and flow simulation
│   ├── network_visualizer.py # Real-time visualization system
│   └── config_manager.py    # Configuration management
├── tests/
│   ├── test_network.py      # Network simulation unit tests
│   └── test_data/          # Test data and fixtures
├── docs/
│   ├── api.md              # API documentation
│   └── examples/           # Usage examples and tutorials
├── config.yaml            # System configuration
├── .env                   # Environment configuration
├── requirements.txt       # Python dependencies
├── main.py               # Main application entry point
└── README.md             # Project documentation
```

## Contributing

Contributions are welcome! Please feel free to submit pull requests.

## License

This project is licensed under the MIT License.
