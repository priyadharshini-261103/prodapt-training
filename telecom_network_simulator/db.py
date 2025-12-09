import mysql.connector
from mysql.connector import Error
from datetime import datetime, timezone

class Database:
    PACKET_TABLE = "packets_log"
    EVENT_TABLE = "events_log"
    FLOW_TABLE = "flows"
    NODE_TABLE = "nodes"
    LINK_TABLE = "links"

    def __init__(self, host="localhost", user="root", password="", database="telecom"):
        try:
            self.conn = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            self.cursor = self.conn.cursor(dictionary=True)
            print("✅ Database connected successfully.")
        except Error as e:
            print(f"❌ Database connection failed: {e}")
            raise

    def _now(self):
        return datetime.now(timezone.utc)

    def log_packet(self, src, dst, qos, status, reason, latency, path):
        """Log packet events into packets_log table."""
        try:
            sql = f"""
            INSERT INTO {self.PACKET_TABLE} (src, dst, qos, status, reason, latency, path, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(sql, (
                src, dst, qos, status, reason,
                latency, "->".join(path) if path else None,
                self._now()
            ))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Packet log failed: {e}")

    def log_event(self, event_type, description):
        """Log generic events (failures, congestion, recovery)."""
        try:
            sql = f"INSERT INTO {self.EVENT_TABLE} (event_type, description, created_at) VALUES (%s, %s, %s)"
            self.cursor.execute(sql, (event_type, description, self._now()))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Event log failed: {e}")

    def log_flow(self, flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport):
        """Log flow-level summary."""
        try:
            sql = f"""
            INSERT INTO {self.FLOW_TABLE} 
            (flow_id, src, dst, count, delivered, dropped, avg_latency, jitter, app_type, transport, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(sql, (
                flow_id, src, dst, count, delivered, dropped,
                avg_latency, jitter, app_type, transport, self._now()
            ))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Flow log failed: {e}")

    def update_link_load(self, link_id, load):
        """Update load of a link in DB."""
        try:
            sql = f"UPDATE {self.LINK_TABLE} SET current_load=%s WHERE link_id=%s"
            self.cursor.execute(sql, (load, link_id))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Link load update failed: {e}")

    def update_node_status(self, node_id, status):
        """Update node status in DB."""
        try:
            sql = f"UPDATE {self.NODE_TABLE} SET status=%s WHERE node_id=%s"
            self.cursor.execute(sql, (status, node_id))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Node status update failed: {e}")

    def update_link_status(self, link_id, status):
        """Update link status in DB."""
        try:
            sql = f"UPDATE {self.LINK_TABLE} SET status=%s WHERE link_id=%s"
            self.cursor.execute(sql, (status, link_id))
            self.conn.commit()
        except Error as e:
            self.log_error(f"Link status update failed: {e}")

    def fetch_nodes(self):
        try:
            self.cursor.execute(f"SELECT * FROM {self.NODE_TABLE}")
            return self.cursor.fetchall()
        except Error as e:
            self.log_error(f"Fetch nodes failed: {e}")
            return []

    def fetch_links(self):
        try:
            self.cursor.execute(f"SELECT * FROM {self.LINK_TABLE}")
            return self.cursor.fetchall()
        except Error as e:
            self.log_error(f"Fetch links failed: {e}")
            return []

    def log_error(self, message):
        """Log internal errors."""
        try:
            sql = f"INSERT INTO {self.EVENT_TABLE} (event_type, description, created_at) VALUES (%s, %s, %s)"
            self.cursor.execute(sql, ("ERROR", message, self._now()))
            self.conn.commit()
        except:
            print(f"⚠️ Failed to log error: {message}")

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()