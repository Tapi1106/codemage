"""Parse the text format independently of the calendar and terminal."""

from calendar_day import END_OF_DAY, Schedule, Slot


def number(token):
    if not token.isascii() or not token.isdecimal():
        raise ValueError("expected a non-negative integer")
    return int(token)


def interval(start, end):
    return Slot(number(start), number(end))


def listing(items):
    return "\n".join(map(str, items)) or "prazdno"


def identifier(token):
    if not token.isascii() or not token.isalnum():
        raise ValueError("bad identifier")
    return token


class Commands:
    def __init__(self):
        self.day = Schedule()
        # The second value is the exact number of arguments.
        self.actions = {
            "pridej": (self.add, 3),
            "zrus": (self.cancel, 1),
            "najdi": (self.find, 1),
            "vypis": (self.show, 0),
            "volno": (self.free, 2),
            "mezery": (self.gaps, 0),
            "prvni": (self.first, 1),
            "nejdelsi": (self.longest, 0),
            "mezi": (self.between, 2),
            "kdy": (self.at, 1),
            "pocet": (self.count, 0),
            "pomoc": (self.help, 0),
            # BEGIN CHANGE
            "presun": (self.move, 3),
            "celkem": (self.total, 0),
            # END CHANGE
        }

    def execute(self, line):
        words = line.split()
        if not words:
            return ""
        if words[0] not in self.actions:
            return "neznamy prikaz"

        handler, arity = self.actions[words[0]]
        args = words[1:]
        if len(args) != arity:
            return "chyba"
        try:
            return handler(*args)
        except ValueError:
            return "chyba"

    def add(self, key, start, end):
        key = identifier(key)
        slot = interval(start, end)
        return self.day.reserve(key, slot)

    def cancel(self, key):
        return self.day.cancel(identifier(key))

    def find(self, key):
        item = self.day.lookup(identifier(key))
        if item is None:
            return "neznam"
        return str(item)

    def show(self):
        return listing(self.day.ordered())

    def free(self, start, end):
        slot = interval(start, end)
        return "ano" if self.day.available(slot) else "ne"

    def gaps(self):
        return listing(self.day.gaps())

    def first(self, duration):
        minutes = number(duration)
        if not 0 < minutes <= END_OF_DAY:
            raise ValueError("invalid duration")
        slot = self.day.first_gap(minutes)
        if slot is None:
            return "obsazeno"
        return str(slot)

    def longest(self):
        slot = self.day.longest_gap()
        if slot is None:
            return "obsazeno"
        return str(slot)

    def between(self, start, end):
        slot = interval(start, end)
        return listing(self.day.between(slot))

    def at(self, token):
        booking = self.day.at(number(token))
        return booking.key if booking else "volno"

    def count(self):
        return str(len(self.day.by_id))

    def help(self):
        return " ".join(sorted(self.actions))

    # BEGIN CHANGE
    def move(self, key, start, end):
        return self.day.move(identifier(key), interval(start, end))

    def total(self):
        return str(self.day.total())
    # END CHANGE
