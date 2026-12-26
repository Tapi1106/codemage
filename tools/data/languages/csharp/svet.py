"""Repliky, příručka a prolog pro průchod v C#."""
from kit import code, pair


def _cast(source):
    return (source.replace("void cast(Mage& me, World& world)", "void Cast(Mage me, World world)")
                  .replace("void cast(", "void Cast(")
                  .replace("Element::", "Element.")
                  .replace("me.shoot(", "me.Shoot(")
                  .replace("me.facing()", "me.Facing()"))


def _prologue(data):
    data["final_spell"]["code"] = _cast(data["final_spell"]["code"])
    for step in data["steps"]:
        if "spell" in step:
            step["spell"]["code"] = _cast(step["spell"]["code"])
        if "template" in step:
            step["template"] = _cast(step["template"])
        if "show" in step:
            step["show"] = {language: _cast(text) for language, text in step["show"].items()}
        match step["id"]:
            case "element":
                step["ada"] = pair(("Změň Fire na Ice. Za tečkou v Element. se píše jméno elementu.",
                                    "Change Fire to Ice. The dot after Element introduces the element name."))
                step["goal"] = pair(("Sešli ledovou střelu (Element.Ice).", "Cast an ice bolt (Element.Ice)."))
            case "first_error":
                step["trigger"]["code"] = "syntax"
            case "predict":
                for option in step["predict"]["options"]:
                    if option["code"]:
                        line = _cast(option["code"])
                        option["code"] = "void Cast(Mage me, World world) {\n    " + line + "\n}\n"
            case "boxes":
                step["ada"] = pair(("Zápis int sila = 5; založí proměnnou pro celé číslo. Do Shoot místo posledního čísla napiš sila.",
                                    "The declaration int sila = 5; creates a variable for a whole number. In Shoot, replace the last number with sila."))
                step["trigger"]["code_regex"] = r"Shoot\([^;]*\bsila\b"
            case "own_line":
                step["ada"] = pair(("Do prázdného okénka napiš příkaz pro výstřel. Začni me.Shoot.",
                                    "Write a shot in the empty box. Start with me.Shoot."))
                step["goal"] = pair(("Napiš příkaz me.Shoot(…) zakončený středníkem.",
                                     "Write a me.Shoot(…) statement ending in a semicolon."))
                step["help"] = pair(("Do závorek patří element, směr me.Facing() a síla.",
                                     "Inside the parentheses put the element, direction me.Facing() and power."))
                step["trigger"]["code_regex"] = r"me\.Shoot\(.+\);"
                step["solution"]["holes"] = [_cast(text) for text in step["solution"]["holes"]]
            case "parsons":
                step["ada"] = pair(("Vítr rozházel svitek. Seřaď řádky metody Cast. Dva do ní nepatří.",
                                    "The wind scattered the scroll. Arrange the lines of Cast. Two do not belong."))
                step["help"] = pair(("Metoda začíná void Cast(…) a příkazy jsou uvnitř složených závorek. Založ sila dřív, než ji použiješ.",
                                     "The method starts with void Cast(…) and statements go inside braces. Declare sila before using it."))
                for key in ("lines", "distractors"):
                    step["parsons"][key] = [_cast(text) for text in step["parsons"][key]]
                step["parsons"]["entry"] = "Cast"
            case "hack":
                step["help"] = pair(("Proměnná sila určuje poškození. Kolik poškození tě nezraní?",
                                     "The sila variable determines damage. How much damage will leave you unharmed?"))
                step["show"] = pair(("Na označený řádek napiš int sila = 0;",
                                     "On the marked line, write int sila = 0;"))
                step["solution"]["hack_replace"] = ["int sila = 10;", "int sila = 0;"]
            case "build":
                step["ada"] = pair(("Rozděl u oltáře deset bodů mezi vlastnosti. Metoda Build vrací záznam Stats s jejich hodnotami.",
                                    "Split ten points between stats at the altar. The Build method returns a Stats object containing them."))
                step["help"] = pair(("Oltář svítí fialově vpravo od věže. Změň čísla u Hp, Speed a dalších vlastností a potvrď.",
                                     "The altar glows purple east of the tower. Change the numbers for Hp, Speed and the other properties, then apply."))
    data["skip_test"] = [
        {"q": pair(("Kolik dá v C# výraz 7 / 2?", "What does 7 / 2 give in C#?")),
         "options": ["3", "3.5", "4"], "correct": 0},
        {"q": pair(("Co ohraničuje tělo metody?", "What encloses a method body?")),
         "options": ["()", "{}", "[]"], "correct": 1},
        {"q": pair(("Který zápis označuje ledový element?", "Which name denotes the ice element?")),
         "options": ["Element.Ice", "Element::Ice", "element.ice"], "correct": 0},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division"],
                            "concepts": ["variables", "integer_division"]}
    return data


