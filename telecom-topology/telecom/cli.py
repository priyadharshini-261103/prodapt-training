# telecom/cli.py
from telecom.network import Network
from telecom.visualizer import Visualizer


def start_cli():
    print("📡 Telecom Network Topology Simulator")
    print("Type 'help' for list of commands. Type 'exit' to quit.\n")

    net = Network(db_password="root")  # update as needed

    while True:
        try:
            cmd = input(">> ").strip().split()
            if not cmd:
                continue

            command = cmd[0].lower()

            if command == "help":
                print("""
Available commands:
  add_node <NodeID> <router/switch>
  fail_node <NodeID>
  recover_node <NodeID>
  add_link <NodeA> <NodeB> <capacity> <latency>
  fail_link <NodeA> <NodeB>
  recover_link <NodeA> <NodeB>
  delete_node <NodeID>
  delete_link <NodeA> <NodeB>
  reset_loads
  show_network
  visualize [filename]   draw topology (optional save to PNG/PDF)
  send <src> <dst> [count]   send packets from src to dst
  send_visual <src> <dst> [count]   animate packet flow (cleaner, no duplicates)
  find_path <src> <dst>
  metrics
  exit
    """)

            elif command == "visualize":
                filename = cmd[1] if len(cmd) == 2 else None
                nodes = net.get_nodes()
                links = net.get_links()
                Visualizer.draw_topology(nodes, links, save_as=filename)

            elif command == "recover_node" and len(cmd) == 2:
                net.recover_node(cmd[1])

            elif command == "recover_link" and len(cmd) == 3:
                net.recover_link(cmd[1], cmd[2])

            elif command == "add_node" and len(cmd) == 3:
                net.add_node(cmd[1], cmd[2])

            elif command == "fail_node" and len(cmd) == 2:
                net.fail_node(cmd[1])

            elif command == "delete_node" and len(cmd) == 2:
                net.delete_node(cmd[1])

            elif command == "delete_link" and len(cmd) == 3:
                net.delete_link(cmd[1], cmd[2])


            elif command == "add_link" and len(cmd) == 5:
                net.add_link(cmd[1], cmd[2], int(cmd[3]), int(cmd[4]))

            elif command == "fail_link" and len(cmd) == 3:
                net.fail_link(cmd[1], cmd[2])

            elif command == "reset_loads":
                net.reset_loads()

            elif command == "show_network":
                net.show_network()

            elif command == "find_path" and len(cmd) == 3:
                src, dst = cmd[1], cmd[2]
                print(f"\n📍 Finding path from {src} to {dst}...\n")
                # Use the enhanced find_path method
                net.find_path(src, dst, max_alternatives=3)
                print()  # extra newline for readability

            elif command == "send" and (len(cmd) == 3 or len(cmd) == 4):
                src, dst = cmd[1], cmd[2]
                count = int(cmd[3]) if len(cmd) == 4 else 1
                print(f"\n📤 Sending {count} packet(s) from {src} to {dst}...\n")

                delivered = 0
                dropped = 0
                total_latency = 0

                for i in range(count):
                    path, latency, status, reason, attempted, rerouted, drop_links = net.send_single_packet(src, dst)

                    if status == "DELIVERED":
                        delivered += 1
                        total_latency += latency
                        reroute_msg = " (rerouted)" if rerouted else ""
                        print(f"✅ Packet {i+1}: Delivered via {' -> '.join(path)} | latency={latency}{reroute_msg}")
                        if rerouted and attempted:
                            print(f"   ⚠️ Original attempt was: {' -> '.join(attempted)}")

                    else:
                        dropped += 1
                        print(f"❌ Packet {i+1}: Dropped | reason={reason}")
                        if attempted:
                            print(f"   Attempted path: {' -> '.join(attempted)}")

                loss_percent = (dropped / count) * 100
                avg_latency = total_latency / delivered if delivered > 0 else 0
                print(f"\n📊 Summary: Sent={count}, Delivered={delivered}, Dropped={dropped}, Loss={loss_percent:.1f}%, Avg latency={avg_latency}\n")

            elif command == "send_visual" and (len(cmd) == 3 or len(cmd) == 4):
                src, dst = cmd[1], cmd[2]
                count = int(cmd[3]) if len(cmd) == 4 else 1
                print(f"\n📤 Animating {count} packet(s) from {src} to {dst}...\n")

                # Use send_packets() which handles multiple packets + animation
                result = net.send_packets(src, dst, count=count, visualize=True)

                # Summary
                print("\n📊 Packet Summary:")
                print(f"  - Total packets sent: {result['sent']}")
                print(f"  - Delivered: {result['delivered']}")
                print(f"  - Dropped: {result['dropped']} ({result['loss_ratio']:.1f}%)")
                print(f"  - Average latency: {result['avg_latency']:.2f}")

                # Optional: detailed per-packet info
                for i, (path, latency, status, reason) in enumerate(result['details'], start=1):
                    path_str = ' -> '.join(path) if path else "No path"
                    print(f"    Packet {i}: {status} | Path: {path_str} | Latency: {latency} | Reason: {reason}")


            elif command == "metrics":
                net.metrics()

            elif cmd[0] == "reset_db":
                net.reset_database()    

            elif command == "exit":
                print("👋 Exiting Telecom Simulator...")
                break

            else:
                print("❌ Invalid command. Type 'help' to see available options.")

        except Exception as e:
            print(f"⚠️ Error: {e}")


if __name__ == "__main__":
    start_cli()
