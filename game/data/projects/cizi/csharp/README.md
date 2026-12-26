# Klubovna / Clubroom

dotnet run

Složka potřebuje soubor .csproj. V jiné prázdné složce spusť `dotnet new console` a zkopíruj sem jen soubor .csproj.
The folder needs a .csproj file. Run `dotnet new console` in a separate empty folder and copy just the .csproj file here.

## Česky

Jedna klubovna na jeden den. Spusť příkaz výše ve složce projektu.
Každý řádek je jeden příkaz. Prázdné řádky se ignorují. Konec vstupu nebo
`konec` ukončí program. Při dalším spuštění začínáš s prázdným rozvrhem.
Začni v main, pak projdi commands (příkazy) a Day (časy a rezervace).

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
starts empty. Follow main → commands (parsing) → Day (scheduling).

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
