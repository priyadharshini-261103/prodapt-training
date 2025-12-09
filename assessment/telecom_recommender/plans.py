from enums import OTT
from usage import Usage
from planquote import PlanQuote
from base_plan import Plan


# ---------- PLAN IMPLEMENTATIONS ----------
class BasicLite(Plan):
    def __init__(self):
        super().__init__("Basic Lite", 249, 28)

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_data = 30 * 1024  # 1 GB/day * 30 days
        included_voice = int(100 * factor)
        included_sms = 0
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over,
                         self.ott_benefits, 2)


class Saver30(Plan):
    def __init__(self):
        super().__init__("Saver 30", 499, 30, {OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = int(30 * 1.5 * 1024)  # 1.5 GB/day * 30
        included_voice, included_sms = 300, 100
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over,
                         self.ott_benefits, 2)


class UnlimitedTalk30(Plan):
    def __init__(self):
        super().__init__("Unlimited Talk 30", 650, 30, {OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = 5 * 1024  # 5 GB total
        data_over = max(0, usage.data_mb - included_data) * 0.07
        return PlanQuote(self.name, rental, data_over, 0, 0,
                         self.ott_benefits, 1)


class DataMax20(Plan):
    def __init__(self):
        super().__init__("Data Max 20", 749, 20, {OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_voice = int(100 * factor)  # voice quota normalized
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        return PlanQuote(self.name, rental, 0, voice_over, 0,
                         self.ott_benefits, 0)


class StudentStream56(Plan):
    def __init__(self):
        super().__init__("Student Stream 56", 435, 30, {OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_data = int(30 * 2 * 1024)  # 2GB/day * 30
        included_voice, included_sms = 300, 200
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over,
                         self.ott_benefits, 2)


class FamilyShare30(Plan):
    def __init__(self):
        super().__init__("Family Share 30", 500, 28, {OTT.PRIME})

    def price(self, usage: Usage) -> PlanQuote:
        factor = self.normalize_factor()
        rental = self.base_price * factor
        included_data = int(50 * 1024 * factor)  # 50 GB total normalized
        included_voice = int(1000 * factor)
        included_sms = int(500 * factor)
        data_over = max(0, usage.data_mb - included_data) * 0.07
        voice_over = max(0, usage.voice_mins - included_voice) * 0.60
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, data_over, voice_over, sms_over,
                         self.ott_benefits, 1)


class DataMaxPlus30(Plan):
    def __init__(self):
        super().__init__("Data Max Plus 30", 1499, 30, {OTT.PRIME, OTT.HOTSTAR})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        included_voice, included_sms = 300, 200
        voice_over = max(0, usage.voice_mins - included_voice) * 0.75
        sms_over = max(0, usage.sms_count - included_sms) * 0.20
        return PlanQuote(self.name, rental, 0, voice_over, sms_over,
                         self.ott_benefits, 0)


class PremiumUltra30(Plan):
    def __init__(self):
        super().__init__("Premium Ultra 30", 2999, 30,
                         {OTT.NETFLIX, OTT.PRIME, OTT.HOTSTAR, OTT.SPOTIFY})

    def price(self, usage: Usage) -> PlanQuote:
        rental = self.base_price
        return PlanQuote(self.name, rental, 0, 0, 0,
                         self.ott_benefits, 0)
