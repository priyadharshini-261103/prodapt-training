from collections import defaultdict
from typing import Set
from model.content import Content

class RuleContext:
    def __init__(self,day:int,weekend_days:Set[int]):
        self.day=day
        self.weekend_days=weekend_days
        self.runs_left=defaultdict(int)
        self.genre_counts=defaultdict(int)

    def is_weekend(self)->bool:
        return self.day in self.weekend_days
    
    def genre_over_cap(self,genre:str)->bool:
        return self.genre_counts[genre]>=4
    
    def decrement_run(self,content:Content):
        if self.runs_left[content.id]<=0:
            from util.exceptions import MaxRunsExceeded
            raise MaxRunsExceeded
        self.runs_left[content.id]-=1
        self.genre_counts[content.genre()]+=1