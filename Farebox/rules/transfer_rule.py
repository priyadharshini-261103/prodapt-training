from datetime import timedelta
class TransferRule:
    def apply(self,fare,context,tap_time):
        if context.last_charged_time:
            diff=tap_time-context.last_charged_time
            if diff <= timedelta(minutes=30):
                return 0.0
        return fare