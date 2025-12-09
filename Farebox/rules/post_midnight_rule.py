class PostMidnightRule:
    def apply(self,fare,context,tap_time):
        if 0<=tap_time.hour < 4:
            return 16.25
        return fare
