from datetime import datetime
class Context:
    def __init__(self):
        self.last_charged_time=None
        self.last_fare=None
    def update(self,fare:float,time:datetime):
        self.last_charged_time=time
        self.last_fare=fare