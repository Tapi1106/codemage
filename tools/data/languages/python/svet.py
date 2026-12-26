"""Repliky, příručka a Adin úvod pro průchod v Pythonu."""
import re

from kit import code, hide, show


def pair(cs, en):
    return {"cs": cs, "en": en}


REPLIKY = {
    "witch.done": ("Hydra je pryč. Na jihu se otevírá Propast Ozvěn. Naučíš se, kdy různé proměnné sdílejí stejný seznam.",
                   "The Hydra is gone. The Abyss of Echoes opens to the south. Learn when different variables share a list."),
    "warden.start": ("Jsem Vesna a hlídám Propast Ozvěn. Dole žije Stín, který mění záznamy, i když čekáš, že jsou nezávislé.",
                     "I'm Vesna, guardian of the Abyss of Echoes. Below lives a Shadow that changes records you thought were independent."),
    "warden.help": ("Ukážu ti dvě jména pro stejný seznam. Pomoz kartografovi, lampáři, kovářce a sběrateli.",
                    "I'll show you two names for the same list. Help the cartographer, lamp keeper, smith and collector."),
    "warden.ready": ("Síň Stínu je na dně na jihu. Jeho kouzla mění seznamy a vybírají hodnoty podle klíče. Zkus je upravit klávesou F.",
                     "The Shadow's Hall is below to the south. Its spells modify lists and select values by key. Try editing them with F."),
    "warden.boss": ("Síň je na jihu po lávce dolů. Zkontroluj, která položka slovníku dává Stínu sílu.",
                    "The hall is south across the footbridge. Check which dictionary entry gives the Shadow its power."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Záznamů. Tam se ze záznamů stávají objekty a z návodů třídy.",
                    "The Shadow has vanished. Beyond the abyss stands the Citadel of Records, where records become objects and blueprints become classes."),
    "castellan.start": ("Vítej v Citadele Záznamů. Jsem Ilsa. Výzbroj tu nejdřív popíšeme slovníkem a potom třídou, která ji umí i používat. V sále čeká rytíř.",
                        "Welcome to the Citadel of Records. I'm Ilsa. We first describe gear with a dictionary and then with a class that can also use it. A knight awaits in the hall."),
    "castellan.help": ("Ukážu ti záznam rytíře a třídu, která z něj vznikne. Pak pomoz panošovi, zbrojíři, hlasateli a učenci.",
                       "I'll show you a knight's record and the class that grows from it. Then help the squire, armourer, herald and scholar."),
    "castellan.ready": ("Trůnní sál je na severu. Zkus změnit klíč, podle kterého rytíř vybírá sílu zbraně.",
                        "The throne room is to the north. Try changing the key the knight uses to choose weapon power."),
    "castellan.done": ("Rytíř padl. Na obzoru je Věž Algoritmů, kde se kouzla třídí a řadí.",
                       "The knight has fallen. The Tower of Algorithms on the horizon teaches sorting and grouping."),
    "archmage.start": ("Vítej ve Věži Algoritmů. Jedna dobře napsaná funkce může zpracovat různé hodnoty.",
                       "Welcome to the Tower of Algorithms. A well-written function can process different values."),
    "archmage.help": ("Ukážu ti, jak řadit podle vlastního klíče a jak postavit seznam jedním výrazem. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni.",
                      "I'll show you how to sort by your own key and build a list with one expression. Then help the apprentice, sorceress, golem smith and prophet."),
    "archmage.done": ("Mág padl. Teď zbývá Jádro, kde se naučíš zachytit chyby dřív, než zastaví kouzlo.",
                      "The mage has fallen. The Core awaits, where you'll learn to handle errors before they stop a spell."),
    "apprentice.idle": ("Když chci přesnou polovinu, použiju /. Lektvar si pak zachová i desetinnou část.",
                        "I use / for an exact half. The potion retains its fractional part."),
    "keeper.start": ("Vítej v Jádru. Než sestoupíš k nestvůře, nauč se, kdy Python vyvolá výjimku a jak ji zachytit.",
                     "Welcome to the Core. Before you face its creature, learn when Python raises an exception and how to catch it."),
    "keeper.not_ready": ("Jádro ti děkuje. Před zkouškou ještě procvič: {missing}.",
                         "The Core thanks you. Before the trial, practise: {missing}."),
    "keeper.done": ("Jádro je bezpečné a první dějství končí. Za Bránou Programů tě čeká vstup, výstup a samostatné programy v Pythonu.",
                    "The Core is safe and Act 1 is over. Beyond the Program Gate you'll work with input, output and standalone Python programs."),
    "gatekeeper.start": ("Za Bránou Programů se naučíš zpracovat zprávy ze vstupu. Začni zkouškou v kovárně a pak se vrať za mnou.",
                         "Beyond the Program Gate you'll process messages from input. Start with the forge exercise, then come back to me."),
    "gatekeeper.ready": ("Umíš číst vstup a opravit chybu Pythonu. Teď zkouška na hraniční případy objednávek.",
                         "You can read input and fix Python errors. Now try the order boundary cases."),
    "gatekeeper.boss": ("Zkouška čeká v deníku. Ověř i prázdnou objednávku.",
                        "The trial is in the journal. Remember to check an empty order."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Funkčních Cechů.",
                        "The gate is open. The City of Function Guilds awaits."),
    "forgemaster.idle": ("Výheň hoří. Teď můžeš zpracovávat číselné štítky přímo v Pythonu.",
                         "The forge is burning. You can now process numeric labels in Python."),
    "linker.idle": ("Volání i jméno pomocné funkce konečně souhlasí.",
                    "The call now matches the helper's name."),
    "mayor.start": ("Vítej v Městě Funkčních Cechů. Každý cech má vlastní úkol. Pomoz nám rozdělit program na malé funkce.",
                    "Welcome to the City of Function Guilds. Every guild has its own job. Help us split a program into small functions."),
    "mayor.ready": ("Cechy spolupracují. Ve zkoušce najdeš titul v městské knihovně.",
                    "The guilds are cooperating. In the trial, look up a title in the city library."),
    "mayor.done": ("Město má hotový katalog. Na východě začínají Sklady Algoritmů.",
                   "The city has its catalogue. The Algorithm Warehouses start to the east."),
    "quartermaster.start": ("Jsem Mira, správkyně Skladů Algoritmů. Ukážu ti, jak počítat četnosti a urychlit opakované dotazy.",
                            "I'm Mira, keeper of the Algorithm Warehouses. I'll show you how to count frequencies and speed up repeated queries."),
    "memsmith.boss": ("Zkouška čeká v deníku. Pořadí prvních výskytů při odstranění opakování zachovej.",
                      "The trial is in the journal. Preserve first occurrence order when removing duplicates."),
    "judge.done": ("Program obstál. Za soudem je Dílna Nástrojů, kde budeš ladit a testovat Python.",
                   "Your program passed. Beyond the court is the Tool Workshop, where you'll debug and test Python."),
    "toolmaster.start": ("Jsem Ida. V dílně budeme krokovat chybný kód a psát testy pro obyčejné vstupy i jejich hranice.",
                         "I'm Ida. Here we'll step through broken code and test ordinary inputs and their boundaries."),
    "toolmaster.ready": ("Umíš najít chybu a zkontrolovat hranice. Zkouška prověří seznam vstupů.",
                         "You can find errors and check boundaries. The trial will validate a list of inputs."),
    "toolmaster.done": ("Stroj běží a testy ho hlídají. Za dílnou je Akademie Pythonu.",
                        "The machine is running and protected by tests. Beyond the workshop lies the Python Academy."),
    "inspector.idle": ("Hodnoty sedí i na hranicích, přesně tak to má být.",
                       "The values are correct even at the boundaries."),
    "dean.start": ("Vítej v Akademii Pythonu. Jsem děkanka Moderna. Starý kód přepisujeme, aby se dal číst a testovat.",
                   "Welcome to the Python Academy. I'm Dean Moderna. We rewrite old code so it can be read and tested."),
    "dean.ready": ("Píšeš čitelný Python. Ve zkoušce teď vyber kandidáta podle pravidel Akademie.",
                   "You write readable Python. Now select a candidate according to the Academy's rules."),
    "grandmaster.start": ("Došel jsi do Síně Mistrů. Titul Arcimág Pythonu se nedává za slova. Předložíš Mistrovské dílo?",
                          "You have reached the Hall of Masters. The title Python Archmage is not given for words. Will you present a Masterwork?"),
    "grandmaster.ready": ("Testy inventáře máš. Teď napiš celé dílo v Pythonu a ověř hraniční vstupy.",
                          "You've checked the inventory tests. Now write the Masterwork in Python and verify boundary inputs."),
    "grandmaster.done": ("Rada uznává dílo. Zvládni celý Strom Znalostí pro titul Arcimág Pythonu. Tabule Mistrů už nabízí nové výzvy.",
                         "The Council accepts your work. Master the whole Tree of Knowledge to earn Python Archmage. The Masters' Board now has new challenges."),
}

