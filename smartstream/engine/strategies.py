from scoring.scoring import Scoring
from scoring.rule_context import RuleContext
from model.content import Content
from typing import Callable

def by_revenue(scoring: Scoring, ctx: RuleContext) -> Callable[[Content], float]:
    return lambda c: scoring.adjusted(c, "prime")[0]

def by_engagement(scoring: Scoring, ctx: RuleContext) -> Callable[[Content], float]:
    return lambda c: scoring.adjusted(c, "daytime")[1]

def balanced(scoring: Scoring, ctx: RuleContext, wR=0.6, wE=0.4) -> Callable[[Content], float]:
    return lambda c: wR * scoring.adjusted(c, "prime")[0] + wE * scoring.adjusted(c, "daytime")[1]