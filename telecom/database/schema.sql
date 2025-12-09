-- Network Simulation Database Schema

CREATE DATABASE IF NOT EXISTS network_simulation;
USE network_simulation;

-- Devices table to store network devices
CREATE TABLE IF NOT EXISTS devices (
    device_id VARCHAR(36) PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    device_type ENUM('router', 'switch', 'firewall', 'server', 'workstation') NOT NULL,
    ip_address VARCHAR(15) NOT NULL,
    mac_address VARCHAR(17),
    location VARCHAR(255),
    status ENUM('active', 'inactive', 'maintenance') DEFAULT 'active',
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Links table to store network connections
CREATE TABLE IF NOT EXISTS links (
    link_id VARCHAR(36) PRIMARY KEY,
    source_device_id VARCHAR(36),
    target_device_id VARCHAR(36),
    link_type ENUM('ethernet', 'fiber', 'wireless') NOT NULL,
    bandwidth VARCHAR(50),
    status ENUM('up', 'down') DEFAULT 'up',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_device_id) REFERENCES devices(device_id),
    FOREIGN KEY (target_device_id) REFERENCES devices(device_id)
);

-- Network Events table
CREATE TABLE IF NOT EXISTS network_events (
    event_id VARCHAR(36) PRIMARY KEY,
    device_id VARCHAR(36),
    event_type ENUM('connection', 'disconnection', 'error', 'warning', 'info') NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical') NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
);

-- Performance Metrics table
CREATE TABLE IF NOT EXISTS performance_metrics (
    metric_id VARCHAR(36) PRIMARY KEY,
    device_id VARCHAR(36),
    cpu_usage FLOAT,
    memory_usage FLOAT,
    bandwidth_usage FLOAT,
    packet_loss FLOAT,
    latency FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
);

-- Network Topology table
CREATE TABLE IF NOT EXISTS topologies (
    topology_id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Topology Devices mapping
CREATE TABLE IF NOT EXISTS topology_devices (
    topology_id VARCHAR(36),
    device_id VARCHAR(36),
    x_position INT,
    y_position INT,
    PRIMARY KEY (topology_id, device_id),
    FOREIGN KEY (topology_id) REFERENCES topologies(topology_id),
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
);
