"""
AI utilities for intelligent plan recommendations and insights
Uses OpenAI for natural language processing (optional)
"""
from typing import Dict, List, Any, Optional
import json
from app.config import settings

# Try to import OpenAI (optional dependency)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = bool(settings.OPENAI_API_KEY)
    if OPENAI_AVAILABLE:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
except ImportError:
    OPENAI_AVAILABLE = False
    client = None

def get_plan_recommendations_ai(user_data: Dict[str, Any], plans: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Get AI-powered plan recommendations based on user data and usage patterns
    Falls back to rule-based recommendations if OpenAI is not available
    """
    
    if OPENAI_AVAILABLE and client:
        try:
            return _get_openai_recommendations(user_data, plans)
        except Exception as e:
            print(f"OpenAI recommendation failed: {e}, falling back to rule-based")
            return _get_rule_based_recommendations(user_data, plans)
    else:
        return _get_rule_based_recommendations(user_data, plans)

def _get_openai_recommendations(user_data: Dict[str, Any], plans: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Get recommendations using OpenAI"""
    
    # Prepare context
    context = f"""
    User Profile:
    - Current Data Usage: {user_data.get('data_used_gb', 0)}GB / {user_data.get('data_total_gb', 0)}GB
    - Voice Usage: {user_data.get('voice_used_minutes', 0)} minutes
    - SMS Usage: {user_data.get('sms_used', 0)} messages
    - Budget: ₹{user_data.get('budget', 500)}
    - Preferences: {user_data.get('preferences', 'balanced')}
    
    Available Plans:
    {json.dumps(plans[:8], indent=2)}
    
    Please recommend the top 3 most suitable plans for this user, explaining why each plan fits their needs.
    Return as JSON array with: plan_id, confidence (0-1), reason
    """
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful telecom plan advisor."},
            {"role": "user", "content": context}
        ],
        temperature=0.7,
        max_tokens=500
    )
    
    ai_response = response.choices[0].message.content
    
    # Parse AI response
    try:
        recommendations = json.loads(ai_response)
        return recommendations[:3]
    except:
        # Fallback if parsing fails
        return _get_rule_based_recommendations(user_data, plans)