PRIRUCKA = {
    "Quests, map and bosses": ("Mluv s postavami a v deníku sleduj aktivní úkoly. Vyřeš Pythonový kód, spusť testy a řešení odevzdej. Cíle najdeš na mapě.",
        "Talk to characters and track tasks in the journal. Solve the Python code, run the tests and submit it. Find objectives on the map.",
        None, None),
    "Language phases": ("Vesnice učí hodnoty a výrazy, les podmínky, hory cykly, město funkce a bažina seznamy s texty. V propasti sdílíš odkazy, v citadele stavíš třídy, ve věži řadíš a skládáš kolekce a v Jádru zachytáváš výjimky. Další fáze odemykají svitky herního API.",
        "The village teaches values and expressions, the forest conditions, the mountains loops, the city functions, and the swamp lists and text. You share references in the abyss, build classes in the citadel, sort and shape collections in the tower and catch exceptions in the Core. Later phases unlock game API scrolls.",
        None, None),
    "Regions and bosses": ("Strom Znalostí (K) ukazuje témata všech 17 oblastí. V prvním dějství zpracováváš kouzla a bojuješ, ve druhém řešíš pokročilé Pythonové zkoušky.",
        "The Knowledge Tree (K) lists topics in all 17 regions. Act One teaches through spellcasting and battles. Act Two adds advanced Python trials.",
        None, None),
    "Exploration and both acts": ("Na cestách hledej zadavatele úkolů a opevněné tábory. Čtyři místní strážci mají vlastní slabiny a hlídají truhlu. Druhé dějství přidává konzoli a testy Pythonových programů.",
        "Look for quest givers and fortified camps. Four local guards have their own weaknesses and guard a chest. Act Two adds a console and tests for Python programs.",
        None, None),
    "Where to find more help": ("K úkolům najdeš nápovědy, minilekce a příklady v Kodexu v deníku. Nejdřív si vždy vyzkoušej viditelné testy.",
        "Tasks have hints, mini-lessons and examples in the journal's Codex. Try the visible tests first.",
        None, None),
    "Settings and accessibility": ("V pauze upravíš obtížnost, zvuk, kameru, FOV, grafiku, jazyk rozhraní i velikost písma. Pythonové úkoly spouští hra přímo.",
        "Pause to change difficulty, audio, camera, FOV, graphics, interface language and font sizes. Python exercises run inside the game.",
        None, None),
    "Kinds of tasks": ("Předpovíš výstup, seřadíš řádky, opravíš chybu nebo napíšeš celou funkci. Čím dál se dostaneš, tím méně ti zadání napoví: ve druhém dějství píšeš celé programy jen podle popisu chování. Při hacku můžeš upravit cokoliv, na co ti stačí Hack Points.",
        "Predict output, arrange lines, fix a bug or write a whole function. The further you get, the less the task gives you: in Act Two you write whole programs from a description of their behaviour. In a hack you can edit anything your Hack Points allow.",
        None, None),
    "Codex and Tree of Knowledge": ("Kodex v deníku ukazuje Pythonové příklady. Strom Znalostí (K) sleduje pojmy. Tři úlohy bez nejsilnější nápovědy zvládnou téma. Nástěnka ti nabídne opakování.",
        "The journal's Codex shows Python examples. The Knowledge Tree (K) tracks topics. Master a topic with three tasks without the strongest hint. The board offers review.",
        None, None),
    "How gear code works": ("Hra volá funkci výbavy při události. Akce stojí manu a příliš dlouhý běh výbavu dočasně přehřeje.",
        "The game calls a gear function on a matching event. Actions cost mana and code that runs too long briefly overheats the item.",
        None, None),
    "The variables you get": ("Argument me představuje mága. Róba a kápě dostanou také slovník s popisem zásahu nebo kouzla.",
        "The me argument represents the mage. Robes and hoods also receive a dictionary describing the hit or spell.",
        None, None),
    "What me (Mage) can do": ("Herní funkce jako me.mana(), me.facing() a me.shoot() voláš přes tečku. Dostupné svitky vidíš v grimoáru.",
        "Use dot notation for game functions such as me.mana(), me.facing() and me.shoot(). The grimoire lists available scrolls.",
        None, None),
    "Types Damage, Spell, Vec2, Element and Event": ("Zásah a kouzlo jsou slovníky s poli amount, damage nebo element. Element zapisuj například jako Element.FIRE. Vektor vytvoří vec2(x, y). Události prstenu mají jména jako Event.HIT a Event.ENEMY_KILLED.",
        "Hits and spells are dictionaries with fields such as amount, damage or element. Use Element.FIRE for fire. Make a vector with vec2(x, y). Ring events have names such as Event.HIT and Event.ENEMY_KILLED.",
        None, ("Záznamy, vektory a elementy", "Records, vectors and elements")),
    "Robe: onHit": ("Róba dostane údaje o zásahu a vrátí slovník s výsledným poškozením.",
        "The robe receives hit details and returns a dictionary with the resulting damage.",
        code("""
        def onHit(incoming, me):
            return {'amount': incoming['amount'] // 2}
    """), None),
    "Hood: onSpellIncoming": ("Kápě vrátí slovník s parametry přicházejícího kouzla. Hra uplatní limit obrany podle vzácnosti.",
        "The hood returns a dictionary describing the incoming spell. Gear rarity limits its mitigation.",
        None, None),
    "Gloves: onCast": ("Rukavice při seslání dostanou údaje o kouzlu a mohou vrátit upravenou sílu.",
        "When you cast, gloves receive spell information and may return changed power.",
        None, None),
    "Boots: onDash": ("Boty se ozvou při úskoku. Spouštějí akce, které dovolují tvoje svitky.",
        "Boots trigger when dodging. They can perform actions unlocked by your scrolls.",
        None, None),
    "Amulet: onTick": ("Amulet opakovaně volá svou funkci. Podmínkou omez, kdy má akci provést.",
        "The amulet calls its function repeatedly. Use a condition to decide when to act.",
        None, None),
    "Ring: onEvent and mana": ("Prsten dostane hodnotu události. Porovnej ji třeba s Event.HIT, Event.DASH nebo Event.ENEMY_KILLED.",
        "A ring receives an event value. Compare it with Event.HIT, Event.DASH or Event.ENEMY_KILLED.",
        None, None),
    "Ring: attack after an event": ("Podmínkou vyber událost, po které má prsten zaútočit. Dodrž požadovanou signaturu uvedenou u předmětu.",
        "Use a condition to select when your ring attacks. Follow the item’s required signature.",
        None, None),
    "Write your first shot": ("Kouzlo začíná funkcí def cast(me, world). Odsazený příkaz vystřelí ve směru, kterým se díváš.",
        "A spell starts with def cast(me, world). The indented command shoots where you are facing.",
        code("""
        def cast(me, world):
            me.shoot(Element.FIRE, me.facing(), 10)
    """), None),
    "Spell types": ("Typ kouzla určují použité příkazy a průběh. Cyklem for můžeš z jedné funkce seslat několik střel.",
        "Commands and execution determine the spell type. A for loop can fire several shots from one function.",
        code("""
        def cast(me, world):
            for i in range(3):
                me.shoot(Element.FIRE, me.facing(), 4)
    """), None),
    "Scrolls: what you can call": ("Svitky odemykají volání herního API. Nejbližšího nepřítele načti přes world.nearestEnemy(); None znamená, že žádný není.",
        "Scrolls unlock game API calls. Read the nearest enemy with world.nearestEnemy(); None means no enemy.",
        code("""
        enemy = world.nearestEnemy()
        if enemy is not None and enemy.hp() < 20:
            me.shoot(Element.FIRE, me.facing(), 8)
    """), None),
    "Lightning": ("Blesk umí přeskočit mezi blízkými cíli.",
        "Lightning can chain between nearby targets.",
        code("""
        me.shoot(Element.LIGHTNING, me.facing(), 10)
    """), None),
    "Mixing elements": ("Kombinuj elementy a pozoruj vzniklé reakce.",
        "Combine elements and observe their reactions.",
        code("""
        me.shoot(Element.ICE, me.facing(), 5)
        me.shoot(Element.FIRE, me.facing(), 5)
    """), None),
    "Weaknesses and area damage": ("Pro slabinu protivníka můžeš v kódu číst e.weakness(), pokud máš platný cíl e. Na skupiny zkus řetězový Blesk, Výbuch ohně nebo reakci s plošným účinkem.",
        "Read an enemy’s weakness with e.weakness() when e is a valid target. Against groups try chained Lightning, the Fire explosion or an area reaction.",
        None, None),
    "A locked element in code": ("Zápis jako Element.POISON vyžaduje odemknutý element. Pořiď ho ve Stromu dovedností nebo ze svitku.",
        "A name such as Element.POISON requires the corresponding element. Unlock it in the Skill Tree or from a scroll.",
        None, None),
    "Stats in C++": ("V oltáři napiš funkci build(), která vrací slovník požadovaných bodů.",
        "Write build() at the altar. It returns a dictionary of requested stat points.",
        code("""
        def build():
            return {'hp': 1, 'speed': 0, 'magic': 0, 'mana': 0, 'regen': 0}
    """), ("Statistiky v Pythonu", "Stats in Python")),
    "Gear with code": ("Výstroj má vlastní vstupní funkce v Pythonu. Otevři programovatelný předmět z inventáře a najdi jeho signaturu.",
        "Gear uses Python entry functions. Open a programmable item in the inventory to see its signature.",
        None, None),
    "Familiar (owl)": ("Získej svitek pomocníka a použij world.summon(). Hra volá update čtyřikrát za sekundu po dobu 15 sekund. Slovník state si sova ponechá mezi voláními. Střely pomocníka spotřebují manu.",
        "Unlock the familiar scroll and use world.summon(). The game calls update four times per second for 15 seconds. The owl keeps its state dictionary between calls. Its shots spend mana.",
        code("""
        def cast(me, world):
            world.summon()

        def update(owl, world, state):
            state['ticks'] = state.get('ticks', 0) + 1
            if state['ticks'] % 4 == 0:
                owl.shoot(Element.ARCANE, vec2(1, 0), 5)
    """), None),
    "Act 2: a real compiler": ("Ve druhém dějství píšeš samostatné programy v Pythonu 3.12. input() čte vstup po řádcích, print() vypisuje a testy porovnají výstup. Program můžeš rozdělit do více souborů a stejný kód spustíš i mimo hru ve svém editoru, hra ti k tomu v deníku připraví složku.",
        "In Act Two you write standalone Python 3.12 programs. input() reads the input line by line, print() writes and the tests compare the output. You can split a program into several files, and the same code runs outside the game in your own editor; the journal prepares a folder for it.",
        code("""
        def main():
            print(int(input()) * 2)
    """), ("Programy a konzole", "Programs and console")),
    "What Act 2 covers": ("Vstup a soubory, moduly a typové anotace, datové struktury a cena algoritmu, kopie a uzávěry, with a ověření vstupu, vlastní testy a ladění, generátory a dekorátory a nakonec velký program s ukládáním. Mezitím roste Kniha cechu, tvůj první opravdový projekt. Po závěru se otevře osm výzev na Tabuli Mistrů.",
        "Input and files, modules and type hints, data structures and the cost of algorithms, copies and closures, with and input checks, your own tests and debugging, generators and decorators, and finally a large program that stores its data. Meanwhile the Guild Ledger grows, your first real project. Finishing opens eight challenges on the Masters' Board.",
        None, None),
}


