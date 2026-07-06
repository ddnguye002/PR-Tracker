from dataclasses import dataclass, field  # field lets us set a default for list-type attributes safely
from enum import Enum
from datetime import date  # Python's built-in way to represent a calendar date


class WeightUnit(Enum):
    KG = "kg"
    LB = "lb"


class LiftType(Enum):
    SQUAT = "squat"
    BENCH = "bench"
    DEADLIFT = "deadlift"


@dataclass
class SetEntry:
    """A single set: weight lifted (in a specific unit), reps, and whether it was a grind."""
    weight: float
    unit: WeightUnit
    reps: int
    was_grinder: bool

    def weight_in_kg(self) -> float:
        """Convert this set's weight to kilograms, regardless of how it was logged."""
        if self.unit == WeightUnit.KG:
            return self.weight
        else:
            return self.weight * 0.453592

    def weight_in_lb(self) -> float:
        """Convert this set's weight to pounds, regardless of how it was logged."""
        if self.unit == WeightUnit.LB:
            return self.weight
        else:
            return self.weight / 0.453592


@dataclass
class Session:
    """One training session: a specific lift, on a specific date, with the sets performed."""
    session_date: date              # when this session happened, e.g. date(2026, 7, 5)
    lift_type: LiftType              # which lift this session was for — SQUAT, BENCH, or DEADLIFT
    sets: list[SetEntry] = field(default_factory=list)
    # ^ the list of sets performed. default_factory=list means "start empty by default"
    #   we can't just write `sets: list = []` here — Python would share ONE list across
    #   every Session ever created, which is a classic bug. default_factory avoids that.

    def top_set(self) -> SetEntry | None:
        """Return the heaviest set in this session (by kg), or None if there are no sets yet."""
        if not self.sets:          # if the list is empty
            return None
        return max(self.sets, key=lambda s: s.weight_in_kg())
        # ^ max() scans the list and returns whichever SetEntry has the largest weight_in_kg()
        #   the `key=` tells max() what to compare by, since SetEntry objects aren't
        #   directly comparable on their own — we have to tell it "compare by this value"

    def had_a_grinder(self) -> bool:
        """Whether any set in this session was flagged as a grind."""
        return any(s.was_grinder for s in self.sets)