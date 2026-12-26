"use strict";

const END_OF_DAY = 24 * 60;

class Slot {
    constructor(start, end) {
        if (start < 0 || start >= end || end > END_OF_DAY) {
            throw new RangeError("Invalid interval");
        }
        this.start = start;
        this.end = end;
    }

    get duration() {
        return this.end - this.start;
    }

    overlaps(other) {
        return this.start < other.end && other.start < this.end;
    }

    toString() {
        return this.start + " " + this.end;
    }
}

class Booking {
    constructor(id, slot) {
        this.id = id;
        this.slot = slot;
    }

    toString() {
        return this.id + " " + this.slot;
    }
}

class Schedule {
    constructor() {
        this.byId = new Map();
    }

    ordered() {
        return [...this.byId.values()].sort(
            (a, b) => a.slot.start - b.slot.start
        );
    }

    available(slot, skip = null) {
        for (const booking of this.byId.values()) {
            if (booking.id !== skip && slot.overlaps(booking.slot)) {
                return false;
            }
        }
        return true;
    }

    reserve(id, slot) {
        if (this.byId.has(id)) return "duplicita";
        if (!this.available(slot)) return "obsazeno";

        this.byId.set(id, new Booking(id, slot));
        return "ok";
    }

    cancel(id) {
        return this.byId.delete(id) ? "ok" : "neznam";
    }

    lookup(id) {
        return this.byId.get(id);
    }

    get count() {
        return this.byId.size;
    }

    // Only positive gaps are valid slots.
    gaps() {
        const free = [];
        let cursor = 0;
        for (const booking of this.ordered()) {
            if (cursor < booking.slot.start) {
                free.push(new Slot(cursor, booking.slot.start));
            }
            cursor = booking.slot.end;
        }
        if (cursor < END_OF_DAY) {
            free.push(new Slot(cursor, END_OF_DAY));
        }
        return free;
    }

    firstGap(minutes) {
        const gap = this.gaps().find(slot => slot.duration >= minutes);
        if (!gap) return null;
        return new Slot(gap.start, gap.start + minutes);
    }

    longestGap() {
        let best = null;
        for (const slot of this.gaps()) {
            if (!best || slot.duration > best.duration) {
                best = slot;
            }
        }
        return best;
    }

    between(slot) {
        return this.ordered().filter(booking => slot.overlaps(booking.slot));
    }

    at(minute) {
        if (minute >= END_OF_DAY) {
            throw new RangeError("Invalid minute");
        }
        return this.ordered().find(({ slot }) =>
            slot.start <= minute && minute < slot.end
        );
    }

    // BEGIN CHANGE
    move(id, slot) {
        if (!this.byId.has(id)) return "neznam";
        if (!this.available(slot, id)) return "obsazeno";
        this.byId.set(id, new Booking(id, slot));
        return "ok";
    }

    total() {
        return this.ordered().reduce((sum, item) => sum + item.slot.duration, 0);
    }
    // END CHANGE
}

module.exports = { Slot, Schedule, END_OF_DAY };
