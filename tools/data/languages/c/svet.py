"""Repliky, příručka a Adin úvod pro průchod v C."""
from kit import code


def pair(cs, en):
    return {"cs": cs, "en": en}


REPLIKY = {
    "elder.ready": ("Strážce Typů hlídá pevnost na severu. Zkus zachytit jeho kouzlo klávesou F a přesměrovat cíl na strazce. Odraz ho omráčí a pak můžeš udeřit naplno.",
                    "The Type Guardian defends the fortress to the north. Catch its spell with F and redirect the target to strazce. The reflection stuns it so you can strike at full power."),
    "sage.ready": ("Golem čeká na vrcholu nad průsmykem. Zachyť jeho lavinu a zkrať cyklus, který ji krmí.",
                    "The golem waits on the peak above the pass. Catch its avalanche and shorten the loop that feeds it."),
    "librarian.ready": ("Archivář sídlí ve Velké knihovně na severu. Zkus změnit argument nebo se podívej, jestli volající vůbec používá to, co funkce vrací.",
                        "The Archivist dwells in the Great Library to the north. Try changing an argument or check whether the caller uses the value the function returns."),
    "librarian.boss": ("Velká knihovna je na severu za náměstím. Najdi vstup, pro který se jeho katalog obejde bez dalšího volání.",
                       "The Great Library is north past the square. Find the input for which his catalogue needs no further call."),
    "witch.help": ("Ukážu ti pole a text zakončený nulou. Pak pomoz rybáři, obchodníkovi, runaři a převozníkovi.",
                   "I'll show you arrays and strings ending in zero. Then help the fisher, trader, runesmith and ferryman."),
    "witch.ready": ("Hydra číhá v tůni na severu. Zachyť kouzlo a zmenši počet čtených prvků nebo zkrať řetězec s jedem.",
                    "The Hydra lurks in the northern pool. Catch a spell and reduce the number of array entries read or shorten the poison string."),
    "witch.boss": ("Tůň je na severu. Každý průchod polem přidá Hydře sílu. Zkus jí jich pár ubrat.",
                   "The pool is to the north. Each pass through the array adds to the Hydra's strength. Try taking a few away."),
    "warden.ready": ("Síň Stínu je na dně na jihu. Jeho kouzla čtou hodnoty přes ukazatele. Zkus ukázat na slabší ránu nebo vyměnit hodnotu v poli.",
                     "The Shadow's Hall is below to the south. Its spells read values through pointers. Try pointing at a weaker blow or changing a value in the array."),
    "warden.boss": ("Síň je za lávkou na jihu. Pozorně sleduj, kam ukazatel míří a kdy ho kouzlo přečte.",
                    "The hall is across the footbridge to the south. Watch where the pointer points and when the spell reads it."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Záznamů, kde čtou kouzla z pojmenovaných polí.",
                    "The Shadow has vanished. Beyond the abyss stands the Citadel of Records, where spells read from named members."),
    "forger.idle": ("Každý ingot má vlastní adresu. Už vím, kterého se právě dotýkám.",
                    "Each ingot has its own address. I know which one I'm touching now."),
    "collector.idle": ("Dvě šipky na mapě mohou ukázat na stejnou bednu.",
                       "Two arrows on the map can point to the same chest."),
    "castellan.start": ("Vítej v Citadele Záznamů. Jsem Ilsa. Kováři tu zapisují výzbroj do struktur a v trůnním sále čeká rytíř.",
                        "Welcome to the Citadel of Records. I'm Ilsa. The smiths record equipment in structs and a knight awaits in the throne room."),
    "castellan.help": ("Ukážu ti rytířův záznam. Pak pomoz panošovi, zbrojíři, hlasateli a učenci.",
                       "I'll show you the knight's record. Then help the squire, armourer, herald and scholar."),
    "castellan.ready": ("Trůnní sál je na severu. Změň pole v rytířově záznamu nebo vyber jiný záznam z výzbroje.",
                        "The throne room is to the north. Change a member of the knight's record or pick a different equipment record."),
    "castellan.boss": ("Trůnní sál je v donjonu na severu. Když kouzlo čte přes šipku, sleduj, na který záznam ukazatel míří.",
                       "The throne room is in the keep to the north. When a spell reads through an arrow, watch which record the pointer addresses."),
    "castellan.done": ("Turnaj je tvůj. Na obzoru stojí Věž Algoritmů, kde třídí runy a vybírají vhodné funkce.",
                       "The tournament is yours. The Tower of Algorithms on the horizon sorts runes and chooses suitable functions."),
    "archmage.start": ("Vítej ve Věži Algoritmů. Jsem Tobiáš. Stejnému postupu tu umíme podstrčit různé funkce. Ukážu ti, jak na to.",
                       "Welcome to the Tower of Algorithms. I'm Tobiáš. We can pass different functions to the same procedure here. I'll show you how."),
    "archmage.help": ("Ukážu ti ukazatel na funkci. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni.",
                      "I'll show you a function pointer. Then help the apprentice, enchantress, golemsmith and oracle."),
    "archmage.ready": ("Schody na vrchol jsou na severu. Uprav výběr runy nebo dej kouzlu jinou pomocnou funkci.",
                       "The stairs to the top are north. Change which rune a spell selects or give it a different helper."),
    "archmage.boss": ("Vrchol je na severu. Druhá funkce musí mít stejnou hlavičku, aby ji kouzlo mohlo zavolat.",
                      "The peak is north. A replacement function needs the same signature so the spell can call it."),
    "apprentice.idle": ("Každou runu teď dokážu porovnat stejně. Stačí si vybrat, podle čeho.",
                        "I can compare all the runes the same way now. I just have to choose what I compare."),
    "enchanter.idle": ("Změnila jsem porovnávací funkci a nejsilnější kouzlo je první.",
                       "I changed the comparison function and the strongest spell comes first."),
    "keeper.start": ("Došel jsi do Jádra. Za mnou čeká Undefined Behavior. Nauč se vracet chybové kódy, dokud ještě můžeš.",
                     "You have reached the Core. Undefined Behavior waits behind me. Learn to return error codes while you can."),
    "keeper.help": ("Ukážu ti, jak vrátit stav a výsledek zvlášť. Pak pomoz poutnici, ladičce, kronikáři a hlídce.",
                    "I'll show you how to return status and result separately. Then help the traveller, debugger, chronicler and guard."),
    "keeper.ready": ("Jádro je na jihu za předsíní. Změň vstup tak, aby ho kontrola kouzla odmítla.",
                     "The Core is south beyond the antechamber. Change an input so the spell's own check rejects it."),
    "keeper.boss": ("Jádro je na jihu. Když je index mimo meze, dobrá kontrola zablokuje čtení.",
                    "The Core is to the south. If an index is out of bounds, a good check prevents the read."),
    "keeper.done": ("Jádro je bezpečné. Za Bránou Programů tě čekají samostatné programy v C, které čtou vstup a tisknou výsledky.",
                    "The Core is safe. Beyond the Program Gate you'll write standalone C programs that read input and print results."),
    "debugger.idle": ("Teď už poznám z návratového kódu, na čem se kouzlo zastavilo.",
                      "Now I can tell what stopped a spell from its return code."),
    "sentinel.idle": ("Kroky sedí a prázdná hlídka se ohlásí vlastním kódem.",
                      "The steps are right and an empty watch reports its own status code."),
    "gatekeeper.start": ("Za touto branou začínají celé programy. Čtou příkazy a vypisují výsledky do konzole. Začni zkouškou v kovárně.",
                         "Beyond this gate you'll write whole programs. They read commands and print results to the console. Start with the forge exercise."),
    "gatekeeper.ready": ("Bránu otevře úplný výkaz obchodu. Načti záznamy, rozliš nákup a prodej a nepřehlédni špatnou značku.",
                         "A complete trade report opens the gate. Read the records, tell purchases from sales and catch invalid markers."),
    "gatekeeper.boss": ("Zkouška čeká v deníku. Vyzkoušej neúplný poslední záznam i den bez obchodů.",
                        "The trial is in the journal. Try a partial final record and a day without any trade."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Hlaviček, kde se cechy dorozumívají přes prototypy.",
                        "The gate is open. The City of Headers lies beyond, where the guilds communicate through prototypes."),
    "forgemaster.idle": ("Výheň hoří a převody z výhně už mají čitelný výpis.",
                         "The forge is burning and its conversions now have a readable output."),
    "courier.idle": ("Konečně poznám z výpisu, jak dopadla každá dodávka.",
                     "I can finally tell from the output how each delivery went."),
    "mayor.start": ("Vítej v Městě Hlaviček. Jsem starostka Ota. Každý cech má vlastní funkce. Dohodneme se, co se dá zavolat a jak?",
                    "Welcome to the City of Headers. I'm Mayor Ota. Each guild has its own functions. Shall we agree how to call them?"),
    "mayor.ready": ("Čtvrti si rozumějí. Svěřím ti městskou pokladnu. Každé ráno se začíná od nuly, pak už si pokladna zůstatek pamatuje po celý den.",
                    "The districts understand each other. I'll put you in charge of the treasury. It starts at zero each morning and keeps its balance throughout the day."),
    "mayor.boss": ("Pokladna čeká v deníku. Neplatný výdaj nesmí změnit stav, jen počet odmítnutých.",
                   "The treasury awaits in the journal. An invalid expense must change the rejection count only."),
    "mayor.done": ("Město má hotový účet. Za východní branou jsou Sklady Datových Struktur.",
                   "The city's accounts are ready. The Data Structure Warehouses are beyond the east gate."),
    "notary.idle": ("Nejdřív slíbím, jak funkce vypadá. Teprve její tělo rozhodne, co udělá.",
                    "First I declare what a function looks like. Its body then determines what it does."),
    "watchman.idle": ("Čísla směn už sedí. Prototyp je vidět dřív, než ho někdo potřebuje.",
                      "The watch numbers are right. The prototype is visible before anyone needs it."),
    "quartermaster.start": ("Jsem Mira, správkyně skladů. Pro objednávky mám frontu, pro vratky zásobník. Přiložíš ruku k dílu?",
                            "I'm Mira, keeper of the warehouses. I have a queue for orders and a stack for returns. Will you lend a hand?"),
    "quartermaster.ready": ("Teď zkus vést sklad i čekací list. První čekající na stejný druh zboží dostane dodávku.",
                            "Now try running both the warehouse and the waiting list. A delivery goes to the first person waiting for that item."),
    "quartermaster.boss": ("Zkouška čeká v deníku. Po výdeji zachovej pořadí ostatních čekajících.",
                           "The trial is in the journal. Preserve the order of the remaining requests after dispatch."),
    "quartermaster.done": ("Sklady mají hotovo. Na jihu dýmá Kovárna Paměti, kde se hlídá, kdo drží každý kus.",
                           "The warehouse work is done. To the south the Memory Forge smokes, where every piece has an owner."),
    "dispatcher.idle": ("Výdej odsýpá. První zapsaná žádost má první šanci.",
                        "Dispatch is moving. The first request logged gets the first chance."),
    "accountant.idle": ("Každý druh zboží má vlastní přihrádku. Inventura konečně sedí.",
                        "Each item type has its own bin. The stocktake finally balances."),
    "memsmith.start": ("Vítej v Kovárně Paměti. Jsem Brok. Ukážu ti, kdo uklízí paměť po odlití a jak vyrobit vlastní kopii formy.",
                       "Welcome to the Memory Forge. I'm Brok. I'll show you who releases memory after a cast and how to make your own mould copy."),
    "memsmith.ready": ("Kopie mají jasného majitele. Zkus dolévat dávky do licího bubnu a spočítat nejtěžší komoru.",
                       "The copies have clear owners. Try pouring batches into the drum and finding its heaviest chamber."),
    "memsmith.boss": ("Buben čeká v deníku. Po poslední komoře se vrať do první. Při odchodu uklidíš všechny komory.",
                      "The drum awaits in the journal. Wrap from the last chamber to the first. Release every chamber before you leave."),
    "memsmith.done": ("Výheň chladne a nic nezůstalo v paměti. Na kopci zasedá Soud Chybových Kódů.",
                      "The forge is cooling and no storage remains allocated. The Court of Status Codes is sitting on the hill."),
    "melter.idle": ("Po vážení každý pomocný odlitek uklidím.",
                    "After weighing I release every temporary casting."),
    "jeweler.idle": ("Vzory nechávám v truhle. Brousím vlastní kopie.",
                     "I keep the reference stones in the chest. I polish my own copies."),
    "assayer.idle": ("Když opracuju kopii, hmotnost původní destičky se nezmění.",
                     "Working on the copy leaves the original plate's weight unchanged."),
    "judge.ready": ("Umíš chybný spis odmítnout a uklidit po něm. Zkouška prověří stejná pravidla v soudní úschovně.",
                    "You can reject a bad brief and clean up afterwards. The trial checks the same principles in court deposits."),
    "judge.boss": ("Kniha čeká v deníku. První chyba zastaví zápis a kopie knihy musí pryč.",
                   "The ledger is in the journal. The first error stops processing and the working copy must be released."),
    "judge.done": ("Úschovna je v pořádku. Za soudem je Dílna Nástrojů, kde se závady hledají pomocí měření a testů.",
                   "The deposit ledger is sound. Beyond the court is the Tool Workshop, where you will find faults with readings and tests."),
    "recorder.idle": ("Špatný zápis má vlastní kód a platné zápisy nechá na pokoji.",
                      "A bad entry has its own code and leaves valid entries alone."),
    "advocate.idle": ("Námitka má přednost, když ještě není zapsaný žádný svědek.",
                      "The objection takes precedence if no witness has been registered."),
    "bailiff.idle": ("Pracovní kopii spisu uklízím i v den, kdy narazím na vadný list.",
                     "I release the working copy even on days when I find a bad folio."),
    "toolmaster.start": ("Jsem Ida. V Dílně Nástrojů zkoušíme běžné vstupy i jejich hranice. Zkusíme najít vadu dřív, než stroj vyjede.",
                         "I'm Ida. Here in the Tool Workshop we test ordinary inputs and their boundaries. Let's find the fault before the machine starts."),
    "toolmaster.ready": ("Umíš najít vadu. Teď prověř výstupy zdvihu. Jedna známá zkouška na to stačit nebude.",
                         "You can find a fault. Now check the lift outputs. One familiar trial won't be enough."),
    "toolmaster.boss": ("V deníku najdeš zkoušku zdvihu. Prověř dávku přesně na hranici, dávku nad ní a takovou, kterou musí stroj zvednout ještě jednou kvůli zbytku.",
                        "The lift trial is in the journal. Check a batch right at the limit, one above it and one that needs another lift for the remainder."),
    "toolmaster.done": ("Stroj běží a testy ho hlídají. Za dílnou je Akademie C, kde se čtou bity v pečetích.",
                        "The machine is running and the tests guard it. Beyond the workshop is the C Academy, where students read the bits in seals."),
    "inspector.idle": ("Hodnoty sedí i na hranicích, přesně tak to má být.",
                       "The readings agree even at the boundaries, just as they should."),
    "dean.start": ("Vítej v Akademii C. Jsem děkanka Moderna. Do jedné pečeti uložíme několik příznaků a žádný se nesmí splést s jiným.",
                   "Welcome to the C Academy. I'm Dean Moderna. We store several flags in one seal without confusing one with another."),
    "dean.ready": ("Umíš vybrat bity z pečeti. Teď se podívej, na které kanály smí vysílat akademický rozhlas.",
                   "You can select bits from a seal. Now work out which channels the academy can broadcast on."),
    "dean.boss": ("Zkouška je v deníku. Oprávnění a kanál leží v různých částech téže pečeti.",
                  "The trial is in the journal. Permissions and channels occupy different parts of the same seal."),
    "lecturer.idle": ("Když přepíšu údaj uvnitř pečeti, okolní příznaky pořád drží.",
                      "When I rewrite a field in the seal, its neighbouring flags stay put."),
    "student.idle": ("Nastavit světlo a přepnout světlo už si nepletu.",
                     "I no longer mix up setting a light and toggling it."),
    "examiner.idle": ("Teď poznám průkaz se všemi potřebnými právy, i když má něco navíc.",
                      "I can now recognise a pass with every required permission, even if it has extras."),
    "grandmaster.start": ("Došel jsi do Síně Mistrů. Rada ti svěří knihu zakázek. Zvládneš z ní udělat své Mistrovské dílo?",
                          "You reached the Hall of Masters. The Council will entrust its order book to you. Can you make it your Masterwork?"),
    "grandmaster.ready": ("Příjem i slučování máš hotové. Teď za celý den načti záznamy a vytiskni uzávěrku.",
                          "Intake and merging are ready. Read a full day's records and print the closing report."),
    "grandmaster.waiting": ("Připravil jsem první část příjmu a mistrová Vela má druhou. Podívej se do deníku.",
                            "I prepared the first intake stage and Master Vela has the second. Look in the journal."),
    "grandmaster.boss": ("Kniha čeká v deníku. Ověř opakovanou zakázku i úplně plnou knihu.",
                         "The ledger is in your journal. Check a repeat order and a completely full book."),
    "grandmaster.done": ("Rada uznává dílo. Celý zvládnutý Strom Znalostí ti dá titul Arcimág C. Tabule Mistrů už nabízí nové výzvy.",
                         "The Council accepts the work. Master the full Tree of Knowledge to earn the title of C Archmage. The Masters' Board has new challenges now."),
    "artisan.idle": ("Přídavky už přičítáme k původním zakázkám. Na uzávěrce je řada.",
                     "We now add extra units to the original orders. The closing report is next."),
}


