#ifndef DAY_H
#define DAY_H

#include <stdbool.h>
#include <stddef.h>

#define END_OF_DAY (24 * 60)
#define MAX_ID 31
/* Every booking takes at least one minute, so the day cannot hold more. */
#define MAX_BOOKINGS END_OF_DAY

typedef struct {
    int start;
    int end;
} Slot;

typedef struct {
    char id[MAX_ID + 1];
    Slot slot;
} Booking;

/* Bookings stay sorted by their start time. */
typedef struct {
    Booking items[MAX_BOOKINGS];
    size_t count;
} Schedule;

bool slot_valid(Slot slot);
int slot_duration(Slot slot);
bool slot_overlaps(Slot slot, Slot other);

/* Returns NULL for an unknown ID. */
const Booking *schedule_find(const Schedule *day, const char *id);
/* The booking passed as skip does not count as a conflict. It may be NULL. */
bool schedule_available(const Schedule *day, Slot slot, const Booking *skip);
const char *schedule_reserve(Schedule *day, const char *id, Slot slot);
const char *schedule_cancel(Schedule *day, const char *id);
/* Returns the booking running at the given minute, or NULL. */
const Booking *schedule_at(const Schedule *day, int minute);

/* Fills gaps with the free slots and returns how many there are. */
size_t schedule_gaps(const Schedule *day, Slot gaps[static MAX_BOOKINGS + 1]);
bool schedule_first_gap(const Schedule *day, int minutes, Slot *found);
bool schedule_longest_gap(const Schedule *day, Slot *found);

// BEGIN CHANGE
const char *schedule_move(Schedule *day, const char *id, Slot slot);
int schedule_total(const Schedule *day);
// END CHANGE

#endif
