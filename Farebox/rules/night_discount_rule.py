class NightDiscountRule:
    def apply(self,fare,context,tap_time):
        if tap_time.hour in [22,23]:
            return 20.0
        return fare