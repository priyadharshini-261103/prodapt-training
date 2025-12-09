# telecom/mysql_storage.py
import mysql.connector

class MySQLStorage:
    def __init__(self, host="localhost", user="root", password="root", database="telecom"):
        try:
            self.conn = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
        except Exception as e:
            raise Exception(f"DB Connection failed: {e}")

    def execute(self, query, params=None, commit=False, fetch=None):
        cur = self.conn.cursor(dictionary=True)
        cur.execute(query, params or ())
        
        # Only fetch for SELECT queries or when explicitly asked
        result = None
        if fetch=="all":
            result = cur.fetchall()
        elif fetch=="one":
            result = cur.fetchone()
        # fetch=None is safe for INSERT/UPDATE/DELETE
        
        if commit:
            self.conn.commit()
        cur.close()
        return result


    def close(self):
        self.conn.close()

    # --- Link Operations ---
    def get_link(self, node_a, node_b):
        query = """
        SELECT * FROM links 
        WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)
        """
        return self.execute(query, (node_a, node_b, node_b, node_a), fetch="one")

    def bump_load_on_pair(self, node_a, node_b, delta=1):
        # First get current load and capacity
        link = self.get_link(node_a, node_b)
        if not link:
            return
            
        # Calculate new load but don't exceed capacity
        new_load = min(link['current_load'] + delta, link['capacity'])
        
        query = """
        UPDATE links
        SET current_load = %s
        WHERE (node_a=%s AND node_b=%s) OR (node_a=%s AND node_b=%s)
        """
        self.execute(query, (new_load, node_a, node_b, node_b, node_a), commit=True, fetch=None)

    # --- Packet Logging ---
    def log_packet(self, src, dst, qos, status, reason, latency, path_nodes, used_links):
        query = """
        INSERT INTO packets (src, dst, qos, status, reason, latency_ms, path, used_links)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        self.execute(
            query,
            (
                src,
                dst,
                int(qos or 0),
                status,
                reason,
                latency,
                ",".join(path_nodes) if path_nodes else None,
                ",".join(used_links) if used_links else None,
            ),
            commit=True,
            fetch=None
        )

    # --- Metrics ---
    def get_metrics(self):
        metrics = {}
        metrics['total_packets'] = self.execute("SELECT COUNT(*) as total FROM packets", fetch="one")['total']
        metrics['delivered'] = self.execute("SELECT COUNT(*) as delivered FROM packets WHERE status='DELIVERED'", fetch="one")['delivered']
        metrics['dropped'] = self.execute("SELECT COUNT(*) as dropped FROM packets WHERE status='DROPPED'", fetch="one")['dropped']
        metrics['links'] = self.execute("SELECT node_a, node_b, capacity, current_load FROM links", fetch="all")
        return metrics

    def clear_database(self):
        """Deletes all data from nodes, links, and packets."""
        try:
            self.execute("DELETE FROM packets", commit=True, fetch=None)
            self.execute("DELETE FROM links", commit=True, fetch=None)
            self.execute("DELETE FROM nodes", commit=True, fetch=None)
            print("🗑️ Database cleared: all nodes, links, and packets removed.")
        except Exception as e:
            print(f"⚠️ Could not clear database: {e}")
