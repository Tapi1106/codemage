"""Volitelné projekty v Dokumentech. Spusť python tools/data/projects/outside.py.

Další jazyk přidá do game/data/projects/cizi/<id>/ README.md a soubory v kořeni
(Main.java, Program.cs, main.c či main.sql a moduly). Smlouvou je BOOKINGS.
Do game/tests/projects/outside/<id>/cizi/ patří opravená verze se stejnými názvy.
Testy evidence výdajů a oprav vždy běží v pořadí uvedeném níže.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "game/data/projects/outside.json"


def text(cs, en):
    return {"cs": cs, "en": en}


def case(cs, en, lines, result):
    return dict(label=text(cs, en), input=lines.replace("|", "\n") + "\n",
                expect_output=result.replace("|", "\n") + "\n")


EXPENSES = [
    case("První zápis", "First entry", "pridej jidlo 48|pridej vlak 90|pridej jidlo 12|soucet jidlo|celkem", "60|150"),
    case("Po novém spuštění", "After restarting", "celkem|soucet vlak|pridej vlak 10|soucet vlak|celkem", "150|90|100|160"),
    case("Neznámá kategorie a chybná částka", "Unknown category and invalid amount",
         "soucet kino|pridej vlak 0|pridej vlak -1|soucet vlak|celkem", "0|chyba|chyba|100|160"),
]
BOOKINGS = [
    case("Původní rezervace a rušení", "Existing bookings and cancellation",
         "pridej a 60 120|pridej b 90 130|pridej c 240 300|vypis|zrus a|vypis|zrus x",
         "ok|obsazeno|ok|a 60 120|c 240 300|ok|c 240 300|neznam"),
    case("Původní pravidla a řazení", "Original rules and ordering",
         "vypis|pridej a 40 30|pridej b 80 110|pridej a 10 30|pridej b 200 300|najdi b|volno 15 20|vypis",
         "prazdno|chyba|ok|ok|duplicita|b 80 110|ne|a 10 30|b 80 110"),
    case("Navazující časy", "Adjacent time slots",
         "pridej b 60 90|pridej a 0 60|volno 90 100|pridej c 90 100|pridej d 59 61|vypis",
         "ok|ok|ano|ok|obsazeno|a 0 60|b 60 90|c 90 100"),
    case("Přesun včetně kolize", "Moving a booking and handling conflicts",
         "pridej a 10 30|pridej b 60 80|presun a 20 40|presun a 50 70|najdi a|presun x 0 5|presun b 80 80|vypis",
         "ok|ok|ok|obsazeno|a 20 40|neznam|chyba|a 20 40|b 60 80"),
    case("Obsazené minuty", "Minutes booked",
         "celkem|pridej a 10 25|pridej b 90 120|celkem|zrus b|celkem", "0|ok|ok|45|ok|15"),
]

TOOLS = {
    "cpp": ("GCC (g++)", "https://gcc.gnu.org", "g++ -std=c++20 *.cpp -o kniha", "g++"),
    "c": ("GCC (gcc)", "https://gcc.gnu.org", "gcc -std=c17 *.c -o kniha", "gcc"),
    "python": ("Python 3", "https://www.python.org/downloads/", "python3 main.py", "python3"),
    "javascript": ("Node.js", "https://nodejs.org/", "node -r ./readline.cjs main.js", "nodejs"),
    "csharp": (".NET SDK", "https://dotnet.microsoft.com/download", "dotnet run", "dotnet-sdk"),
    "java": ("OpenJDK 25+", "https://jdk.java.net/", "javac Main.java\njava Main", "openjdk-25"),
    "sql": ("SQLite Tools", "https://sqlite.org/download.html", 'sqlite3 kniha.db ".read main.sql"', "sqlite3"),
}


def guide(lang, windows):
    name, url, run, package = TOOLS[lang]
    if lang in ("cpp", "c"):
        run += "\n" + (r".\kniha.exe" if windows else "./kniha")
    if lang == "python" and windows:
        run = "python main.py"
    first = {"cpp": "main.cpp", "c": "main.c", "python": "main.py", "javascript": "main.js readline.cjs",
             "csharp": "Program.cs", "java": "Main.java", "sql": "main.sql"}[lang]
    other = text("", "") if windows else text(f" Jinak je přidej přes správce balíčků (hledej git a {package}).",
                                              f" Otherwise use your package manager (look for git and {package}).")
    setup = text(f"{name} a Git stahuje instalátor hry. Když ti chybí, spusť ho znovu a zaškrtni svůj jazyk.{other['cs']} Vlastní počítač bez hry vybavíš z {url} a https://git-scm.com/downloads.",
                 f"The game’s installer downloads {name} and Git. If they are missing, run it again and tick your language.{other['en']} For a computer without the game, get them from {url} and https://git-scm.com/downloads.")
    extra = {
        "javascript": text("Soubor readline.cjs dodává funkci readline() ze hry. Na konci vstupu stiskni Ctrl+Z a Enter ve Windows nebo Ctrl+D na Linuxu.",
                           "readline.cjs provides the game’s readline(). End input with Ctrl+Z and Enter on Windows or Ctrl+D on Linux."),
        "java": text("V Main.java použij void main() nebo třídu Main s public static void main(String[] args).",
                     "Use void main() or class Main with public static void main(String[] args) in Main.java."),
        "csharp": text("Nejdřív v jiné prázdné složce spusť dotnet new console a překopíruj do dílny jen soubor .csproj. Kód dej do Program.cs.",
                       "First run dotnet new console in a separate empty folder. Copy just the .csproj file to your workshop. Put your code in Program.cs."),
        "sql": text("Vytvoř si ve zkušební databázi tabulky z posledního zadání. Při kontrole je doplní hra.",
                    "Create the tables from the last brief in your scratch database. The game supplies them for checks."),
    }.get(lang, text("", ""))
    return text(
        f"1. {setup['cs']}\n2. Vytvoř složku. Hra do ní uloží tvé řešení posledního hotového kroku Knihy. Tlačítkem Terminál v ní otevřeš příkazový řádek, který nástroje zná. Kód piš třeba ve VS Code (https://code.visualstudio.com/), z terminálu ho otevřeš příkazem code .\n"
        f"3. {extra['cs']} Spusť program a vyzkoušej vstup z posledního kroku.\n{run}\n"
        f'4. Založ místní historii. Za git add doplň i názvy svých dalších zdrojových souborů.\ngit init\ngit status\ngit add {first}\ngit diff --staged\ngit commit -m "První verze knihy"\n'
        'Pokud Git požádá o jméno a e-mail, nastav je podle jeho pokynů a commit zopakuj.\n'
        '5. Udělej další dvě užitečné změny, třeba doplň návod a přidej test. Každou zapiš zvlášť. Ověř git log --oneline. Hra vyzkouší poslední splněný krok a zkontroluje tři commity.',
        f"1. {setup['en']}\n2. Create the folder to export your latest completed Ledger step. The Terminal button opens a command line there that knows the tools. Write your code in VS Code (https://code.visualstudio.com/), for example. To open it from the terminal, type code .\n"
        f"3. {extra['en']} Run your program and try the input from your last step.\n{run}\n"
        f'4. Start a local history. Include your other source filenames after git add.\ngit init\ngit status\ngit add {first}\ngit diff --staged\ngit commit -m "First ledger version"\n'
        'If Git asks for your name and email, follow its instructions and repeat the commit.\n'
        '5. Make two useful changes, such as adding instructions and a test. Commit each separately. Check git log --oneline. The game checks your last completed step and three commits.')


GIT = dict(id="git", title=text("Git v dílně", "Git in your workshop"),
           text=text("git init vytvoří ve složce místní historii. git status ukáže nové a změněné soubory. git diff ukáže změny, které jsi ještě nevybral. Příkazem git add vyber soubory a přes git diff --staged výběr zkontroluj. git commit uloží vybrané změny. git log ukáže historii.",
                     "git init starts a local history. git status lists new and changed files. git diff shows unstaged edits. Select files with git add and review them with git diff --staged. git commit records the selected changes. git log shows the history."),
           example=dict(start=0, code='git init\ngit status\ngit diff\ngit add README.md\ngit diff --staged\ngit commit -m "Document how to run tests"\ngit log --oneline'),
           mistake=text("Jeden dobrý commit řeší jednu věc. Popiš, co se změnilo a proč. Vynech hesla, osobní údaje i výsledky překladu.",
                        "A good commit does one thing. Say what changed and why. Leave out passwords, personal information and build output."))

STAGES = [
    dict(id="venku_dilna", after="kniha_10", title=text("Vlastní dílna", "Your workshop"), commits=3,
         rewards={"xp": 180, "unlocks": ["codex:git"]}),
    dict(id="venku_zadani", after="kniha_17", title=text("Kam mizí peníze?", "Where does the money go?"),
         story=text("Napiš od nuly evidenci výdajů na cesty. Načítej příkazy po řádcích až do konce vstupu, bez výzev. Kategorie je jedno slovo, částka celé číslo.\n\n"
                    "pridej vlak 90 uloží 90 do kategorie vlak a nic nevypíše. Při nulové nebo záporné částce vypiš chyba a nic neukládej.\n"
                    "soucet vlak vypíše součet kategorie, u neznámé 0. celkem vypíše součet všech výdajů. Každý výsledek patří na vlastní řádek.\n\n"
                    "Při prvním spuštění začni s prázdným seznamem. Ukládej do souboru v aktuální složce. Po ukončení a novém spuštění musí celkem stále vypsat 90. Přidej vlastní testy a aspoň pět commitů.",
                    "Build a trip expense tracker from scratch. Read commands one line at a time until end of input, without prompts. A category is one word and an amount is an integer.\n\n"
                    "pridej vlak 90 records 90 under vlak without output. For zero or negative amounts print chyba and save nothing.\n"
                    "soucet vlak prints the category total, or 0 for an unknown category. celkem prints all expenses added together. Print each result on its own line.\n\n"
                    "Start empty on first launch. Save to a file in the working folder. After a restart celkem must still print 90. Include your own tests and at least five commits."),
         commits=5, own_tests=True, tests=EXPENSES, rewards={"xp": 250}),
    dict(id="venku_cizi", after="venku_zadani", title=text("Rezervace klubovny", "Clubroom bookings"),
         story=text("Převezmi rezervační systém. Přečti README, najdi kontrolu časů a zkus chybu zopakovat. Rezervace 60–90 má jít vložit hned za 30–60. Oprav i dotaz volno.\n\n"
                    "Správce chce presun ID OD DO. Při úspěchu vypiš ok. Při chybě ponech původní čas a vypiš neznam, chyba nebo obsazeno podle pravidel v README. Při přesunu můžeš využít i vlastní původní čas.\n\n"
                    "Příkaz celkem vypíše počet obsazených minut. Ověř i původní příkazy.",
                    "Take over the booking system. Read the README, find the time checks and reproduce the bug. It should be possible to book 60–90 immediately after 30–60. Fix volno too.\n\n"
                    "The manager wants presun ID FROM TO. Print ok on success. On failure keep the old time and print neznam, chyba or obsazeno following the README. A booking can move across its own old slot.\n\n"
                    "celkem prints the number of minutes booked. Check the original commands too."),
         tests=BOOKINGS, rewards={"xp": 300}),
    dict(id="venku_vlastni", after="venku_cizi", title=text("Tvůj vlastní nápad", "Your own idea"),
         story=text("Nejdřív založ README.md. Pod nadpisy ## Pro koho, ## Co umí a ## Co neumí popiš svůj nápad a jeho hranice. Pak napiš a otestuj program, který se spustí i s prázdným vstupem.\n\n"
                    "Napiš aspoň 200 neprázdných řádků vlastního kódu ve třech nebo více souborech. Testy dej zvlášť. Zapiš aspoň deset commitů během nejméně dvou dnů. Hra spočítá řádky, autorství a kvalitu posoudíš ty. Získáš titul Mistr svého jazyka.",
                    "Start with README.md. Describe your idea and its limits under ## Audience, ## Features and ## Non-goals. Then write and test a program that can run with empty input.\n\n"
                    "Write at least 200 nonblank lines of your own code across three or more files. Keep tests separate. Make at least ten commits over two or more days. The game counts lines. You judge authorship and quality. You’ll earn your language’s Master title."),
         questions=[text("Vyzná se v projektu někdo cizí?", "Could someone else find their way around?"),
                    text("Co ověřují moje testy?", "What do my tests cover?"),
                    text("Co bych příště udělal jinak?", "What would I change next time?")],
         commits=10, days=2, own_tests=True, tests=[dict(label=text("Spuštění", "Startup"), input="")],
         rewards={"xp": 400, "unlocks": ["flag:project_master"], "items": [{"slot": "amulet", "tier": "legendary"}]}),
]


README = """# Klubovna / Clubroom

