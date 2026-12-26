"""Repliky, příručka a Adin úvod pro průchod v JavaScriptu."""
import re

from kit import code


def pair(cs, en):
    return {"cs": cs, "en": en}


REPLIKY = {
    "elder.ready": ("Výborně! Teď jsi připraven. Strážce Typů hlídá pevnost na severu a jeho štít tlumí zásahy. Zachyť jeho kouzlo (F) a změň target: t na target: strazce. Odraz ho omráčí a pak udeříš naplno.",
                    "Excellent! You're ready. The Type Guardian holds the northern fortress and its shield softens your hits. Catch its spell (F) and change target: t to target: strazce. The reflection stuns it, then strike at full power."),
    "librarian.ready": ("Jsi připraven. Archivář sídlí ve Velké knihovně na severu. Jeho kouzla jsou funkce. Zachyť je (F) a změň argument nebo to, co funkce vrací.",
                        "You're ready. The Archivist dwells in the Great Library to the north. Its spells are functions. Catch them (F) and change an argument or what a function returns."),
    "witch.help": ("Ukážu ti pole a řetězce. Pak pomoz rybáři, obchodníkovi, runaři a převozníkovi. Úkoly máš v deníku (J).",
                   "I'll show you arrays and strings. Then help the fisher, trader, runesmith and ferryman. Your tasks are in the journal (J)."),
    "witch.ready": ("Jsi připraven. Hydra číhá v tůni na severu. Její kouzla procházejí pole. Zachyť je (F) a zmenši počet čtených prvků nebo zkrať řetězec.",
                    "You're ready. The Hydra lurks in the northern pool. Its spells walk through arrays. Catch them (F) and read fewer entries or shorten the string."),
    "witch.boss": ("Tůň je na severu. Každý průchod polem přidá Hydře sílu. Zkus jí jich pár ubrat.",
                   "The pool is to the north. Each pass through the array adds to the Hydra's strength. Try taking a few away."),
    "witch.done": ("Hydra je pryč a bažina dýchá. Na jihu se otevírá Propast Odkazů. Tam uvidíš, kdy dvě jména mluví o stejné věci.",
                   "The Hydra is gone and the swamp breathes. The Abyss of References opens to the south. There you'll see when two names mean the same thing."),
    "warden.start": ("Stůj na kraji, poutníku. Jsem Vesna a hlídám Propast Odkazů. Dole žije Stín, který mění věci, o kterých si myslíš, že jsou jen tvoje.",
                     "Stay by the edge, traveller. I'm Vesna, guardian of the Abyss of References. Below lives a Shadow that changes things you thought were only yours."),
    "warden.help": ("Ukážu ti dvě jména pro jedno pole. Pak pomoz kartografovi, lampáři, kovářce a sběrateli. Úkoly máš v deníku (J).",
                    "I'll show you two names for one array. Then help the cartographer, lamp keeper, smith and collector. Your tasks are in the journal (J)."),
    "warden.ready": ("Jsi připraven. Síň Stínu je na dně, na jihu. Jeho kouzla sdílejí pole a objekty. Zachyť je (F) a pohlídej, co které jméno opravdu drží.",
                     "You're ready. The Shadow's Hall is at the bottom, to the south. Its spells share arrays and objects. Catch them (F) and watch what each name really holds."),
    "warden.boss": ("Síň je na jihu, po lávce dolů. Sleduj, ze které položky kouzlo bere sílu.",
                    "The hall is south, down the footbridge. Watch which entry the spell takes its power from."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Objektů, kde se učí stavět objekty a třídy.",
                    "The Shadow has vanished. Beyond the abyss stands the Citadel of Objects, where objects and classes are built."),
    "forger.idle": ("Kopie ingotu je nový ingot. Druhé jméno pro tentýž ne.",
                    "A copy of an ingot is a new ingot. A second name for the same one isn't."),
    "collector.idle": ("Na mapě jsou dvě šipky a jedna bedna. Kdo do ní sáhne, toho změnu uvidí oba.",
                       "Two arrows on the map, one chest. Whoever reaches in, both of them see the change."),
    "castellan.start": ("Vítej v Citadele Objektů. Jsem Ilsa, kastelánka. Každý tady staví své objekty a v trůnním sále čeká Rytíř Dědičnosti. Naučíš se stavět třídy?",
                        "Welcome to the Citadel of Objects. I'm Ilsa, the castellan. Everyone here builds objects, and the Knight of Inheritance waits in the throne room. Will you learn to build classes?"),
    "castellan.ready": ("Jsi připraven. Trůnní sál je v donjonu na severu. Zachyť rytířovo kouzlo (F) a změň údaj objektu nebo klíč, podle kterého vybírá zbraň.",
                        "You're ready. The throne room is in the northern keep. Catch the knight's spell (F) and change an object's value or the key it uses to pick a weapon."),
    "castellan.boss": ("Trůnní sál je v donjonu na severu. Metodu vybírá objekt, na kterém ji voláš, ne to, jak si ho pojmenoval.",
                       "The throne room is in the northern keep. The object you call it on picks the method, not the name you gave it."),
    "castellan.done": ("Rytíř padl a turnaj je tvůj. Na obzoru se tyčí Věž Funkcí. Tam se s funkcemi zachází jako s hodnotami.",
                       "The knight has fallen and the tournament is yours. The Tower of Functions rises on the horizon. There functions are handled like values."),
    "archmage.start": ("Vítej ve Věži Funkcí. Jsem Tobiáš. Na vrcholu sídlí Generický Mág, jehož kouzla si berou jiné funkce jako hodnoty. Naučíš se to taky?",
                       "Welcome to the Tower of Functions. I'm Tobiáš. A Generic Mage lives at the top, and its spells take other functions as values. Will you learn that too?"),
    "archmage.help": ("Ukážu ti map, filter a šipkové funkce. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni. Úkoly máš v deníku (J).",
                      "I'll show you map, filter and arrow functions. Then help the apprentice, sorceress, golem smith and prophet. Your tasks are in the journal (J)."),
    "archmage.ready": ("Jsi připraven. Schody na vrchol jsou na severu. Jeho kouzla skládají funkce. Zachyť je (F) a změň, co funkci předávají.",
                       "You're ready. The stairs to the top are north. Its spells combine functions. Catch them (F) and change what they pass in."),
    "archmage.boss": ("Vrchol je na severu. Pamatuj, že funkce vidí proměnnou takovou, jaká je ve chvíli volání.",
                      "The peak is north. Remember that a function sees a variable as it is at the moment of the call."),
    "archmage.done": ("Mág padl a Věž je volná. Teď zbývá jen Jádro, kde se učí, co dělat s chybami.",
                      "The mage has fallen and the Tower is free. Only the Core remains, where you learn what to do with errors."),
    "apprentice.idle": ("Stejnou funkci použiju na čísla i na hole. Stačí jí dát jinou pomocnou.",
                        "I use one function on numbers and staffs alike. I just hand it a different helper."),
    "enchanter.idle": ("Změnil jsem porovnávací funkci a nejsilnější kouzlo je první.",
                       "I changed the comparison function and the strongest spell comes first."),
    "keeper.not_ready": ("Jádro ti děkuje. Ale Undefined Behavior tě pohltí, dokud neovládneš: {missing}. Strom Znalostí (K) ti poradí.",
                         "The Core thanks you. But Undefined Behavior will swallow you until you master: {missing}. The Tree of Knowledge (K) will help."),
    "keeper.ready": ("Jsi připraven. Jádro je na jihu za předsíní. Zachyť kouzlo (F) a změň vstup, který kouzlo nedokáže snést.",
                     "You're ready. The Core is south beyond the antechamber. Catch a spell (F) and change the input it can't take."),
    "keeper.done": ("Undefined Behavior je spoután a 1. dějství je u konce. Za Bránou Programů tě čekají celé programy, které čtou vstup a vypisují výsledek.",
                    "Undefined Behavior is bound and Act 1 is over. Beyond the Program Gate await whole programs that read input and print results."),
    "gatekeeper.start": ("Stůj, kouzelníku. Za touto branou už píšeš celé programy. Řádky vstupu čtou herní funkcí readline() a výsledky vypisují přes console.log. Začni v kovárně.",
                         "Halt, mage. Beyond this gate you write whole programs. They read input lines with the game's readline() function and print results with console.log. Start at the forge."),
    "gatekeeper.ready": ("Umíš číst vstup, převést ho na čísla a rozumíš chybám. Teď zkouška: program, který čte příkazy a počítá váhu u brány.",
                         "You can read input, turn it into numbers and understand errors. Now the trial: a program that reads commands and tracks the weight at the gate."),
    "gatekeeper.waiting": ("Kovář, tlumočnice, spojovač a kurýr tě čekají. Podívej se do deníku (J).",
                           "The smith, interpreter, linker and courier are waiting. Check your journal (J)."),
    "gatekeeper.boss": ("Zkouška čeká v deníku (J). Mysli i na prázdný první řádek a na neplatný příkaz.",
                        "The trial is in your journal (J). Think about an empty first line and an invalid command."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Rozkladu, kde se z polí a objektů vytahují jen ty kusy, které potřebuješ.",
                        "The gate is open. Beyond it lies the City of Destructuring, where you pull just the pieces you need from arrays and objects."),
    "forgemaster.idle": ("Výheň hoří a řetěz z dvou kusů už drží. Čísla ze vstupu si nejdřív převedu.",
                         "The forge burns and the two-piece chain holds. I convert the numbers from input first."),
    "translator.idle": ("Každou zprávu rozdělím poctivě, i když má mezi slovy dvě mezery.",
                        "I split every message honestly, even with two spaces between words."),
    "linker.idle": ("Kurýrní trasa sedí a směnárna vrací správně na drobné.",
                    "The courier route adds up and the exchange gives correct change."),
    "courier.idle": ("Štítky jsou vypsané a soupis nákladu nemá prázdné položky.",
                     "The labels are written and the cargo list has no empty entries."),
    "mayor.start": ("Vítej v Městě Rozkladu! Jsem starostka Ota. Všechno tu chodí v balíčcích: pole a objekty. Pomůžeš nám je rozbalit?",
                    "Welcome to the City of Destructuring! I'm Mayor Ota. Everything here travels in bundles: arrays and objects. Will you help us unpack them?"),
    "mayor.ready": ("Umíš rozbalit dvojice, objekty i zbytek seznamu. Teď zkouška: přehled z městské knihy.",
                    "You can unpack pairs, objects and the rest of a list. Now the trial: an overview from the town ledger."),
    "mayor.boss": ("Zkouška čeká v deníku (J). Nezapomeň na prázdnou knihu a na průměr jako hranici.",
                   "The trial is in your journal (J). Don't forget an empty book and the average as a boundary."),
    "mayor.done": ("Město má svou knihu v pořádku. Na východě začínají Sklady Map a Množin, kde se hledá rychle.",
                   "The city's book is in order. The Warehouses of Maps and Sets begin to the east, where finding things is fast."),
    "notary.idle": ("Listina má vítěze na prvním místě a zbytek spočítaný.",
                    "The charter names the winner first and counts the rest."),
    "watchman.idle": ("Teď se hlásí jménem. undefined už u brány neslouží.",
                      "The watch reports by name now. undefined no longer serves at the gate."),
    "bridgekeeper.idle": ("Úpravy plánu přepsaly staré údaje a nové přibyly.",
                          "The plan changes replaced the old values and added new ones."),
    "surveyor.idle": ("Parcely jsou změřené a nejdelší hranice má jméno.",
                      "The plots are measured and the longest border has a name."),
    "quartermaster.start": ("Jsem Mira, správkyně Skladů Map a Množin. Ukážu ti, jak počítat a hledat bez zbytečných průchodů. Jdeš do toho?",
                            "I'm Mira, keeper of the Warehouses of Maps and Sets. I'll show you how to count and search without needless loops. Ready?"),
    "quartermaster.ready": ("Víš, kdy stačí pole a kdy chceš Map nebo Set. Teď zkouška: kniha skladu s příjmy a výdeji.",
                            "You know when an array is enough and when you want a Map or a Set. Now the trial: a warehouse book of arrivals and issues."),
    "quartermaster.boss": ("Zkouška čeká v deníku (J). Výdej, na který není dost kusů, sklad nezmění.",
                           "The trial is in your journal (J). An issue without enough stock leaves the warehouse unchanged."),
    "quartermaster.done": ("Sklady jsou rychlé jako nikdy. Na jihu dýmá Kovárna Kopií, kde se učí, kdy vzniká nová hodnota.",
                           "The warehouses have never been faster. The Forge of Copies smokes to the south, where you learn when a new value is made."),
    "clerk.idle": ("Poličky už nejsou prázdné. Mapa se čte přes get.",
                   "The shelves aren't empty any more. A map is read with get."),
    "dispatcher.idle": ("Vím, kdo přišel podruhé a která police je nejcennější.",
                        "I know who came twice and which shelf is the most valuable."),
    "accountant.idle": ("Zásoby sedí. Položka na nule z knih mizí.",
                        "Stock adds up. An entry at zero leaves the books."),
    "memsmith.start": ("Vítej v Kovárně Kopií. Jsem Brok. Tady se učí, kdy měníš předlohu a kdy jen její kopii. Naučíš se to?",
                       "Welcome to the Forge of Copies. I'm Brok. Here you learn when you change the original and when only a copy. Will you learn?"),
    "memsmith.ready": ("Umíš kopírovat do potřebné hloubky a schovat stav do funkce. Teď zkouška: dílna, kde jde vrátit krok.",
                       "You can copy as deep as needed and hide state inside a function. Now the trial: a workshop where you can undo a step."),
    "memsmith.boss": ("Zkouška čeká v deníku (J). Uložený stav se nesmí měnit s tím nynějším.",
                      "The trial is in your journal (J). A saved state must not change along with the current one."),
    "memsmith.done": ("Výheň chladne a předlohy jsou celé. Na kopci nad kovárnou zasedá Soud Poctivých Vstupů.",
                      "The forge is cooling and the originals are intact. Up the hill sits the Court of Honest Input."),
    "melter.idle": ("Pec si pamatuje, kolik v ní je. Zvenku se na to nesáhne.",
                    "The furnace remembers what's inside. Nobody can touch it from outside."),
    "jeweler.idle": ("Nový recept má novou přísadu a starý zůstal, jak byl.",
                     "The new recipe has its new ingredient and the old one stayed as it was."),
    "assayer.idle": ("Zkušební odlitek se změnil a původní forma ne.",
                     "The test casting changed and the original mould didn't."),
    "judge.start": ("Ticho v soudní síni. Jsem soudkyně Lex. Tady se rozhoduje, co program udělá se špatným vstupem. Chceš se to naučit?",
                    "Silence in court. I'm Judge Lex. Here we decide what a program does with bad input. Do you want to learn?"),
    "judge.ready": ("Umíš vstup ověřit, chybu vyhodit i uklidit po ní. Teď zkouška: kniha dluhů plná lidských chyb.",
                    "You can check input, throw an error and clean up after it. Now the trial: a debt book full of human mistakes."),
    "judge.done": ("Rozsudek: tvůj program obstál. Za soudem je Dílna Nástrojů, kde se chyby hledají a zkoušky píšou.",
                   "Verdict: your program stands. Beyond the court is the Tool Workshop, where you hunt bugs and write tests."),
    "advocate.idle": ("Špatný řádek teď vrací jasnou chybu, ne záhadné číslo.",
                      "A bad line now returns a clear error, not a mystery number."),
    "recorder.idle": ("Zamítnutá žaloba má svůj vlastní druh chyby.",
                      "A rejected complaint has its own kind of error."),
    "bailiff.idle": ("Spisy se zavírají i po odročení. Na to je finally.",
                     "Files close even after an adjournment. That's what finally is for."),
    "toolmaster.start": ("Vítej v Dílně Nástrojů. Jsem Ida. Stroje se tu nespravují kladivem, ale čtením chyb a zkouškami. Kdo to umí, nehádá. Začneme?",
                         "Welcome to the Tool Workshop. I'm Ida. Machines aren't fixed with hammers here but by reading errors and writing tests. Those who can don't guess. Shall we?"),
    "toolmaster.ready": ("Umíš závadu najít a napsat zkoušky, které ji odhalí. Teď zkouška: stroj na medián a jeho zkoušky.",
                         "You can find a fault and write tests that expose it. Now the trial: a median machine and its tests."),
    "toolmaster.boss": ("Stroj čeká v deníku (J). Zkus sudý počet, prázdné pole a neseřazený vstup.",
                        "The machine is in your journal (J). Try an even count, an empty array and unsorted input."),
    "toolmaster.done": ("Stroj běží a zkoušky ho hlídají. Za dílnou je Akademie JavaScriptu, kde se skládá víc nástrojů dohromady.",
                        "The machine runs and the tests stand guard. Beyond the workshop is the JavaScript Academy, where tools are combined."),
    "mechanic.idle": ("Dílna už nespadne, když všechno stojí. Balicí stroj má zkoušky.",
                      "The workshop no longer crashes when everything is off. The packing machine has tests."),
    "inspector.idle": ("Hodiny přetáčejí přes půlnoc správně a měřič nepadá.",
                       "The clock rolls past midnight correctly and the gauge no longer crashes."),
    "tester.idle": ("Tvoje zkoušky chytí i chybu, kterou ještě nikdo neudělal.",
                    "Your tests would catch a mistake nobody has made yet."),
    "dean.start": ("Vítej v Akademii JavaScriptu. Jsem děkanka Moderna. Tady se z malých funkcí skládají celé nástroje. Chceš se přidat?",
                   "Welcome to the JavaScript Academy. I'm Dean Moderna. Here small functions are composed into whole tools. Will you join?"),
    "dean.ready": ("Píšeš čitelný JavaScript. Zkouška: výroční zpráva o fakultách.",
                   "You write readable JavaScript. The trial: an annual report on the faculties."),
    "dean.boss": ("Zkouška čeká v deníku (J). Zkontroluj prázdný seznam studentů a studenta bez zkoušek.",
                  "The trial is in your journal (J). Check an empty student list and a student with no exams."),
    "lecturer.idle": ("Jeden pomocník na seskupování nahradil tři skoro stejné.",
                      "One grouping helper has replaced three near-identical ones."),
    "student.idle": ("Jedna funkce najde vítěze v čemkoli. Stačí jí říct, kdo koho předčí.",
                     "One function finds a winner in anything. Just tell it who beats whom."),
    "examiner.idle": ("Arch je vyplněný do poslední známky.",
                      "The sheet is filled in down to the last mark."),
    "grandmaster.start": ("Došel jsi až do Síně Mistrů. Rada tě vyslechne, ale titul Arcimág JavaScriptu se nedává za slova. Předložíš Mistrovské dílo?",
                          "You have reached the Hall of Masters. The Council will hear you, but the title JavaScript Archmage isn't given for words. Will you present a Masterwork?"),
    "grandmaster.ready": ("Seznam i hlasování máš. Teď je spoj v program, který čte příkazy a vede knihu Rady.",
                          "You have the register and the voting. Now join them into a program that reads commands and keeps the Council's book."),
    "grandmaster.boss": ("Kniha čeká v deníku (J). Ověř opakované hlasování a neznámý příkaz.",
                         "The book is in your journal (J). Check a repeated vote and an unknown command."),
    "grandmaster.done": ("Rada uznává tvé Mistrovské dílo. Zvládni celý Strom Znalostí a ponese tvé jméno titul Arcimág JavaScriptu. Tabule Mistrů už nabízí nové výzvy.",
                         "The Council accepts your Masterwork. Master the whole Tree of Knowledge and your name will carry the title JavaScript Archmage. The Masters' Board has new challenges."),
    "artisan.idle": ("Hlasování s váhami drží. Zbytek díla je tvůj.",
                     "Weighted voting holds up. The rest of the work is yours."),
}


