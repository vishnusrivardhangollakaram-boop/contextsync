"""Unit economics for general publisher inventory under explicit mix changes."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Pilot:
    upgrades: int = 80
    lost: int = 15
    baseline: int = 90
    targeted: int = 140
    cost: Decimal = Decimal(2)

    def __post_init__(self):
        if (
            min(self.upgrades, self.lost, self.baseline, self.targeted, self.cost) < 0
            or self.upgrades + self.lost > 1000
        ):
            raise ValueError("Use nonnegative counts with no more than 1,000 requests.")

    @property
    def gain(self):
        return Decimal(self.upgrades * (self.targeted - self.baseline)) / 1000

    @property
    def loss(self):
        return Decimal(self.lost * self.baseline) / 1000

    @property
    def delta(self):
        return self.gain - self.loss - self.cost

    @property
    def threshold(self):
        spread = self.targeted - self.baseline
        if spread <= 0:
            return None
        n = int((self.cost * 1000 + self.lost * self.baseline) // spread) + 1
        return n if n + self.lost <= 1000 else None
