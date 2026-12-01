"""Vygeneruje český a anglický text příručky hráče."""
import json
from pathlib import Path


def section(cs, en, text_cs, text_en, **details):
    return dict(heading_cs=cs, heading_en=en, text_cs=text_cs, text_en=text_en, **details)


def chapter(cs, en, *sections):
    return dict(title_cs=cs, title_en=en, sections=sections)


CHAPTERS = [
    chapter("Postup", "Progress",
        section("První kroky s Adou", "First steps with Ada",
            "Řiď se zadáním ve svitku Ady. V grimoáru uprav kouzlo, ulož ho a vyzkoušej na cvičném panákovi. Po dokončení lekcí projdi branou do vesnice.",
            "Follow Ada’s scroll. Edit and save a spell in the grimoire, then try it on the training dummy. After the lessons, go through the gate to the village."),
        section("Úkoly, mapa a bossové", "Quests, map and bosses",
            "Mluv s postavami a v deníku sleduj aktivní úkoly. Vyřeš zadaný kód, spusť testy a řešení odevzdej. Mapa vede k cílům aktivních úkolů. Hlavní úkol tě dovede k bossovi a postup odemyká další oblasti a možnosti C++.",
            "Talk to characters and track active quests in the journal. Solve the coding task, run the tests and submit it. The map guides you to active quest objectives. Follow the main quest to the boss and unlock more areas and C++ features."),
        section("Průzkum a obě dějství", "Exploration and both acts",
            "Přibliž se ke zkušenostem a výstroji po poražených nestvůrách. Ve venkovních oblastech hledej střežené truhly. V prvním dějství se učíš na kouzlech a úlohách v herním interpretu. Druhé přidává samostatné projekty, skutečný kompilátor C++ a práci s více soubory.",
            "Walk up to experience and gear dropped by enemies. Look for guarded chests in outdoor areas. Act One teaches through spells and tasks in the game interpreter. Act Two adds standalone projects, a real C++ compiler and multi-file work."),
        section("Zlato a obchod", "Gold and shopping",
            "Zlato získáš za některé úkoly a sesbíráš ho spolu se zkušenostmi ze zabitých nestvůr. Silnější protivníci nechávají víc mincí. U obchodníka ve Vesnici Proměnných nebo u obchodníka s bylinami v Bažině Polí zvol Prohlédnout výstroj. Nakoupené kousky najdeš v inventáři. Množství zlata ukazuje i deník.",
            "Earn gold from some quests and collect it alongside experience from slain monsters. Tougher enemies drop more coins. Choose Browse gear when speaking to the village merchant or the swamp herb trader. Purchases go to your inventory. The journal also shows your gold."),
        section("Noční oblasti", "Night regions",
            "V Bažině Polí a Propasti Ukazatelů je noc. Terén osvětluje měsíc a podél některých cest svítí pochodně.",
            "The Array Swamp and Pointer Abyss are set at night. Moonlight lights the terrain and torches mark some paths."),
        section("Kde hledat další pomoc", "Where to find more help",
            "V deníku najdeš Kodex s odemčenými vysvětleními pojmů C++. Strom Znalostí ukazuje, které pojmy už máš procvičené.",
            "The journal’s Codex contains unlocked explanations of C++ concepts. The Knowledge Tree tracks the concepts you have practised.")),
    chapter("Výbava", "Equipment",
        section("Róba / brnění", "Robe / armour", "Změní příchozí poškození při zásahu. Hra omezuje maximální snížení podle kvality róby.",
            "Changes damage on hit. The robe’s tier caps damage reduction.", slot="armor"),
        section("Kápě / přilba", "Hood / helmet", "Upraví poškození příchozího kouzla bosse před zásahem.",
            "Modifies the damage of an incoming boss spell before it hits.", slot="helmet"),
        section("Rukavice", "Gloves", "Mohou upravit poškození vlastní střely při seslání.",
            "Can modify the damage of your projectile on cast.", slot="gloves"),
        section("Boty", "Boots", "Spouštějí kód při úskoku. Třeba si na krátkou dobu přidej štít.",
            "Run code on dash. Try granting yourself a short-lived shield.", slot="boots"),
        section("Amulet", "Amulet", "Volá funkci opakovaně v krátkých intervalech. Parametr dt je čas mezi voláními.",
            "Calls its function repeatedly at short intervals. The dt parameter is the time between calls.", slot="amulet"),
        section("Prsteny", "Rings", "Máš dva sloty. Každý prsten dostává události jako zásah, zabití nestvůry nebo úskok. Podmínkou si vyber, na kterou odpoví.",
            "You have two slots. Each ring receives events such as a hit, an enemy kill or a dash. Use a condition to choose which to respond to.", slot="ring"),
        section("Hůlka", "Wand", "Hůlka určuje počet slotů, limit příkazů a nejvyšší základní sílu střely. Kód pro hůlku píšeš jako kouzlo v grimoáru. Samotná hůlka vlastní funkci nemá.",
            "The wand sets the number of unlocked spell slots, the statement limit and the maximum base shot power. Write spell code for it in the grimoire. The wand itself has no hook function.", slot="wand"),
        section("Nasazení a programování", "Equipping and programming",
            "Otevři nabídku postavy, vyber předmět a nasaď ho do příslušného slotu. U programovatelné výbavy najeď na předmět a stiskni F2 nebo ho vyber a klikni na Kódovat. V editoru uprav předvyplněnou funkci a ulož kód. Hra funkci zavolá při příslušné události. Vyšší vzácnost obvykle zvyšuje limity výbavy. Dva nasazené kusy ze stejného regionu dávají +2 příkazy programovatelným kusům z této soupravy.",
            "Open the character menu, select an item and equip it in its slot. For programmable gear, hover the item and press F2, or select it and click Edit code. Edit the supplied function and save the code. The game calls it on the matching event. Higher rarity generally raises gear limits. Two pieces from the same region give programmable pieces in that set two extra statements.")),
    chapter("Kouzlení", "Spellcasting",
        section("Napiš první střelu", "Write your first shot",
            "Otevři grimoár, vyber odemčený slot a napiš funkci cast. me.facing() míří směrem, kterým je postava otočená. Kouzlo ulož a sešli klávesou zobrazenou u slotu. Uložení zároveň přepíše export grimoar.cpp a codemage_api.hpp.",
            "Open the grimoire, choose an unlocked slot and write a cast function. me.facing() aims where your character is facing. Save the spell and cast it using the key shown on the slot. Saving also refreshes the grimoar.cpp and codemage_api.hpp export.",
            code="void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 10);\n}"),
        section("Síla, mana a typ kouzla", "Power, mana and spell type",
            "Přehled v grimoáru ukazuje cenu many, typ kouzla, dobu obnovení a limit kódu. Strop základní síly střely závisí na hůlce. Grimoár ukáže aktuální limit a zablokuje uložení, pokud suchý běh odhalí překročení. Při seslání se síla znovu ověří. Začni Reflexem bez cyklu. Postupem odemykáš Rituál s cyklem, Velký rituál s vnořenými cykly a Prastaré kouzlo s rekurzí.",
            "The grimoire shows mana cost, spell type, cooldown and code limit. Your wand sets the base power limit per shot. The grimoire shows the limit and blocks saving if the preview detects excessive power. Power is checked again on cast. Start with a Reflex without loops. Progress unlocks looping Rituals, nested-loop Grand Rituals and recursive Ancient spells."),
        section("Výpočet many", "Calculating mana",
            "Jedna střela stojí 2 many + zadanou sílu. K součtu akcí přičti 1 manu za každých započatých 100 kroků kódu. Jednoduchá střela se silou 3 tedy stojí 6 many, se silou 10 stojí 13 a se silou 25 stojí 28. Každá další střela se přičte zvlášť. Grimoár ukazuje odhad ze zkušebního běhu. Pokud se v boji vykoná jiná větev nebo jiný počet opakování, cena se přepočítá. Při nedostatku many se kouzlo nesešle.",
            "One shot costs 2 mana plus its specified power. Add 1 mana per started block of 100 code steps to the total cost of the actions. A simple power-3 shot costs 6 mana, a power-10 shot costs 13, and a power-25 shot costs 28. Each extra shot adds its own cost. The grimoire estimates the cost from a preview run. A different branch or loop count changes the actual cost. If you lack mana, the spell does not cast."),
        section("Boj s bossy", "Boss encounters",
            "Když hra nabídne hackování (F), můžeš ve zvláštním editoru přepsat zachycené kouzlo bosse – jen řádky označené [EDIT] a jen tolik změn, kolik máš Hack Points. Strážce Typů má Typový štít: tvoje kouzla mu ubírají jen pětinu poškození. Rozbité kouzlo (poškození 0, mine, přetečení) se jen zruší – tebe nezraní, ale štít drží. Omráčí ho jen odraz: změň s.target = t na s.target = strazce. Kouzlo se vrátí, ubere Strážci svou sílu a na 3,5 s ho omráčí – v té době útoč naplno. Tlak a Přesná rána letí rovně (dá se uhnout), Obr tě sleduje. Dvojitý náboj se nabíjí a odrazí se jen oslabený na nejvýš 40 – na to potřebuješ dvě úpravy.",
            "When the game offers a hack (F), you can rewrite the intercepted boss spell in a separate editor – only lines marked [EDIT] and only as many changes as your Hack Points allow. The Type Guardian has a Type Shield: your spells deal only a fifth of their damage. A broken spell (0 damage, miss, overflow) is just cancelled – it won't hurt you, but the shield holds. Only a reflection stuns him: change s.target = t to s.target = strazce. The spell flies back, deals its own damage and stuns him for 3.5 s – attack at full power then. Pressure and Precise Strike fly straight (dodge them), Giant tracks you. The Twin Charge winds up and only reflects when weakened to 40 or less – that takes two edits.")),
    chapter("Elementy", "Elements",
        section("Arcane · Arkána", "Arcane", "Základní element bez hoření, zpomalení nebo řetězení. Hodí se proti nepřátelům se slabinou na Arkánu.", "A basic element without burning, slowing or chaining. Use it against enemies weak to Arcane."),
        section("Fire · Oheň", "Fire", "Zasažený nepřítel hoří a dál ztrácí životy.", "The target burns and keeps losing health."),
        section("Ice · Led", "Ice", "Zasažený nepřítel se zpomalí.", "The target slows down."),
        section("Lightning · Blesk", "Lightning", "Blesk může přeskočit na další blízké nepřátele. Každý další zásah je slabší.", "Lightning can chain to nearby enemies. Each jump hits for less.",
            code="me.shoot(Element::Lightning, me.facing(), 10);"),
        section("Earth · Země", "Earth", "Zásah nepřítele odhodí.", "The hit knocks the enemy back."),
        section("Slabiny a plošný zásah", "Weaknesses and area damage",
            "Pro slabinu protivníka můžeš v kódu číst e->weakness(), pokud máš platný cíl e. Pro skupinu zkus řetězový Lightning. Samostatný element ani příkaz Explosion hra nemá.",
            "Read an enemy’s weakness with e->weakness() when e is a valid target. Try chained Lightning against groups. The game has no separate Explosion element or command.")),
    chapter("Statistiky", "Stats",
        section("Zkušenosti a přímé body", "XP and direct points",
            "Úroveň vidíš pod manou a v nabídce postavy. Za každou úroveň po první dostaneš přímý bod. Na kartě Statistiky ho můžeš kdykoli mimo otevřená okna přidělit tlačítkem +.",
            "Your level appears below mana and in the character menu. Gain one direct point for each level after the first. Spend it with a + button on the Stats tab."),
        section("Co vlastnosti mění", "What each stat does",
            "Životy (hp) určují, kolik poškození vydržíš. Rychlost (speed) mění tempo pohybu, Magie (magic) zesiluje účinky kouzel a přidává kapacitu pro příkazy výbavy, Mana (mana) zvětšuje zásobu many a Regenerace (regen) obnovuje manu rychleji.",
            "Health (hp) determines how much damage you can take. Speed changes movement pace, Magic strengthens spell effects and adds equipment statement capacity, Mana increases your mana pool and Regeneration restores mana faster."),
        section("Statistiky v C++", "Stats in C++",
            "Na stejné kartě můžeš upravit Stats build(). Zkus předvolbu tank, běžec nebo mág a sleduj cenu a výsledky. Body pro build mají vlastní rozpočet, vyšší hodnoty stojí víc a všechny statistiky mají strop. Schválený build aktivuj tlačítkem Vtělit build.",
            "Edit Stats build() on the same tab. Try a tank, runner or mage preset and watch its cost and results. The build has a separate budget, larger allocations cost more and all stats are capped. Apply a valid build with the apply button.")),
]

if __name__ == "__main__":
    target = Path(__file__).resolve().parents[2] / "game/data/guidebook.json"
    target.write_text(json.dumps(CHAPTERS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
