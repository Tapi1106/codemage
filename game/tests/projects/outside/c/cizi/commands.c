#include "commands.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_ARGS 3

/* A handler returns false when its arguments make no sense. */
typedef bool (*Handler)(Schedule *day, char *args[]);

typedef struct {
    const char *name;
    int arity;
    Handler run;
} Command;

static bool print_help(Schedule *day, char *args[]);

static bool parse_minutes(const char *text, int *value)
{
    for (const char *c = text; *c != '\0'; c++) {
        if (!isdigit((unsigned char)*c)) {
            return false;
        }
    }
    long number = strtol(text, NULL, 10);
    /* Anything past the end of the day is equally wrong. */
    *value = number > END_OF_DAY ? END_OF_DAY + 1 : (int)number;
    return true;
}

static bool parse_interval(char *args[], Slot *slot)
{
    return parse_minutes(args[0], &slot->start) && parse_minutes(args[1], &slot->end)
            && slot_valid(*slot);
}

static bool valid_id(const char *text)
{
    size_t length = strlen(text);
    if (length > MAX_ID) {
        return false;
    }
    for (size_t i = 0; i < length; i++) {
        if (!isalnum((unsigned char)text[i])) {
            return false;
        }
    }
    return true;
}

static void print_booking(const Booking *booking)
{
    printf("%s %d %d\n", booking->id, booking->slot.start, booking->slot.end);
}

static void print_slot(Slot slot)
{
    printf("%d %d\n", slot.start, slot.end);
}

static bool add(Schedule *day, char *args[])
{
    Slot slot;
    if (!valid_id(args[0]) || !parse_interval(args + 1, &slot)) {
        return false;
    }
    puts(schedule_reserve(day, args[0], slot));
    return true;
}

static bool cancel(Schedule *day, char *args[])
{
    if (!valid_id(args[0])) {
        return false;
    }
    puts(schedule_cancel(day, args[0]));
    return true;
}

static bool find(Schedule *day, char *args[])
{
    if (!valid_id(args[0])) {
        return false;
    }
    const Booking *booking = schedule_find(day, args[0]);
    if (booking != NULL) {
        print_booking(booking);
    } else {
        puts("neznam");
    }
    return true;
}

static bool show(Schedule *day, char *args[])
{
    (void)args;
    for (size_t i = 0; i < day->count; i++) {
        print_booking(&day->items[i]);
    }
    if (day->count == 0) {
        puts("prazdno");
    }
    return true;
}

static bool is_free(Schedule *day, char *args[])
{
    Slot slot;
    if (!parse_interval(args, &slot)) {
        return false;
    }
    puts(schedule_available(day, slot, NULL) ? "ano" : "ne");
    return true;
}

static bool show_gaps(Schedule *day, char *args[])
{
    (void)args;
    Slot gaps[MAX_BOOKINGS + 1];
    size_t count = schedule_gaps(day, gaps);
    for (size_t i = 0; i < count; i++) {
        print_slot(gaps[i]);
    }
    if (count == 0) {
        puts("prazdno");
    }
    return true;
}

static bool first_gap(Schedule *day, char *args[])
{
    int minutes;
    if (!parse_minutes(args[0], &minutes) || minutes == 0 || minutes > END_OF_DAY) {
        return false;
    }
    Slot slot;
    if (schedule_first_gap(day, minutes, &slot)) {
        print_slot(slot);
    } else {
        puts("obsazeno");
    }
    return true;
}

static bool longest_gap(Schedule *day, char *args[])
{
    (void)args;
    Slot slot;
    if (schedule_longest_gap(day, &slot)) {
        print_slot(slot);
    } else {
        puts("obsazeno");
    }
    return true;
}

static bool between(Schedule *day, char *args[])
{
    Slot slot;
    if (!parse_interval(args, &slot)) {
        return false;
    }
    bool found = false;
    for (size_t i = 0; i < day->count; i++) {
        if (slot_overlaps(slot, day->items[i].slot)) {
            print_booking(&day->items[i]);
            found = true;
        }
    }
    if (!found) {
        puts("prazdno");
    }
    return true;
}

static bool at_minute(Schedule *day, char *args[])
{
    int minute;
    if (!parse_minutes(args[0], &minute) || minute >= END_OF_DAY) {
        return false;
    }
    const Booking *booking = schedule_at(day, minute);
    puts(booking != NULL ? booking->id : "volno");
    return true;
}

static bool count(Schedule *day, char *args[])
{
    (void)args;
    printf("%zu\n", day->count);
    return true;
}

// BEGIN CHANGE
static bool move(Schedule *day, char *args[])
{
    Slot slot;
    if (!valid_id(args[0]) || !parse_interval(args + 1, &slot)) {
        return false;
    }
    puts(schedule_move(day, args[0], slot));
    return true;
}

static bool total(Schedule *day, char *args[])
{
    (void)args;
    printf("%d\n", schedule_total(day));
    return true;
}
// END CHANGE

/* Sorted by name, which is the order pomoc prints them in. */
static const Command commands[] = {
    // BEGIN CHANGE
    {"celkem", 0, total},
    // END CHANGE
    {"kdy", 1, at_minute},
    {"mezery", 0, show_gaps},
    {"mezi", 2, between},
    {"najdi", 1, find},
    {"nejdelsi", 0, longest_gap},
    {"pocet", 0, count},
    {"pomoc", 0, print_help},
    // BEGIN CHANGE
    {"presun", 3, move},
    // END CHANGE
    {"pridej", 3, add},
    {"prvni", 1, first_gap},
    {"volno", 2, is_free},
    {"vypis", 0, show},
    {"zrus", 1, cancel},
};

static const size_t command_count = sizeof commands / sizeof commands[0];

static bool print_help(Schedule *day, char *args[])
{
    (void)day;
    (void)args;
    for (size_t i = 0; i < command_count; i++) {
        printf("%s%s", i > 0 ? " " : "", commands[i].name);
    }
    putchar('\n');
    return true;
}

static const Command *find_command(const char *name)
{
    for (size_t i = 0; i < command_count; i++) {
        if (strcmp(commands[i].name, name) == 0) {
            return &commands[i];
        }
    }
    return NULL;
}

bool execute(Schedule *day, char *line)
{
    const char *spaces = " \t\r\n";
    char *name = strtok(line, spaces);
    if (name == NULL) {
        return true;
    }
    char *args[MAX_ARGS] = {NULL};
    int given = 0;
    for (char *word = strtok(NULL, spaces); word != NULL; word = strtok(NULL, spaces)) {
        if (given < MAX_ARGS) {
            args[given] = word;
        }
        given++;
    }
    if (given == 0 && strcmp(name, "konec") == 0) {
        return false;
    }

    const Command *command = find_command(name);
    if (command == NULL) {
        puts("neznamy prikaz");
    } else if (given != command->arity || !command->run(day, args)) {
        puts("chyba");
    }
    return true;
}
