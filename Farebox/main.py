from datetime import datetime
from context import Context
from rules_engine import RulesEngine
from rules.base_fare_rule import BaseFareRule
from rules.peak_rule import PeakRule
from rules.transfer_rule import TransferRule
from rules.night_discount_rule import NightDiscountRule
from rules.post_midnight_rule import PostMidnightRule

if __name__=="__main__":
    context = Context()
    engine=RulesEngine([BaseFareRule(),PeakRule(),TransferRule(),NightDiscountRule(),PostMidnightRule()])
    engine.rules[2]["enabled"]=True
    taps=[
        datetime(2025,5,1,7,30),
        datetime(2025,5,1,8,15),
        datetime(2025,5,1,8,35),
        datetime(2025,5,1,22,30),
        datetime(2025,5,2,1,15)
    ]
    for tap in taps:
        fare=engine.apply(context,tap)
        print(f"Tap at {tap.strftime('%Y-%m-%d %H:%M')} -> Fare: Rs.{fare}")