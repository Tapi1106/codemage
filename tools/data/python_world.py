"""Build Python repair templates and guidebook sections."""
import json
from python_quests import DATA, function


def save(name, value):
    (DATA / name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


def repair_data():
    variants = {}
    originals = json.loads((DATA / "tutorial/broken_things.json").read_text(encoding="utf-8"))
    workshop = json.loads((DATA / "tutorial/forest_golem.json").read_text(encoding="utf-8"))
    exercises = [
        (originals["bell"],"hodina","pocet = 0\nwhile True:\n    pocet += 1\nreturn pocet","pocet = 0\nwhile pocet < hodina:\n    pocet += 1\nreturn pocet",
         "Zvon se zasekl. Oprav while, aby počet úderů odpovídal hodině.","The bell is stuck. Fix while so the number of rings matches the hour."),
        (originals["bridge"],"delka","polozeno = 0\nfor i in range(1, delka):\n    polozeno += 1\nreturn polozeno","polozeno = 0\nfor i in range(1, delka + 1):\n    polozeno += 1\nreturn polozeno",
         "Mostu chybí poslední prkno. Oprav horní mez range.","The last plank is missing. Fix the upper bound of range."),
        (originals["guard_golem"],"pritel, hp","return pritel","return not pritel and hp > 0",
         "Golem má útočit na ne-přítele, který má kladné zdraví. Použij and a not.","The golem should attack a non-friend with positive health. Use and and not."),
        (workshop[0],"","return 3","return 10","Nastav počet kroků na 10.","Set the step count to 10."),
        (workshop[1],"hp","return hp < 0","return hp < 30","Zapni štít, pokud zdraví klesne pod 30.","Enable the shield when health falls below 30."),
        (workshop[2],"hp, mana","return 0","if mana < 6:\n    return 0\nif hp < 30:\n    return 1\nreturn 2",
         "Při maně pod 6 vrať 0. Jinak při zdraví pod 30 vrať 1, při vyšším zdraví 2.",
         "Return 0 below 6 mana. Otherwise return 1 below 30 health, or 2 at higher health."),
    ]
    for original,args,starter,answer,cs,en in exercises:
        entry=original["entry"]
        variants[entry]={"code_language": "python","template":function(entry,args,starter),
                         "solution":function(entry,args,answer),"story":{"cs":cs,"en":en}}
    save("tutorial/python_repairs.json", variants)


GUIDE = {
    "Quests, map and bosses": ("Mluv s postavami a v deníku sleduj aktivní úkoly. Vyřeš Pythonový kód, spusť testy a řešení odevzdej. Cíle najdeš na mapě.", "Talk to characters and track tasks in the journal. Solve the Python code, run the tests and submit it. Find objectives on the map."),
    "Language phases": ("Vesnice učí výrazy, les podmínky, hory cykly, město funkce, bažina seznamy, propast sdílené hodnoty, citadela slovníky a věž algoritmy. Další fáze odemykají svitky herního API.", "The village teaches expressions, forest conditions, mountains loops, city functions, swamp lists, abyss shared values, citadel dictionaries and tower algorithms. Later phases unlock game API scrolls."),
    "Regions and bosses": ("Strom Znalostí (K) ukazuje témata všech 17 oblastí. V prvním dějství zpracováváš kouzla a bojuješ, ve druhém řešíš pokročilé Pythonové zkoušky.", "The Knowledge Tree (K) lists topics in all 17 regions. Act One teaches through spellcasting and battles. Act Two adds advanced Python trials."),
    "Exploration and both acts": ("Na cestách hledej zadavatele úkolů a opevněné tábory. Čtyři místní strážci mají vlastní slabiny a hlídají truhlu. Druhé dějství přidává konzoli a testy Pythonových programů.", "Look for quest givers and fortified camps. Four local guards have their own weaknesses and guard a chest. Act Two adds a console and tests for Python programs."),
    "Where to find more help": ("K úkolům najdeš nápovědy, minilekce a příklady v Kodexu v deníku. Nejdřív si vždy vyzkoušej viditelné testy.", "Tasks have hints, mini-lessons and examples in the journal's Codex. Try the visible tests first."),
    "Settings and accessibility": ("V pauze upravíš obtížnost, zvuk, kameru, FOV, grafiku, jazyk rozhraní i velikost písma. Pythonové úkoly spouští hra přímo.", "Pause to change difficulty, audio, camera, FOV, graphics, interface language and font sizes. Python exercises run inside the game."),
    "Kinds of tasks": ("Předpovíš výstup, seřadíš odsazené řádky, doplníš výraz, opravíš chybu nebo napíšeš celou funkci. Při hacku můžeš upravit cokoliv, na co ti stačí Hack Points.", "Predict output, arrange indented lines, complete an expression, debug code or write a whole function. In a hack you can edit anything your Hack Points allow."),
    "Codex and Tree of Knowledge": ("Kodex v deníku ukazuje Pythonové příklady. Strom Znalostí (K) sleduje pojmy. Tři úlohy bez nejsilnější nápovědy zvládnou téma. Nástěnka ti nabídne opakování.", "The journal's Codex shows Python examples. The Knowledge Tree (K) tracks topics. Master a topic with three tasks without the strongest hint. The board offers review."),
    "How gear code works": ("Hra volá funkci výbavy při události. Akce stojí manu a příliš dlouhý běh výbavu dočasně přehřeje.", "The game calls a gear function on a matching event. Actions cost mana and code that runs too long briefly overheats the item."),
    "The variables you get": ("Argument me představuje mága. Róba a kápě dostanou také slovník s popisem zásahu nebo kouzla.", "The me argument represents the mage. Robes and hoods also receive a dictionary describing the hit or spell."),
    "What me (Mage) can do": ("Herní funkce jako me.mana(), me.facing() a me.shoot() voláš přes tečku. Dostupné svitky vidíš v grimoáru.", "Use dot notation for game functions such as me.mana(), me.facing() and me.shoot(). The grimoire lists available scrolls."),
    "Types Damage, Spell, Vec2, Element and Event": ("Zásah a kouzlo jsou slovníky s poli amount, damage nebo element. Element zapisuj například jako Element.FIRE. Vektor vytvoří vec2(x, y). Události prstenu mají jména jako Event.HIT a Event.ENEMY_KILLED.", "Hits and spells are dictionaries with fields such as amount, damage or element. Use Element.FIRE for fire. Make a vector with vec2(x, y). Ring events have names such as Event.HIT and Event.ENEMY_KILLED."),
    "Robe: onHit": ("Róba dostane údaje o zásahu a vrátí slovník s výsledným poškozením.", "The robe receives hit details and returns a dictionary with the resulting damage.", "def onHit(incoming, me):\n    return {'amount': incoming['amount'] // 2}"),
    "Hood: onSpellIncoming": ("Kápě vrátí slovník s parametry přicházejícího kouzla. Hra uplatní limit obrany podle vzácnosti.", "The hood returns a dictionary describing the incoming spell. Gear rarity limits its mitigation."),
    "Gloves: onCast": ("Rukavice při seslání dostanou údaje o kouzlu a mohou vrátit upravenou sílu.", "When you cast, gloves receive spell information and may return changed power."),
    "Boots: onDash": ("Boty se ozvou při úskoku. Spouštějí akce, které dovolují tvoje svitky.", "Boots trigger when dodging. They can perform actions unlocked by your scrolls."),
    "Amulet: onTick": ("Amulet opakovaně volá svou funkci. Podmínkou omez, kdy má akci provést.", "The amulet calls its function repeatedly. Use a condition to decide when to act."),
    "Ring: onEvent and mana": ("Prsten dostane hodnotu události. Porovnej ji třeba s Event.HIT, Event.DASH nebo Event.ENEMY_KILLED.", "A ring receives an event value. Compare it with Event.HIT, Event.DASH or Event.ENEMY_KILLED."),
    "Ring: attack after an event": ("Podmínkou vyber událost, po které má prsten zaútočit. Dodrž požadovanou signaturu uvedenou u předmětu.", "Use a condition to select when your ring attacks. Follow the item’s required signature."),
    "Write your first shot": ("Kouzlo začíná funkcí def cast(me, world). Odsazený příkaz vystřelí ve směru, kterým se díváš.", "A spell starts with def cast(me, world). The indented command shoots where you are facing.", "def cast(me, world):\n    me.shoot(Element.FIRE, me.facing(), 10)"),
    "Spell types": ("Typ kouzla určují použité příkazy a průběh. Cyklem for můžeš z jedné funkce seslat několik střel.", "Commands and execution determine the spell type. A for loop can fire several shots from one function.", "def cast(me, world):\n    for i in range(3):\n        me.shoot(Element.FIRE, me.facing(), 4)"),
    "Scrolls: what you can call": ("Svitky odemykají volání herního API. Nejbližšího nepřítele načti přes world.nearestEnemy(); None znamená, že žádný není.", "Scrolls unlock game API calls. Read the nearest enemy with world.nearestEnemy(); None means no enemy.", "enemy = world.nearestEnemy()\nif enemy is not None and enemy.hp() < 20:\n    me.shoot(Element.FIRE, me.facing(), 8)"),
    "Lightning": ("Blesk umí přeskočit mezi blízkými cíli.", "Lightning can chain between nearby targets.", "me.shoot(Element.LIGHTNING, me.facing(), 10)"),
    "Mixing elements": ("Kombinuj elementy a pozoruj vzniklé reakce.", "Combine elements and observe their reactions.", "me.shoot(Element.ICE, me.facing(), 5)\nme.shoot(Element.FIRE, me.facing(), 5)"),
    "A locked element in code": ("Zápis jako Element.POISON vyžaduje odemknutý element. Pořiď ho ve Stromu dovedností nebo ze svitku.", "A name such as Element.POISON requires the corresponding element. Unlock it in the Skill Tree or from a scroll."),
    "Stats in C++": ("V oltáři napiš funkci build(), která vrací slovník požadovaných bodů.", "Write build() at the altar. It returns a dictionary of requested stat points.", "def build():\n    return {'hp': 1, 'speed': 0, 'magic': 0, 'mana': 0, 'regen': 0}"),
    "Familiar (owl)": ("Získej svitek pomocníka a použij world.summon(). Hra volá update čtyřikrát za sekundu po dobu 15 sekund. Slovník state si sova ponechá mezi voláními. Střely pomocníka spotřebují manu.",
                      "Unlock the familiar scroll and use world.summon(). The game calls update four times per second for 15 seconds. The owl keeps its state dictionary between calls. Its shots spend mana.",
                      "def cast(me, world):\n    world.summon()\n\ndef update(owl, world, state):\n    state['ticks'] = state.get('ticks', 0) + 1\n    if state['ticks'] % 4 == 0:\n        owl.shoot(Element.ARCANE, vec2(1, 0), 5)"),
    "Gear with code": ("Výstroj má vlastní vstupní funkce v Pythonu. Otevři programovatelný předmět z inventáře a najdi jeho signaturu.", "Gear uses Python entry functions. Open a programmable item in the inventory to see its signature."),
    "Act 2: a real compiler": ("Ve druhém dějství spouštíš samostatné Pythonové programy. Zadáš vstup v konzoli, input() ho načte po řádcích a print() vypíše výsledek. Testy porovnávají očekávaný výstup.", "In Act Two you run standalone Python programs. Enter text in the console, read lines with input() and display results with print(). Tests compare output.", "def main():\n    print(int(input()) * 2)"),
    "What Act 2 covers": ("Čekají tě pomocné funkce, vyhledávání a součty, práce se seznamy a slovníky, výjimky, ladění, testy a Mistrovské dílo. Po závěru se otevře osm výzev na Tabuli Mistrů.", "Practise helpers, search and sums, lists and dictionaries, exceptions, debugging, tests and a Masterwork. Finish to unlock eight challenges on the Masters' Board."),
}


def guide_data():
    chapters = json.loads((DATA / "guidebook.json").read_text(encoding="utf-8"))
    for chapter in chapters:
        for section in chapter["sections"]:
            heading = section["heading_en"]
            if "spell" in section:
                section["code"] = json.loads((DATA / "boss_spells/python.json").read_text(encoding="utf-8"))[section["spell"]]["source"].strip()
            for language in ("cs", "en"):
                key = "text_" + language
                section[key] = section[key].replace("e->weakness()", "e.weakness()")
            if heading not in GUIDE:
                continue
            cs,en,*code = GUIDE[heading]
            section.update(text_cs=cs,text_en=en)
            section.pop("code",None)
            if code:
                section["code"] = code[0]
            if heading == "Stats in C++":
                section.update(heading_cs="Statistiky v Pythonu",heading_en="Stats in Python")
            if heading == "Act 2: a real compiler":
                section.update(heading_cs="Programy a konzole",heading_en="Programs and console")
            if heading == "Types Damage, Spell, Vec2, Element and Event":
                section.update(heading_cs="Záznamy, vektory a elementy",heading_en="Records, vectors and elements")
    save("guidebook_python.json",chapters)


if __name__ == "__main__":
    repair_data()
    guide_data()
