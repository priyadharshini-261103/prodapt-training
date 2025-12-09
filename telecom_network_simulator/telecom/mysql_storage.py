import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
from random import uniform

class MySQLStorage:
    def __init__(self, host="localhost", user="root", password="", database="telecom", pool_size=10, max_retries=3):
        self.max_retries = max_retries
        self._init_pool(host, user, password, database, pool_size)

    def _init_pool(self, host, user, password, database, pool_size, attempt=1):
        try:
            self.pool = pooling.MySQLConnectionPool(
                pool_name="telecom_pool",
                pool_size=pool_size,
                pool_reset_session=True,
                host=host, user=user, password=password, database=database
            )
        except mysql.connector.Error as e:
            if attempt < self.max_retries:
                print(f"Connection attempt {attempt} failed: {e}")
                import time
                time.sleep(2 ** attempt)
                self._init_pool(host, user, password, database, pool_size, attempt + 1)
            else:
                raise Exception(f"Failed to connect after {self.max_retries} attempts: {e}")

    @contextmanager
    def cursor(self):
        conn = self.pool.get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    def execute(self, query, params=None, fetch=None, commit=False):
        with self.cursor() as cur:
            cur.execute(query, params or ())
            if commit:
                pass
            if fetch == "one":
                return cur.fetchone()
            elif fetch == "all":
                return cur.fetchall()
            return None

    # --- Node / Link CRUD ---
    def insert_node(self, node_id, node_type, status="UP"):
        return self.execute(
            "INSERT INTO nodes (node_id,node_type,status) VALUES (%s,%s,%s)",
            (node_id, node_type.lower(), status),
            commit=True
        )

    def update_node_status(self, node_id, status):
        return self.execute(
            "UPDATE nodes SET status=%s WHERE node_id=%s",
            (status, node_id),
            commit=True
        )

    def get_nodes(self):
        return self.execute("SELECT * FROM nodes", fetch="all") or []

    def delete_node(self, node_id):
        self.execute("DELETE FROM links WHERE node_a=%s OR node_b=%s", (node_id, node_id), commit=True)
        self.execute("DELETE FROM nodes WHERE node_id=%s", (node_id,), commit=True)

    def insert_link(self, node_a, node_b, capacity, latency, status="UP"):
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
        path = ",".join(packet.path) if packet.path else None
        links = ",".join(packet.path) if packet.path else None
        return self.execute(
            """INSERT INTO packets 
            (src, dst, qos, status, reason, latency, path, used_links, jitter, flow_id, app_type, retry_count, size, ttl) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                packet.src, packet.dst, packet.qos, packet.status, packet.reason,
                float(packet.latency), path, links, packet.jitter,
                packet.flow_id, packet.app_type, packet.retry_count,
                packet.size, packet.ttl
            ),
            commit=True
        )

    # --- Flow Logging ---
    def log_flow(self, flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport):
    # Retry-safe insert or update
        return self.execute(
        """INSERT INTO flows 
        (flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            count = VALUES(count),
            delivered = VALUES(delivered),
            dropped = VALUES(dropped),
            avg_latency = VALUES(avg_latency),
            jitter = VALUES(jitter),
            app_type = VALUES(app_type),
            transport = VALUES(transport)""",
        (flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport),
        commit=True
    )

    # --- Link Load Attribution ---
    def log_link_load(self, link_id, flow_id, delta):
        return self.execute(
            "INSERT INTO link_load_log (link_id, flow_id, delta) VALUES (%s, %s, %s)",
            (link_id, flow_id, delta),
            commit=True
        )

    # --- Failure Logging ---
    def log_failure(self, entity_type, entity_id, event):
        return self.execute(
            "INSERT INTO failures (entity_type,entity_id,event) VALUES (%s,%s,%s)",
            (entity_type, entity_id, event),
            commit=True
        )

    # --- Error Logging ---
    def log_error(self, message):
        return self.execute(
            "INSERT INTO events_log (event_type, description) VALUES (%s, %s)",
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

        qos_breakdown = self.execute("""
            SELECT qos, COUNT(*) as count
            FROM packets
            GROUP BY qos
        """, fetch="all") or []

        links = self.get_links()
        metrics['total_packets'] = total.get('total', 0)
        metrics['delivered'] = delivered.get('delivered', 0)
        metrics['dropped'] = dropped.get('dropped', 0)
        metrics['avg_latency'] = avg_latency.get('avg', 0.0)
        metrics['qos_breakdown'] = qos_breakdown
        metrics['links'] = links

        mttr_rows = self.execute("""
            SELECT entity_id, AVG(TIMESTAMPDIFF(SECOND,
                (SELECT MIN(happened_at) FROM failures f2 WHERE f2.entity_id=f.entity_id AND f2.event='DOWN' AND f2.happened_at<=f.happened_at),
                happened_at)) as mttr_seconds
            FROM failures f WHERE event='UP' GROUP BY entity_id
        """, fetch="all") or []

        metrics['mttr'] = mttr_rows
        return metrics

    def clear_database(self):
        self.execute("SET FOREIGN_KEY_CHECKS=0", commit=True)
        self.execute("DELETE FROM packets", commit=True)
        self.execute("DELETE FROM failures", commit=True)
        self.execute("DELETE FROM links", commit=True)
        self.execute("DELETE FROM nodes", commit=True)
        self.execute("DELETE FROM flows", commit=True)
        self.execute("DELETE FROM events_log", commit=True)
        self.execute("DELETE FROM link_load_log", commit=True)
        self.execute("DELETE FROM link_load_log", commit=True)
        self.execute("SET FOREIGN_KEY_CHECKS=1", commit=True)
        print("🗑️ Database cleared.")