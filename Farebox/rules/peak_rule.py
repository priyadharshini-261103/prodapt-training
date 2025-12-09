class PeakRule:
    def apply(self,fare,context,tap_time):
        if tap_time.hour in [8,9] or tap_time.hour in [18,19]:
            return 37.5
        return fare