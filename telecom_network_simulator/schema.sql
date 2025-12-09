CREATE DATABASE IF NOT EXISTS telecom;
USE telecom;

-- Nodes table
CREATE TABLE IF NOT EXISTS nodes (
    node_id VARCHAR(64) PRIMARY KEY,
    node_type ENUM('router','switch') NOT NULL,
    status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP'
);

-- Links table
CREATE TABLE IF NOT EXISTS links (
    link_id INT AUTO_INCREMENT PRIMARY KEY,
    node_a VARCHAR(64) NOT NULL,
    node_b VARCHAR(64) NOT NULL,
    capacity INT NOT NULL,
    latency FLOAT NOT NULL,
    status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP',
    current_load INT NOT NULL DEFAULT 0,
    INDEX(node_a),
    INDEX(node_b)
);

-- Packets log
CREATE TABLE IF NOT EXISTS packets (
    packet_id INT AUTO_INCREMENT PRIMARY KEY,
    src VARCHAR(64),
    dst VARCHAR(64),
    qos INT,
    status ENUM('DELIVERED','DROPPED') NOT NULL,
    reason VARCHAR(255),
    latency FLOAT DEFAULT 0,
    path TEXT,
    used_links TEXT,
    jitter FLOAT DEFAULT 0,
    flow_id VARCHAR(128),
    transport ENUM('TCP','UDP') DEFAULT 'TCP',
    retry_count INT DEFAULT 0,
    size INT DEFAULT 1500,
    ttl INT DEFAULT 16,
    app_type VARCHAR(64) DEFAULT 'Generic',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(status),
    INDEX(timestamp),
    INDEX(flow_id)
);

-- Flows log
CREATE TABLE IF NOT EXISTS flows (
    flow_id VARCHAR(128) PRIMARY KEY,
    src VARCHAR(64),
    dst VARCHAR(64),
    count INT,
    delivered INT,
    dropped INT,
    avg_latency FLOAT,
    jitter FLOAT,
    app_type VARCHAR(64),
    transport ENUM('TCP','UDP') DEFAULT 'TCP',
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL
);

-- Link load attribution
CREATE TABLE IF NOT EXISTS link_load_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    link_id INT,
    flow_id VARCHAR(128),
    delta INT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(link_id),
    INDEX(flow_id)
);

-- Metrics (SNMP-like)
CREATE TABLE IF NOT EXISTS metrics (
    metric_id INT AUTO_INCREMENT PRIMARY KEY,
    node_id VARCHAR(64),
    link_id INT,
    metric_type VARCHAR(50),
    metric_value FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Failures log
CREATE TABLE IF NOT EXISTS failures (
    failure_id INT AUTO_INCREMENT PRIMARY KEY,
    entity_type VARCHAR(50),
    entity_id VARCHAR(64),
    event ENUM('DOWN','UP'),
    happened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(entity_id),
    INDEX(event)
);

-- Events log
CREATE TABLE IF NOT EXISTS events_log (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_type VARCHAR(50),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(event_type),
    INDEX(created_at)
);