def fill(lang):
    lang.prologue(_prologue)
    _dialogue(lang)
    _guide(lang)


def _dialogue(lang):
    lang.say("elder.ready",
        "Strážce Typů hlídá pevnost na severu. Zmáčkni F a změň cíl jeho kouzla na strazce. Odraz ho omráčí a pak udeříš naplno.",
        "The Type Guardian guards the northern fortress. Press F and change the spell's target to strazce. A reflection stuns him so you can strike at full power.")
    lang.say("librarian.ready",
        "Archivář sídlí v knihovně na severu. Stiskni F a zkus změnit argument, předat hodnotu přes ref nebo vybrat jiné přetížení.",
        "The Archivist lives in the northern library. Press F and try changing an argument, passing it with ref or selecting another overload.")
    lang.say("witch.help", "Ukážu ti pole a seznam List<T>. Potom pomoz rybáři, obchodníkovi s bylinami, runaři a převozníkovi. Úkoly najdeš v deníku (J).",
        "I'll show you arrays and List<T>. Then help the fisher, herb trader, runesmith and ferryman. Find their tasks in your journal (J).")
    lang.say("witch.done", "Hydra je pryč. Na jihu v Propasti odkazů uvidíš, jak dvě proměnné mohou sdílet stejný předmět.",
        "The Hydra is gone. In the Abyss of References to the south, you'll see how two variables can share the same object.")
    lang.say("warden.start", "Drž se u kraje. Jsem Vesna a hlídám Propast odkazů. Naučím tě poznat, kdy dvě jména ukazují na tutéž věc a kdy nikam.",
        "Stay near the edge. I'm Vesna and I guard the Abyss of References. I'll teach you when two names refer to the same thing and when a name refers to nothing.")
    lang.say("warden.help", "Ukážu ti, co se stane, když přiřadíš stejné pole dvěma proměnným. Pak pomoz kartografovi, lampáři, kovářce a sběrateli.",
        "I'll show you what happens when two variables refer to the same array. Then help the cartographer, lamplighter, smith and collector.")
    lang.say("warden.ready", "Stín čeká v síni dole na jihu. Jeho kouzla sdílejí pole a doplňují chybějící hodnoty. Stiskni F a využij toho.",
        "The Shadow waits in the hall below to the south. Its spells share arrays and fill in missing values. Press F and use that to your advantage.")
    lang.say("warden.boss", "Síň je dole na jihu. Když je hodnota null, operátor ?? vezme náhradní hodnotu.",
        "The hall is below to the south. When a value is null, ?? supplies a fallback.")
    lang.say("forger.idle", "Když změním společný seznam, druhý kovář tu změnu hned vidí.",
        "When I change a shared list, the other smith sees the change at once.")
    lang.say("collector.idle", "Každý máme svůj seznam beden. Už si je navzájem nepřepisujeme.",
        "We each have our own crate list. We no longer overwrite each other's notes.")
    lang.say("castellan.ready", "Trůnní sál je na severu. U rytířových kouzel můžeš změnit instanci, počet plátů nebo obsah přepsané metody (F).",
        "The throne room is to the north. In the Knight's spells you can change the instance, plate count or overridden method body (F).")
    lang.say("castellan.boss", "Rytíř čeká na severu. U virtuální metody rozhoduje typ vytvořené instance.",
        "The Knight waits to the north. A virtual call follows the instance's actual type.")
    lang.say("castellan.done", "Rytíř padl a turnaj je tvůj. Na obzoru stojí Věž generik. Tam píšou metody pro různé typy.",
        "The Knight has fallen and the tournament is yours. The Tower of Generics stands on the horizon. There they write methods for different types.")
    lang.say("archmage.start", "Vítej ve Věži generik. Jsem Tobiáš. Mág na vrcholu umí použít jednu metodu pro různé typy. Chceš to zkusit?",
        "Welcome to the Tower of Generics. I'm Tobias. The mage at the top can use one method for different types. Want to try?")
    lang.say("archmage.help", "Ukážu ti generickou metodu, lambdu a výběr run pomocí LINQ. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni.",
        "I'll show you a generic method, a lambda and how to select runes with LINQ. Then help the apprentice, enchantress, golemsmith and oracle.")
    lang.say("archmage.ready", "Schody na vrchol vedou ze severu. Ve střehu změň argument, zachycenou proměnnou nebo podmínku ve Where (F).",
        "The stairs to the top are north. When challenged, change an argument, a captured variable or a Where condition (F).")
    lang.say("archmage.boss", "Lambda použije novou hodnotu zachycené proměnné. Where propustí jen runy, které splní podmínku.",
        "A lambda uses the current value of a captured variable. Where lets through only the runes that meet its condition.")
    lang.say("archmage.done", "Věž je volná. Zbývá Jádro, kde se naučíš chytat chyby, které vystřelí až za běhu.",
        "The tower is free. The Core remains, where you'll learn to catch errors that arise at run time.")
    lang.say("apprentice.idle", "Stejná generická metoda mi teď vrací číslo i hůl v jejich vlastním typu.",
        "The same generic method now returns both a number and a staff in their own types.")
    lang.say("keeper.start", "Dostal ses do Jádra. Jsem jeho strážce. Tvor za mnou tě zkouší, když se kód dostane do potíží. Naučím tě zachytit výjimku.",
        "You've reached the Core. I am its keeper. The creature behind me tests you when code runs into trouble. I'll teach you to catch an exception.")
    lang.say("keeper.not_ready", "Chrám ti děkuje. Než půjdeš do Jádra, procvič si {missing}. Poradí ti Strom Znalostí (K).",
        "The temple thanks you. Before entering the Core, practise {missing}. The Tree of Knowledge (K) will guide you.")
    lang.say("keeper.ready", "Jádro leží na jihu za předsíní. V kouzlu se podívej, co se stane po skoku do catch (F).",
        "The Core lies south beyond the antechamber. Look at what happens when a spell jumps into catch (F).")
    lang.say("keeper.boss", "Drž se cesty na jih. Neplatný index nebo zakázaný argument může změnit cestu výpočtu.",
        "Follow the path south. An invalid index or forbidden argument can change the path through the code.")
    lang.say("keeper.done", "Jádro je klidné. Za bránou už budeš v C# psát celé programy, které čtou vstup a tisknou výsledek.",
        "The Core is quiet. Beyond the gate you'll write whole C# programs that read input and print results.")
    lang.say("gatekeeper.start", "Za bránou si každý svitek vyžádá vstup a vypíše odpověď. Nejdřív se zastav u mistra výhně.",
        "Beyond the gate, each scroll reads input and prints an answer. Start with the forgemaster.")
    lang.say("gatekeeper.ready", "Umíš přečíst vstup a poznat chybné hlášení. Teď napiš celý program pro bránu.",
        "You can read input and understand error messages. Now write a complete program for the gate.")
    lang.say("gatekeeper.boss", "Zkoušku máš v deníku (J). Zkus si vstup na hranici a pohlídej přesný výpis.",
        "The trial is in your journal (J). Try an input at the boundary and check the exact output.")
    lang.say("gatekeeper.done", "Brána je otevřená. Ve Městě záznamů si rozdělíš práci mezi metody a typy.",
        "The gate is open. In the City of Records you'll divide the work between methods and types.")
    lang.say("forgemaster.idle", "Výheň hoří. Každý nový řádek vstupu už ví, kam patří.",
        "The forge is alight. Every new line of input now knows where it belongs.")
    lang.say("linker.idle", "Teď mám zápis, kterému rozumí oba konce poselské linky.",
        "Now I have a format both ends of the courier route understand.")
    lang.say("mayor.start", "Vítej ve Městě záznamů. Jsem starostka Ota. Každý cech má vlastní knihy, ale musí se shodnout na tom, co si předává. Pomůžeš?",
        "Welcome to the City of Records. I'm Mayor Ota. Each guild keeps its own books, but they must agree on what they exchange. Will you help?")
    lang.say("mayor.ready", "Cechy si předávají záznamy. Teď slož společný přehled pro městskou radu.",
        "The guilds can share records. Now put together their report for the city council.")
    lang.say("mayor.boss", "Zkouška je v deníku (J). Nejdřív si ujasni, co přijme vstupní metoda a co má vrátit.",
        "The trial is in your journal (J). Start with what the entry method takes and what it returns.")
    lang.say("mayor.done", "Město má hotový přehled. Za východní bránou jsou sklady a hromady zásilek.",
        "The city's report is finished. Beyond the east gate lie the warehouses and their stacks of deliveries.")
    lang.say("notary.idle", "Doklad má odteď pevný tvar. Číslo i částka jsou tam, kde je hledám.",
        "The receipt now has a fixed shape. I know where to find the number and the amount.")
    lang.say("watchman.idle", "Hlídky si konečně předávají záznamy ve stejném tvaru.",
        "The watches finally hand over records in the same format.")
    lang.say("quartermaster.start", "Jsem Mira a spravuju sklady. U nás se pozná, co patří do fronty, co do zásobníku a co potřebuje vlastní štítek. Pustíš se do toho?",
        "I'm Quartermaster Mira. Here you'll learn what belongs in a queue, what belongs in a stack and what needs its own key. Ready?")
    lang.say("quartermaster.ready", "Znáš fronty i množiny. Teď vyprav čekající vozíky tak, aby žádný nevyjel dvakrát.",
        "You know queues and sets. Now dispatch the waiting carts without sending any twice.")
    lang.say("quartermaster.boss", "Zkouška je v deníku (J). Pořadí příjezdu zachovej a pohlídej, kdy vozík obsadí místo.",
        "The trial is in your journal (J). Preserve arrival order and watch when a cart takes up a place.")
    lang.say("quartermaster.done", "Sklady odbavují vozíky. Na jihu kouří Kovárna paměti. Tam si vyzkoušíš kopie i sdílené seznamy.",
        "The warehouses are dispatching carts. The Memory Forge smokes to the south. There you'll try copies and shared lists.")
    lang.say("dispatcher.idle", "Teď vydávám nejstarší lístky první. Vozíky se přestaly hádat o pořadí.",
        "I serve the oldest tickets first now. The carts have stopped arguing over their places.")
    lang.say("accountant.idle", "Jednu pečeť počítám jednou, i když je v soupisu třikrát.",
        "I count each seal once even when it appears three times in the inventory.")
    lang.say("memsmith.start", "Vítej v Kovárně paměti. Jsem Brok. Nauč se poznat, kdy druhý zápis mění předlohu a kdy pracuješ s kopií.",
        "Welcome to the Memory Forge. I'm Brok. Learn when a second reference changes the original and when you're working with a copy.")
    lang.say("memsmith.ready", "Teď už poznáš sdílenou hodnotu od kopie. U zkoušky připrav nový soupis a ponech předlohu v pořádku.",
        "You can tell a shared value from a copy now. For the trial, prepare a new inventory and leave the original intact.")
    lang.say("memsmith.boss", "Zkouška je v deníku (J). U každé změny zkontroluj, která verze na ni má pamatovat.",
        "The trial is in your journal (J). For each change, check which version should remember it.")
    lang.say("memsmith.done", "Pec chladne a předlohy jsou v pořádku. Na kopci tě čeká Soud výjimek.",
        "The furnace is cooling and the originals are safe. The Court of Exceptions awaits up the hill.")
    lang.say("melter.idle", "Zkušební odlitek má vlastní hodnotu. Na předloze se ryska nezměnila.",
        "The test casting has its own value. The mark on the original stayed put.")
    lang.say("jeweler.idle", "Na nové objednávce opravuji prsten a starý zápis mi zůstane.",
        "I can correct the ring on the new order and still keep the old entry.")
    lang.say("assayer.idle", "Kopie soupisu se dá opravit, aniž bych zasáhl do předlohy.",
        "I can correct the inventory copy without touching the original.")
    lang.say("bailiff.idle", "Když opustím blok using, pomůcka se uklidí i při chybě.",
        "When I leave a using block, the resource is cleaned up even after an error.")
    lang.say("judge.done", "Rozsudek obstál. Za soudem je Dílna nástrojů. Tam ti zkoušky prozradí, co se v kódu rozbilo.",
        "The verdict stands. Beyond the court is the Workshop, where tests reveal what broke in your code.")
    lang.say("toolmaster.start", "Vítej v Dílně nástrojů. Jsem Ida. Když se stroj zasekne, nejdřív najdeme vstup, na němž se chyba dá zopakovat. Zkusíme to?",
        "Welcome to the Workshop. I'm Ida. When a machine jams, we first find an input that reproduces the fault. Shall we try?")
    lang.say("toolmaster.ready", "Umíš závadu najít a připravit zkoušku, která ji odhalí. Teď prověř celý stroj.",
        "You can locate a fault and prepare a test that exposes it. Now check the whole machine.")
    lang.say("toolmaster.boss", "Zkouška je v deníku (J). Zkus hraniční případy a nech správnou verzi projít.",
        "The trial is in your journal (J). Try boundary cases and let the correct version pass.")
    lang.say("toolmaster.done", "Stroj běží a zkoušky ho hlídají. Za dílnou je Akademie C#. Tam skládají přehledy z proudů záznamů.",
        "The machine is running and the tests stand guard. Beyond the workshop, the C# Academy builds reports from sequences of records.")
    lang.say("inspector.idle", "Hraniční hodnoty jsem si zapsal. Příště stejná závada neprojde.",
        "I've recorded the boundary values. The same fault won't get through next time.")
    lang.say("dean.start", "Vítej v Akademii C#. Jsem děkanka Moderna. Dnes si ukážeme, jak rozdělit data do skupin a rozpoznat jejich tvar.",
        "Welcome to the C# Academy. I'm Dean Moderna. Today we'll group data and recognise its shape.")
    lang.say("dean.ready", "Umíš seřadit i seskupit záznamy. Teď tě čeká závěrečný přehled pro akademii.",
        "You can sort and group records. Now prepare the academy's final report.")
    lang.say("lecturer.idle", "Když má kategorie vlastní jméno ve výčtu, student se nesplete v jejím čísle.",
        "When a category has a name in an enum, students needn't remember its number.")
    lang.say("student.idle", "V přehledu se mi konečně potkávají správné dvojice hodnot.",
        "The right pairs of values finally meet in my report.")
    lang.say("grandmaster.start", "Dorazil jsi do síně Mistrů. Rada ti naslouchá. Předložíš jí Mistrovské dílo v C#?",
        "You've reached the Hall of Masters. The Council is listening. Will you present a C# Masterwork?")
    lang.say("grandmaster.ready", "Záznamy už drží tvar a kontrola odhalí špatné vstupy. Teď radě předlož úplný přehled.",
        "The records hold their shape and validation spots bad input. Now present the full report to the Council.")
    lang.say("grandmaster.done", "Rada uznává tvé dílo. Až zvládneš celý Strom Znalostí, získáš titul arcimág C#. Na Tabuli Mistrů tě čekají další výzvy.",
        "The Council recognises your Masterwork. Master the whole Tree of Knowledge to earn the title C# Archmage. The Masters' Board has more challenges.")



