-- Schema for the telecom network simulator
-- Tables will be created in the telecom database

-- Nodes table
CREATE TABLE IF NOT EXISTS nodes (
    node_id VARCHAR(64) PRIMARY KEY,
    node_type ENUM('ROUTER','SWITCH','HOST') NOT NULL,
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
    CONSTRAINT fk_node_a FOREIGN KEY (node_a) REFERENCES nodes(node_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_node_b FOREIGN KEY (node_b) REFERENCES nodes(node_id) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX(node_a),
    INDEX(node_b),
    INDEX(status),
    UNIQUE KEY uq_nodes_pair (node_a, node_b)
);

-- Packets log
CREATE TABLE IF NOT EXISTS packets (
    packet_id INT AUTO_INCREMENT PRIMARY KEY,
    src VARCHAR(64) DEFAULT NULL,
    dst VARCHAR(64) DEFAULT NULL,
    qos INT NOT NULL DEFAULT 0,
    status ENUM('DELIVERED','DROPPED') NOT NULL,
    reason VARCHAR(255),
    latency FLOAT DEFAULT 0,
    path TEXT,
    used_links TEXT,
    jitter FLOAT DEFAULT 0,
    flow_id VARCHAR(128),
    transport ENUM('TCP','UDP') DEFAULT 'TCP',
    app_type VARCHAR(64),
    retry_count INT DEFAULT 0,
    size INT DEFAULT 1500,
    ttl INT DEFAULT 16,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_packet_src FOREIGN KEY (src) REFERENCES nodes(node_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_packet_dst FOREIGN KEY (dst) REFERENCES nodes(node_id) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX(status),
    INDEX(timestamp),
    INDEX(flow_id),
    INDEX(src, dst)
);

-- Flows log
CREATE TABLE IF NOT EXISTS flows (
    flow_id VARCHAR(128) PRIMARY KEY,
    src VARCHAR(64) DEFAULT NULL,
    dst VARCHAR(64) DEFAULT NULL,
    count INT DEFAULT 0,
    delivered INT DEFAULT 0,
    dropped INT DEFAULT 0,
    avg_latency FLOAT DEFAULT 0,
    jitter FLOAT DEFAULT 0,
    app_type VARCHAR(64),
    transport ENUM('TCP','UDP') DEFAULT 'TCP',
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP NULL,
    CONSTRAINT fk_flow_src FOREIGN KEY (src) REFERENCES nodes(node_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_flow_dst FOREIGN KEY (dst) REFERENCES nodes(node_id) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX(src, dst)
);

-- Link load attribution
CREATE TABLE IF NOT EXISTS link_load_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    link_id INT NOT NULL,
    flow_id VARCHAR(128),
    delta INT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_load_link FOREIGN KEY (link_id) REFERENCES links(link_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_load_flow FOREIGN KEY (flow_id) REFERENCES flows(flow_id) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX(link_id),
    INDEX(flow_id)
);

-- Metrics (SNMP-like)
CREATE TABLE IF NOT EXISTS metrics (
    metric_id INT AUTO_INCREMENT PRIMARY KEY,
    node_id VARCHAR(64),
    link_id INT,
    metric_type VARCHAR(50) NOT NULL,
    metric_value FLOAT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_metric_node FOREIGN KEY (node_id) REFERENCES nodes(node_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_metric_link FOREIGN KEY (link_id) REFERENCES links(link_id) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX(node_id),
    INDEX(link_id),
    INDEX(metric_type)
);

-- Failures log
CREATE TABLE IF NOT EXISTS failures (
    failure_id INT AUTO_INCREMENT PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(64) NOT NULL,
    event ENUM('DOWN','UP') NOT NULL,
    happened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(entity_id),
    INDEX(event)
);

-- Events log
CREATE TABLE IF NOT EXISTS events_log (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX(event_type),
    INDEX(created_at)
);
