# Alerts & Notifications Update

## Summary
Updated the alerts and notifications system to work with real-time usage data from the usage simulator. All alerts now calculate voice and SMS usage correctly based on remaining values.

## Changes Made

### 1. **Usage Alerts Endpoint** (`/usage/alerts`)
- **File**: `working_server.py`
- **Key Updates**:
  - ✅ Fixed voice and SMS calculation: `used = total - remaining`
  - ✅ Gets plan totals from PLANS data
  - ✅ Calculates real-time percentages for data, voice, and SMS
  - ✅ Generates alerts at 75% (warning) and 90% (critical) thresholds
  - ✅ Includes remaining amounts in alert messages

**Alert Thresholds**:
- **Data**: 50% (info), 75% (warning), 90% (critical)
- **Voice**: 75% (warning), 90% (critical)
- **SMS**: 75% (warning), 90% (critical)

### 2. **Notifications Endpoint** (`/notifications/`)
- **File**: `working_server.py`
- **Key Updates**:
  - ✅ Fetches real-time usage data from database
  - ✅ Calculates voice_used and sms_used from remaining values
  - ✅ Added separate alerts for voice and SMS usage
  - ✅ Enhanced messages with specific remaining counts
  - ✅ Added low balance alert (< ₹300)
  - ✅ Includes plan expiry warnings (7 days, critical at 3 days)

**New Dynamic Notifications**:
1. **Plan Expiry Alert**: Shows at 7 days, critical at 3 days
2. **Data Usage Alert**: 75% warning, 90% critical
3. **Voice Usage Alert**: 75% warning, 90% critical with remaining minutes
4. **SMS Usage Alert**: 75% warning, 90% critical with remaining SMS count
5. **Low Balance Alert**: When balance < ₹300

### 3. **Mark Notification Read Endpoint**
- **File**: `working_server.py`
- **Updates**:
  - ✅ Added `voice_alert`, `sms_alert`, and `balance_alert` to dynamic notification types
  - ✅ Proper handling for dismissing real-time alerts

### 4. **Dashboard Alerts** (`dashboard.py`)
- **File**: `app/api/dashboard.py`
- **Updates**:
  - ✅ Queries database for real-time usage data
  - ✅ Gets plan details to calculate totals
  - ✅ Calculates voice_used and sms_used from remaining values
  - ✅ Generates comprehensive alert summary with counts

## How It Works

### Voice & SMS Calculation Logic
```python
# Database stores REMAINING values, not USED
voice_remaining = row['voice_minutes']  # From database
sms_remaining = row['sms_count']        # From database

# Get plan totals
plan = get_plan_by_id(plan_id)
voice_total = plan.voice_minutes
sms_total = plan.sms_count

# Calculate USED from REMAINING
voice_used = max(0, voice_total - voice_remaining)
sms_used = max(0, sms_total - sms_remaining)

# Calculate percentages
voice_percent = (voice_used / voice_total * 100) if voice_total > 0 else 0
sms_percent = (sms_used / sms_total * 100) if sms_total > 0 else 0
```

### Real-Time Updates
1. **Usage Simulator** runs in background every 3 seconds (when toggled ON)
2. **Decreases** remaining voice minutes and SMS count
3. **Increases** data used
4. **Alerts** automatically trigger when thresholds are crossed
5. **Notifications** update dynamically without page refresh

## Alert Types & Severities

### Critical Alerts (🔴)
- Data usage ≥ 90%
- Voice usage ≥ 90%
- SMS usage ≥ 90%
- Plan expires in ≤ 1 day

### Warning Alerts (⚠️)
- Data usage ≥ 75%
- Voice usage ≥ 75%
- SMS usage ≥ 75%
- Plan expires in ≤ 7 days
- Low balance (< ₹300)

### Info Alerts (ℹ️)
- Data usage ≥ 50%

## Testing

### To Test Alerts & Notifications:
1. **Start the server**: Already running on port 8000 ✅
2. **Login** to the dashboard
3. **Click the green "▶️ START" button** to enable real-time simulation
4. **Watch the notifications bell icon** - should show count of unread alerts
5. **Check usage percentages** - voice and SMS should now update correctly
6. **View Notifications page** - should show real-time alerts as usage increases

### Expected Behavior:
- At 75% usage: Warning notification appears
- At 90% usage: Critical alert appears (red)
- Notifications update every 3 seconds during simulation
- Alert counts in dashboard summary update dynamically
- Voice/SMS remaining counts shown in alert messages

## API Endpoints Updated

1. `GET /usage/alerts` - Returns real-time usage alerts
2. `GET /notifications/` - Returns dynamic notifications with usage-based alerts
3. `POST /notifications/{id}/mark-read` - Dismisses alerts
4. `GET /api/dashboard/summary` - Dashboard summary with voice/SMS calculation
5. `GET /api/usage/alerts` - Dashboard-specific alerts endpoint

## Benefits

✅ **Real-time awareness**: Users see accurate usage alerts as they use services  
✅ **Proactive notifications**: Warnings before hitting limits  
✅ **Clear messaging**: Shows exact remaining amounts (e.g., "Only 50 minutes remaining")  
✅ **Multiple alert levels**: Info, warning, critical based on severity  
✅ **Dynamic updates**: No page refresh needed to see new alerts  
✅ **Smart thresholds**: Different thresholds for different resource types  

## Next Steps

The alerts and notifications system is now fully integrated with:
- ✅ Real-time usage simulation
- ✅ Voice/SMS usage tracking
- ✅ Data usage monitoring
- ✅ Plan expiry warnings
- ✅ Balance alerts
- ✅ Dynamic dashboard updates

**Status**: COMPLETE ✅

Refresh your dashboard and click the START button to see the new alerts in action!