def _guide(lang):
    section = lang.guide_section
    section("Quests, map and bosses",
        "Mluv s postavami a v deníku sleduj aktivní úkoly. Vyzkoušej řešení v testech a odevzdej ho. Mapa vede k cílům. Hlavní úkol tě dovede k bossovi a otevře další oblast.",
        "Talk to characters and track active quests in the journal. Test your solution and submit it. The map shows objectives. Follow the main quest to the boss to open the next area.")
    section("Progress and what I know",
        "Ve Stromu Znalostí (K) rozbal oblast a najdi pojmy, které znáš nebo máš rozpracované. Vidíš i aktivní úkoly a podmínky k místní zkoušce.",
        "In the Tree of Knowledge (K), expand a region to see the concepts you've learnt or started. It also shows active quests and requirements for the local trial.")
    section("Language phases",
        "Začínáš s čísly a výrazy. V lese přibudou podmínky, v horách cykly, ve městě metody, v bažině pole a seznamy. Propast učí odkazy a null, citadela třídy a věž LINQ. Jádro přidá výjimky.",
        "You begin with numbers and expressions. The forest adds conditions, the mountains loops, the city methods, and the swamp arrays and lists. The abyss teaches references and null, the citadel classes and the tower LINQ. The Core adds exceptions.")
    section("Regions and bosses",
        "Strom Znalostí (K) ukazuje všech sedmnáct oblastí a jejich výuku. Zvládni hlavní pojmy oblasti a splň úkoly, aby tě boss pustil dál.",
        "The Tree of Knowledge (K) shows all seventeen regions and their lessons. Master a region's main concepts and complete its quests for the boss to let you through.")
    section("Exploration and both acts",
        "Poražené nestvůry po sobě nechávají zkušenosti a výbavu, stačí k nim dojít. V táborech čtyři místní strážci chrání truhlu. V prvním dějství se učíš na kouzlech, ve druhém řešíš celé programy a delší zkoušky v C#.",
        "Walk up to experience and gear dropped by enemies. In camps, four local guards protect a chest. Act One teaches through spells. Act Two adds whole programs and longer C# trials.")
    section("Night regions",
        "Bažina polí a Propast odkazů jsou v noci. Za tmy si tě nestvůry všimnou zblízka. Oheň, blesk nebo světlo tě prozradí na tři sekundy. Led, jed a stín září méně.",
        "The Swamp of Arrays and the Abyss of References are set at night. Monsters see you up close in darkness. Fire, Lightning or Light gives you away for three seconds. Ice, Poison and Shadow glow less.")
    section("Where to find more help",
        "Kodex v deníku vysvětluje pojmy C# na ukázkách. Strom Znalostí sleduje, které už máš procvičené.",
        "The journal's Codex explains C# concepts with examples. The Tree of Knowledge tracks those you have practised.")
    section("Settings and accessibility",
        "V nastavení změň obtížnost, hlasitost, grafiku, kameru a jazyk. Velikost písma editoru a dialogů jde nastavit zvlášť. Zkus také čitelné písmo nebo kontrastní téma.",
        "In Settings you can change difficulty, volume, graphics, camera and language. Set font sizes for code and dialogue separately. You can also try the readable font or the high-contrast theme.")
    section("Codex and Tree of Knowledge",
        "Kodex ukazuje C# na příkladech. Ve Stromu Znalostí (K) jsou neznámé pojmy šedé, seznámené jantarové a zvládnuté zelené. U tématu vidíš, na co navazuje.",
        "The Codex shows C# through examples. In the Tree of Knowledge (K), unknown concepts are grey, familiar ones amber and mastered ones green. Select a concept to see what it builds on.")
    section("The smith and ore",
        "Rudu najdeš v truhlách, za průzkum a opravy. Kovář vylepší nasazenou róbu nebo hůlku o jednu vzácnost. Za každou úroveň zaplatíš dvě rudy. Zkouška chce metodu OnHit, která o čtvrtinu sníží poškození.",
        "Find ore in chests and earn it by exploring or repairing things. The smith upgrades your equipped robe or wand by one rarity. Pay two ore per tier. The coding challenge asks for OnHit to reduce damage by a quarter.")
    section("Level and experience",
        "Zkušenosti získáš z úkolů a nestvůr. Nejvyšší úroveň je 13. Každá vyšší úroveň dá přímý bod vlastnosti, dva body dovedností a víc bodů pro metodu Build.",
        "Earn experience from quests and monsters up to level 13. Each level after the first grants a direct stat point, two skill points and more points for Build.")
    section("Rings",
        "Do dvou slotů můžeš nasadit dva prsteny. Prsten dostává události jako Event.PreciseHit nebo Event.ShieldBlock. Po zachycení zásahu štítem může me.RecoverMana(4) vrátit nejvýš čtyři many za dvě sekundy.",
        "You can equip two rings. A ring receives events such as Event.PreciseHit and Event.ShieldBlock. After your shield catches a hit, me.RecoverMana(4) can refund at most four mana every two seconds.")
    section("How gear code works",
        "Hra volá metodu výbavy při příslušné události. Používáš stejný C# a stejné svitky jako u kouzel. Akce stojí manu. Pokud kód překročí limit kroků, předmět se na tři sekundy přehřeje.",
        "The game calls a gear method on its matching event. It uses the same C# and scrolls as spells. Actions cost mana. Exceeding the step limit overheats gear for three seconds.")
    section("The variables you get",
        "Parametr me je tvůj mág. Róba dostává Damage, kápě a rukavice Spell, amulet také čas dt a prsten událost Event. Proměnné uvnitř metody se vytvoří při každém volání znovu.",
        "The me parameter is your mage. Robes receive Damage, hoods and gloves receive Spell, amulets also receive the time dt and rings receive an Event. Local variables are created afresh on each call.")
    section("What me (Mage) can do",
        "Směr zjistíš z me.Facing(), polohu z me.Pos(). Střílej s me.Shoot(element, smer, sila). Jakmile získáš svitky, můžeš volat třeba me.Heal, me.Shield nebo me.Dash. Volání me.RecoverMana patří do prstenu při Event.ShieldBlock.",
        "Use me.Facing() for direction and me.Pos() for position. Shoot with me.Shoot(element, direction, power). Once unlocked by scrolls, try me.Heal, me.Shield or me.Dash. Call me.RecoverMana from a ring during Event.ShieldBlock.")
    section("Types Damage, Spell, Vec2, Element and Event",
        "Damage má Amount, Element, Critical a Pierce. Spell má Damage, Element, Hit, Target, Speed a Count. Vektor má X a Y. Element a událost se píší s tečkou, třeba Element.Fire a Event.Hit.",
        "Damage has Amount, Element, Critical and Pierce. Spell has Damage, Element, Hit, Target, Speed and Count. A vector has X and Y. Use dots for elements and events, such as Element.Fire and Event.Hit.")
    section("Robe: onHit",
        "Róba při zásahu vrací upravené Damage. Její vzácnost omezuje největší snížení poškození.",
        "On a hit, the robe returns adjusted Damage. Its rarity caps the reduction.",
        code("""
            Damage OnHit(Damage incoming, Mage me) {
                if (incoming.Element == Element.Fire) {
                    incoming.Amount /= 2;
                }
                return incoming;
            }
        """), heading=("Róba a metoda OnHit", "Robe and OnHit"))
    section("Hood: onSpellIncoming", "Kápě vrací upravené kouzlo bosse před zásahem. Platí limit obrany podle vzácnosti.",
        "The hood returns an adjusted boss spell before it hits. Rarity caps the damage reduction.",
        code("""
            Spell OnSpellIncoming(Spell spell, Mage me) {
                if (spell.Damage > 20) spell.Damage -= 6;
                return spell;
            }
        """), heading=("Kápě a metoda OnSpellIncoming", "Hood and OnSpellIncoming"))
    section("Gloves: onCast", "Rukavice při seslání vrátí tvoje kouzlo s upravenou silou. Hra připustí nejvýš dvojnásobek.",
        "When you cast, gloves return your spell with its power adjusted. The game caps power at twice the original.",
        code("""
            Spell OnCast(Spell spell, Mage me) {
                if (me.Mana() > me.MaxMana() / 2) spell.Damage += 3;
                return spell;
            }
        """), heading=("Rukavice a metoda OnCast", "Gloves and OnCast"))
    section("Boots: onDash", "Při úskoku mohou boty vytvořit krátký štít. Akce spotřebuje manu.",
        "Boots can raise a short shield when you dash. The action spends mana.",
        "void OnDash(Mage me) {\n    me.Shield(6, 1.0);\n}", heading=("Boty a metoda OnDash", "Boots and OnDash"))
    section("Amulet: onTick", "Amulet spouští svou metodu čtyřikrát za sekundu. Podmínka může hlídat, kdy má utratit manu.",
        "The amulet runs its method four times a second. A condition can control when to spend mana.",
        code("""
            void OnTick(Mage me, double dt) {
                if (me.Hp() < me.MaxHp() / 3) me.Heal(2);
            }
        """), heading=("Amulet a metoda OnTick", "Amulet and OnTick"))
    section("Ring: onEvent and mana", "Při události Event.ShieldBlock může prsten vrátit až čtyři many jednou za dvě sekundy.",
        "On Event.ShieldBlock a ring can refund up to four mana once every two seconds.",
        code("""
            void OnEvent(Event e, Mage me) {
                if (e == Event.ShieldBlock) me.RecoverMana(4);
            }
        """), heading=("Prsten, OnEvent a mana", "Ring, OnEvent and mana"))
    section("Ring: attack after an event", "Prsten může vystřelit po události. Směr bere z me.Facing().",
        "A ring can shoot after an event. It takes its direction from me.Facing().",
        code("""
            void OnEvent(Event e, Mage me) {
                if (e == Event.EnemyKilled) me.Shoot(Element.Fire, me.Facing(), 4);
                if (e == Event.PreciseHit) me.Shoot(Element.Arcane, me.Facing(), 3);
            }
        """))
    section("Common gear mistakes", "Róba vrací Damage, kápě i rukavice vrací Spell. Akce amuletu bez podmínky vyčerpají manu. Dlouhé cykly přehřívají výbavu. RecoverMana patří do prstenu při ShieldBlock.",
        "Robes return Damage, hoods and gloves return Spell. Unconditional amulet actions drain mana. Long loops overheat gear. Use RecoverMana in a ring on ShieldBlock.")
    section("Write your first shot", "V grimoáru otevři volný slot, napiš metodu Cast a ulož ji. Střela poletí ve směru, kterým se díváš.",
        "Open a free grimoire slot, write Cast and save it. The shot travels in the direction you are facing.",
        _cast("void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 10);\n}"))
    section("Spell types", "Kouzlo bez cyklu je reflex. Cyklus s více střelami může vytvořit rituál, vnořené cykly velký rituál a dostatečně hluboká rekurze prastaré kouzlo.",
        "A spell without a loop is a reflex. A loop with multiple shots can make a ritual, nested loops a grand ritual and sufficiently deep recursion an ancient spell.",
        code("""
            void Cast(Mage me, World world) {
                for (int i = 0; i < 3; i++) {
                    me.Shoot(Element.Fire, me.Facing(), 4);
                }
            }
        """))
    section("Scrolls: what you can call", "Svitky odemykají další volání. Z World.NearestEnemy dostaneš nejbližšího nepřítele nebo null.",
        "Scrolls unlock more calls. World.NearestEnemy gives you the nearest enemy or null.",
        code("""
            void Cast(Mage me, World world) {
                Enemy enemy = world.NearestEnemy();
                if (enemy != null && enemy.Hp() < 20) {
                    me.Shoot(Element.Fire, me.Facing(), 8);
                }
            }
        """))
    section("Action costs", "Střela stojí dvě many plus svou sílu, léčení polovinu vyléčeného a štít polovinu své síly. Úskok stojí pět many, přivolání pomocníka deset. Přičti jednu manu za každých započatých sto kroků. Wait prodlouží dobu obnovení.",
        "A shot costs two mana plus its power, healing half the amount healed and shielding half its strength. A dash costs five mana and summoning ten. Add one mana per started block of a hundred steps. Wait lengthens the cooldown.")
    section("Boss encounters", "Stiskem F zastavíš hru a upravíš zachycené kouzlo, kdekoliv chceš. Kód s chybou ti vybuchne v rukou. U Strážce Typů změníš cíl na strazce. Samotná změna cíle nestačí: pojistka vrací kouzlo na tebe, dokud v kódu neopravíš i chybu z látky oblasti. Odraz ho omráčí na 3,5 sekundy. Dvojitý náboj se odrazí jen při poškození nejvýš 40.",
        "Press F to stop the game and edit a caught spell anywhere you like. Broken code explodes in your hands. Against the Type Guardian, change the target to strazce. Changing the target alone is not enough: a safeguard returns the spell to you until you also fix the mistake from the region's topic. Reflection stuns him for 3.5 seconds. The Twin Charge reflects only at 40 damage or less.")
    section("Unsaved spells and export", "Grimoár si pamatuje rozepsaný kód pro každý slot. Ctrl+S uloží kouzlo do slotu. Vrácení změn obnoví poslední uloženou verzi.",
        "The grimoire keeps drafts for each slot. Ctrl+S stores the spell in its slot. Reverting restores the last saved version.")
    section("Lightning", "Blesk přeskočí mezi blízkými nepřáteli. Každý další zásah je slabší.",
        "Lightning jumps between nearby enemies. Each additional hit is weaker.",
        "me.Shoot(Element.Lightning, me.Facing(), 10);")
    section("Mixing elements", "Zasáhni nepřítele dvěma různými elementy během čtyř sekund. Led a oheň vytvoří páru. Všechny reakce najdeš ve Stromu dovedností (N).",
        "Hit an enemy with two different elements within four seconds. Ice and Fire make Steam. Find all reactions in the Skill Tree (N).",
        "me.Shoot(Element.Ice, me.Facing(), 5);\nme.Shoot(Element.Fire, me.Facing(), 5);")
    section("Weaknesses and area damage", "U platného cíle zjistíš slabinu metodou enemy.Weakness(). Proti skupinám zkus řetězení blesku, explozi ohně nebo plošnou reakci.",
        "For a valid target, use enemy.Weakness(). Against groups try chained Lightning, Fire Explosion or an area reaction.")
    section("A locked element in code", "Pokud použiješ neznámý element, třeba Element.Poison, editor napíše, kde ho odemkneš. Podobně poradí u neznámých svitků, třeba Wait.",
        "If you use a locked element such as Element.Poison, the editor tells you where to unlock it. It also points you to missing scrolls, such as Wait.")
    section("Stats in C++", "Na kartě statistik upravíš metodu Build. Vrátí hodnoty vlastností v objektu Stats. Počet bodů i maxima jednotlivých vlastností hlídá hra.",
        "On the Stats tab, edit Build. It returns the stat values in a Stats object. The game checks the budget and limits for each stat.",
        "Stats Build() {\n    return new Stats { Hp = 1, Speed = 0, Magic = 0, Mana = 0, Regen = 0 };\n}",
        heading=("Statistiky v C#", "Stats in C#"))
    section("Gear with code", "Róba používá OnHit, kápě OnSpellIncoming, rukavice OnCast, boty OnDash, amulet OnTick a prsten OnEvent. Celou hlavičku uvidíš v kódu předmětu.",
        "Robes use OnHit, hoods OnSpellIncoming, gloves OnCast, boots OnDash, amulets OnTick and rings OnEvent. Open the item's code to see its complete signature.",
        code("""
            void OnEvent(Event e, Mage me) {
                if (e == Event.LowHp) me.Heal(5);
            }
        """))
    section("Ring events", "Prsten dostává například Event.LowHp, Event.EnemyKilled, Event.Dash a Event.ShieldBlock. Event.PreciseHit označuje zásah do slabiny nepřítele.",
        "A ring receives events such as Event.LowHp, Event.EnemyKilled, Event.Dash and Event.ShieldBlock. Event.PreciseHit marks a hit on an enemy weakness.")
    section("Familiar (owl)", "Po odemčení svitku zavolej world.Summon(). Hra volá Update čtyřikrát za sekundu po dobu 15 sekund. Slovník state si sova mezi voláními ponechá.",
        "Once the scroll is unlocked, call world.Summon(). The game calls Update four times a second for 15 seconds. The owl keeps its state dictionary between calls.",
        code("""
            void Cast(Mage me, World world) {
                world.Summon();
            }

            void Update(Familiar owl, World world, Dictionary<string, int> state) {
                state.TryGetValue("ticks", out int ticks);
                state["ticks"] = ticks + 1;
            }
        """))
    section("Act 2: a real compiler", "Za bránou píšeš celé C# programy. Console.ReadLine čte řádky vstupu, Console.WriteLine vypisuje odpověď. Hra porovná výpis s očekáváním v testech.",
        "Beyond the gate you write complete C# programs. Console.ReadLine reads lines of input and Console.WriteLine prints the answer. The game compares your output with the tests.",
        "int pocet = int.Parse(Console.ReadLine());\nConsole.WriteLine(pocet * 2);",
        heading=("Programy a konzole", "Programs and console"))
    section("What Act 2 covers", "Ve městě spojíš záznamy s metodami. Ve skladech pracuješ s kolekcemi, v kovárně s kopiemi, u soudu s výjimkami a v dílně s testy. Akademie přidá přehledy a všechny dovednosti spojíš v Mistrovském díle.",
        "In the city you combine records and methods. Work with collections in the warehouses, copies in the forge, exceptions at court and tests in the workshop. The academy adds reports and the Masterwork brings the skills together.")

