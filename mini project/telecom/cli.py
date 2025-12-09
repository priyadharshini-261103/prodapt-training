import asyncio
import mysql.connector
from telecom.network import Network
from telecom.simulator import Simulator
from telecom.protocols import Protocols
import uuid

def start_cli():
    net = Network()
    sim = Simulator(net)
    current_phase = 1

    print(f"📡 Telecom Network Topology Simulator CLI — Phase {current_phase}")
    print("Type 'help' for commands. Type 'exit' to quit.\n")

    async def send_flow_async(args):
        if len(args) < 3:
            print("Usage: send_flow <src> <dst> <count> [qos] [tcp/udp] [flow_id] [app_type]")
            return

        try:
            src, dst, count = args[0], args[1], int(args[2])
            qos = int(args[3]) if len(args) > 3 else 0
            transport = args[4].upper() if len(args) > 4 else "TCP"
            flow_id = args[5] if len(args) > 5 else f"F{uuid.uuid4().hex[:6]}"
            app_type = args[6] if len(args) > 6 else "Generic"

            sim.add_flow(src, dst, count, qos, transport, flow_id=flow_id, app_type=app_type)
            print(f"📤 Flow added: {flow_id} | {src} → {dst} | count={count} qos={qos} transport={transport} app={app_type}")

            results = await sim.run_async(speed=0.1)

            delivered = sum(1 for r in results if r[2] == "DELIVERED")
            dropped = sum(1 for r in results if r[2] == "DROPPED")
            avg_latency = sum(r[1] for r in results if r[2] == "DELIVERED") / max(1, delivered)

            print(f"✅ Flow complete: Delivered={delivered}, Dropped={dropped}, Avg latency={avg_latency:.2f}ms")
            if qos == 2 and avg_latency > 150:
                print("⚠️ SLA violation: VoIP latency exceeds threshold.")
            if qos == 1 and dropped > 0:
                print("⚠️ Video flow experienced packet loss.")

        except ValueError as ve:
            print(f"❌ Invalid parameter: {ve}")
        except Exception as e:
            print(f"❌ Error adding flow: {e}")

    while True:
        try:
            cmd_input = input(f">> Phase {current_phase} > ").strip()
            if not cmd_input:
                continue

            cmd = cmd_input.split()
            action, *args = cmd

            if action in ["exit", "quit"]:
                print("👋 Exiting simulator...")
                break

            elif action == "help":
                print("""
Commands:
  add_node <node_id> <type=router/switch/host>
  delete_node <node_id>
  fail_node <node_id>
  recover_node <node_id>
  add_link <node_a> <node_b> <capacity> <latency>
  delete_link <node_a> <node_b>
  fail_link <node_a> <node_b>
  recover_link <node_a> <node_b>
  send_flow <src> <dst> <count> [qos] [tcp/udp] [flow_id] [app_type]
  show_network
  health
  dashboard
  report
  metrics
  clear
  reset
  next_phase
  exit
                """)

            elif action == "add_node":
                nid = args[0]
                ntype = args[1].lower() if len(args) > 1 else "router"
                net.add_node(nid, ntype)
                print(f"✅ Node {nid} ({ntype}) added.")

            elif action == "delete_node":
                net.delete_node(args[0])
                print(f"✅ Node {args[0]} deleted.")

            elif action == "fail_node":
                net.fail_node(args[0])
                print(f"⚠️ Node {args[0]} set to DOWN.")

            elif action == "recover_node":
                net.recover_node(args[0])
                print(f"✅ Node {args[0]} recovered to UP.")

            elif action == "add_link":
                a, b, cap, lat = args[0], args[1], int(args[2]), float(args[3])
                net.add_link(a, b, cap, lat)
                print(f"✅ Link {a}<->{b} added: cap={cap}, lat={lat}")

            elif action == "delete_link":
                net.delete_link(args[0], args[1])
                print(f"✅ Link {args[0]}<->{args[1]} deleted.")

            elif action == "fail_link":
                net.fail_link(args[0], args[1])
                print(f"⚠️ Link {args[0]}<->{args[1]} set to DOWN.")

            elif action == "recover_link":
                net.recover_link(args[0], args[1])
                print(f"✅ Link {args[0]}<->{args[1]} recovered to UP.")

            elif action == "send_flow":
                asyncio.run(send_flow_async(args))

            elif action == "show_network":
                net.show_network()

            elif action == "health":
                sim.show_network_health()

            elif action == "dashboard":
                sim.show_performance_dashboard()

            elif action == "report":
                sim.generate_report()

            elif action == "metrics":
                m = net.metrics()
                print(f"📊 Packets: Total={m.get('total_packets')}, Delivered={m.get('delivered')}, Dropped={m.get('dropped')}")
                print(f"📈 Avg latency: {m.get('avg_latency', 0):.2f}ms")

            elif action == "clear":
                net.reset_database()
                print("🗑️ Database cleared.")

            elif action == "reset":
                sim.reset()
                print("✅ Network and simulator reset.")

            elif action == "next_phase":
                current_phase += 1
                sim.reset()
                print(f"🔄 Moved to Phase {current_phase}. Simulator reset.")

            else:
                print("❌ Unknown command. Type 'help' for commands.")

        except KeyboardInterrupt:
            print("\n👋 Exiting simulator...")
            break
        except ValueError as ve:
            print(f"❌ Invalid input: {ve}")
        except mysql.connector.Error as db_err:
            print(f"❌ Database error: {db_err}")
        except Exception as e:
            print(f"❌ Error: {e}")
