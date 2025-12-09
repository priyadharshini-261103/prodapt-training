"""
Real-time usage simulator for data, voice, and SMS
Simulates realistic usage patterns for active users
"""
import asyncio
import random
import sqlite3
from contextlib import contextmanager
from datetime import datetime, time


DATABASE_PATH = "mobile_plan_app.db"

@contextmanager
def get_db_connection():
    """Database connection context manager"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


class UsageSimulator:
    """Simulates realistic mobile usage patterns"""
    
    def __init__(self):
        self.is_running = False
        self.simulation_task = None
        
    async def start(self):
        """Start the usage simulation"""
        if self.is_running:
            print("⚠️ Usage simulator is already running")
            return
            
        self.is_running = True
        self.simulation_task = asyncio.create_task(self._simulate_usage())
        print("✅ Real-time usage simulator started")
        
    async def stop(self):
        """Stop the usage simulation"""
        self.is_running = False
        if self.simulation_task:
            self.simulation_task.cancel()
            try:
                await self.simulation_task
            except asyncio.CancelledError:
                pass
        print("🛑 Usage simulator stopped")
    
    async def simulate_once(self, user_id=None):
        """
        Manually trigger usage simulation once
        
        Args:
            user_id: If provided, simulate only for this user. Otherwise, simulate for all active users.
        
        Returns:
            dict: Summary of simulated usage
        """
        try:
            current_hour = datetime.now().hour
            intensity = self._get_time_based_intensity(current_hour)
            
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get users with active plans
                if user_id:
                    cursor.execute('''
                        SELECT id, plan_id, data_used_gb, data_total_gb, 
                               voice_minutes, sms_count
                        FROM users 
                        WHERE id = ? AND plan_id IS NOT NULL 
                        AND plan_expiry_date > datetime('now')
                    ''', (user_id,))
                else:
                    cursor.execute('''
                        SELECT id, plan_id, data_used_gb, data_total_gb, 
                               voice_minutes, sms_count
                        FROM users 
                        WHERE plan_id IS NOT NULL 
                        AND plan_expiry_date > datetime('now')
                        AND email != 'demo@example.com'
                    ''')
                
                active_users = cursor.fetchall()
                
                if not active_users:
                    return {
                        "success": False,
                        "message": "No active users found",
                        "users_updated": 0
                    }
                
                updated_users = []
                
                for user in active_users:
                    user_id_current, plan_id, data_used, data_total, voice_total, sms_total = user
                    
                    # Simulate usage (allow even if data is at limit - voice/SMS still work)
                    data_increment = self._simulate_data_usage(intensity)
                    voice_decrement = self._simulate_voice_usage(intensity)
                    sms_decrement = self._simulate_sms_usage(intensity)
                    
                    # Calculate new values
                    new_data_used = min(data_used + data_increment, data_total)
                    new_voice_remaining = max(voice_total - voice_decrement, 0)
                    new_sms_remaining = max(sms_total - sms_decrement, 0)
                    
                    # Update database
                    cursor.execute('''
                        UPDATE users 
                        SET data_used_gb = ?,
                            voice_minutes = ?,
                            sms_count = ?
                        WHERE id = ?
                    ''', (new_data_used, new_voice_remaining, new_sms_remaining, user_id_current))
                    
                    updated_users.append({
                        "user_id": user_id_current,
                        "data_added_mb": round(data_increment * 1024, 2),
                        "voice_used_min": round(voice_decrement, 2),
                        "sms_used": int(sms_decrement),
                        "new_data_used_gb": round(new_data_used, 2),
                        "new_voice_remaining": int(new_voice_remaining),
                        "new_sms_remaining": int(new_sms_remaining)
                    })
                
                conn.commit()
                
                # Log the updates
                if updated_users:
                    for update in updated_users:
                        print(f"  📊 User {update['user_id']}: Data +{update['data_added_mb']}MB, Voice -{update['voice_used_min']}min, SMS -{update['sms_used']}")
                
                return {
                    "success": True,
                    "message": f"Simulated usage for {len(updated_users)} user(s)",
                    "users_updated": len(updated_users),
                    "intensity": round(intensity * 100, 1),
                    "time_of_day": current_hour,
                    "details": updated_users
                }
                
        except Exception as e:
            print(f"❌ Error in manual simulation: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "message": f"Error: {str(e)}",
                "users_updated": 0
            }
        
    async def _simulate_usage(self):
        """Main simulation loop"""
        while self.is_running:
            try:
                current_hour = datetime.now().hour
                
                # Simulate usage every 30 seconds
                await asyncio.sleep(30)
                
                # Get usage intensity based on time of day
                intensity = self._get_time_based_intensity(current_hour)
                
                # Update usage for all active users
                with get_db_connection() as conn:
                    cursor = conn.cursor()
                    
                    # Get users with active plans (excluding demo user to preserve demo data)
                    cursor.execute('''
                        SELECT id, plan_id, data_used_gb, data_total_gb, 
                               voice_minutes, sms_count
                        FROM users 
                        WHERE plan_id IS NOT NULL 
                        AND plan_expiry_date > datetime('now')
                        AND email != 'demo@example.com'
                    ''')
                    
                    active_users = cursor.fetchall()
                    
                    for user in active_users:
                        user_id, plan_id, data_used, data_total, voice_total, sms_total = user
                        
                        # Skip if already exceeded limits
                        if data_used >= data_total:
                            continue
                        
                        # Simulate data usage (in MB, converted to GB)
                        data_increment = self._simulate_data_usage(intensity)
                        new_data_used = min(data_used + data_increment, data_total)
                        
                        # Simulate voice usage (in minutes) - stored as remaining
                        voice_decrement = self._simulate_voice_usage(intensity)
                        new_voice_remaining = max(voice_total - voice_decrement, 0)
                        
                        # Simulate SMS usage - stored as remaining
                        sms_decrement = self._simulate_sms_usage(intensity)
                        new_sms_remaining = max(sms_total - sms_decrement, 0)
                        
                        # Update database
                        cursor.execute('''
                            UPDATE users 
                            SET data_used_gb = ?,
                                voice_minutes = ?,
                                sms_count = ?
                            WHERE id = ?
                        ''', (new_data_used, new_voice_remaining, new_sms_remaining, user_id))
                    
                    conn.commit()
                    
                    if active_users:
                        print(f"📊 Simulated usage for {len(active_users)} active users (intensity: {intensity:.1%})")
                        
            except Exception as e:
                print(f"❌ Error in usage simulation: {e}")
                import traceback
                traceback.print_exc()
                
    def _get_time_based_intensity(self, hour):
        """Get usage intensity based on time of day"""
        # Peak hours: 9am-11am, 6pm-10pm
        # Low hours: 12am-6am
        # Medium: Rest of the day
        
        if 0 <= hour < 6:  # Night - very low usage
            return random.uniform(0.05, 0.15)
        elif 6 <= hour < 9:  # Morning - medium usage
            return random.uniform(0.3, 0.5)
        elif 9 <= hour < 12:  # Late morning - high usage
            return random.uniform(0.6, 0.9)
        elif 12 <= hour < 14:  # Lunch - peak usage
            return random.uniform(0.7, 1.0)
        elif 14 <= hour < 18:  # Afternoon - medium usage
            return random.uniform(0.4, 0.6)
        elif 18 <= hour < 22:  # Evening - peak usage
            return random.uniform(0.8, 1.0)
        else:  # Late night - low usage
            return random.uniform(0.2, 0.4)
    
    def _simulate_data_usage(self, intensity):
        """Simulate data usage in GB"""
        # Base usage: 1-50 MB per interval
        # Adjusted by time-based intensity
        base_mb = random.uniform(1, 50) * intensity
        
        # Occasional spikes (video streaming, downloads)
        if random.random() < 0.1:  # 10% chance of spike
            base_mb *= random.uniform(3, 10)
        
        # Convert MB to GB
        return base_mb / 1024
    
    def _simulate_voice_usage(self, intensity):
        """Simulate voice call usage in minutes"""
        # Base usage: 0-3 minutes per interval
        # Adjusted by time-based intensity
        
        # Not every interval has a call
        if random.random() > intensity * 0.3:
            return 0
        
        # Call duration
        minutes = random.uniform(0.5, 5) * intensity
        
        # Occasional long calls
        if random.random() < 0.05:  # 5% chance
            minutes = random.uniform(10, 30)
        
        return minutes
    
    def _simulate_sms_usage(self, intensity):
        """Simulate SMS usage"""
        # Base usage: 0-2 SMS per interval
        # Adjusted by time-based intensity
        
        # Not every interval has SMS
        if random.random() > intensity * 0.4:
            return 0
        
        # Number of SMS
        count = random.randint(1, 3) if random.random() < intensity else 0
        
        return count


# Global simulator instance
usage_simulator = UsageSimulator()
