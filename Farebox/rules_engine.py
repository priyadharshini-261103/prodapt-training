class RulesEngine:
    def __init__(self,rules):
        self.rules=[{"rule":r,"enabled":True} for r in rules]
    def apply(self,context,tap_time):
        fare=0
        for r in self.rules:
            if r["enabled"]:
                fare=r["rule"].apply(fare,context,tap_time)
        context.update(fare,tap_time)
        return fare