def _get_rule_based_recommendations(user_data: Dict[str, Any], plans: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rule-based recommendations (fallback)"""
    
    data_used = user_data.get('data_used_gb', 0)
    data_total = user_data.get('data_total_gb', 10)
    voice_used = user_data.get('voice_used_minutes', 0)
    budget = user_data.get('budget', 500)
    preferences = user_data.get('preferences', {})
    
    # Calculate usage patterns
    data_usage_rate = (data_used / data_total) if data_total > 0 else 0
    is_heavy_data_user = data_usage_rate > 0.7 or data_used > 15
    is_heavy_voice_user = voice_used > 1000
    is_budget_conscious = budget < 300
    is_light_user = data_used < 3 and voice_used < 300
    
    recommendations = []
    
    for plan in plans:
        if plan.get('category') == 'addon':
            continue  # Skip add-ons for main recommendations
        
        score = 0
        reasons = []
        
        # Price matching (30 points)
        if plan['price'] <= budget:
            score += 30
            reasons.append(f"✓ Within your budget of ₹{budget}")
        elif plan['price'] <= budget * 1.2:
            score += 15
            reasons.append(f"✓ Slightly above budget but offers great value")
        elif plan['price'] <= budget * 1.5:
            score += 5
            reasons.append(f"✓ Premium option with extra benefits")
        
        # Data matching (40 points)
        if is_heavy_data_user and plan['data_gb'] >= 20:
            score += 40
            reasons.append("✓ High data allocation perfect for heavy usage")
        elif is_heavy_data_user and plan['data_gb'] >= 10:
            score += 25
            reasons.append("✓ Good data allocation for active users")
        elif not is_heavy_data_user and not is_light_user and 5 <= plan['data_gb'] <= 15:
            score += 35
            reasons.append("✓ Balanced data for moderate usage")
        elif is_light_user and 1 <= plan['data_gb'] <= 5:
            score += 30
            reasons.append("✓ Perfect for light users, no wastage")
        elif is_budget_conscious and plan['data_gb'] >= 3:
            score += 25
            reasons.append("✓ Good data value for budget")
        
        # Voice matching (20 points)
        if is_heavy_voice_user and plan['voice_minutes'] >= 5000:
            score += 20
            reasons.append("✓ Unlimited or very high voice minutes")
        elif is_heavy_voice_user and plan['voice_minutes'] >= 2000:
            score += 12
            reasons.append("✓ High voice minutes for heavy callers")
        elif plan['voice_minutes'] >= 500:
            score += 10
            reasons.append("✓ Sufficient voice minutes")
        
        # Validity (10 points)
        if plan['validity_days'] >= 60:
            score += 10
            reasons.append("✓ Long validity - less frequent recharges")
        elif plan['validity_days'] >= 28:
            score += 5
            reasons.append("✓ Standard monthly validity")
        
        # Features bonus (10 points)
        features = plan.get('features', [])
        if len(features) > 4:
            score += 10
            reasons.append(f"✓ {len(features)} premium features included")
        elif len(features) > 2:
            score += 5
            reasons.append(f"✓ {len(features)} useful features")
        
        # Value for money bonus (bonus points)
        value_score = (plan['data_gb'] / plan['price']) * 100 if plan['price'] > 0 else 0
        if value_score > 50:
            score += 10
            reasons.append("✓ Excellent value for money")
        elif value_score > 30:
            score += 5
            reasons.append("✓ Good value for money")
        
        # Confidence calculation (0-1 scale)
        max_possible_score = 120  # 30+40+20+10+10+10
        confidence = min(score / max_possible_score, 0.98)
        
        if confidence > 0.3:  # Only include decent matches
            recommendations.append({
                "plan_id": plan['id'],
                "plan_name": plan['name'],
                "plan_price": plan['price'],
                "plan_data": plan['data_gb'],
                "plan_voice": plan['voice_minutes'],
                "plan_validity": plan['validity_days'],
                "confidence": round(confidence, 2),
                "score": score,
                "reasons": reasons[:5],  # Top 5 reasons
                "estimated_savings": _calculate_savings(user_data, plan),
                "category": plan.get('category', 'prepaid'),
                "features": plan.get('features', [])[:3]  # Top 3 features
            })
    
    # Sort by score and return top 3
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    return recommendations[:3]

def _calculate_savings(user_data: Dict[str, Any], plan: Dict[str, Any]) -> float:
    """Calculate estimated savings compared to current plan"""
    current_plan_price = user_data.get('current_plan_price', 0)
    if current_plan_price > 0:
        savings = current_plan_price - plan['price']
        return round(savings, 2)
    return 0.0

def get_usage_insights(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze usage patterns and provide insights"""
    
    data_used = user_data.get('data_used_gb', 0)
    data_total = user_data.get('data_total_gb', 10)
    voice_used = user_data.get('voice_used_minutes', 0)
    voice_total = user_data.get('voice_total_minutes', 500)
    sms_used = user_data.get('sms_used', 0)
    sms_total = user_data.get('sms_total', 100)
    days_remaining = user_data.get('days_remaining', 15)
    days_elapsed = 30 - days_remaining
    
    insights = []
    predictions = {}
    recommendations = []
    
    # Data insights
    if data_total > 0:
        data_percent = (data_used / data_total) * 100
        daily_data_rate = data_used / days_elapsed if days_elapsed > 0 else 0
        predicted_data = daily_data_rate * 30
        
        if data_percent >= 90:
            insights.append({
                "type": "warning",
                "category": "data",
                "message": f"Critical: {data_percent:.0f}% data used. You may run out soon!",
                "priority": "high"
            })
            recommendations.append("Consider purchasing a data add-on or upgrading your plan")
        elif data_percent >= 75:
            insights.append({
                "type": "warning",
                "category": "data",
                "message": f"High usage: {data_percent:.0f}% data consumed",
                "priority": "medium"
            })
        elif data_percent < 30 and days_remaining < 5:
            insights.append({
                "type": "info",
                "category": "data",
                "message": f"Only {data_percent:.0f}% data used. Consider a smaller plan next time.",
                "priority": "low"
            })
            recommendations.append("Downgrade to save money on your next renewal")
        
        predictions["data"] = {
            "predicted_usage_gb": round(predicted_data, 2),
            "will_exceed": predicted_data > data_total,
            "excess_gb": max(0, round(predicted_data - data_total, 2))
        }
    
    # Voice insights
    if voice_total > 0 and voice_total < 9999:  # Not unlimited
        voice_percent = (voice_used / voice_total) * 100
        
        if voice_percent >= 90:
            insights.append({
                "type": "warning",
                "category": "voice",
                "message": f"{voice_percent:.0f}% voice minutes used",
                "priority": "medium"
            })
    
    # SMS insights
    if sms_total > 0 and sms_total < 9999:  # Not unlimited
        sms_percent = (sms_used / sms_total) * 100
        
        if sms_percent >= 90:
            insights.append({
                "type": "info",
                "category": "sms",
                "message": f"{sms_percent:.0f}% SMS used",
                "priority": "low"
            })
    
    # Usage pattern analysis
    if days_elapsed > 0:
        usage_pace = (data_used / days_elapsed) / (data_total / 30) if data_total > 0 else 0
        
        if usage_pace > 1.2:
            insights.append({
                "type": "info",
                "category": "pattern",
                "message": "You're using data faster than expected",
                "priority": "medium"
            })
        elif usage_pace < 0.8:
            insights.append({
                "type": "info",
                "category": "pattern",
                "message": "You're on track with data usage",
                "priority": "low"
            })
    
    # Efficiency score
    efficiency = 100
    if data_total > 0:
        data_efficiency = min(100, (data_used / data_total) * 100)
        efficiency = data_efficiency
    
    return {
        "insights": insights,
        "predictions": predictions,
        "recommendations": recommendations,
        "efficiency_score": round(efficiency, 1),
        "usage_pattern": "heavy" if efficiency > 80 else "moderate" if efficiency > 50 else "light"
    }

def explain_plan_feature(feature: str, plan_context: Dict[str, Any]) -> str:
    """Explain a plan feature in simple language"""
    
    explanations = {
        "unlimited_voice": "Make unlimited voice calls to any network without worrying about minutes.",
        "unlimited_sms": "Send unlimited text messages to any number.",
        "high_speed_data": "Enjoy fast 4G/5G internet speeds for streaming and browsing.",
        "roaming": "Use your plan while traveling without extra charges in specified regions.",
        "data_rollover": "Unused data carries over to the next month.",
        "family_share": "Share your plan benefits with family members.",
        "premium_support": "Get priority customer support 24/7.",
        "ott_subscription": "Free subscription to streaming services like Netflix or Amazon Prime.",
    }
    
    feature_key = feature.lower().replace(" ", "_")
    return explanations.get(feature_key, f"This feature provides {feature} benefits as part of your plan.")

def natural_language_query(query: str, user_data: Dict[str, Any], plans: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Process natural language queries about plans
    Example: "What's the best plan under 500 rupees with lots of data?"
    """
    
    query_lower = query.lower()
    
    # Extract price range
    budget = None
    if "under" in query_lower or "less than" in query_lower or "below" in query_lower:
        import re
        price_match = re.search(r'(\d+)', query_lower)
        if price_match:
            budget = int(price_match.group(1))
    
    # Extract data requirement
    high_data = any(word in query_lower for word in ["lots", "high", "unlimited", "heavy"])
    moderate_data = any(word in query_lower for word in ["moderate", "medium", "normal"])
    
    # Extract validity preference
    long_validity = any(word in query_lower for word in ["long", "extended", "90 days", "3 months"])
    
    # Filter plans
    filtered_plans = []
    for plan in plans:
        if plan.get('category') == 'addon':
            continue
            
        matches = True
        
        if budget and plan['price'] > budget:
            matches = False
        
        if high_data and plan['data_gb'] < 15:
            matches = False
        
        if moderate_data and (plan['data_gb'] < 5 or plan['data_gb'] > 15):
            matches = False
        
        if long_validity and plan['validity_days'] < 60:
            matches = False
        
        if matches:
            filtered_plans.append(plan)
    
    if not filtered_plans:
        return {
            "response": "I couldn't find plans matching your exact criteria. Here are some popular options:",
            "plans": plans[:3],
            "suggestions": ["Try adjusting your budget", "Consider plans with add-ons"]
        }
    
    return {
        "response": f"I found {len(filtered_plans)} plan(s) matching your requirements:",
        "plans": filtered_plans[:3],
        "summary": _generate_plan_summary(filtered_plans[0]) if filtered_plans else None
    }

def _generate_plan_summary(plan: Dict[str, Any]) -> str:
    """Generate a natural language summary of a plan"""
    return f"{plan['name']} offers {plan['data_gb']}GB data, " \
           f"{'unlimited' if plan['voice_minutes'] >= 9999 else str(plan['voice_minutes'])} voice minutes, " \
           f"and {'unlimited' if plan['sms_count'] >= 9999 else str(plan['sms_count'])} SMS " \
           f"for ₹{plan['price']} valid for {plan['validity_days']} days."
