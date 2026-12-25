extends RefCounted
## Knihovny C# a Javy, které sdílejí všechny programy. Skript bez vlastních funkcí: statická proměnná čtená z funkce téhož skriptu
## by ho při konci hry držela v paměti.

static var libraries := {}      ## je to Java? -> typed_library.gd
static var functions := {}      ## jméno funkce knihovny -> Callable
