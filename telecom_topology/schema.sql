-- schema.sql
CREATE DATABASE IF NOT EXISTS telecom;
USE telecom;

CREATE TABLE IF NOT EXISTS nodes (
  node_id VARCHAR(64) PRIMARY KEY,
  node_type ENUM('router','switch') NOT NULL,
  status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP'
);

CREATE TABLE IF NOT EXISTS links (
  link_id INT AUTO_INCREMENT PRIMARY KEY,
  node_a VARCHAR(50) NOT NULL,
  node_b VARCHAR(50) NOT NULL,
  capacity INT NOT NULL,
  latency INT NOT NULL,
  current_load INT NOT NULL DEFAULT 0,
  status ENUM('UP','DOWN') NOT NULL DEFAULT 'UP',
  FOREIGN KEY (node_a) REFERENCES Nodes(node_id),
  FOREIGN KEY (node_b) REFERENCES Nodes(node_id)
);


CREATE TABLE IF NOT EXISTS packets (
  packet_id INT AUTO_INCREMENT PRIMARY KEY,
  src VARCHAR(64) NOT NULL,
  dst VARCHAR(64) NOT NULL,
  qos INT DEFAULT 0,
  flow_id VARCHAR(64),
  status ENUM('DELIVERED','DROPPED','REROUTED') NOT NULL,
  reason VARCHAR(255),
  latency_ms INT,
  queuing_delay INT DEFAULT 0,
  path TEXT,
  used_links TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS failures (
  id INT AUTO_INCREMENT PRIMARY KEY,
  entity_type ENUM('NODE','LINK') NOT NULL,
  entity_id VARCHAR(64) NOT NULL,
  event ENUM('DOWN','UP') NOT NULL,
  happened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
