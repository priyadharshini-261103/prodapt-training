from typing import List, Set
from abc import ABC, abstractmethod
from enum import Enum


# ---------- ENUM for OTT ----------
class OTT(Enum):
    NETFLIX = "Netflix"
    PRIME = "Prime"
    HOTSTAR = "Hotstar"
    SPOTIFY = "Spotify"


# ---------- USAGE ----------
class Usage:
    def __init__(self, voice_mins: int, sms_count: int, data_mb: int):
        self.voice_mins = voice_mins
        self.sms_count = sms_count
        self.data_mb = data_mb


# ---------- PLANQUOTE ----------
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


# ---------- ABSTRACT PLAN ----------
class Plan(ABC):
    def __init__(self, name: str, base_price: float, validity_days: int, ott_benefits: Set[OTT] = None):
        self.name = name
        self.base_price = base_price
        self.validity_days = validity_days
        self.ott_benefits = ott_benefits or set()

    def normalize_factor(self) -> float:
        return 30.0 / self.validity_days

    @abstractmethod
    def price(self, usage: Usage) -> PlanQuote:
        pass


# ---------- PLAN IMPLEMENTATIONS ----------
class BasicLite(Plan):
    def __init__(self):
        super().__init__("Basic Lite", 249, 28)

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_data = 30 * 1024
        included_voice = int(100 * factor)
        included_sms = 0
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over, self.ott_benefits, 2)


class Saver30(Plan):
    def __init__(self):
        super().__init__("Saver 30", 499, 30, {OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = int(30 * 1.5 * 1024)
        included_voice = 300
        included_sms = 100
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over, self.ott_benefits, 2)


class UnlimitedTalk30(Plan):
    def __init__(self):
        super().__init__("Unlimited Talk 30", 650, 30, {OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = 5 * 1024
        data_over = max(0, usage.data_mb - included_data) * 0.07
        return PlanQuote(self.name, rental, data_over, 0, 0, self.ott_benefits, 1)


class DataMax20(Plan):
    def __init__(self):
        super().__init__("Data Max 20", 749, 20, {OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_voice = int(100 * factor)
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        return PlanQuote(self.name, rental, 0, voice_over, 0, self.ott_benefits, 0)


class StudentStream56(Plan):
    def __init__(self):
        super().__init__("Student Stream 56", 435, 30, {OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = int(30 * 2 * 1024)
        included_voice = 300
        included_sms = 200
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over, self.ott_benefits, 2)


class FamilyShare30(Plan):
    def __init__(self):
        super().__init__("Family Share 30", 500, 28, {OTT.PRIME})

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_data = int(50 * 1024 * factor)
        included_voice = int(1000 * factor)
        included_sms = int(500 * factor)
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.60
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over, self.ott_benefits, 1)


class DataMaxPlus30(Plan):
    def __init__(self):
        super().__init__("Data Max Plus 30", 1499, 30, {OTT.PRIME, OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_voice, included_sms = 300, 200
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, 0, voice_over, sms_over, self.ott_benefits, 0)


class PremiumUltra30(Plan):
    def __init__(self):
        super().__init__("Premium Ultra 30", 2999, 30,
                         {OTT.NETFLIX, OTT.PRIME, OTT.HOTSTAR, OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        return PlanQuote(self.name, rental, 0, 0, 0, self.ott_benefits, 0)


# ---------- OPTIMIZER ----------
class PlanOptimizer:
    def __init__(self):
        self.plans: List[Plan] = [
            BasicLite(), Saver30(), UnlimitedTalk30(),
            DataMax20(), StudentStream56(), FamilyShare30(),
            DataMaxPlus30(), PremiumUltra30()
        ]

    def compute_all(self, usage: Usage) -> List[PlanQuote]:
        return [p.price(usage) for p in self.plans]

    def recommend(self, usage: Usage, required_otts: Set[OTT]):
        eligible = [p.price(usage) for p in self.plans if required_otts.issubset(p.ott_benefits)]
        if not eligible:
            return None, "❌ No plan meets the OTT requirements."

        # Pick best plan with tie-breaker rule
        best = min(
            eligible,
            key=lambda q: (q.totalCost, -q.ott_count, q.quota_type)
        )

        # Build reason
        reason = f"Cheapest (₹{best.totalCost:.2f}) and meets required OTTs ({', '.join(o.value for o in required_otts)})"
        same_cost = [q for q in eligible if abs(q.totalCost - best.totalCost) < 1e-6 and q != best]

        if same_cost:  # apply tie-break explanation
            if any(q.ott_count != best.ott_count for q in same_cost):
                reason += " → chosen because it offers more OTTs"
            elif any(q.quota_type != best.quota_type for q in same_cost):
                reason += " → chosen because it has simpler quota structure"

        return best, reason


# ---------- MAIN ----------
if __name__ == "__main__":
    print("📱 Telecom Smart Plan Recommender 📱")

    # Get customer input
    voice = int(input("Enter voice minutes required (30-day): "))
    sms = int(input("Enter SMS count required (30-day): "))
    data_gb = float(input("Enter data usage in GB (30-day): "))
    data_mb = int(data_gb * 1024)

    # Ask OTT requirements
    print("\nDo you need these OTT services? (y/n)")
    required_otts = set()
    for o in OTT:
        choice = input(f"  Need {o.value}? (y/n): ").strip().lower()
        if choice == "y":
            required_otts.add(o)

    usage = Usage(voice, sms, data_mb)
    optimizer = PlanOptimizer()

    print("\n---- Plan Cost Breakdown ----")
    for q in optimizer.compute_all(usage):
        print(q)

    best, reason = optimizer.recommend(usage, required_otts)
    print("\n---- Recommendation ----")
    if best:
        print(f"✅ Recommended Plan: {best.plan_name} (₹{best.totalCost:.2f})")
        print(f"Reason: {reason}")
    else:
        print(reason)
