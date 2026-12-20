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


@dataclass(frozen=True)
class Inventory:
    """Expected reach for non-overlapping, approved windows in a single story.

    Traffic during a window can differ from ordinary traffic. Normalize by the
    weighted total so bursts never create extra requests in the denominator.
    """

    windows: int = 1
    seconds: int = 120
    duration_minutes: int = 180
    traffic_factor: Decimal = Decimal(1)
    alignment_pct: int = 80
    paid_win_pct: int = 75

    def __post_init__(self):
        if (
            self.seconds <= 0
            or self.windows < 0
            or self.duration_minutes <= 0
            or self.traffic_factor <= 0
        ):
            raise ValueError(
                "Use a positive duration, traffic factor and window length"
            )
        if self.windows * self.seconds > self.duration_minutes * 60:
            raise ValueError("Remove overlapping time before modelling inventory")
        if any(not 0 <= v <= 100 for v in (self.alignment_pct, self.paid_win_pct)):
            raise ValueError("Percentages must be in [0, 100]")

    @property
    def inside(self):
        covered = self.windows * self.seconds
        weighted = covered * self.traffic_factor
        return 1000 * weighted / (self.duration_minutes * 60 - covered + weighted)

    @property
    def aligned(self):
        return self.inside * self.alignment_pct / 100

    @property
    def wins(self):
        return self.aligned * self.paid_win_pct / 100

    def expected_change(self, mix: Mix):
        """Swap in the reachable volume, retaining non-premium losses and costs."""
        available = Decimal(1000 - mix.empty - mix.paper)
        return (
            mix.change
            + (min(self.wins, available) - mix.premium) * (mix.rate - 105) / 1000
        )
