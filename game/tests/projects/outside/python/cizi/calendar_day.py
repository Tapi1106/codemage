"""One clubroom, one day. Times are minutes from midnight."""

from dataclasses import dataclass

END_OF_DAY = 24 * 60


@dataclass(frozen=True, order=True)
class Slot:
    start: int
    end: int

    def __post_init__(self):
        if not 0 <= self.start < self.end <= END_OF_DAY:
            raise ValueError("invalid time")

    @property
    def duration(self):
        return self.end - self.start

    def overlaps(self, other):
        return self.start < other.end and other.start < self.end

    def __str__(self):
        return f"{self.start} {self.end}"


@dataclass(frozen=True)
class Booking:
    key: str
    slot: Slot

    def __str__(self):
        return f"{self.key} {self.slot}"


class Schedule:
    """Booking identifiers are unique within the day."""

    def __init__(self):
        self.by_id = {}

    def ordered(self):
        return sorted(self.by_id.values(), key=lambda booking: booking.slot)

    def lookup(self, key):
        return self.by_id.get(key)

    def available(self, slot, skip=None):
        for booking in self.by_id.values():
            if booking.key != skip and slot.overlaps(booking.slot):
                return False
        return True

    def reserve(self, key, slot):
        if key in self.by_id:
            return "duplicita"
        if not self.available(slot):
            return "obsazeno"
        self.by_id[key] = Booking(key, slot)
        return "ok"

    def cancel(self, key):
        if key not in self.by_id:
            return "neznam"
        del self.by_id[key]
        return "ok"

    def gaps(self):
        """Yield unused intervals in chronological order."""
        cursor = 0
        for booking in self.ordered():
            if cursor < booking.slot.start:
                yield Slot(cursor, booking.slot.start)
            cursor = booking.slot.end
        if cursor < END_OF_DAY:
            yield Slot(cursor, END_OF_DAY)

    def first_gap(self, minutes):
        for gap in self.gaps():
            if gap.duration >= minutes:
                return Slot(gap.start, gap.start + minutes)
        return None

    def longest_gap(self):
        return max(self.gaps(), key=lambda gap: gap.duration, default=None)

    def between(self, slot):
        return [
            booking
            for booking in self.ordered()
            if booking.slot.overlaps(slot)
        ]

    def at(self, minute):
        if not 0 <= minute < END_OF_DAY:
            raise ValueError("invalid minute")
        for booking in self.ordered():
            if booking.slot.start <= minute < booking.slot.end:
                return booking
        return None

    # BEGIN CHANGE
    def move(self, key, slot):
        if key not in self.by_id:
            return "neznam"
        if not self.available(slot, skip=key):
            return "obsazeno"
        self.by_id[key] = Booking(key, slot)
        return "ok"

    def total(self):
        return sum(item.slot.duration for item in self.by_id.values())
    # END CHANGE