def preved_cast(source):
    return (source.replace("Mage& me, World& world", "Mage *me, World *world")
            .replace("me.facing()", "mage_facing(me)")
            .replace("me.shoot(", "mage_shoot(me, ")
            .replace("Element::[[Fire]]", "ELEMENT_[[FIRE]]")
            .replace("Element::Fire", "ELEMENT_FIRE")
            .replace("Element::Ice", "ELEMENT_ICE"))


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
                s["ada"] = pair("Přepiš FIRE na ICE. Obě jména patří mezi konstanty s předponou ELEMENT_.",
                                "Change FIRE to ICE. Both names are element constants with the ELEMENT_ prefix.")
                s["goal"] = pair("Sešli ledovou střelu (ELEMENT_ICE).", "Cast an ice bolt (ELEMENT_ICE).")
                s["help"] = pair("Uvnitř zlatého okénka nahraď FIRE za ICE, ulož a sešli.",
                                 "Replace FIRE with ICE inside the golden box, then save and cast.")
                s["solution"]["holes"] = ["ICE"]
            case "first_error":
                s["trigger"]["code"] = "syntax"
            case "predict":
                for option in s["predict"]["options"]:
                    if option["code"]:
                        shot = preved_cast(option["code"])
                        option["code"] = f"void cast(Mage *me, World *world) {{\n    {shot}\n}}"
            case "boxes":
                s["ada"] = pair("Zápis int sila = 5; založí proměnnou sila s celým číslem 5. V příkazu mage_shoot nahraď číslo 10 jménem té proměnné.",
                                "The line int sila = 5; makes sila an integer variable holding 5. In mage_shoot replace 10 with that variable's name.")
                s["trigger"]["code_regex"] = r"mage_shoot\([^;]*\bsila\b"
            case "own_line":
                s["ada"] = pair("Do prázdného okénka napiš výstřel pomocí mage_shoot.",
                                "Write a shot with mage_shoot in the empty box.")
                s["goal"] = pair("Napiš úplný příkaz mage_shoot a zakonči ho středníkem.",
                                 "Write a full mage_shoot statement and end it with a semicolon.")
                s["help"] = pair("Předej me, element, směr mage_facing(me) a sílu. Na konec napiš středník.",
                                 "Pass me, an element, the direction mage_facing(me) and the power. Finish with a semicolon.")
                s["trigger"]["code_regex"] = r"mage_shoot\(.+\)\s*;"
                s["solution"]["holes"] = [preved_cast(x) for x in s["solution"]["holes"]]
            case "parsons":
                for k in ("lines", "distractors"):
                    s["parsons"][k] = [preved_cast(x) for x in s["parsons"][k]]
                s["show"] = pair("Hlavička cast, otevřená závorka, proměnná, výstřel, zavřená závorka.",
                                 "The cast header, opening brace, variable, shot and closing brace.")
            case "hack":
                s["help"] = pair("Proměnná sila určuje poškození. Které číslo ti neublíží?",
                                 "The sila variable determines damage. Which value will leave you unharmed?")
                s["show"] = pair("Na označeném řádku dej proměnné sila hodnotu 0.",
                                 "Set sila to 0 on the marked line.")
                s["solution"]["hack_replace"] = ["int sila = 10;", "int sila = 0;"]
            case "build":
                s["ada"] = pair("U Oltáře Sebe rozděl prvních 10 bodů. Výsledek funkce build je záznam Stats.",
                                "At the Altar of Self, assign the first 10 points. The build function returns a Stats record.")
                s["help"] = pair("Oltář svítí fialově vpravo od věže. Změň čísla pro hp, speed a další vlastnosti a zvol Vtělit build.",
                                 "The altar glows purple to the right of the tower. Change the values for hp, speed and the other stats, then apply the build.")
    data["skip_test"] = [
        {"q": pair("Jaký je výsledek 7 / 2 v C, pokud obě čísla mají typ int?",
                   "In C, what is 7 / 2 when both numbers are ints?"), "options": ["3.5", "3", "4"], "correct": 1},
        {"q": pair("Co zakončuje příkaz int sila = 5 v C?", "What ends the statement int sila = 5 in C?"),
         "options": [".", ";", ","], "correct": 1},
        {"q": pair("Co určuje druhý argument v mage_shoot(me, ELEMENT_ICE, mage_facing(me), 8)?",
                   "What does the second argument in mage_shoot(me, ELEMENT_ICE, mage_facing(me), 8) select?"),
         "options": [pair("Směr", "Direction"), pair("Element", "Element"), pair("Sílu střely", "Shot power")], "correct": 1},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division", "modulo"],
                            "concepts": ["variables", "integer_division", "modulo"]}
    return data


