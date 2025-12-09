"""
Configuration management for the network simulation system.
"""
import yaml
import os
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class NetworkConfig:
    simulation_tick_rate: float = 0.001  # seconds
    max_packet_size: int = 1500  # bytes
    buffer_size: int = 1000  # packets
    default_link_capacity: float = 1000  # Mbps
    propagation_speed: float = 200000  # km/s
    
    # QoS configurations
    qos_priorities: Dict[str, int] = None
    qos_bandwidth_allocation: Dict[str, float] = None
    
    # Routing configurations
    max_paths: int = 3
    path_cost_weights: Dict[str, float] = None
    
    # Visualization configurations
    visualization_update_rate: float = 0.5  # seconds
    enable_advanced_metrics: bool = True
    
    def __post_init__(self):
        # Default QoS priorities (lower number = higher priority)
        self.qos_priorities = self.qos_priorities or {
            'VOICE': 1,
            'VIDEO': 2,
            'DATA': 3
        }
        
        # Default bandwidth allocation percentages
        self.qos_bandwidth_allocation = self.qos_bandwidth_allocation or {
            'VOICE': 0.2,  # 20%
            'VIDEO': 0.5,  # 50%
            'DATA': 0.3    # 30%
        }
        
        # Default path cost weights for routing decisions
        self.path_cost_weights = self.path_cost_weights or {
            'latency': 0.4,
            'bandwidth': 0.3,
            'utilization': 0.2,
            'hop_count': 0.1
        }

class ConfigManager:
    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> NetworkConfig:
        """Load configuration from file or create default."""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                config_dict = yaml.safe_load(f)
                return NetworkConfig(**config_dict)
        return NetworkConfig()

    def save_config(self):
        """Save current configuration to file."""
        config_dict = {
            'simulation_tick_rate': self.config.simulation_tick_rate,
            'max_packet_size': self.config.max_packet_size,
            'buffer_size': self.config.buffer_size,
            'default_link_capacity': self.config.default_link_capacity,
            'propagation_speed': self.config.propagation_speed,
            'qos_priorities': self.config.qos_priorities,
            'qos_bandwidth_allocation': self.config.qos_bandwidth_allocation,
            'max_paths': self.config.max_paths,
            'path_cost_weights': self.config.path_cost_weights,
            'visualization_update_rate': self.config.visualization_update_rate,
            'enable_advanced_metrics': self.config.enable_advanced_metrics
        }
        
        with open(self.config_file, 'w') as f:
            yaml.dump(config_dict, f, default_flow_style=False)

    def update_config(self, **kwargs):
        """Update configuration parameters."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        self.save_config()

    def get_qos_priority(self, traffic_type: str) -> int:
        """Get QoS priority for traffic type."""
        return self.config.qos_priorities.get(traffic_type.upper(), 3)

    def get_bandwidth_allocation(self, traffic_type: str) -> float:
        """Get bandwidth allocation percentage for traffic type."""
        return self.config.qos_bandwidth_allocation.get(traffic_type.upper(), 0.1)

    def calculate_path_cost(self, metrics: Dict[str, float]) -> float:
        """Calculate path cost based on configured weights."""
        cost = 0
        for metric, value in metrics.items():
            if metric in self.config.path_cost_weights:
                cost += value * self.config.path_cost_weights[metric]
        return cost