HEADER = "def cast(me, world):"


def cast(source):
    source = source.replace("void cast(Mage& me, World& world) {", HEADER)
    source = re.sub(r"^}\s*$", "", source, flags=re.MULTILINE)
    source = re.sub(r"\bint (?=\w+\s*=)", "", source)
    source = re.sub(r"Element::(\[\[)?([A-Za-z]+)", lambda match: "Element." + (match[1] or "") + match[2].upper(), source)
    return source.replace(";", "")


def prolog(data):
    data["final_spell"]["code"] = cast(data["final_spell"]["code"])
    for s in data["steps"]:
        if "spell" in s:
            s["spell"]["code"] = cast(s["spell"]["code"])
        if "template" in s:
            s["template"] = cast(s["template"])
        if "show" in s:
            s["show"] = {lang: cast(text) for lang, text in s["show"].items()}
        match s["id"]:
            case "element":
                s["ada"] = pair("Změň FIRE na ICE a ulož kouzlo.", "Change FIRE to ICE and save the spell.")
                s["goal"] = pair("Sešli ledovou střelu (Element.ICE).", "Cast an ice bolt (Element.ICE).")
                s["help"] = s["ada"]
                s["solution"]["holes"] = ["ICE"]
            case "first_error":
                s["template"] = HEADER + "\n    me.shoot(Element.ICE, me.facing(), 10[[)]]\n"
                s["trigger"]["code"] = "python"
                s["ada"] = pair("Smaž poslední závorku a podívej se, co ti editor řekne.", "Remove the final parenthesis and read what the editor says.")
                s["goal"] = pair("Smaž závorku a pak ji vrať.", "Remove the parenthesis, then add it back.")
                s["help"] = s["goal"]
                s["on_error"] = pair("Python čeká na uzavření volání. Doplň ) za poslední argument.", "Python expects the call to close. Add ) after the last argument.")
                s["solution"]["holes_sequence"] = [[""], [")"]]
            case "predict":
                for option in s["predict"]["options"]:
                    option["code"] = cast(option["code"])
            case "boxes":
                s["ada"] = pair("Přiřazení sila = 5 uloží číslo pod jménem sila. Použij to jméno místo čísla 10 ve výstřelu.", "The assignment sila = 5 binds the number to sila. Use that name instead of 10 in the shot.")
                s["help"] = s["ada"]
                s["trigger"]["code_regex"] = r"shoot\([^\n]*\bsila\b"
            case "own_line":
                s["ada"] = pair("Napiš do těla cast výstřel pomocí me.shoot a dodrž odsazení.", "Write an indented me.shoot call inside cast.")
                s["goal"] = pair("Napiš výstřel bez středníku.", "Write a shot without a semicolon.")
                s["help"] = s["ada"]
                s["trigger"]["code_regex"] = r"me\.shoot\(.+\)"
                s["solution"]["holes"] = ["me.shoot(Element.FIRE, me.facing(), 8)"]
            case "parsons":
                s["parsons"]["lines"] = [HEADER, "    sila = 6", "    me.shoot(Element.ICE, me.facing(), sila)"]
                s["parsons"]["distractors"] = ["sila = 6", "    me.shoot(Element.ICE, me.facing(), )"]
                s["show"] = pair("Nejdřív hlavička def, pak odsazené přiřazení a výstřel.", "Start with def, then the indented assignment and shot.")
                s["help"] = s["show"]
                s["done"] = pair("Svitek je celý. Odsazené příkazy patří do těla funkce.", "The scroll is complete. Indented statements are the function body.")
                s["solution"]["order"] = [0, 1, 2]
            case "build":
                s["ada"] = pair("Funkce build() vrací slovník: u každé vlastnosti je její počet bodů.", "The build() function returns a dictionary mapping each stat to its points.")
                s["help"] = s["ada"]
            case "hack":
                s["help"] = pair("Na řádku damage nastav poškození na nulu.", "Set the damage line to zero.")
                s["show"] = pair("Změň damage = 10 na damage = 0.", "Change damage = 10 to damage = 0.")
                s["solution"]["hack_replace"] = ["damage = 10", "damage = 0"]
    data["skip_test"] = [
        {"q": pair("Kolik vrátí 7 // 2?", "What does 7 // 2 return?"), "options": ["3", "3.5", "4"], "correct": 0},
        {"q": pair("Jak Python pozná, které příkazy patří do funkce?", "How does Python know which statements belong to a function?"),
         "options": [pair("Podle velikosti písmen", "From letter case"), pair("Podle odsazení", "From indentation"), pair("Podle čárek", "From commas")], "correct": 1},
        {"q": pair("Co udělá return uvnitř funkce?", "What does return do inside a function?"),
         "options": [pair("Vrátí výsledek volajícímu", "Sends the value to the caller"), pair("Znovu spustí funkci", "Restarts the function"), pair("Vypíše výsledek", "Prints the value")], "correct": 0},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division"], "concepts": ["variables", "integer_division"]}
    return data


def fill(p):
    for key, (cs, en) in REPLIKY.items():
        p.say(key, cs, en)
    for heading, data in PRIRUCKA.items():
        p.guide_section(heading, *data)
    p.prologue(prolog)
    # Zkoušky v terénu patří k příběhu místa, běžná úloha oblasti by k nim neseděla.
    p.field(2, ("Druh 1 je vlk a druh 2 pocestný. Vrať True jen pro vlka.", "Kind 1 is a wolf and kind 2 is a traveller. Return True only for the wolf."),
        entry="straz",
        starter="def straz(druh):\n    return True\n",
        solution="def straz(druh):\n    return druh == 1\n",
        tests=[show([1], True), show([2], False), hide([3], False)], quest="field_02_trial")
    p.field(3, ("Sečti čísla od 1 do počtu run včetně. Pro 0 run vrať 0.", "Add the numbers from 1 to the number of runes inclusive. Return 0 for no runes."),
        entry="pulzy",
        starter="def pulzy(pocet):\n    return pocet\n",
        solution="def pulzy(pocet):\n    return sum(range(1, pocet + 1))\n",
        tests=[show([1], 1), show([3], 6), hide([0], 0), hide([10], 55)], quest="field_03_trial")
