#ifndef COMMANDS_H
#define COMMANDS_H

#include <stdbool.h>

#include "day.h"

/* Runs one input line and prints the reply. Changes the line. Returns false on "konec". */
bool execute(Schedule *day, char *line);

#endif
