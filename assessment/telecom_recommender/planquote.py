from typing import Set
from enums import OTT

class PlanQuote:
    def __init__(self, plan_name: str, rental_30d: float, data_over: float, voice_over: float, sms_over: float,
                 otts: Set[OTT], quota_type: int):
        self.plan_name = plan_name
        self.rental30d = rental_30d
        self.dataOverage = data_over
        self.voiceOverage = voice_over
        self.smsOverage = sms_over
        self.totalCost = rental_30d + data_over + voice_over + sms_over
        self.ott_benefits = otts
        self.ott_count = len(otts)
        self.quota_type = quota_type  # 0=unlimited, 1=total quota, 2=per-day quota

    def __str__(self):
        otts_str = ", ".join(o.value for o in self.ott_benefits) if self.ott_benefits else "None"
        return (f"{self.plan_name} -> Rental: ₹{self.rental30d:.2f}, "
                f"DataOv: ₹{self.dataOverage:.2f}, VoiceOv: ₹{self.voiceOverage:.2f}, "
                f"SmsOv: ₹{self.smsOverage:.2f}, TOTAL: ₹{self.totalCost:.2f} "
                f"(OTTs: {otts_str})")