def preved_cast(source):
    """Úvodní kouzla z C++ do JavaScriptu: hlavička, let místo int, Element.FIRE."""
    source = source.replace("void cast(Mage& me, World& world) {", "function cast(me, world) {")
    source = re.sub(r"\bint (?=\w+\s*=)", "let ", source)
    return re.sub(r"Element::(\[\[)?([A-Za-z]+)", lambda m: "Element." + (m[1] or "") + m[2].upper(), source)


def uvod(data):
    data["final_spell"]["code"] = preved_cast(data["final_spell"]["code"])
    for s in data["steps"]:
        if "spell" in s:
            s["spell"]["code"] = preved_cast(s["spell"]["code"])
        if "template" in s:
            s["template"] = preved_cast(s["template"])
        if "show" in s:
            s["show"] = {lang: preved_cast(value) for lang, value in s["show"].items()}
        match s["id"]:
            case "element":
                s["ada"] = pair("Slova v kouzle mají význam. Přepiš FIRE na ICE. Po napsání Element. ti editor nabídne všechny elementy (Ctrl+Mezerník).",
                                "Words have meaning. Change FIRE to ICE. After Element. the editor offers all elements (Ctrl+Space).")
                s["goal"] = pair("Sešli ledovou střelu (Element.ICE).", "Cast an ice bolt (Element.ICE).")
                s["help"] = pair("Najeď myší na FIRE, uvidíš, co znamená. Přepiš ho na ICE, ulož a sešli.",
                                 "Hover over FIRE to see what it means. Replace it with ICE, save and cast.")
                s["solution"]["holes"] = ["ICE"]
            case "first_error":
                s["template"] = "function cast(me, world) {\n    me.shoot(Element.ICE, me.facing(), 10[[)]];\n}\n"
                s["ada"] = pair("Teď něco rozbij naschvál. Smaž poslední závorku ) před středníkem a podívej se, co ti editor řekne. Nic se nestane, slibuju.",
                                "Now break something on purpose. Delete the last ) before the semicolon and see what the editor says. Nothing bad will happen, I promise.")
                s["goal"] = pair("Smaž závorku, přečti si chybu a pak ji zase dopiš.", "Delete the parenthesis, read the error, then add it back.")
                s["on_error"] = pair("Vidíš? Editor ukáže, kde chyba je. Každá otevřená závorka potřebuje svou zavírací. Teď ji zase dopiš.",
                                     "See? The editor shows where the error is. Every opening parenthesis needs a closing one. Now add it back.")
                s["help"] = pair("Závorka je ve zlatém okénku. Smaž ji (Backspace), počkej na hlášku a napiš ) zpátky.",
                                 "The parenthesis is in the golden box. Delete it (Backspace), wait for the message and type ) again.")
                s["trigger"]["code"] = "bracket"
                s["solution"]["holes_sequence"] = [[""], [")"]]
            case "predict":
                for option in s["predict"]["options"]:
                    if option["code"]:
                        option["code"] = "function cast(me, world) {\n    %s\n}" % preved_cast(option["code"])
            case "boxes":
                s["ada"] = pair("V mé dílně jsou krabičky se štítky. V kódu je to proměnná: let sila = 5; je krabička „sila“ s číslem 5. Napiš do shoot místo čísla 10 jméno krabičky.",
                                "My workshop is full of labelled boxes. In code that's a variable: let sila = 5; is a box 'sila' holding 5. In shoot, write the box name instead of 10.")
                s["trigger"]["code_regex"] = r"shoot\([^\n]*\bsila\b"
            case "own_line":
                s["ada"] = pair("Teď to napíšeš sám, od nuly. Do prázdného okénka napiš výstřel. Začni „me.“ a editor ti nabídne, co kouzelník umí.",
                                "Now write it yourself, from scratch. In the empty box type a shot. Start with 'me.' and the editor will offer what a mage can do.")
                s["goal"] = pair("Napiš řádek me.shoot(…); tak, aby kód prošel kontrolou.", "Write a me.shoot(…); line that passes the check.")
                s["help"] = pair("Napiš me. a vyber shoot. Doplň element, směr me.facing() a sílu. Na konec dej středník.",
                                 "Type me. and choose shoot. Add an element, the direction me.facing() and the power. Finish with a semicolon.")
                s["trigger"]["code_regex"] = r"me\.shoot\(.+\)"
                s["solution"]["holes"] = [preved_cast(x) for x in s["solution"]["holes"]]
            case "parsons":
                s["parsons"]["lines"] = [preved_cast(x) for x in s["parsons"]["lines"]]
                s["parsons"]["distractors"] = ["sila = 6;", "me.shoot(Element.ice, me.facing(), sila);"]
                s["help"] = pair("Funkce začíná řádkem function cast(…) { a končí }. Krabička musí vzniknout dřív, než ji použiješ. Jeden falešný řádek zapomněl let, druhý píše element malými písmeny.",
                                 "The function starts with function cast(…) { and ends with }. A box must exist before you use it. One fake line forgot let, the other writes the element in lowercase.")
                s["show"] = pair("function cast(…) {  →  let sila = 6;  →  me.shoot(…, sila);  →  }",
                                 "header → let sila = 6; → me.shoot(…, sila); → }")
                s["done"] = pair("Svitek je celý. Tohle je stavba funkce: hlavička, tělo ve složených závorkách a příkazy.",
                                 "The scroll is whole. This is how a function is built: header, body in braces and statements.")
            case "hack":
                s["help"] = pair("Kouzlo zraní podle damage. Kolik poškození tě nezraní?", "The spell hurts by its damage. How much damage won't hurt you?")
                s["show"] = pair("Na označeném řádku změň damage = 10 na damage = 0.", "On the marked line change damage = 10 to damage = 0.")
                s["solution"]["hack_replace"] = ["const damage = 10;", "const damage = 0;"]
            case "build":
                s["ada"] = pair("U Oltáře Sebe rozděl prvních 10 bodů. Funkce build() vrací objekt, kde má každá vlastnost svůj počet bodů.",
                                "At the Altar of Self split your first 10 points. build() returns an object with a number of points for each stat.")
                s["help"] = pair("Oltář svítí fialově vpravo od věže. Změň čísla u hp, speed a dalších vlastností a klikni „Vtělit build“.",
                                 "The altar glows purple east of the tower. Change the numbers for hp, speed and the other stats, then apply the build.")
    data["skip_test"] = [
        {"q": pair("Co udělá řádek  let sila = 5; ?", "What does  let sila = 5;  do?"),
         "options": [pair("Vytvoří proměnnou sila s hodnotou 5", "Creates a variable sila holding 5"),
                     pair("Porovná sila s číslem 5", "Compares sila with 5"),
                     pair("Vypíše číslo 5", "Prints 5")], "correct": 0},
        {"q": pair("Kolik v JavaScriptu vrátí  7 / 2 ?", "What does  7 / 2  give in JavaScript?"),
         "options": ["3.5", "3", "4"], "correct": 0},
        {"q": pair("Co se stane, když do proměnné založené přes const přiřadíš znovu?", "What happens if you assign again to a const variable?"),
         "options": [pair("Hodnota se přepíše", "The value is replaced"),
                     pair("Program skončí chybou", "The program stops with an error"),
                     pair("Vznikne druhá proměnná", "A second variable is created")], "correct": 1},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division", "modulo"],
                            "concepts": ["variables", "integer_division", "modulo"]}
    return data


