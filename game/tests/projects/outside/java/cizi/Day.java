import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

record Slot(int start, int end) {
    static final int END_OF_DAY = 24 * 60;

    Slot {
        if (start < 0 || start >= end || end > END_OF_DAY) {
            throw new IllegalArgumentException("Invalid interval");
        }
    }

    int duration() {
        return end - start;
    }

    boolean overlaps(Slot other) {
        return start < other.end && other.start < end;
    }

    String text() {
        return start + " " + end;
    }
}

record Booking(String id, Slot slot) {
    String text() {
        return id + " " + slot.text();
    }
}

class Schedule {
    private final Map<String, Slot> byId = new HashMap<>();

    List<Booking> ordered() {
        var bookings = new ArrayList<Booking>();
        for (var id : byId.keySet()) {
            bookings.add(new Booking(id, byId.get(id)));
        }
        bookings.sort(Comparator.comparingInt(booking -> booking.slot().start()));
        return bookings;
    }

    boolean available(Slot slot) {
        return available(slot, null);
    }

    // The booking with the ID skip does not count as a conflict.
    private boolean available(Slot slot, String skip) {
        for (var booking : ordered()) {
            if (!booking.id().equals(skip) && slot.overlaps(booking.slot())) {
                return false;
            }
        }
        return true;
    }

    String reserve(String id, Slot slot) {
        if (byId.containsKey(id)) {
            return "duplicita";
        }
        if (!available(slot)) {
            return "obsazeno";
        }
        byId.put(id, slot);
        return "ok";
    }

    String cancel(String id) {
        if (!byId.containsKey(id)) {
            return "neznam";
        }
        byId.remove(id);
        return "ok";
    }

    Optional<Booking> lookup(String id) {
        return Optional.ofNullable(byId.get(id)).map(slot -> new Booking(id, slot));
    }

    int count() {
        return byId.size();
    }

    // Only positive gaps are valid slots.
    List<Slot> gaps() {
        var free = new ArrayList<Slot>();
        int cursor = 0;
        for (var booking : ordered()) {
            if (cursor < booking.slot().start()) {
                free.add(new Slot(cursor, booking.slot().start()));
            }
            cursor = booking.slot().end();
        }
        if (cursor < Slot.END_OF_DAY) {
            free.add(new Slot(cursor, Slot.END_OF_DAY));
        }
        return free;
    }

    Optional<Slot> firstGap(int minutes) {
        return gaps().stream()
                .filter(gap -> gap.duration() >= minutes)
                .findFirst()
                .map(gap -> new Slot(gap.start(), gap.start() + minutes));
    }

    Optional<Slot> longestGap() {
        Slot best = null;
        for (var gap : gaps()) {
            if (best == null || gap.duration() > best.duration()) {
                best = gap;
            }
        }
        return Optional.ofNullable(best);
    }

    List<Booking> between(Slot slot) {
        return ordered().stream()
                .filter(booking -> slot.overlaps(booking.slot()))
                .toList();
    }

    Optional<Booking> at(int minute) {
        if (minute >= Slot.END_OF_DAY) {
            throw new IllegalArgumentException("Invalid minute");
        }
        return ordered().stream()
                .filter(booking -> booking.slot().start() <= minute && minute < booking.slot().end())
                .findFirst();
    }

    // BEGIN CHANGE
    String move(String id, Slot slot) {
        if (!byId.containsKey(id)) {
            return "neznam";
        }
        if (!available(slot, id)) {
            return "obsazeno";
        }
        byId.put(id, slot);
        return "ok";
    }

    int total() {
        return ordered().stream().mapToInt(booking -> booking.slot().duration()).sum();
    }
    // END CHANGE
}
