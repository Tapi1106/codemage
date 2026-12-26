# Klubovna / Clubroom

sqlite3 (viz níže / see below)

## Česky

Jedna klubovna na jeden den. Spusť příkaz výše ve složce projektu.
Každý řádek je jeden příkaz. Prázdné řádky se ignorují. Konec vstupu nebo
`konec` ukončí program. Při dalším spuštění začínáš s prázdným rozvrhem.
Začni v main, pak projdi handlers (příkazy) a day (časy a rezervace).

- `pridej ID OD DO` rezervuje čas v minutách od půlnoci. Platí 0 ≤ OD < DO ≤ 1440.
  ID tvoří písmena anglické abecedy a číslice. Čas DO už do rezervace nepatří.
  Úspěch vrátí ok, vadné údaje chyba, použité ID duplicita, překryv obsazeno.
- `zrus ID` vrátí ok. `najdi ID` vypíše ID OD DO. Neznámé ID vrací neznam.
- `vypis` seřadí rezervace podle začátku. `mezi OD DO` omezí výpis na rezervace
  zasahující do zadaného intervalu. Prázdný výpis vrací prazdno.
- `volno OD DO` vrátí ano nebo ne. `kdy MINUTA` vypíše ID nebo volno.
- `mezery`, `nejdelsi` a `prvni DELKA` hledají volné časy. `pocet` spočítá rezervace.

## English

One room for one day. Run the command above in the project folder. Enter one
command per line. Blank lines are ignored. End with EOF or `konec`. Each run
starts empty. Follow main → handlers (parsing) → day (scheduling).

- `pridej ID FROM TO` books minutes from midnight, 0 ≤ FROM < TO ≤ 1440.
  Use ASCII letters and digits for ID. The end minute is excluded. Results
  are ok, chyba (invalid input), duplicita (duplicate ID), obsazeno (overlap).
- `zrus ID` cancels with ok. `najdi ID` prints ID FROM TO. Unknown IDs return neznam.
- `vypis` lists bookings by start time. `mezi FROM TO` lists overlapping bookings.
  Empty listings print prazdno.
- `volno FROM TO` returns ano or ne. `kdy MINUTE` prints the ID or volno.
- `mezery`, `nejdelsi` and `prvni LENGTH` find free slots. `pocet` counts bookings.

## Ukázka / Example

    pridej kurz 60 90
    najdi kurz
    konec

    ok
    kurz 60 90

## Jen pro SQL / SQL only

Hra dá vstupní řádky do tabulky `vstup(id, radek)`. Na zkoušení si ji naplň sám
v příkazu před soubory, například:

The game puts the input lines into the table `vstup(id, radek)`. To try the
program yourself, fill it before the files, for example:

    sqlite3 :memory: "CREATE TABLE vstup(id INTEGER PRIMARY KEY, radek TEXT); INSERT INTO vstup(radek) VALUES ('pridej kurz 60 90'), ('najdi kurz');" ".read day.sql" ".read handlers.sql" ".read main.sql"

Soubory spouštěj v pořadí day, handlers, main. Příkazy zpracovává trigger.

Run the files in the order day, handlers, main. A trigger handles the commands.
