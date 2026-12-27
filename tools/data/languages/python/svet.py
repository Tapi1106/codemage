"""Repliky, příručka a Adin úvod pro průchod v Pythonu."""
import re

from kit import code, hide, show


def pair(cs, en):
    return {"cs": cs, "en": en}


REPLIKY = {
    "elder.ready": ("Výborně! Teď jsi připraven. Strážce Typů hlídá pevnost na severu. Jeho štít tlumí zásahy. Pamatuješ na cvičný hack? Odraž mu kouzlo zpátky (F, s[\"target\"] = strazce) – to ho omráčí a pak můžeš udeřit naplno.",
        "Excellent! You're ready. The Type Guardian holds the fortress in the north. Its shield softens your hits. Remember the practice hack? Reflect its spell back (F, s[\"target\"] = strazce) – that stuns it, then strike with full force."),
    "ranger.boss": ("Mýtina je na severovýchodě, za stezkou. Pamatuj: and chce obojí, or stačí jedno a not všechno otočí.",
        "The clearing is to the north-east, beyond the path. Remember: and wants both, or needs just one and not flips everything."),
    "librarian.ready": ("Jsi připraven. Archivář sídlí ve Velké knihovně na severu. Jeho kouzla jsou funkce – změň argument, pořadí parametrů nebo to, co funkce vrací (F).",
        "You're ready. The Archivist sits in the Great Library to the north. Its spells are functions – change an argument, the order of parameters or what a function returns (F)."),
    "witch.help": ("Ukážu ti seznamy a práci s textem. Pak pomoz rybáři, obchodníkovi, runaři a převozníkovi. Úkoly máš v deníku (J).",
        "I'll show you lists and how to work with text. Then help the fisher, the trader, the runesmith and the ferryman. Your tasks are in the journal (J)."),
    "witch.ready": ("Jsi připraven. Hydra číhá v tůni na severu. Její kouzla procházejí seznamy a texty – oprav indexy, vyprázdni text nebo změň prvky (F).",
        "You're ready. The Hydra lurks in the pool to the north. Its spells walk through lists and strings – fix the indexes, empty the string or change the items (F)."),
    "witch.done": ("Hydra je pryč. Na jihu se otevírá Propast Ozvěn. Naučíš se, kdy různé proměnné sdílejí stejný seznam.",
        "The Hydra is gone. The Abyss of Echoes opens to the south. Learn when different variables share a list."),
    "warden.start": ("Jsem Vesna a hlídám Propast Ozvěn. Dole žije Stín, který mění seznamy, i když čekáš, že jsou nezávislé. Naučíš se to?",
        "I'm Vesna, guardian of the Abyss of Echoes. Below lives a Shadow that changes lists you thought were independent. Will you learn?"),
    "warden.help": ("Ukážu ti dvě jména pro stejný seznam. Pomoz kartografovi, lampáři, kovářce a sběrateli.",
        "I'll show you two names for the same list. Help the cartographer, lamp keeper, smith and collector."),
    "warden.ready": ("Síň Stínu je na dně na jihu. Jeho kouzla sdílejí seznamy a počítají s None. Zkus je upravit klávesou F.",
        "The Shadow's Hall is below to the south. Its spells share lists and rely on None. Try editing them with F."),
    "warden.boss": ("Síň je na jihu po lávce dolů. Pamatuj: dvě jména mohou patřit jednomu seznamu – a None není nula.",
        "The hall is south across the footbridge. Remember: two names can belong to one list – and None is not zero."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Záznamů. Tam se ze záznamů stávají objekty a z návodů třídy.",
        "The Shadow has vanished. Beyond the abyss stands the Citadel of Records, where records become objects and blueprints become classes."),
    "forger.idle": ("Police se už neplní celé najednou a při výdeji se nic neztratí.",
        "The shelves no longer fill all at once and nothing gets lost when I hand out stock."),
    "collector.idle": ("Volné místo na polici najdu hned a soupis nálezů sedí.",
        "I find a free spot on the shelf at once and the list of finds adds up."),
    "castellan.start": ("Vítej v Citadele Záznamů. Jsem Ilsa. Výzbroj tu nejdřív popíšeme slovníkem a potom třídou, která ji umí i používat. V sále čeká rytíř. Naučíš se to?",
        "Welcome to the Citadel of Records. I'm Ilsa. We first describe gear with a dictionary and then with a class that can also use it. A knight awaits in the hall. Will you learn?"),
    "castellan.help": ("Ukážu ti záznam rytíře a třídu, která z něj vznikne. Pak pomoz panošovi, zbrojíři, hlasateli a učenci.",
        "I'll show you a knight's record and the class that grows from it. Then help the squire, armourer, herald and scholar."),
    "castellan.ready": ("Trůnní sál je na severu. Rytířova kouzla staví slovníky – zkontroluj, co do nich ukládá a pod jakým klíčem (F).",
        "The throne room is to the north. The knight's spells build dictionaries – check what it stores in them and under which key (F)."),
    "castellan.boss": ("Trůnní sál je v donjonu na severu. Pamatuj: překlep v klíči slovníku neohlásí chybu, jen přidá novou položku.",
        "The throne room is in the keep to the north. Remember: a typo in a dictionary key raises no error, it just adds a new item."),
    "castellan.done": ("Rytíř padl. Na obzoru je Věž Algoritmů, kde se kouzla třídí a řadí.",
        "The knight has fallen. The Tower of Algorithms on the horizon teaches sorting and grouping."),
    "squire.idle": ("Štít drží a prohlídku mám poctivě zapsanou.",
        "The shield holds and the inspection is properly recorded."),
    "armorer.idle": ("Každý panoš má vlastní výstroj a toulec nepřeteče.",
        "Every squire has their own gear and the quiver never overflows."),
    "herald.idle": ("Turnajová listina sedí a i drak mluví sám za sebe.",
        "The tournament list adds up and even the dragon speaks for itself."),
    "scholar.idle": ("Led i oheň mají své místo a svitky svou kartotéku.",
        "Ice and fire have their place and the scrolls have their card index."),
    "archmage.start": ("Vítej ve Věži Algoritmů. Tady se kouzla řadí, třídí a skládají jedním výrazem. Chceš se to naučit?",
        "Welcome to the Tower of Algorithms. Here spells are sorted, grouped and built with a single expression. Do you want to learn?"),
    "archmage.help": ("Ukážu ti, jak řadit podle vlastního klíče a jak postavit seznam jedním výrazem. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni.",
        "I'll show you how to sort by your own key and build a list with one expression. Then help the apprentice, sorceress, golem smith and prophet."),
    "archmage.ready": ("Jsi připraven. Schody na vrchol jsou na severu. Jeho kouzla řadí a počítají – změň, co vybírají, od čeho počítají nebo co porovnávají (F).",
        "You're ready. The stairs to the top are to the north. Its spells sort and count – change what they pick, where they start counting or what they compare (F)."),
    "archmage.boss": ("Vrchol je na severu. Pamatuj: sorted řadí od nejmenšího a get vrátí náhradní hodnotu, když klíč chybí.",
        "The summit is to the north. Remember: sorted starts with the smallest and get returns a fallback when the key is missing."),
    "archmage.done": ("Mág padl. Teď zbývá Jádro, kde se naučíš zachytit chyby dřív, než zastaví kouzlo.",
        "The mage has fallen. The Core awaits, where you'll learn to handle errors before they stop a spell."),
    "apprentice.idle": ("Hole stojí od nejsilnější a rejstřík už nic nezapomíná.",
        "The staves stand from the strongest and the index no longer forgets anything."),
    "oracle.idle": ("Vidím, které vize jsou nové a které se už splnily.",
        "I can see which visions are new and which have already come true."),
    "keeper.start": ("Vítej v Jádru. Než sestoupíš k nestvůře, nauč se, kdy Python vyvolá výjimku a jak ji zachytit.",
        "Welcome to the Core. Before you face its creature, learn when Python raises an exception and how to catch it."),
    "keeper.help": ("Ukážu ti raise a except. Pak pomoz poutnici, ladičce, kronikáři a hlídce. Úkoly máš v deníku (J).",
        "I'll show you raise and except. Then help the pilgrim, the debugger, the chronicler and the sentinel. Your tasks are in the journal (J)."),
    "keeper.not_ready": ("Jádro ti děkuje. Před zkouškou ještě procvič: {missing}.",
        "The Core thanks you. Before the trial, practise: {missing}."),
    "keeper.ready": ("Jsi připraven. Jádro je na jihu, za předsíní. Jeho kouzla stojí na výjimkách a mezích cyklů – použij to proti němu (F).",
        "You're ready. The Core is to the south, past the antechamber. Its spells rest on exceptions and loop bounds – turn that against it (F)."),
    "keeper.boss": ("Jádro je na jihu. Pamatuj: spolknutá výjimka, cyklus, který skončí o krok dřív, a blok except – to jsou jeho slabiny.",
        "The Core is to the south. Remember: a swallowed exception, a loop that ends one step early and the except block are its weak spots."),
    "keeper.done": ("Jádro je bezpečné a první dějství končí. Za Bránou Programů tě čeká vstup, výstup a samostatné programy v Pythonu.",
        "The Core is safe and Act 1 is over. Beyond the Program Gate you'll work with input, output and standalone Python programs."),
    "pilgrim.idle": ("Zásoby se dělí poctivě a milodary jsou sečtené.",
        "The supplies are shared fairly and the offerings are added up."),
    "chronicler.idle": ("Letopočty sedí a u vadné runy vím, kde stojí.",
        "The years add up and I know where a faulty rune stands."),
    "sentinel.idle": ("Kroky sedí a vadné záznamy mám sepsané.",
        "The steps add up and I have the bad entries listed."),
    "gatekeeper.start": ("Za Bránou Programů se naučíš zpracovat zprávy ze vstupu. Začni zkouškou v kovárně a pak se vrať za mnou.",
        "Beyond the Program Gate you'll process messages from input. Start with the forge exercise, then come back to me."),
    "gatekeeper.ready": ("Umíš číst vstup a opravit chybu Pythonu. Teď zkouška: výkaz vybraného cla.",
        "You can read input and fix Python errors. Now for the trial: a report of the collected toll."),
    "gatekeeper.boss": ("Zkouška čeká v deníku (J). Ověř i vadné řádky a prázdný vstup.",
        "The trial is in the journal (J). Check bad lines and empty input too."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Funkčních Cechů.",
        "The gate is open. The City of Function Guilds awaits."),
    "forgemaster.idle": ("Výheň hoří a účet za kování sedí na haléř.",
        "The forge is burning and the smithing bill is right to the last coin."),
    "linker.idle": ("Řetěz je spočítaný a deník bezpečně uložený v souboru.",
        "The chain is counted and the diary is safely stored in a file."),
    "courier.idle": ("Účet za zásilku sedí a váhy balíků jsou zapsané.",
        "The parcel bill is right and the parcel weights are written down."),
    "mayor.start": ("Vítej v Městě Funkčních Cechů. Každý cech má vlastní úkol. Pomoz nám rozdělit program do modulů.",
        "Welcome to the City of Function Guilds. Every guild has its own job. Help us split a program into modules."),
    "mayor.ready": ("Cechy spolupracují. Ve zkoušce sestavíš daňový výkaz čtvrtí z více modulů.",
        "The guilds are cooperating. In the trial you'll build the districts' tax report from several modules."),
    "mayor.boss": ("Zkouška čeká v deníku (J). Výpočty patří do statistika.py, čtení a výpis do main.py.",
        "The trial is in the journal (J). Calculations go in statistika.py, input and output in main.py."),
    "mayor.done": ("Město má hotový výkaz. Na východě začínají Sklady Algoritmů.",
        "The city has its report. The Algorithm Warehouses start to the east."),
    "notary.idle": ("Clo se počítá na jednom místě a obálky mají správné adresy.",
        "The toll is calculated in one place and the envelopes have the right addresses."),
    "watchman.idle": ("Brána zná pravidlo ze sousedního modulu a noční služby jsou rozepsané.",
        "The gate knows the rule from the neighbouring module and the night shifts are all written out."),
    "bridgekeeper.idle": ("Most drží a každý pilíř se při importu staví jen jednou.",
        "The bridge holds and each pillar is built only once on import."),
    "surveyor.idle": ("Pozemky mají svůj modul a výměry sedí.",
        "The plots have their own module and the areas add up."),
    "quartermaster.start": ("Jsem Mira, správkyně Skladů Algoritmů. Ukážu ti, jak počítat četnosti a urychlit opakované dotazy.",
        "I'm Mira, keeper of the Algorithm Warehouses. I'll show you how to count frequencies and speed up repeated queries."),
    "quartermaster.done": ("Sklady jsou rychlé jako nikdy. Na jihu dýmá Kovárna Paměti – tam se učí, kdy data sdílet a kdy kopírovat.",
        "The warehouses have never been faster. The Memory Forge smokes to the south – it teaches when to share data and when to copy it."),
    "memsmith.start": ("Vítej v Kovárně Paměti. Jsem Brok. Tady se učí, kdy dvě jména sdílejí jednu věc a kdy potřebuješ kopii. Naučíš se to?",
        "Welcome to the Memory Forge. I'm Brok. Here you learn when two names share one thing and when you need a copy. Will you learn it?"),
    "memsmith.ready": ("Víš, kdy sdílet a kdy kopírovat. Teď zkouška: dílna a pokladnice se zálohou.",
        "You know when to share and when to copy. Now the trial: a workshop and a treasury with a backup."),
    "memsmith.boss": ("Zkouška čeká v deníku (J). Příkaz, který nejde provést, nesmí nic změnit – a záloha se nesmí měnit s originálem.",
        "The trial is in the journal (J). A command that cannot be done must change nothing – and a backup must not change along with the original."),
    "memsmith.done": ("Výheň chladne a žádná kopie se nepopletla. Na kopci nad kovárnou zasedá Soud Výjimek – tam se rozhoduje, co dělat, když se něco pokazí.",
        "The forge cools and no copy got mixed up. The Court of Exceptions sits on the hill above – there it's decided what to do when something goes wrong."),
    "melter.idle": ("Každá zbroj má teď jen své vlastní pláty.",
        "Every armour now has only its own plates."),
    "jeweler.idle": ("Varianty šperků jsou hotové a historii mečů nikdo nepřepíše.",
        "The jewel variants are done and no one can rewrite the sword history."),
    "assayer.idle": ("Do truhly se teď dostaneš jen přes jednu funkci.",
        "Now you can only get into the chest through one function."),
    "judge.done": ("Program obstál. Za soudem je Dílna Nástrojů, kde budeš ladit a testovat Python.",
        "Your program passed. Beyond the court is the Tool Workshop, where you'll debug and test Python."),
    "bailiff.idle": ("Spisy se zavírají samy a archiv drží slib.",
        "The files close on their own and the archive keeps its promise."),
    "toolmaster.start": ("Jsem Ida. V dílně budeme krokovat chybný kód a psát testy pro obyčejné vstupy i jejich hranice.",
        "I'm Ida. Here we'll step through broken code and test ordinary inputs and their boundaries."),
    "toolmaster.ready": ("Umíš najít chybu a zkontrolovat hranice. Zkouška: oprav rozbitý stroj a napiš k němu testy.",
        "You can find errors and check boundaries. The trial: fix a broken machine and write tests for it."),
    "toolmaster.boss": ("Stroj čeká v deníku (J). Tvoje testy musí odhalit každou pokaženou funkci.",
        "The machine is in the journal (J). Your tests must catch every broken function."),
    "toolmaster.done": ("Stroj běží a testy ho hlídají. Za dílnou je Akademie Pythonu.",
        "The machine is running and protected by tests. Beyond the workshop lies the Python Academy."),
    "inspector.idle": ("Hodnoty sedí i na hranicích, přesně tak to má být.",
        "The values are correct even at the boundaries."),
    "dean.start": ("Vítej v Akademii Pythonu. Jsem děkanka Moderna. Starý kód přepisujeme, aby se dal číst a testovat. Chceš se přidat?",
        "Welcome to the Python Academy. I'm Dean Moderna. We rewrite old code so it can be read and tested. Will you join us?"),
    "dean.ready": ("Píšeš čitelný Python. Ve zkoušce teď přepiš starý program z knihovny.",
        "You write readable Python. In the trial, rewrite an old program from the library."),
    "dean.boss": ("Svitek čeká v deníku (J). Nový formát výpisu musí jít přidat bez zásahu do ostatního kódu.",
        "The scroll is in the journal (J). A new output format must be addable without touching the rest of the code."),
    "lecturer.idle": ("Co už jednou spočítáme, nemusíme počítat znovu.",
        "What we've computed once, we needn't compute again."),
    "student.idle": ("Generátory jsou úžasné – hodnotu vyrobí, až když je potřeba!",
        "Generators are wonderful – they make a value only when it's needed!"),
    "grandmaster.start": ("Došel jsi do Síně Mistrů. Titul Arcimág Pythonu se nedává za slova. Předložíš Mistrovské dílo?",
        "You have reached the Hall of Masters. The title Python Archmage is not given for words. Will you present a Masterwork?"),
    "grandmaster.ready": ("Testy inventáře máš. Teď napiš celé dílo v Pythonu a ověř hraniční vstupy.",
        "You've checked the inventory tests. Now write the Masterwork in Python and verify boundary inputs."),
    "grandmaster.boss": ("Dílo čeká v deníku (J). Malé kroky, časté spouštění – a testy napřed.",
        "The work is in the journal (J). Small steps, run it often – and tests first."),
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
    "Python outside the game": ("Všechno, co ses naučil, funguje i mimo hru. Takhle začneš na vlastním počítači:\n1. Python ti stáhl instalátor hry. Zná ho terminál, který otevřeš tlačítkem Terminál u projektů mimo hru. Na jiný počítač ho stáhni z python.org. Spouští se příkazem python, v Linuxu python3. Když ho Windows neznají, zkus py. Příkaz python --version vypíše verzi.\n2. Program napiš v obyčejném editoru a ulož jako main.py. V terminálu přejdi do jeho složky (cd cesta) a spusť python main.py.\n3. Samotné python otevře interaktivní režim: napíšeš výraz a hned vidíš výsledek. Skončíš příkazem exit().\n4. Když nevíš, co funkce umí, zeptej se v něm help(str.split). Celá dokumentace je na docs.python.org.\n\nVětší program rozděl do souborů ve stejné složce a spoj je příkazem import, stejně jako ve hře. Testy dej do souboru, jehož jméno začíná test, a spusť je přes python -m unittest. Cizí balíčky instaluje pip do virtuálního prostředí projektu, které založíš příkazem python -m venv .venv.\n\nHra má vlastní Python a drží se verze 3.12. Neumí jen pár věcí, které v kurzu nepotřebuješ: bytes a encode, komplexní čísla, async, except*, moduly decimal a logging, os.remove a cizí balíčky. Skutečný Python umí i ty.\n\nPrvní vlastní programy si vyzkoušej v projektech mimo hru. Otevírají se v deníku postupně podle Knihy cechu: Vlastní dílna, Kam mizí peníze?, Rezervace klubovny a nakonec tvůj vlastní nápad.",
        "Everything you have learned works outside the game too. This is how to start on your own computer:\n1. The game's installer downloaded Python for you. The terminal you open with the Terminal button of the projects outside the game knows it. For another computer get it from python.org. You run it with the command python, on Linux python3. If Windows does not know it, try py. The command python --version prints the version.\n2. Write a program in any plain editor and save it as main.py. In the terminal go to its folder (cd path) and run python main.py.\n3. python alone opens the interactive mode: type an expression and see the result at once. Leave it with exit().\n4. When you do not know what a function does, ask help(str.split) there. The full documentation is at docs.python.org.\n\nSplit a larger program into files in the same folder and connect them with import, just as in the game. Put tests in a file whose name starts with test and run them with python -m unittest. Third-party packages are installed by pip into the project's virtual environment, which you create with python -m venv .venv.\n\nThe game has its own Python that follows version 3.12. It lacks only a few things you do not need in the course: bytes and encode, complex numbers, async, except*, the modules decimal and logging, os.remove and third-party packages. Real Python has them too.\n\nTry your first own programs in the projects outside the game. They open in the journal gradually along with the Guild Ledger: Your workshop, Where does the money go?, Clubroom bookings and finally your own idea.",
        code("""
        # ceny.py
        def sleva(cena):
            return cena * 9 // 10

        # test_ceny.py
        import unittest
        from ceny import sleva

        class TestCeny(unittest.TestCase):
            def test_sleva(self):
                self.assertEqual(sleva(50), 45)
    """), ("Python mimo hru", "Python outside the game"), "What Act 2 covers"),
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
                s["trigger"]["code"] = "SyntaxError"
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