{run}

## Česky

Jedna klubovna na jeden den. Spusť příkaz výše ve složce projektu.
Každý řádek je jeden příkaz. Prázdné řádky se ignorují. Konec vstupu nebo
`konec` ukončí program. Při dalším spuštění začínáš s prázdným rozvrhem.
Začni v main, pak projdi {commands} (příkazy) a {day} (časy a rezervace).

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
starts empty. Follow main → {commands} (parsing) → {day} (scheduling).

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
"""


CSHARP_RUN = """dotnet run

Složka potřebuje soubor .csproj. V jiné prázdné složce spusť `dotnet new console` a zkopíruj sem jen soubor .csproj.
The folder needs a .csproj file. Run `dotnet new console` in a separate empty folder and copy just the .csproj file here."""


# Co hráč potřebuje vědět navíc a v ostatních jazycích to neplatí.
NOTES = {
    "c": """
## Jen pro C / C only

ID má nejvýš 31 znaků. / An ID has at most 31 characters.
""",
    "sql": """
## Jen pro SQL / SQL only

Hra dá vstupní řádky do tabulky `vstup(id, radek)`. Na zkoušení si ji naplň sám
v příkazu před soubory, například:

The game puts the input lines into the table `vstup(id, radek)`. To try the
program yourself, fill it before the files, for example:

    sqlite3 :memory: "CREATE TABLE vstup(id INTEGER PRIMARY KEY, radek TEXT); INSERT INTO vstup(radek) VALUES ('pridej kurz 60 90'), ('najdi kurz');" ".read day.sql" ".read handlers.sql" ".read main.sql"

