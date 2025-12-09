class Protocols:
    @staticmethod
    def ospf_routing(network, src, dst, ignore_load=False):
        """OSPF-like dynamic routing."""
        path, cost = network.compute_shortest(src, dst, ignore_load=ignore_load)
        return path, cost

    @staticmethod
    async def tcp_send(network, src, dst, max_retries=3, qos=0, flow_id=None, app_type="Generic"):
        """TCP-like send with retries."""
        return await network.send_single_packet_async(
            src, dst, qos=qos, transport="TCP", flow_id=flow_id
        )

    @staticmethod
    async def udp_send(network, src, dst, qos=0, flow_id=None, app_type="Generic"):
        """UDP-like send, no retry."""
        return await network.send_single_packet_async(
            src, dst, qos=qos, transport="UDP", flow_id=flow_id
        )

    @staticmethod
    async def qos_send(network, src, dst, qos_level=0, transport="TCP", max_retries=3, flow_id=None, app_type="Generic"):
        """QoS-aware send."""
        if transport.upper() == "TCP":
            return await Protocols.tcp_send(network, src, dst, max_retries=max_retries, qos=qos_level, flow_id=flow_id, app_type=app_type)
        else:
            return await Protocols.udp_send(network, src, dst, qos=qos_level, flow_id=flow_id, app_type=app_type)