PRIRUCKA = {
    "Quests, map and bosses": ("Mluv s postavami a v deníku sleduj aktivní úkoly. Uprav kód v C, spusť testy a řešení odevzdej. Mapa vede k cílům aktivních úkolů.",
                              "Talk to characters and track active quests in the journal. Edit the C code, run the tests and submit your solution. The map guides you to active quest objectives."),
    "Progress and what I know": ("Ve Stromu Znalostí (K) najdeš postup pro všech 17 oblastí, hlavní pojmy i podmínky zkoušek. Svitky odemykají další volání herního API.",
                                 "The Tree of Knowledge (K) shows progress in all 17 regions, the main concepts and trial requirements. Scrolls unlock more game API calls."),
    "Language phases": ("Vesnice učí výrazy, les podmínky, hory cykly a město funkce. V bažině potkáš pole a text, v propasti ukazatele, v citadele struktury a ve věži algoritmy. Další fáze odemykají svitky a přístup do oblastí.",
                        "The village teaches expressions, the forest conditions, the mountains loops and the city functions. The swamp covers arrays and strings, the abyss pointers, the citadel structs and the tower algorithms. Later phases unlock scrolls and access to new regions."),
    "Regions and bosses": ("Témata všech 17 oblastí najdeš ve Stromu Znalostí (K). V prvním dějství zkoušíš C při opravách a v soubojích, ve druhém přidáš programy, správu paměti a Mistrovské dílo. Před místní zkouškou si vždy projdi hlavní pojmy.",
                           "The Tree of Knowledge (K) lists topics in all 17 regions. Act One teaches C through repairs and battles. Act Two adds programs, memory management and a Masterwork. Review the main concepts before each regional trial."),
    "Exploration and both acts": ("Na cestách hledej zadavatele úkolů a opevněné tábory. Čtyři místní strážci mají vlastní slabiny a hlídají truhlu. Druhé dějství přidává konzoli a testy samostatných programů v C.",
                                  "Look for quest givers and fortified camps. Four local guards have their own weaknesses and guard a chest. Act Two adds a console and tests for standalone C programs."),
    "Where to find more help": ("V Kodexu v deníku najdeš vysvětlení C a krátké příklady. Strom Znalostí ukazuje, které pojmy už máš procvičené.",
                                "The journal's Codex contains C explanations and short examples. The Tree of Knowledge shows which concepts you have practised."),
    "Settings and accessibility": ("V pauze upravíš obtížnost, hlasitost, kameru, FOV, způsob vykreslování, jazyk a velikost písma. Dialogy mohou běžet okamžitě nebo postupně. C úlohy spouští přímo hra.",
                                   "Pause to change difficulty, volume, camera, FOV, graphics, interface language and font sizes. Dialogue can appear instantly or gradually. C exercises run inside the game."),
    "Kinds of tasks": ("Předpovíš výstup, seřadíš řádky, doplníš výraz, opravíš chybu nebo napíšeš celou funkci. Při hacku můžeš upravit cokoliv, na co ti stačí Hack Points. Ve druhém dějství píšeš i programy s funkcí main.",
                       "Predict output, arrange lines, complete an expression, debug code or write a whole function. In a hack, edit anything your Hack Points allow. In Act Two you also write programs with a main function."),
    "Codex and Tree of Knowledge": ("Kodex v deníku ukazuje příklady pro C. Strom Znalostí (K) sleduje pojmy. Tři úlohy bez nejsilnější nápovědy zvládnou téma. Nástěnka ti ho později nabídne k opakování.",
                                   "The journal's Codex shows C examples. The Tree of Knowledge (K) tracks concepts. Complete three tasks without the strongest hint to master a topic. The board later offers review."),
    "The smith and ore": ("Rudu najdeš v truhlách, za průzkumné pečeti a za opravy rozbitých věcí. Kovář vylepší róbu nebo hůlku o vzácnost. Za každou úroveň chce 2 rudy a funkci on_hit, která sníží poškození o čtvrtinu.",
                          "Find ore in chests and as rewards for exploration seals and repairs. The smith upgrades a robe or wand by one rarity level. Each level costs 2 ore and requires an on_hit function to reduce damage by a quarter."),
    "How gear code works": ("Hra zavolá funkci výbavy při příslušné události. Akce stojí manu stejně jako kouzla. Kód, který překročí povolený počet kroků, předmět na tři sekundy přehřeje.",
                            "The game calls a gear function at the corresponding event. Actions cost mana just as spells do. Code exceeding the step limit overheats the item for three seconds."),
    "The variables you get": ("me je ukazatel na tvého mága. Róba dostane kopii zásahu typu Damage, kápě a rukavice kopii kouzla typu Spell. Po změně musíš hodnotu vrátit. dt je počet sekund od minulého volání amuletu a Event popisuje událost prstenu.",
                              "me is a pointer to your mage. Robes receive a Damage copy, and hoods and gloves receive a Spell copy. Return the value after changing it. dt is the time in seconds since the last amulet call and Event identifies a ring event."),
    "What me (Mage) can do": ("Herní funkce dostávají mága jako první argument. Směr vrátí mage_facing(me), životy mage_hp(me) a manu mage_mana(me). Střela potřebuje mága, element, směr a sílu. Svitky s dalšími voláními najdeš v grimoáru.",
                             "Game functions take the mage as their first argument. mage_facing(me) returns direction, mage_hp(me) health and mage_mana(me) mana. A shot needs a mage, element, direction and power. Find more unlocked calls in the grimoire."),
    "Types Damage, Spell, Vec2, Element and Event": ("Damage má pole amount, element, critical a pierce. Spell má hit, damage, element, target, speed a count. Vektor vytvoříš zápisem (Vec2){x, y}. Oheň je ELEMENT_FIRE a běžný zásah prstenu EVENT_HIT.",
                                                     "Damage has amount, element, critical and pierce members. Spell has hit, damage, element, target, speed and count. Make a vector with (Vec2){x, y}. Fire is ELEMENT_FIRE and an ordinary hit event is EVENT_HIT.",
                                                     None, ("Záznamy, vektory, elementy a události", "Records, vectors, elements and events")),
    "Robe: onHit": ("Róba dostane kopii zásahu. Uprav incoming.amount a vrať incoming. Vzácnost určuje strop snížení poškození.",
                    "The robe receives a copy of the hit. Change incoming.amount and return incoming. Rarity sets the damage reduction limit.",
                    code("""
                        Damage on_hit(Damage incoming, Mage *me) {
                            (void)me;
                            if (incoming.element == ELEMENT_FIRE) incoming.amount /= 2;
                            return incoming;
                        }
                    """), ("Róba: on_hit", "Robe: on_hit")),
    "Hood: onSpellIncoming": ("Kápě může ztlumit přicházející kouzlo bosse. Vrať upravenou strukturu Spell. Strop snížení platí i tady.",
                              "The hood can dampen an incoming boss spell. Return the changed Spell struct. The reduction cap applies here too.",
                              code("""
                                  Spell on_spell_incoming(Spell s, Mage *me) {
                                      (void)me;
                                      if (s.damage > 20) s.damage -= 6;
                                      return s;
                                  }
                              """), ("Kápě: on_spell_incoming", "Hood: on_spell_incoming")),
    "Gloves: onCast": ("Při seslání dostanou rukavice kouzlo. Úpravu vrať z funkce. Výsledná síla je od 0 do dvojnásobku původní.",
                       "The gloves receive the spell on cast. Return your changes from the function. Resulting power is between 0 and twice the original.",
                       code("""
                           Spell on_cast(Spell s, Mage *me) {
                               if (mage_mana(me) > mage_max_mana(me) / 2) s.damage += 3;
                               return s;
                           }
                       """), ("Rukavice: on_cast", "Gloves: on_cast")),
    "Boots: onDash": ("Boty zavolají funkci při úskoku. Třeba krátký štít stojí manu a potřebuje svitek.",
                      "Boots call a function when dodging. A short shield, for example, costs mana and needs a scroll.",
                      "void on_dash(Mage *me) {\n    mage_shield(me, 6, 1.0);\n}", ("Boty: on_dash", "Boots: on_dash")),
    "Amulet: onTick": ("Amulet volá funkci čtyřikrát za sekundu. Podmínkou omez, kdy má akci provést, aby nevyčerpal manu.",
                       "The amulet calls its function four times a second. Use a condition to limit when it acts and avoid draining mana.",
                       code("""
                           void on_tick(Mage *me, double dt) {
                               (void)dt;
                               if (mage_hp(me) < mage_max_hp(me) / 3) mage_heal(me, 2);
                           }
                       """), ("Amulet: on_tick", "Amulet: on_tick")),
    "Ring: onEvent and mana": ("Prsten dostane událost. Při EVENT_SHIELD_BLOCK může mage_recover_mana(me, 4) vrátit nejvýš 4 many jednou za dvě sekundy.",
                               "The ring receives an event. On EVENT_SHIELD_BLOCK, mage_recover_mana(me, 4) can restore up to 4 mana once every two seconds.",
                               code("""
                                   void on_event(Event e, Mage *me) {
                                       if (e == EVENT_SHIELD_BLOCK) mage_recover_mana(me, 4);
                                       if (e == EVENT_LOW_HP) mage_heal(me, 15);
                                   }
                               """), ("Prsten: on_event a mana", "Ring: on_event and mana")),
    "Ring: attack after an event": ("Podmínkou vyber událost, po které má prsten zaútočit. Směr urči pomocí mage_facing(me).",
                                    "Use a condition to select when your ring attacks. Aim with mage_facing(me).",
                                    code("""
                                        void on_event(Event e, Mage *me) {
                                            if (e == EVENT_ENEMY_KILLED) {
                                                mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 4);
                                            }
                                        }
                                    """)),
    "Common gear mistakes": ("on_hit, on_spell_incoming a on_cast musí vrátit upravenou hodnotu. Pokud amulet volá drahou akci každý tik, rychle vyčerpá manu. mage_recover_mana funguje jen v prstenu při EVENT_SHIELD_BLOCK.",
                             "on_hit, on_spell_incoming and on_cast must return the changed value. If your amulet calls an expensive action every tick, it drains mana quickly. mage_recover_mana only works in a ring on EVENT_SHIELD_BLOCK."),
    "Write your first shot": ("Kouzlo začíná funkcí cast, která dostane mága a svět. Uvnitř funkce vystřel ve směru, kterým se díváš.",
                              "A spell starts with cast, which receives the mage and the world. Inside the function, shoot in the direction you are facing.",
                              "void cast(Mage *me, World *world) {\n    (void)world;\n    mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 10);\n}"),
    "Boss encounters": ("Zachycené kouzlo přepíšeš klávesou F. Hra při tom stojí. Změnit smíš cokoliv, počet úprav omezují Hack Points, a kód s chybou ti vybuchne v rukou. Strážcův štít zlomí až odražená střela. Na řádku cíle vyměň t za strazce. Samotná změna cíle nestačí: pojistka vrací kouzlo na tebe, dokud v kódu neopravíš i chybu z látky oblasti. Dvojitý náboj se odrazí jen oslabený nejvýš na 40.",
                        "Edit a caught spell with F. The game waits meanwhile. You may change anything, Hack Points limit the number of edits, and broken code explodes in your hands. A reflected shot breaks the Type Guardian's shield. Replace t with strazce on the target line. Changing the target alone is not enough: a safeguard returns the spell to you until you also fix the mistake from the region's topic. The double charge only reflects when reduced to 40 power or less."),
    "Spell types": ("Typ kouzla určí průběh kódu. Reflex vystřelí bez cyklu. Rituál spotřebuje několik průchodů, Velký rituál využívá vnořené cykly a Prastaré kouzlo rekurzi.",
                    "Execution determines the spell type. Reflex fires without a loop. A Ritual uses several iterations, a Grand Ritual uses nested loops and an Ancient Spell uses recursion.",
                    code("""
                        for (int i = 0; i < 3; i++) {
                            mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 4);
                        }
                    """)),
    "Unsaved spells and export": ("Grimoár si pamatuje rozepsaný kód každého slotu. Uložit (Ctrl+S) zapíše kouzlo do slotu a všechny uložené svitky vyexportuje do grimoar.c. Vrátit uložené zahodí rozepsanou variantu.",
                                 "The grimoire remembers the draft for each slot. Save (Ctrl+S) stores the spell in the slot and exports saved scrolls to grimoar.c. Restore discards the draft."),
    "Scrolls: what you can call": ("Svitky odemykají další herní příkazy. Nejbližšího protivníka najde world_nearest_enemy(world). Před použitím ověř, zda funkce vrátila platný cíl a ne NULL.",
                                  "Scrolls unlock game commands. world_nearest_enemy(world) finds the nearest opponent. Before using the pointer, check that the function returned a valid target rather than NULL.",
                                  code("""
                                      Enemy *e = world_nearest_enemy(world);
                                      if (e != NULL && enemy_hp(e) < 20) {
                                          mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 8);
                                      }
                                  """)),
    "Lightning": ("Blesk přeskočí mezi blízkými cíli. Každý další zásah je slabší.",
                  "Lightning chains between nearby targets. Each subsequent hit is weaker.",
                  "mage_shoot(me, ELEMENT_LIGHTNING, mage_facing(me), 10);"),
    "Mixing elements": ("Zasáhni nepřítele jedním elementem a do čtyř sekund jiným. Led a oheň třeba vytvoří páru. Seznam reakcí najdeš ve Stromu dovedností.",
                        "Hit an enemy with one element and then another within four seconds. Ice and fire produce steam, for example. Find reactions in the Skill Tree.",
                        "mage_shoot(me, ELEMENT_ICE, mage_facing(me), 5);\nmage_shoot(me, ELEMENT_FIRE, mage_facing(me), 5);"),
    "Weaknesses and area damage": ("Jakmile máš platný cíl e, slabinu zjistí enemy_weakness(e). Na skupinu zkus řetězový blesk nebo plošnou reakci.",
                                  "Once you have a valid target e, enemy_weakness(e) reads its weakness. Try chain lightning or an area reaction on groups."),
    "A locked element in code": ("Konstanta jako ELEMENT_POISON potřebuje odemčený element. Pořiď ho ve Stromu dovedností nebo ze svitku.",
                                 "A constant such as ELEMENT_POISON needs the corresponding element unlocked. Obtain it in the Skill Tree or from a scroll."),
    "Stats in C++": ("Rozděl body ve funkci build a vrať záznam Stats. Vyšší hodnoty stojí víc, statistiky mají strop. Schválený build aktivuj tlačítkem Vtělit build.",
                    "Allocate points in build and return a Stats record. Higher values cost more and stats have caps. Activate an approved build with Apply build.",
                    "Stats build(void) {\n    Stats s = {.hp = 1};\n    return s;\n}", ("Statistiky v C", "Stats in C")),
    "Gear with code": ("Róba používá on_hit, kápě on_spell_incoming, rukavice on_cast, boty on_dash, amulet on_tick a prsten on_event. Otevři programovatelný předmět v inventáři a najdi jeho hlavičku.",
                       "Robes use on_hit, hoods on_spell_incoming, gloves on_cast, boots on_dash, amulets on_tick and rings on_event. Open a programmable item in the inventory to see its signature.",
                       code("""
                           void on_event(Event e, Mage *me) {
                               if (e == EVENT_LOW_HP) mage_heal(me, 5);
                           }
                       """)),
    "Ring events": ("Prsten může číst EVENT_LOW_HP, EVENT_ENEMY_KILLED, EVENT_MANA_EMPTY, EVENT_HIT, EVENT_CAST, EVENT_DASH, EVENT_LEVEL_UP, EVENT_SHIELD_BLOCK a EVENT_PRECISE_HIT.",
                    "A ring can read EVENT_LOW_HP, EVENT_ENEMY_KILLED, EVENT_MANA_EMPTY, EVENT_HIT, EVENT_CAST, EVENT_DASH, EVENT_LEVEL_UP, EVENT_SHIELD_BLOCK and EVENT_PRECISE_HIT."),
    "Familiar (owl)": ("Získej svitek pomocníka a použij world_summon(world). Hra volá update čtyřikrát za sekundu po 15 sekund. Osm čísel v state začne na nule a hodnoty sova uchová mezi voláními.",
                       "Unlock the familiar scroll and use world_summon(world). The game calls update four times per second for 15 seconds. The eight values in state start at zero and the owl keeps them between calls.",
                       code("""
                           void cast(Mage *me, World *world) {
                               (void)me;
                               world_summon(world);
                           }

                           void update(Familiar *owl, World *world, int state[8]) {
                               (void)world;
                               state[0]++;
                               if (state[0] % 4 == 0) {
                                   familiar_shoot(owl, ELEMENT_ARCANE, (Vec2){1, 0}, 5);
                               }
                           }
                       """)),
    "Act 2: a real compiler": ("Od Brány Programů píšeš samostatné programy s int main(void). scanf čte údaje z konzole. printf vypisuje na standardní výstup a testy ověřují jeho přesný obsah.",
                             "From the Program Gate onwards you write standalone programs with int main(void). scanf reads from the console. printf writes to standard output and the tests check its exact contents.",
                             code(r"""
                                 #include <stdio.h>
                                 int main(void) {
                                     int n;
                                     if (scanf("%d", &n) != 1) return 1;
                                     printf("%d\n", n);
                                     return 0;
                                 }
                             """), ("Programy a konzole", "Programs and console")),
    "What Act 2 covers": ("V Městě Hlaviček se naučíš rozhraní funkcí, ve skladech fronty a zásobníky. Kovárna hlídá vlastnictví paměti, soud chybové kódy a dílna testy. Akademie přidá bitové masky a u Rady vše spojíš v úplnou evidenci.",
                         "The City of Headers teaches function interfaces, and the warehouses cover queues and stacks. The forge covers ownership, the court status codes and the workshop tests. The academy adds bit masks and the Council brings the parts together in a complete ledger."),
}


def fill(c):
    for klic, text in REPLIKY.items():
        c.say(klic, *text)
    for nadpis, udaje in PRIRUCKA.items():
        c.guide_section(nadpis, *udaje)
    c.prologue(uvod)
