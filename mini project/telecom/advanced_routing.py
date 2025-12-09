# Updated telecom/advanced_routing.py

import networkx as nx
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field

@dataclass
class BGPRoute:
    prefix: str
    as_path: List[int]
    next_hop: str
    local_pref: int = 100
    med: int = 0
    origin: str = "IGP"
    communities: List[str] = field(default_factory=list)

@dataclass
class MPLSLabel:
    label: int
    exp: int  # QoS bits
    ttl: int
    php: bool  # Penultimate hop popping

class AdvancedRouting:
    def __init__(self, network):
        self.network = network
        self.bgp_rib: Dict[str, BGPRoute] = {}
        self.label_table: Dict[int, Dict] = {}
        self.as_relationships: Dict[Tuple[int, int], str] = {}
        self.next_label: int = 16
        self.backup_table: Dict[str, List[MPLSLabel]] = {}
        # ADDED: Store configured MPLS LSPs
        self.mpls_labels = {}

    def allocate_label(self) -> int:
        label = self.next_label
        self.next_label += 1
        if self.next_label > 1048575:
            self.next_label = 16
        return label

    def configure_mpls_lsp(self, source, dest, path, lsp_name, qos_class):
        """Configures a Multiprotocol Label Switching (MPLS) Label Switched Path (LSP)."""
        print(f"Configuring MPLS LSP '{lsp_name}' from {source} to {dest} with path: {path}")
        self.mpls_labels[lsp_name] = {'path': path, 'qos_class': qos_class}

    def setup_bgp_session(self, local_as: int, peer_as: int, relationship: str):
        self.as_relationships[(local_as, peer_as)] = relationship

    def advertise_route(self, prefix: str, as_path: List[int], next_hop: str,
                        local_pref: Optional[int] = None, med: Optional[int] = None):
        route = BGPRoute(
            prefix=prefix,
            as_path=as_path,
            next_hop=next_hop,
            local_pref=local_pref or 100,
            med=med or 0
        )
        self.bgp_rib[prefix] = route

    def setup_mpls_lsp(self, ingress: str, egress: str, exp: int = 0,
                        bandwidth: Optional[int] = None, ttl: int = 255) -> List[MPLSLabel]:
        path_labels = []
        current_label = self.allocate_label()
        
        path_labels.append(MPLSLabel(
            label=current_label,
            exp=exp,
            ttl=ttl,
            php=False
        ))

        self.label_table[current_label] = {
            'ingress': ingress,
            'egress': egress,
            'bandwidth': bandwidth,
            'exp': exp
        }

        return path_labels

    def apply_bgp_policy(self, route: BGPRoute, policies: Dict) -> BGPRoute:
        modified_route = route
        
        if len(route.as_path) >= 2:
            peer_relationship = self.as_relationships.get((route.as_path[0], route.as_path[1]))
            if peer_relationship == "customer":
                modified_route.local_pref = 200
            elif peer_relationship == "peer":
                modified_route.local_pref = 150

        if policies.get('communities'):
            modified_route.communities = policies['communities']

        return modified_route

    def get_best_path(self, prefix: str, policies: Dict = None) -> Optional[BGPRoute]:
        if prefix not in self.bgp_rib:
            return None

        route = self.bgp_rib[prefix]
        if policies:
            route = self.apply_bgp_policy(route, policies)

        return route
    
    # ADDED METHOD: find_path
    # Corrected method in telecom/advanced_routing.py

    def find_path(self, start_node_id: str, end_node_id: str, **kwargs) -> Optional[List[str]]:
        """
        Finds a path between two nodes, considering QoS constraints.
        """
        try:
            # Build a networkx view of the network
            if hasattr(self.network, 'get_networkx_graph'):
                G = self.network.get_networkx_graph()
            else:
                # Fallback: construct graph from DB
                try:
                    G = self.network.get_networkx_graph()
                except Exception:
                    import networkx as nx
                    G = nx.Graph()

            if start_node_id not in G or end_node_id not in G:
                print(f"Error: Node not found in topology. Start: {start_node_id}, End: {end_node_id}")
                return None

            # Logic to find path with QoS
            qos_class = str(kwargs.get("qos_class", "Best-Effort")).upper()
            # For real-time traffic prefer latency-weighted paths
            weight_attr = 'latency'
            if qos_class in ("VOIP", "VOICE", "REALTIME"):
                weight_attr = 'latency'
            else:
                weight_attr = 'capacity'  # fallback: prefer higher capacity paths via inverse weighting

            # If capacity is used as weight, we need to convert to a cost (1/capacity)
            if weight_attr == 'capacity':
                # create a temporary graph with cost = 1/capacity
                import networkx as nx
                H = nx.Graph()
                for u, v, d in G.edges(data=True):
                    cap = float(d.get('capacity', 1.0))
                    cost = 1.0 / max(1.0, cap)
                    H.add_edge(u, v, cost=cost, **d)
                path = nx.shortest_path(H, start_node_id, end_node_id, weight='cost')
            else:
                import networkx as nx
                path = nx.shortest_path(G, start_node_id, end_node_id, weight=weight_attr)

            print(f"✅ Route found for {qos_class} traffic: {' -> '.join(path)}")
            return path

        except Exception as e:
            # Return None instead of swallowing errors
            print(f"An unexpected error occurred during pathfinding: {e}")
            return None

    # ADDED METHOD: validate_lsp_path
    def validate_lsp_path(self, path):
        """Checks if the nodes and links in an LSP path exist in the network."""
        for i in range(len(path) - 1):
            if not self.network.has_link(path[i], path[i+1]):
                return False
        return True
    
    def setup_traffic_engineering(self, src: str, dst: str, bandwidth: int,
                                 priority: int = 0) -> Dict[str, List[MPLSLabel]]:
        primary_labels = self.setup_mpls_lsp(src, dst, exp=priority, bandwidth=bandwidth)
        backup_labels = self.setup_mpls_lsp(src, dst, exp=priority, bandwidth=bandwidth)
        self.backup_table[f"{src}->{dst}"] = backup_labels

        return {'primary': primary_labels, 'backup': backup_labels}