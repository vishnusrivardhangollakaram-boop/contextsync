"""Independent publisher sensitivity model in INR per 1,000 opportunities."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Mix:
    premium: int = 100
    rate: int = 180
    paper: int = 20
    empty: int = 0
    cost: Decimal = Decimal(2)

    def __post_init__(self):
        if any(
            type(x) is not int
            for x in (self.premium, self.rate, self.paper, self.empty)
        ):
            raise TypeError("Counts and rates must be integers")
        if (
            self.general < 0
            or min(self.premium, self.rate, self.paper, self.empty, self.cost) < 0
        ):
            raise ValueError("Use nonnegative values and at most 1,000 opportunities")

    @property
    def general(self):
        return 1000 - self.premium - self.paper - self.empty

    @property
    def net(self):
        return (
            Decimal(self.premium * self.rate + 105 * self.general + 90 * self.paper)
            / 1000
            - self.cost
        )

    @property
    def change(self):
        return self.net - 105

    @property
    def needed(self) -> int | None:
        """First whole premium win count strictly above the control."""
        if self.rate <= 105:
            return None
        hurdle = self.cost * 1000 + 15 * self.paper + 105 * self.empty
        count = int(hurdle // (self.rate - 105)) + 1
        return count if count <= 1000 - self.paper - self.empty else None
