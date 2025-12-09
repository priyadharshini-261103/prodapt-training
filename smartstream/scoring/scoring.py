from scoring.rule_context import RuleContext
from model.content import Content
from util.helpers import clamp

class Scoring:
    def __init__(self,ctx:RuleContext):
        self.ctx=ctx

    def adjusted(self,content:Content,slot_time:str)-> tuple[int,int]:
        rev,eng=content.revenue,content.engagement
        if self.ctx.is_weekend():
            eng+=8
            if content.is_ppv():
                rev*=1.15
        if content.is_kids() and slot_time=="daytime":
            eng+=10
        if content.is_ppv() and slot_time=="prime":
            rev*=1.25
        if self.ctx.genre_over_cap(content.genre()):
            eng -=8

        return int(rev),clamp(eng,0,100)
