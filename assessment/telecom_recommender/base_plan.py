from abc import ABC, abstractmethod
from typing import Set
from enums import OTT
from usage import Usage
from planquote import PlanQuote

class Plan(ABC):
    def __init__(self, name: str, base_price: float, validity_days: int, ott_benefits: Set[OTT] = None):
        self.name = name
        self.base_price = base_price
        self.validity_days = validity_days
        self.ott_benefits = ott_benefits or set()

    def normalize_factor(self) -> float:
        return 30.0 / self.validity_days

    @abstractmethod
    def price(self, usage: Usage) -> PlanQuote:
        pass
