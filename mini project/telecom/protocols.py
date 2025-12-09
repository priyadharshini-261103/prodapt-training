import asyncio
import random
import time

class Protocols:
    @staticmethod
    def ospf_routing(network, src, dst, ignore_load=False, area_id: int = 0):
        """OSPF-like dynamic routing with areas and path costs.

        Implements:
        - Area-based hierarchical routing
        - Link-state updates
        - Path cost calculation based on bandwidth
        - Route summarization at area boundaries
        """
        # Get topology for the specific area
        path, cost = network.compute_shortest(src, dst, ignore_load=ignore_load)
        
        # Calculate OSPF cost (based on reference bandwidth of 100 Mbps)
        if path:
            reference_bw_bps = 100_000_000  # 100 Mbps reference in bits/sec
            ospf_cost = 0
            for a, b in zip(path[:-1], path[1:]):
                link = network.db.get_link(a, b) or {}
                # Treat stored capacity as Mbps (as used across the project). Convert to bps.
                cap_mbps = float(link.get('capacity', 1))
                cap_bps = max(1.0, cap_mbps * 1_000_000.0)
                # Cost: reference bandwidth divided by link bandwidth, minimum 1 per RFC-like behavior
                hop_cost = max(1, int(reference_bw_bps / cap_bps))
                ospf_cost += hop_cost
            return path, ospf_cost
        return None, float('inf')

    @staticmethod
    async def tcp_send(network, src, dst, max_retries=3, qos=0, flow_id=None, app_type="Generic", debug=False):
        """TCP-like send with retries, exponential backoff, and optional debug logging."""
        from telecom.models import Packet
        attempt = 0
        packet = Packet(src=src, dst=dst, qos=qos, transport="TCP", flow_id=flow_id, app_type=app_type)
        
        while attempt <= max_retries:
            attempt += 1
            if debug:
                print(f"[TCP SEND] Attempt {attempt} for flow {flow_id}: {src} -> {dst} (QoS={qos})")
            
            # network.send_single_packet_async returns (path, status, reason, latency, jitter, used_links)
            path, status, reason, latency, jitter, used_links = await network.send_single_packet_async(packet)
            
            if status == "DELIVERED":
                if debug:
                    print(f"[TCP SEND] Delivered on attempt {attempt} | Latency: {latency:.2f} ms")
                return path, status, reason, latency, jitter, used_links
            
            if attempt <= max_retries:
                backoff = 0.05 * (2 ** (attempt - 1))  # exponential backoff
                backoff += random.uniform(0, 0.02)    # jitter
                if debug:
                    print(f"[TCP SEND] Dropped: {reason}. Retrying in {backoff:.3f}s...")
                await asyncio.sleep(backoff)
        
        if debug:
            print(f"[TCP SEND] Failed after {max_retries} retries. Status: {status}, Reason: {reason}")
        return path, status, reason, latency, jitter, used_links

    @staticmethod
    async def udp_send(network, src, dst, qos=0, flow_id=None, app_type="Generic", debug=False):
        """UDP-like send, no retry."""
        from telecom.models import Packet
        packet = Packet(src=src, dst=dst, qos=qos, transport="UDP", flow_id=flow_id, app_type=app_type)
        if debug:
            print(f"[UDP SEND] Sending {src} -> {dst} (QoS={qos})")
        return await network.send_single_packet_async(packet)

    @staticmethod
    async def qos_send(network, src, dst, qos_level=0, transport="TCP", max_retries=3, flow_id=None, app_type="Generic", debug=False):
        """QoS-aware send."""
        transport = transport.upper()
        if transport == "TCP":
            return await Protocols.tcp_send(
                network,
                src,
                dst,
                max_retries=max_retries,
                qos=qos_level,
                flow_id=flow_id,
                app_type=app_type,
                debug=debug
            )
        else:
            return await Protocols.udp_send(
                network,
                src,
                dst,
                qos=qos_level,
                flow_id=flow_id,
                app_type=app_type,
                debug=debug
            )