# anglický nadpis v guidebook.json -> (cs, en[, kód[, (nadpis cs, nadpis en)]])
PRIRUCKA = {
    "Quests, map and bosses": ("Mluv s postavami a v deníku sleduj aktivní úkoly. Vyřeš zadaný kód, spusť testy a řešení odevzdej. Mapa vede k cílům aktivních úkolů. Hlavní úkol tě dovede k bossovi a postup odemyká další oblasti a možnosti JavaScriptu.",
                               "Talk to characters and track active quests in the journal. Solve the coding task, run the tests and submit it. The map guides you to objectives. The main quest leads to the boss and unlocks more areas and JavaScript features."),
    "Language phases": ("Fáze 1: proměnné a výpočty. Fáze 2: podmínky. Fáze 3: cykly. Fáze 4: vlastní funkce a uzávěry. Fáze 5: řetězce a pole. Fáze 6: sdílené hodnoty, undefined a null. Fáze 7: objekty a třídy. Fáze 8: funkce jako hodnoty a metody polí. Fázi zvýší porážka bosse regionu 1 až 7. Když použiješ něco, co ještě neznáš, kód se nespustí a editor napíše, kde se to naučíš. Od Brány Programů píšeš celé programy.",
                        "Phase 1: variables and arithmetic. Phase 2: conditions. Phase 3: loops. Phase 4: your own functions and closures. Phase 5: strings and arrays. Phase 6: shared values, undefined and null. Phase 7: objects and classes. Phase 8: functions as values and array methods. Beating the boss of regions 1 to 7 raises the phase. Using something you haven't learned stops the code and the editor tells you where to learn it. From the Program Gate on you write whole programs."),
    "Regions and bosses": ("1. dějství: Vesnice Proměnných (Strážce Typů), Les Podmínek (Dvouhlavý Vlk), Smyčkové hory (Lavinový Golem), Město Funkcí (Archivář), Bažina Polí (Hydra), Propast Odkazů (Stín Dangling), Citadela Objektů (Rytíř Dědičnosti), Věž Funkcí (Generický Mág) a Jádro (Undefined Behavior). 2. dějství: Brána Programů, Město Rozkladu, Sklady Map a Množin, Kovárna Kopií, Soud Poctivých Vstupů, Dílna Nástrojů, Akademie JavaScriptu a Finále 2: Evidence Rady. Boss tě pustí dál, až jsi seznámený s hlavními pojmy regionu. Co chybí, ukáže Postup.",
                           "Act 1: Village of Variables (Type Guardian), Forest of Conditions (Two-headed Wolf), Loop Mountains (Avalanche Golem), City of Functions (Archivist), Swamp of Arrays (Hydra), Abyss of References (Shadow Dangling), Citadel of Objects (Knight of Inheritance), Tower of Functions (Generic Mage) and the Core (Undefined Behavior). Act 2: Program Gate, City of Destructuring, Warehouses of Maps and Sets, Forge of Copies, Court of Honest Input, Tool Workshop, JavaScript Academy and Finale 2: Council Register. A boss lets you through once you know the region's main concepts. The Progress tab shows what is missing."),
    "Exploration and both acts": ("Přibliž se ke zkušenostem a výstroji po poražených nestvůrách. Ve venkovních oblastech hledej opevněné tábory. Čtyři místní strážci mají vlastní slabiny a hlídají truhlu. V prvním dějství se učíš na kouzlech a úlohách. Druhé přidává celé programy, které čtou vstup a vypisují výsledek.",
                                  "Walk up to experience and gear dropped by enemies. Look for fortified camps outdoors. Four local guards have their own weaknesses and protect a chest. Act One teaches through spells and tasks. Act Two adds whole programs that read input and print results."),
    "Night regions": ("V Bažině Polí a Propasti Odkazů je noc. Terén osvětluje měsíc a podél některých cest svítí pochodně. Tma tě skrývá: nestvůry tě zahlédnou až zblízka. Kouzlo s Ohněm, Bleskem nebo Světlem tě ale na 3 sekundy prozradí a uvidí tě z dálky. Led, Jed nebo Stín svítí méně.",
                      "The Array Swamp and the Abyss of References are set at night. Moonlight lights the terrain and torches mark some paths. Darkness hides you: monsters only notice you up close. A Fire, Lightning or Light spell gives you away for 3 seconds and they see you from afar. Ice, Poison or Shadow glow less."),
    "Where to find more help": ("V deníku najdeš Kodex s odemčenými vysvětleními pojmů JavaScriptu. Strom Znalostí ukazuje, které pojmy už máš procvičené.",
                                "The journal's Codex contains unlocked explanations of JavaScript concepts. The Knowledge Tree tracks the concepts you have practised."),
    "Settings and accessibility": ("V pauze v Nastavení najdeš obtížnost, hlasitost hudby a zvuků, celou obrazovku, VSync, kvalitu grafiky (Výkon, Vyvážená, Vysoká), vzdálenost a výšku kamery, jazyk a velikost písma editoru, kódu v grimoáru a textu dialogů od 12 do 80 px. Dialogy mohou běžet okamžitě nebo postupně. Pomoct může čitelné písmo, syntaxe pro barvoslepé a kontrastní téma. JavaScript běží přímo ve hře.",
                                   "Pause and open Settings for difficulty, music and sound volume, fullscreen, VSync, graphics quality (Performance, Balanced, High), camera distance and height, language and font size of the editor, grimoire code and dialogue text from 12 to 80 px. Dialogue can appear instantly or gradually. The readable font, colourblind syntax and high-contrast theme can help. JavaScript runs inside the game."),
    "Kinds of tasks": ("Kódový úkol: doplň funkci, spusť testy, odevzdej. Skládačka: seřaď řádky kódu. Ukázka: spusť hotový kód a sleduj, co dělá. Úprava: změň kousek hotového kódu. Předpověz: řekni, co program vypíše. Program: čti vstup přes readline() a vypiš výsledek přes console.log. Hack: přepiš zachycené kouzlo. Boj a rozhovor: dojdi, poraz nebo promluv.",
                       "Code task: complete a function, run the tests, submit. Parsons: put code lines in order. Demo: run finished code and watch. Modify: change part of finished code. Predict: say what a program prints. Program: read input with readline() and print the result with console.log. Hack: rewrite a captured spell. Combat and talk: go, defeat or speak."),
    "Codex and Tree of Knowledge": ("Kodex v deníku má vysvětlení pojmů JavaScriptu s příklady. Nové záznamy se odemykají úkoly. Strom Znalostí (K) ukazuje pojmy po regionech: šedý neznámý, jantarový seznámen, zelený zvládnutý. Pojem je zvládnutý po 3 úlohách bez třetí nápovědy. Kliknutím na pojem uvidíš, na co navazuje, a otevřeš Kodex. Celý zvládnutý strom dá titul Arcimág JavaScriptu.",
                                   "The journal's Codex explains JavaScript concepts with examples; tasks unlock new entries. The Tree of Knowledge (K) shows concepts by region: grey unknown, amber familiar, green mastered. A concept is mastered after 3 tasks without the third hint. Click a concept to see what it builds on and open the Codex. Mastering the whole tree earns the title JavaScript Archmage."),
    "Level and experience": ("XP dostáváš za úkoly a nestvůry. Na úroveň 2 potřebuješ 100 XP, pak 150, 225, 340 a dál víc, nejvyšší je úroveň 13. Každá úroveň dá přímý bod do statistik, 2 body dovedností a víc bodů pro build().",
                             "You gain XP from tasks and monsters. Level 2 needs 100 XP, then 150, 225, 340 and more; the cap is level 13. Each level gives a direct stat point, 2 skill points and more points for build()."),
    "Rings": ("Máš dva sloty. Každý prsten dostává události jako zásah, zabití nestvůry, úskok nebo přesný zásah do slabiny nepřítele (Event.PRECISE_HIT). Podmínkou si vyber, na kterou odpoví. Při Event.SHIELD_BLOCK můžeš zavolat me.recoverMana(4). Hra vrátí nejvýš 4 many jednou za 2 s.",
              "You have two slots. Each ring receives events such as a hit, a kill, a dash or a precise hit on a weakness (Event.PRECISE_HIT). Use a condition to choose which to answer. On Event.SHIELD_BLOCK you can call me.recoverMana(4). The game refunds at most 4 mana every 2 seconds."),
    "How gear code works": ("Každý programovatelný kus výbavy má jednu funkci, kterou hra zavolá sama: róba při zásahu, kápě před zásahem kouzlem bosse, rukavice při seslání, boty při úskoku, amulet čtyřikrát za sekundu a prsten při každé události. Píšeš v ní stejný JavaScript jako v kouzlech, se stejnou fází jazyka a stejnými svitky. Akce ve výbavě (střela, léčení, štít) stojí manu stejně jako v kouzlech. Když na ně many nemáš, neprovedou se. Kód s víc kroky, než předmět dovolí, se přehřeje a 3 sekundy nefunguje.",
                            "Each programmable gear piece has one function the game calls on its own: the robe on a hit, the hood before a boss spell, the gloves on cast, the boots on dash, the amulet four times a second and the ring on every event. You write the same JavaScript as in spells, with the same language phase and scrolls. Actions cost mana as they do in spells. Without mana they don't happen. Code taking more steps than the item allows overheats it for 3 seconds."),
    "The variables you get": ("Funkce výbavy dostane parametry. me je tvůj mág. incoming je zásah, spell je letící kouzlo bosse nebo tvoje kouzlo u rukavic. dt je čas od minulého volání amuletu v sekundách a event je událost prstenu. Objekt, který dostaneš, můžeš měnit a u róby, kápě a rukavic ho vrať. Vlastní proměnné si můžeš vytvořit, ale při každém volání vzniknou znovu.",
                              "Gear functions receive parameters. me is your mage. incoming is the hit. For the hood, spell is the incoming boss spell. For gloves, it is your own spell. dt is the seconds since the last amulet call and event is the ring event. You may change the object you receive and, for robe, hood and gloves, return it. You can make your own variables, but they start over on every call."),
    "What me (Mage) can do": ("Od začátku: me.pos() poloha, me.facing() směr pohledu a me.shoot(element, směr, síla), střela za 2 many + sílu. Od fáze 2: me.hp() a me.maxHp() životy, me.mana() a me.maxMana() mana a me.heal(n), které vyléčí n životů (nejvýš 100) za n/2 many. Od fáze 3: me.shield(síla, sekundy), štít (síla nejvýš 100, nejvýš 5 s) za polovinu síly v maně. Od fáze 5: me.dash(směr), úskok za 5 many. me.recoverMana(n) funguje jen v prstenu při Event.SHIELD_BLOCK. Jinde hra napíše chybu.",
                              "From the start: me.pos() position, me.facing() view direction and me.shoot(element, direction, power), a shot for 2 mana plus power. Phase 2: me.hp() and me.maxHp() health, me.mana() and me.maxMana() mana and me.heal(n), which restores n health (at most 100) for n/2 mana. Phase 3: me.shield(power, seconds), a shield (power up to 100, up to 5 s) for half its power in mana. Phase 5: me.dash(direction), a dodge for 5 mana. me.recoverMana(n) only works in a ring on Event.SHIELD_BLOCK. Elsewhere the game reports an error."),
    "Types Damage, Spell, Vec2, Element and Event": (
        "Zásah má amount (kolik ubere), element, critical a pierce. Kouzlo má damage, element, hit, target, speed a count. Vektor má x a y a metody add, sub, scale, length, normalized a dot. Nový vytvoříš zápisem new Vec2(x, y). Element je třeba Element.FIRE a událost prstenu Event.HIT. Porovnáš je přes ===.",
        "A hit has amount, element, critical and pierce. A spell has damage, element, hit, target, speed and count. A vector has x and y and the methods add, sub, scale, length, normalized and dot. Make one with new Vec2(x, y). An element is for example Element.FIRE and a ring event Event.HIT. Compare them with ===.",
        None, ("Zásahy, vektory, elementy a události", "Hits, vectors, elements and events")),
    "Robe: onHit": ("Volá se při každém zásahu. Uprav incoming.amount a vrať incoming. Můžeš snížit poškození jen od určitého elementu, nebo víc, když máš málo životů. Hra nedovolí snížit víc, než je strop vzácnosti, a Magie snížení zesílí. Bez return se zásah nezmění.",
                    "Called on every hit. Change incoming.amount and return incoming. You can soften only one element, or more when your health is low. The game never lets you exceed the rarity cap, and Magic strengthens the reduction. Without return the hit doesn't change.",
                    code("""
                        function onHit(incoming, me) {
                            if (incoming.element === Element.FIRE) {
                                incoming.amount = Math.floor(incoming.amount / 2);
                            }
                            return incoming;
                        }
                    """)),
    "Hood: onSpellIncoming": ("Volá se těsně předtím, než tě zasáhne kouzlo bosse. Změň spell.damage a kouzlo vrať. Silná kouzla třeba ztlum o pevnou část. Strop snížení platí i tady.",
                              "Called just before a boss spell hits you. Change spell.damage and return the spell. You might soften strong spells by a fixed amount. The reduction cap applies here too.",
                              code("""
                                  function onSpellIncoming(spell, me) {
                                      if (spell.damage > 20) {
                                          spell.damage -= 6;
                                      }
                                      return spell;
                                  }
                              """)),
    "Gloves: onCast": ("Volá se při seslání tvého kouzla. Změň spell.damage a kouzlo vrať. Výsledek může být nejvýš dvojnásobek původní síly, nejméně 0. Hodí se na podmínky jako „když mám hodně many, přidej“.",
                       "Called when you cast a spell. Change spell.damage and return the spell. The result is between 0 and twice the original power. Good for conditions like 'when I have lots of mana, add more'.",
                       code("""
                           function onCast(spell, me) {
                               if (me.mana() > me.maxMana() / 2) {
                                   spell.damage += 3;
                               }
                               return spell;
                           }
                       """)),
    "Boots: onDash": ("Volá se při každém úskoku (Shift). Typicky krátký štít (od fáze 3) nebo léčení (od fáze 2). Akce stojí manu.",
                      "Called on every dash (Shift). Typically a short shield (phase 3) or a heal (phase 2). Actions cost mana.",
                      "function onDash(me) {\n    me.shield(6, 1.0);\n}"),
    "Amulet: onTick": ("Volá se čtyřikrát za sekundu, dt je 0,25. Hlídá stav: léčí, když jsou životy nízko, nebo vypisuje hodnoty přes print(). Pozor, akce stojí manu při každém volání, takže dej podmínku, jinak manu rychle vyčerpáš.",
                       "Called four times a second with dt 0.25. It can watch your state: heal when health is low, or print values with print(). Actions cost mana every call, so add a condition or you'll drain your mana.",
                       code("""
                           function onTick(me, dt) {
                               if (me.hp() < me.maxHp() / 3) {
                                   me.heal(2);
                               }
                           }
                       """)),
    "Ring: onEvent and mana": ("Prsten dostane každou událost a podmínkou si vybereš, na kterou odpoví. Manu prsten vyrobit neumí, s jedinou výjimkou: při Event.SHIELD_BLOCK (tvůj štít zachytil zásah) vrátí me.recoverMana(n) nejvýš 4 many jednou za 2 sekundy. Event.LOW_HP přijde jednou, když klesneš pod 30 % životů. Nová přijde, až se nad 30 % vrátíš.",
                               "The ring receives every event and you choose which to answer. It can't create mana, with one exception: on Event.SHIELD_BLOCK (your shield caught a hit) me.recoverMana(n) returns at most 4 mana every 2 seconds. Event.LOW_HP arrives once when you fall below 30 % health, and again only after you've risen above it.",
                               code("""
                                   function onEvent(event, me) {
                                       if (event === Event.SHIELD_BLOCK) {
                                           me.recoverMana(4);
                                       }
                                       if (event === Event.LOW_HP) {
                                           me.heal(15);
                                       }
                                   }
                               """)),
    "Ring: attack after an event": ("Prsten může i střílet. Třeba po každém zabití vystřel ohnivou ránu směrem pohledu, nebo po přesném zásahu přidej druhou střelu. Prsten nemá world, takže míří přes me.facing().",
                                    "A ring can shoot too. For example fire a bolt after every kill, or add a second shot after a precise hit. Rings have no world, so aim with me.facing().",
                                    code("""
                                        function onEvent(event, me) {
                                            if (event === Event.ENEMY_KILLED) {
                                                me.shoot(Element.FIRE, me.facing(), 4);
                                            }
                                            if (event === Event.PRECISE_HIT) {
                                                me.shoot(Element.ARCANE, me.facing(), 3);
                                            }
                                        }
                                    """)),
    "Common gear mistakes": ("Chybí return v onHit, takže se nic nezmění. Použitý element ještě neumíš (editor napíše, kde ho odemkneš). if nebo for před jejich fází. Akce v amuletu bez podmínky vyčerpá manu. Cyklus s mnoha kroky předmět přehřeje. me.recoverMana mimo prsten nebo mimo SHIELD_BLOCK je chyba.",
                             "A missing return in onHit changes nothing. Using an element you don't have (the editor says where to unlock it). Using if or for before their phase. An amulet action without a condition drains mana. A long loop overheats the item. me.recoverMana outside a ring or outside SHIELD_BLOCK is an error."),
    "Write your first shot": ("Otevři grimoár, vyber odemčený slot a napiš funkci cast. me.facing() míří směrem, kterým je postava otočená. Kouzlo ulož a sešli klávesou zobrazenou u slotu. Uložení zároveň přepíše export grimoar.js.",
                              "Open the grimoire, pick an unlocked slot and write cast. me.facing() points where your character looks. Save the spell and cast it with the key shown on the slot. Saving also rewrites the grimoar.js export.",
                              "function cast(me, world) {\n    me.shoot(Element.FIRE, me.facing(), 10);\n}"),
    "Boss encounters": ("Když hra nabídne hackování (F), můžeš ve zvláštním editoru přepsat zachycené kouzlo bosse. Hra se zastaví. Měnit smíš cokoliv, jen se musíš vejít do Hack Points. Kód s chybou ti vybuchne v rukou. Strážce Typů má Typový štít: tvoje kouzla mu ubírají jen pětinu poškození. Rozbité kouzlo se jen zruší. Štít zlomí jen odraz: změň target: t na target: strazce. Samotná změna cíle nestačí: pojistka vrací kouzlo na tebe, dokud v kódu neopravíš i chybu z látky oblasti. Kouzlo se vrátí, ubere Strážci svou sílu a na 3,5 s ho omráčí. Dvojitý náboj se odrazí jen oslabený na nejvýš 40.",
                        "When the game offers a hack (F) you can rewrite the caught boss spell in a special editor. The game stops. You may change anything as long as it fits your Hack Points. Broken code explodes in your hands. The Type Guardian has a Type Shield: your spells deal it just a fifth of the damage. A broken spell simply fizzles. Only a reflection breaks the shield: change target: t to target: strazce. Changing the target alone is not enough: a safeguard returns the spell to you until you also fix the mistake from the region's topic. The spell returns, hits the Guardian with its power and stuns it for 3.5 s. The double charge only reflects when weakened to 40 or less."),
    "Spell types": ("Typ určí hra podle toho, co kód při běhu udělá. Reflex: bez cyklu, nejvýš 3 akce, obnovení 0,5 s. Rituál (od fáze 3): cyklus s aspoň 2 iteracemi, které něco dělají, síla ×1,6, až 12 akcí, obnovení 3 s. Velký rituál: vnořené cykly, síla ×1,9, až 20 akcí, obnovení 5 s. Prastaré kouzlo (od fáze 4): rekurze do hloubky aspoň 3, síla ×2,5, až 30 akcí, obnovení 12 s, nejvýš 2× za boj.",
                    "The game decides the type from what the code does when it runs. Reflex: no loop, at most 3 actions, 0.5 s cooldown. Ritual (phase 3): a loop with at least 2 iterations that do something, power x1.6, up to 12 actions, 3 s cooldown. Grand Ritual: nested loops, power x1.9, up to 20 actions, 5 s cooldown. Ancient Spell (phase 4): recursion at least 3 deep, power x2.5, up to 30 actions, 12 s cooldown, at most twice a fight.",
                    code("""
                        for (let i = 0; i < 3; i++) {
                            me.shoot(Element.FIRE, me.facing(), 4);
                        }
                    """)),
    "Unsaved spells and export": ("Grimoár si pamatuje rozepsaný kód každého slotu zvlášť. Můžeš přepnout na jiný slot, zavřít grimoár (Esc) a vrátit se, kód tam bude. Rozepsaná verze se ukládá i s hrou. Uložit (Ctrl+S) kouzlo uloží do slotu a zároveň exportuje všechna kouzla do grimoar.js. Vrátit uložené zahodí rozepsané změny a vrátí poslední uloženou verzi.",
                                  "The grimoire keeps each slot's draft. Switch slots, close the grimoire (Esc) and come back, the code is still there. Drafts are saved with your game. Save (Ctrl+S) stores the spell in the slot and exports every spell to grimoar.js. Restore drops the draft and returns the last saved version."),
    "Scrolls: what you can call": ("Od začátku: me.shoot(element, směr, síla), me.pos(), me.facing(), world.nearestEnemy(), enemy.pos(), print(), level() a rand(od, do). Fáze 2: me.hp(), me.maxHp(), me.mana(), me.maxMana(), me.heal(), enemy.hp(), enemy.maxHp(), enemy.weakness(), enemy.isBoss(). Fáze 3: wait(sekundy), me.shield(), world.time(). Fáze 4: world.distance(). Fáze 5: world.enemies(), me.dash(). Fáze 7: world.summon(). world.nearestEnemy() vrátí null, když nikdo není. Svitek, který ještě nemáš, editor odmítne.",
                                  "From the start: me.shoot(element, direction, power), me.pos(), me.facing(), world.nearestEnemy(), enemy.pos(), print(), level() and rand(min, max). Phase 2: me.hp(), me.maxHp(), me.mana(), me.maxMana(), me.heal(), enemy.hp(), enemy.maxHp(), enemy.weakness(), enemy.isBoss(). Phase 3: wait(seconds), me.shield(), world.time(). Phase 4: world.distance(). Phase 5: world.enemies(), me.dash(). Phase 7: world.summon(). world.nearestEnemy() returns null when nobody is there. The editor rejects scrolls you don't have.",
                                  code("""
                                      const enemy = world.nearestEnemy();
                                      if (enemy !== null && enemy.hp() < 20) {
                                          me.shoot(Element.SHADOW, me.facing(), 8);
                                      }
                                  """)),
    "Lightning": ("Blesk přeskočí na další blízké nepřátele. Každý další zásah je slabší.",
                  "Lightning chains to nearby enemies. Each further hit is weaker.",
                  "me.shoot(Element.LIGHTNING, me.facing(), 10);"),
    "Mixing elements": ("Reakce fungují od začátku. Zasáhni nepřítele jedním elementem a do 4 sekund jiným. Třeba Ledem a pak Ohněm vznikne Pára. Nejjednodušší jsou dvě střely za sebou v jednom kouzle, jako v příkladu. Oheň + Blesk = Plazma, Led + Blesk = Supravodič a další, všechny uvidíš ve Stromu dovedností (N). Reakce násobí poškození a mohou vybuchnout, zapálit zem nebo omráčit.",
                        "Reactions work from the start. Hit an enemy with one element and then another within 4 seconds. Ice then fire makes Steam, for instance. The easiest way is two shots in one spell, as in the example. Fire + Lightning = Plasma, Ice + Lightning = Superconductor and more, all shown in the Skill Tree (N). Reactions multiply damage and may explode, ignite the ground or stun.",
                        "me.shoot(Element.ICE, me.facing(), 5);\nme.shoot(Element.FIRE, me.facing(), 5);"),
    "Weaknesses and area damage": ("Když máš platný cíl enemy, jeho slabinu zjistí enemy.weakness(). Na skupiny zkus řetězový Blesk, Výbuch ohně nebo reakci s plošným účinkem.",
                                   "With a valid target enemy, enemy.weakness() reads its weakness. Against groups try chain lightning, a fire explosion or an area reaction."),
    "A locked element in code": ("Když do kouzla nebo výbavy napíšeš element, který ještě neumíš (třeba Element.POISON na začátku hry), editor řádek podtrhne, napíše, že ho ještě nemáš odemčený, a ukáže, kde a za kolik bodů ho ve Stromu dovedností koupíš. Kouzlo s ním nejde uložit. Stejně editor upozorní na funkce nebo části jazyka, které ještě neznáš.",
                                 "If you write an element you don't have yet (like Element.POISON at the start), the editor underlines the line, says it's locked and shows where and for how many points to buy it in the Skill Tree. The spell can't be saved. The editor flags functions and language features you don't know yet the same way."),
    "Stats in C++": ("Na stejné kartě můžeš upravit funkci build(). Zkus předvolbu tank, běžec nebo mág a sleduj cenu a výsledky. Body pro build mají vlastní rozpočet, vyšší hodnoty stojí víc a všechny statistiky mají strop. Schválený build aktivuj tlačítkem Vtělit build.",
                     "On the same tab you can edit build(). Try the tank, runner or mage preset and watch the cost and results. Build points have their own budget, higher values cost more and every stat has a cap. Activate an approved build with Apply build.",
                     "function build() {\n    return { hp: 1, speed: 0, magic: 0, mana: 0, regen: 0 };\n}",
                     ("Statistiky v kódu", "Stats in code")),
    "Gear with code": ("Róba: onHit(incoming, me) při zásahu. Kápě: onSpellIncoming(spell, me) před zásahem kouzlem bosse. Rukavice: onCast(spell, me) při seslání. Boty: onDash(me) při úskoku. Amulet: onTick(me, dt) pravidelně. Prsten: onEvent(event, me). Vzácnější předmět smí delší kód a víc kroků. Snížení poškození má strop podle vzácnosti (20 až 80 %).",
                       "Robe: onHit(incoming, me) on a hit. Hood: onSpellIncoming(spell, me) before a boss spell. Gloves: onCast(spell, me) on cast. Boots: onDash(me) on dash. Amulet: onTick(me, dt) repeatedly. Ring: onEvent(event, me). Rarer items allow longer code and more steps. Damage reduction is capped by rarity (20 to 80 %).",
                       code("""
                           function onEvent(event, me) {
                               if (event === Event.LOW_HP) {
                                   me.heal(5);
                               }
                           }
                       """)),
    "Ring events": ("Event.LOW_HP (málo životů), ENEMY_KILLED (zabitá nestvůra), MANA_EMPTY (došla mana), HIT (zásah tebe), CAST (seslání), DASH (úskok), LEVEL_UP (nová úroveň), SHIELD_BLOCK (štít zachytil zásah, me.recoverMana vrátí nejvýš 4 many za 2 s) a PRECISE_HIT (zásah do slabiny nepřítele, nejvýš 4× za sekundu).",
                    "Event.LOW_HP (low health), ENEMY_KILLED (monster killed), MANA_EMPTY (out of mana), HIT (you were hit), CAST (cast), DASH (dash), LEVEL_UP (new level), SHIELD_BLOCK (your shield caught a hit, me.recoverMana returns at most 4 mana per 2 s) and PRECISE_HIT (hit on an enemy weakness, at most 4 times a second)."),
    "Familiar (owl)": ("Citadela Objektů odemkne přivolání pomocníka. Napiš vedle cast funkci update(owl, world, state) a v kouzle zavolej world.summon() (10 many). Hra pak volá update 4× za sekundu po dobu 15 sekund. Objekt state patří té sově a přežije mezi voláními, takže si v něm můžeš pamatovat počty.",
                       "The Citadel of Objects unlocks summoning a familiar. Write update(owl, world, state) next to cast and call world.summon() in the spell (10 mana). The game calls update 4 times a second for 15 seconds. The state object belongs to that owl and survives between calls, so you can keep counts in it.",
                       code("""
                           function cast(me, world) {
                               world.summon();
                           }

                           function update(owl, world, state) {
                               state.ticks = (state.ticks ?? 0) + 1;
                               if (state.ticks % 4 === 0) {
                                   owl.shoot(Element.ARCANE, new Vec2(1, 0), 5);
                               }
                           }
                       """)),
    "Act 2: a real compiler": ("Od Brány Programů píšeš celé programy. readline() přečte další řádek vstupu a vrátí null, když už žádný není. console.log vypíše výsledek. Testy posílají vstup a porovnávají výstup. Programy běží přímo ve hře.",
                               "From the Program Gate on you write whole programs. readline() reads the next input line and returns null when there is none. console.log prints the result. Tests feed input and compare output. The programs run inside the game.",
                               code("""
                                   const n = Number(readline());
                                   console.log(n * 2);
                               """), ("2. dějství: celé programy", "Act 2: whole programs")),
    "What Act 2 covers": ("Brána Programů: vstup a výstup. Město Rozkladu: rozklad polí a objektů. Sklady Map a Množin: Map a Set. Kovárna Kopií: kopie a uzávěry. Soud Poctivých Vstupů: ověřování a chyby. Dílna Nástrojů: ladění a zkoušky. Akademie JavaScriptu: skládání funkcí. Finále: evidence Rady z několika propojených dílů.",
                          "Program Gate: input and output. City of Destructuring: unpacking arrays and objects. Warehouses of Maps and Sets: Map and Set. Forge of Copies: copies and closures. Court of Honest Input: validation and errors. Tool Workshop: debugging and tests. JavaScript Academy: combining functions. Finale: the Council register made of linked parts."),
}


def fill(c):
    for key, (cs, en) in REPLIKY.items():
        c.say(key, cs, en)
    for heading, data in PRIRUCKA.items():
        c.guide_section(heading, *data)
    c.prologue(uvod)
