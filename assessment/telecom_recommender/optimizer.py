from typing import List, Set
from enums import OTT
from usage import Usage
from planquote import PlanQuote
from plans import BasicLite, Saver30, UnlimitedTalk30, DataMax20, StudentStream56, FamilyShare30, DataMaxPlus30, PremiumUltra30

class PlanOptimizer:
    def __init__(self):
        self.plans: List = [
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

        best = min(
            eligible,
            key=lambda q: (q.totalCost, -q.ott_count, q.quota_type)
        )

        reason = f"Cheapest (₹{best.totalCost:.2f}) and meets required OTTs ({', '.join(o.value for o in required_otts)})"
        same_cost = [q for q in eligible if abs(q.totalCost - best.totalCost) < 1e-6 and q != best]

        if same_cost:
            if any(q.ott_count != best.ott_count for q in same_cost):
                reason += " → chosen because it offers more OTTs"
            elif any(q.quota_type != best.quota_type for q in same_cost):
                reason += " → chosen because it has simpler quota structure"

        return best, reason