Soubory spouštěj v pořadí day, handlers, main. Příkazy zpracovává trigger.

Run the files in the order day, handlers, main. A trigger handles the commands.
""",
}


def starters():
    """Ze vzorů odstraň nové příkazy a vrať původní chybu na hranici intervalu."""
    for lang, run in {"cpp": "g++ -std=c++20 main.cpp commands.cpp day.cpp -o klub (Windows .\\klub.exe / Linux ./klub)",
                      "javascript": "node main.js", "python": "python main.py (Linux python3 main.py)",
                      "csharp": CSHARP_RUN,
                      "c": "gcc -std=c17 main.c commands.c day.c -o klub (Windows .\\klub.exe / Linux ./klub)",
                      "java": "javac Main.java Commands.java Day.java\njava Main\n\n(JDK 25+)",
                      "sql": "sqlite3 (viz níže / see below)"}.items():
        src = ROOT / "game/tests/projects/outside" / lang / "cizi"
        dest = OUT.parent / "cizi" / lang
        dest.mkdir(parents=True, exist_ok=True)
        lines = 0
        for file in sorted(src.glob("*.*")):
            code = re.sub(r"(?ms)^ *(?:#|//|--) BEGIN CHANGE.*?END CHANGE\n", "", file.read_text(encoding="utf-8"))
            code = code.replace("start < other.end", "start <= other.end").replace("other.start < ", "other.start <= ")
            code = code.replace("Start < other.End", "Start <= other.End").replace("other.Start < ", "other.Start <= ")
            code = code.replace("start_minute < other.end_minute", "start_minute <= other.end_minute")
            code = code.replace("other.start_minute < ", "other.start_minute <= ")
            lines += len(code.splitlines())
            (dest / file.name).write_text(code, encoding="utf-8", newline="\n")
        # C potřebuje hlavičky a vlastní seznam, SQL vystačí s tabulkami a pohledy.
        low, high = {"c": (250, 500), "sql": (150, 400)}.get(lang, (250, 400))
        assert low <= lines <= high, (lang, lines)
        readme = README.format(run=run, day={"python": "calendar_day", "csharp": "Day"}.get(lang, "day"),
                               commands="handlers" if lang == "sql" else "commands") + NOTES.get(lang, "")
        (dest / "README.md").write_text(readme, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    starters()
    data = dict(stages=STAGES, git=GIT,
        files=text("Zdrojové soubory ulož přímo do složky. Hlavní soubor je %s.",
                   "Keep source files in the folder root. The main file is %s."),
        own_tests=text("Testy pojmenuj test_* se stejnou příponou. Hra ověří jejich přítomnost.",
                       "Name your test files test_* with the same extension. The game checks their presence."),
        sql=text("SQLite dostane řádky v dočasné tabulce vstup(id INTEGER PRIMARY KEY, radek TEXT). Skripty běží podle názvu. Databáze mezi běhy zůstane.",
                 "SQLite gets input lines in a temporary table vstup(id INTEGER PRIMARY KEY, radek TEXT). Scripts run in filename order. The database persists between runs."),
        warning=text("Zkontrolovat spustí kopii programu s tvými právy. Spouštěj jen kód, kterému důvěřuješ.",
                     "Check runs a copy with your user permissions. Only run code you trust."),
        guides={
        lang: {"windows": guide(lang, True), "linux": guide(lang, False)} for lang in TOOLS})
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
