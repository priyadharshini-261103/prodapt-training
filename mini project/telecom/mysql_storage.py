import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
from random import uniform
import time

class MySQLStorage:
    def __init__(self, host="localhost", user="root", password="root", database="telecom", pool_size=10, max_retries=3):
        self.max_retries = max_retries
        self.db_config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database
        }
        self._init_pool(pool_size)

    def _init_pool(self, pool_size, attempt=1):
        """Initialize MySQL connection pool with retries."""
        try:
            self.pool = pooling.MySQLConnectionPool(
                pool_name="telecom_pool",
                pool_size=pool_size,
                pool_reset_session=True,
                **self.db_config
            )
        except mysql.connector.Error as e:
            if attempt < self.max_retries:
                print(f"Connection attempt {attempt} failed: {e}. Retrying...")
                time.sleep(2 ** attempt)
                self._init_pool(pool_size, attempt + 1)
            else:
                raise Exception(f"Failed to connect after {self.max_retries} attempts: {e}")

    @contextmanager
    def cursor(self):
        """Context manager for database cursor with automatic commit/rollback."""
        conn = self.pool.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    # Compatibility alias used by other modules
    def metrics(self):
        return self.get_metrics()

    # Small helper wrappers expected by Network and AdvancedRouting
    def get_nodes(self):
        return self.execute("SELECT * FROM nodes", fetch="all") or []

    def get_links(self):
        return self.execute("SELECT * FROM links", fetch="all") or []

    # Ensure execute returns meaningful values for inserts/updates when requested
    def execute(self, query, params=None, fetch=None, commit=False):
        """General-purpose query executor."""
        with self.cursor() as cur:
            cur.execute(query, params or ())
            if fetch == "one":
                return cur.fetchone()
            elif fetch == "all":
                return cur.fetchall()
            # Return lastrowid for inserts for callers that might expect truthy value
            if query.strip().lower().startswith("insert"):
                return cur.lastrowid
            return None

    # --- Node CRUD ---
    def insert_node(self, node_id, node_type, status="UP"):
        node_type = node_type.upper()
        if node_type not in ('ROUTER', 'SWITCH', 'HOST'):
            raise ValueError(f"Invalid node type: {node_type}")
        existing = self.execute("SELECT node_id FROM nodes WHERE node_id=%s", (node_id,), fetch="one")
        if existing:
            raise Exception(f"Node '{node_id}' already exists")
        return self.execute(
            "INSERT INTO nodes (node_id,node_type,status) VALUES (%s,%s,%s)",
            (node_id, node_type, status),
            commit=True
        )

    def update_node_status(self, node_id, status):
        return self.execute(
            "UPDATE nodes SET status=%s WHERE node_id=%s",
            (status, node_id),
            commit=True
        )

    # --- Link CRUD ---
    def insert_link(self, node_a, node_b, capacity, latency, status="UP"):
        nodes = self.execute(
            "SELECT node_id FROM nodes WHERE node_id IN (%s, %s)",
            (node_a, node_b),
            fetch="all"
        )
        if len(nodes) != 2:
            raise Exception(f"One or both nodes '{node_a}' and '{node_b}' do not exist")
        existing = self.get_link(node_a, node_b)
        if existing:
            raise Exception(f"Link between '{node_a}' and '{node_b}' already exists")
        return self.execute(
            "INSERT INTO links (node_a,node_b,capacity,latency,status,current_load) VALUES (%s,%s,%s,%s,%s,0)",
            (node_a, node_b, int(capacity), float(latency), status),
            commit=True
        )

    def get_links(self):
        return self.execute("SELECT * FROM links", fetch="all") or []

    def get_link(self, node_a, node_b):
        return self.execute(
            "SELECT * FROM links WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s) LIMIT 1",
            (node_a, node_b, node_b, node_a),
            fetch="one"
        )

    def update_link_status(self, node_a, node_b, status):
        return self.execute(
            "UPDATE links SET status=%s WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (status, node_a, node_b, node_b, node_a),
            commit=True
        )

    def bump_load_on_pair(self, node_a, node_b, delta=1):
        return self.execute(
            "UPDATE links SET current_load=current_load+%s WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (delta, node_a, node_b, node_b, node_a),
            commit=True
        )

    def reset_all_loads(self):
        return self.execute("UPDATE links SET current_load=0", commit=True)

    def delete_link(self, node_a, node_b):
        return self.execute(
            "DELETE FROM links WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (node_a, node_b, node_b, node_a),
            commit=True
        )

    # --- Packet Logging ---
    def log_packet(self, packet):
        # Accept either an object with attributes or a dict produced by Simulator
        if isinstance(packet, dict):
            path = packet.get('path')
            links = ",".join(packet.get('used_links', [])) if packet.get('used_links') else None
            status = packet.get('status')
            reason = packet.get('reason')
            latency = float(packet.get('latency', 0.0) or 0.0)
            jitter = float(packet.get('jitter', 0.0) or 0.0)
            flow_id = packet.get('flow_id')
            app_type = packet.get('app_type')
            retry_count = int(packet.get('retry_count', 0) or 0)
            size = int(packet.get('size', 1500) or 1500)
            ttl = int(packet.get('ttl', 0) or 0)
            qos = packet.get('qos')
            try:
                return self.execute(
                    """INSERT INTO packets
                    (src, dst, qos, status, reason, latency, path, used_links, jitter, flow_id, app_type, retry_count, size, ttl)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        packet.get('src'), packet.get('dst'), qos, status, reason,
                        latency, path, links, jitter,
                        flow_id, app_type, retry_count,
                        size, ttl
                    ),
                    commit=True
                )
            except Exception:
                # Fall back to legacy attribute-based handling below
                pass

        # Fallback for objects with attributes
        path = "->".join(getattr(packet, 'path', [])) if getattr(packet, 'path', None) else None
        links = ",".join(getattr(packet, 'used_links', [])) if getattr(packet, 'used_links', None) else None
        return self.execute(
            """INSERT INTO packets
            (src, dst, qos, status, reason, latency, path, used_links, jitter, flow_id, app_type, retry_count, size, ttl)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (
                getattr(packet, 'src', None), getattr(packet, 'dst', None), getattr(packet, 'qos', None), getattr(packet, 'status', None), getattr(packet, 'reason', None),
                float(getattr(packet, 'latency', 0.0) or 0.0), path, links, float(getattr(packet, 'jitter', 0.0) or 0.0),
                getattr(packet, 'flow_id', None), getattr(packet, 'app_type', None), getattr(packet, 'retry_count', 0),
                getattr(packet, 'size', 1500), getattr(packet, 'ttl', 0)
            ),
            commit=True
        )

    # --- Flow Logging ---
    def log_flow(self, flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport):
        return self.execute(
            """INSERT INTO flows
            (flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                count=VALUES(count),
                delivered=VALUES(delivered),
                dropped=VALUES(dropped),
                avg_latency=VALUES(avg_latency),
                jitter=VALUES(jitter),
                app_type=VALUES(app_type),
                transport=VALUES(transport)""",
            (flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport),
            commit=True
        )

    # --- Link Load ---
    def log_link_load(self, link_id, flow_id, delta):
        return self.execute(
            "INSERT INTO link_load_log (link_id, flow_id, delta) VALUES (%s,%s,%s)",
            (link_id, flow_id, delta),
            commit=True
        )

    def update_link_capacity(self, node_a, node_b, capacity):
        """Update the capacity of a link between two nodes."""
        return self.execute(
            "UPDATE links SET capacity=%s WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)",
            (capacity, node_a, node_b, node_b, node_a),
            commit=True
        )

    # --- Failure / Error Logging ---
    def log_failure(self, entity_type, entity_id, event):
        return self.execute(
            "INSERT INTO failures (entity_type,entity_id,event) VALUES (%s,%s,%s)",
            (entity_type, entity_id, event),
            commit=True
        )

    def log_error(self, message):
        return self.execute(
            "INSERT INTO events_log (event_type, description) VALUES (%s,%s)",
            ("ERROR", message),
            commit=True
        )

    # --- Metrics ---
    def get_metrics(self):
        metrics = {}
        total = self.execute("SELECT COUNT(*) as total FROM packets", fetch="one") or {'total': 0}
        delivered = self.execute("SELECT COUNT(*) as delivered FROM packets WHERE status='DELIVERED'", fetch="one") or {'delivered': 0}
        dropped = self.execute("SELECT COUNT(*) as dropped FROM packets WHERE status='DROPPED'", fetch="one") or {'dropped': 0}
        avg_latency = self.execute("SELECT AVG(latency) as avg FROM packets WHERE status='DELIVERED'", fetch="one") or {'avg': 0.0}

        qos_breakdown = self.execute("SELECT qos, COUNT(*) as count FROM packets GROUP BY qos", fetch="all") or []
        links = self.get_links()

        metrics.update({
            'total_packets': int(total.get('total', 0)),
            'delivered': int(delivered.get('delivered', 0)),
            'dropped': int(dropped.get('dropped', 0)),
            'avg_latency': float(avg_latency.get('avg', 0.0) or 0.0),
            'qos_breakdown': qos_breakdown,
            'links': links
        })

        mttr_rows = self.execute(
            """SELECT entity_id,
                      AVG(
                          TIMESTAMPDIFF(SECOND,
                              (SELECT MAX(h2.happened_at) FROM failures h2 WHERE h2.entity_id=f.entity_id AND h2.event='DOWN' AND h2.happened_at<=f.happened_at),
                              f.happened_at
                          )
                      ) as mttr_seconds,
                      SUM(CASE WHEN event='DOWN' THEN 1 ELSE 0 END) OVER (PARTITION BY entity_id) AS failures
               FROM failures f
               WHERE event='UP'
               GROUP BY entity_id""",
            fetch="all"
        ) or []

        # Normalize mttr numeric types to floats/ints
        norm_mttr = []
        for r in mttr_rows:
            nr = dict(r)
            for k, v in nr.items():
                try:
                    if v is None:
                        nr[k] = 0
                    else:
                        nr[k] = float(v) if isinstance(v, (int, float)) or hasattr(v, 'as_real') else float(v)
                except Exception:
                    pass
            norm_mttr.append(nr)

        metrics['mttr'] = norm_mttr
        return metrics

    def clear_database(self):
        self.execute("SET FOREIGN_KEY_CHECKS=0", commit=True)
        for table in ['packets','failures','links','nodes','flows','events_log','link_load_log']:
            self.execute(f"DELETE FROM {table}", commit=True)
        self.execute("SET FOREIGN_KEY_CHECKS=1", commit=True)
        print("🗑️ Database cleared.")

    def validate_connection(self):
        """Check DB connection and required tables exist."""
        try:
            with self.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchall()
                cur.execute("SHOW TABLES")
                tables = set(row[f'Tables_in_{self.db_config["database"]}'].lower() for row in cur.fetchall())
                required_tables = {'nodes','links','packets','flows','link_load_log','failures','events_log'}
                missing = required_tables - tables
                if missing:
                    print(f"❌ Missing tables: {missing}")
                    return False
                return True
        except Exception as e:
            print(f"❌ Validation error: {e}")
            return False
        
    def reset_database(self):
        """Reset the database by clearing all tables."""
        try:
            # Disable foreign key checks temporarily
            self.execute("SET FOREIGN_KEY_CHECKS=0", commit=True)

            # Use DELETE instead of TRUNCATE for tables with FKs
            tables = ["packets", "flows", "events_log", "failures", "link_load_log", "links", "nodes"]
            for tbl in tables:
                self.execute(f"DELETE FROM {tbl}", commit=True)

            # Re-enable foreign key checks
            self.execute("SET FOREIGN_KEY_CHECKS=1", commit=True)

            print("✅ Database reset successfully!")

        except Exception as e:
            raise Exception(f"Failed to reset database: {str(e)}")

    def get_recent_failures(self, hours=1):
        """Get failures that occurred within the specified number of hours."""
        return self.execute(
            """SELECT * FROM failures 
            WHERE happened_at >= DATE_SUB(NOW(), INTERVAL %s HOUR)
            ORDER BY happened_at DESC""",
            (hours,),
            fetch="all"
        ) or []

    def recover_all_nodes(self):
        """Set all nodes to UP status."""
        return self.execute("UPDATE nodes SET status='UP'", commit=True)

    def recover_all_links(self):
        """Set all links to UP status."""
        return self.execute("UPDATE links SET status='UP'", commit=True)

    # When recovering a node, also recover its associated links that were downed because of node failure
    def recover_node_with_links(self, node_id):
        """Set node and all its connected links to UP status."""
        self.update_node_status(node_id, "UP")
        self.execute(
            "UPDATE links SET status='UP' WHERE node_a=%s OR node_b=%s",
            (node_id, node_id),
            commit=True
        )
