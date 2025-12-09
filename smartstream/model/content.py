from dataclasses import dataclass
from typing import Tuple 
from model.enums import Monetization
@dataclass(frozen=True)
class Content:
    id:str
    title:str
    duration:int
    monetization:Monetization
    revenue:int
    engagement:int
    premium:bool
    release_window:Tuple[int,int]
    max_runs:int
    def in_window(self,day:int)->bool:
        return self.release_window[0] <= day <= self.release_window[1]
    
    def is_kids(self)->bool:
        return "Kids" in self.title
    
    def is_ppv(self)->bool:
        return self.monetization == Monetization.PPV
    
    def genre(self)->str:
        if "Kids" in self.title:
            return "Kids"
        elif "Originals" in self.title or "Original" in self.title:
            return "Originals"
        elif "Music" in self.title:
            return "Music"
        elif "Comedy" in self.title:
            return "Comedy"
        elif "Sports" in self.title:
            return "Sports"
        elif "Documentary" in self.title:
            return "Documentary"
        elif "Drama" in self.title or "Regional" in self.title:
            return "Regional"
        else:
            return "General"
        