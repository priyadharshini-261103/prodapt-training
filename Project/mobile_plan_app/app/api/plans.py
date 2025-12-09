from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas.plan import Plan, Addon

router = APIRouter(prefix="/api", tags=["plans"])

# Mock data
PLANS = [
    Plan(
        id=1, 
        name="Starter Pack", 
        price=149.0, 
        data_gb=1, 
        voice_minutes=300, 
        sms_count=100, 
        validity_days=28, 
        features=["Voice", "SMS", "Basic Data"],
        category="regular"
    ),
    Plan(
        id=2, 
        name="Family Pack", 
        price=399.0, 
        data_gb=6, 
        voice_minutes=1000, 
        sms_count=1000, 
        validity_days=30, 
        features=["Voice", "SMS", "High Data", "Roaming"],
        category="regular"
    ),
    Plan(
        id=3, 
        name="Unlimited Pro", 
        price=599.0, 
        data_gb=25, 
        voice_minutes=9999, 
        sms_count=9999, 
        validity_days=30, 
        features=["Unlimited Voice", "Unlimited SMS", "High-Speed Data", "Premium Support"],
        category="premium"
    ),
    Plan(
        id=4, 
        name="Data Booster", 
        price=299.0, 
        data_gb=10, 
        voice_minutes=500, 
        sms_count=500, 
        validity_days=30, 
        features=["High Data", "Voice", "SMS"],
        category="regular"
    ),
    Plan(
        id=5, 
        name="Senior Citizen", 
        price=199.0, 
        data_gb=2, 
        voice_minutes=600, 
        sms_count=200, 
        validity_days=30, 
        features=["Voice Priority", "Emergency Support"],
        category="special"
    )
]

ADDONS = [
    Addon(id=1, name="Extra Data 1GB", price=99.0, data_gb=1, description="Additional 1GB data pack"),
    Addon(id=2, name="Voice Pack", price=49.0, voice_minutes=200, description="200 minutes talk time"),
    Addon(id=3, name="SMS Pack", price=29.0, sms_count=500, description="500 SMS bundle"),
    Addon(id=4, name="Roaming Pack", price=199.0, data_gb=2, voice_minutes=100, description="International roaming pack"),
]

@router.get("/plans", response_model=List[Plan])
def get_plans():
    return PLANS

@router.get("/plans/{plan_id}", response_model=Plan)
def get_plan(plan_id: int):
    plan = next((p for p in PLANS if p.id == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan

@router.get("/addons", response_model=List[Addon])
def get_addons():
    return ADDONS

@router.get("/addons/{addon_id}", response_model=Addon)
def get_addon(addon_id: int):
    addon = next((a for a in ADDONS if a.id == addon_id), None)
    if not addon:
        raise HTTPException(status_code=404, detail="Addon not found")
    return addon
