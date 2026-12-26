#include "day.h"

#include <string.h>

bool slot_valid(Slot slot)
{
    return slot.start >= 0 && slot.start < slot.end && slot.end <= END_OF_DAY;
}

int slot_duration(Slot slot)
{
    return slot.end - slot.start;
}

bool slot_overlaps(Slot slot, Slot other)
{
    return slot.start < other.end && other.start < slot.end;
}

const Booking *schedule_find(const Schedule *day, const char *id)
{
    for (size_t i = 0; i < day->count; i++) {
        if (strcmp(day->items[i].id, id) == 0) {
            return &day->items[i];
        }
    }
    return NULL;
}

bool schedule_available(const Schedule *day, Slot slot, const Booking *skip)
{
    for (size_t i = 0; i < day->count; i++) {
        const Booking *booking = &day->items[i];
        if (booking != skip && slot_overlaps(slot, booking->slot)) {
            return false;
        }
    }
    return true;
}

/* The caller has already checked that the slot is free. */
static void insert(Schedule *day, const char *id, Slot slot)
{
    size_t position = 0;
    while (position < day->count && day->items[position].slot.start < slot.start) {
        position++;
    }
    memmove(&day->items[position + 1], &day->items[position],
            (day->count - position) * sizeof day->items[0]);
    Booking *booking = &day->items[position];
    strcpy(booking->id, id);
    booking->slot = slot;
    day->count++;
}

static void erase(Schedule *day, const Booking *booking)
{
    size_t position = (size_t)(booking - day->items);
    memmove(&day->items[position], &day->items[position + 1],
            (day->count - position - 1) * sizeof day->items[0]);
    day->count--;
}

const char *schedule_reserve(Schedule *day, const char *id, Slot slot)
{
    if (schedule_find(day, id) != NULL) {
        return "duplicita";
    }
    if (!schedule_available(day, slot, NULL)) {
        return "obsazeno";
    }
    insert(day, id, slot);
    return "ok";
}

const char *schedule_cancel(Schedule *day, const char *id)
{
    const Booking *booking = schedule_find(day, id);
    if (booking == NULL) {
        return "neznam";
    }
    erase(day, booking);
    return "ok";
}

const Booking *schedule_at(const Schedule *day, int minute)
{
    for (size_t i = 0; i < day->count; i++) {
        const Booking *booking = &day->items[i];
        if (booking->slot.start <= minute && minute < booking->slot.end) {
            return booking;
        }
    }
    return NULL;
}

size_t schedule_gaps(const Schedule *day, Slot gaps[static MAX_BOOKINGS + 1])
{
    size_t count = 0;
    int cursor = 0;
    for (size_t i = 0; i < day->count; i++) {
        Slot slot = day->items[i].slot;
        /* Only positive gaps are valid slots. */
        if (cursor < slot.start) {
            gaps[count++] = (Slot){cursor, slot.start};
        }
        cursor = slot.end;
    }
    if (cursor < END_OF_DAY) {
        gaps[count++] = (Slot){cursor, END_OF_DAY};
    }
    return count;
}

bool schedule_first_gap(const Schedule *day, int minutes, Slot *found)
{
    Slot gaps[MAX_BOOKINGS + 1];
    size_t count = schedule_gaps(day, gaps);
    for (size_t i = 0; i < count; i++) {
        if (slot_duration(gaps[i]) >= minutes) {
            *found = (Slot){gaps[i].start, gaps[i].start + minutes};
            return true;
        }
    }
    return false;
}

bool schedule_longest_gap(const Schedule *day, Slot *found)
{
    Slot gaps[MAX_BOOKINGS + 1];
    size_t count = schedule_gaps(day, gaps);
    for (size_t i = 0; i < count; i++) {
        if (i == 0 || slot_duration(gaps[i]) > slot_duration(*found)) {
            *found = gaps[i];
        }
    }
    return count > 0;
}

// BEGIN CHANGE
const char *schedule_move(Schedule *day, const char *id, Slot slot)
{
    const Booking *booking = schedule_find(day, id);
    if (booking == NULL) {
        return "neznam";
    }
    if (!schedule_available(day, slot, booking)) {
        return "obsazeno";
    }
    erase(day, booking);
    insert(day, id, slot);
    return "ok";
}

int schedule_total(const Schedule *day)
{
    int total = 0;
    for (size_t i = 0; i < day->count; i++) {
        total += slot_duration(day->items[i].slot);
    }
    return total;
}
// END CHANGE
