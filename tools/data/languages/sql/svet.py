"""SQL: repliky, příručka a Adin úvod."""
from kit import code


def pair(cs, en):
    return {"cs": cs, "en": en}


REPLIKY = {
    "elder.start": ("Vítej, mladý mágu. Naše vesnice je v nesnázích. Kouzla se rozpadají, protože nikdo neumí číst tabulky a počítat se sloupci. Pomůžeš nám?",
                    "Welcome, young mage. Our village is in trouble. Spells fall apart because nobody can read tables and calculate with columns. Will you help?"),
    "elder.ready": ("Výborně! Teď jsi připraven. Strážce Typů hlídá pevnost na severu a jeho štít tlumí zásahy. Zachyť jeho kouzlo (F) a změň target = 'player' na target = 'guardian'. Odraz ho omráčí a pak udeříš naplno.",
                    "Excellent! You're ready. The Type Guardian holds the northern fortress and its shield softens your hits. Catch its spell (F) and change target = 'player' to target = 'guardian'. The reflection stuns it, then strike at full power."),
    "elder.boss": ("Strážce čeká v pevnosti na severu. Jeho kouzla jsou jen příkazy UPDATE. Přepiš je (F) a pak udeř.",
                   "The Guardian waits in the northern fortress. Its spells are just UPDATE statements. Rewrite them (F) and then strike."),
    "ranger.boss": ("Mýtina je na severovýchodě, za stezkou. AND chce obojí, OR stačí jedno a NOT všechno otočí.",
                    "The clearing is north-east, past the trail. AND wants both, OR is happy with one and NOT turns everything around."),
    "sage.start": ("Vítej ve Smyčkových horách. Jsem Orm. Tady jeden příkaz pracuje s mnoha řádky najednou a kdo se přepočítá, toho zasype Lavinový Golem. Chceš se to naučit?",
                   "Welcome to the Loop Mountains. I'm Orm. Here one statement works on many rows at once, and whoever miscounts is buried by the Avalanche Golem. Will you learn it?"),
    "sage.help": ("Ukážu ti, jak seřadit řádky, vzít jen první z nich a spočítat je. Pak pomoz horníkovi u dolu, pastevkyni v táboře, staviteli mostů a strážci průsmyku nahoře. Úkoly máš v deníku (J).",
                  "I'll show you how to sort rows, take only the first ones and count them. Then help the miner at the mine, the shepherd in the camp, the bridge builder and the pass guard above. Your tasks are in the journal (J)."),
    "sage.ready": ("Jsi připraven. Golem čeká na vrcholu nad průsmykem. Jeho laviny sčítají řádky. Uber jich pomocí LIMIT nebo WHERE (F) a pak udeř.",
                   "You're ready. The Golem waits on the peak above the pass. Its avalanches add up rows. Take some away with LIMIT or WHERE (F) and then strike."),
    "sage.boss": ("Vrchol je nahoře nad průsmykem. Lavina z nula řádků nikoho nezraní.",
                  "The peak is above the pass. An avalanche of zero rows hurts nobody."),
    "sage.done": ("Hory jsou klidné. Za nimi leží Město Funkcí, kde se hodnoty upravují funkcemi a CASE.",
                  "The mountains are calm. Beyond them lies the City of Functions, where values are shaped with functions and CASE."),
    "librarian.start": ("Vítej ve Městě Funkcí. Jsem Lexa, knihovnice. Archivář zamkl naše kouzla do nekonečných katalogů a kdo neumí pracovat s funkcemi, ten ho nepřemůže. Naučíš se to?",
                        "Welcome to the City of Functions. I'm Lexa, the librarian. The Archivist locked our spells into endless catalogues, and nobody who can't use functions will beat it. Will you learn?"),
    "librarian.help": ("Ukážu ti funkce pro texty a čísla a výběr přes CASE. Pak pomoz písaři, alchymistce, poslovi a architektovi. Úkoly máš v deníku (J).",
                       "I'll show you text and number functions and choosing with CASE. Then help the scribe, the alchemist, the messenger and the architect. Your tasks are in the journal (J)."),
    "librarian.ready": ("Jsi připraven. Archivář sídlí ve Velké knihovně na severu. Jeho kouzla počítají sílu funkcemi. Zachyť je (F) a změň, co do funkce posílá nebo co CASE vrací.",
                        "You're ready. The Archivist dwells in the Great Library to the north. Its spells compute their power with functions. Catch them (F) and change what goes into a function or what CASE returns."),
    "librarian.boss": ("Velká knihovna je na severu, za náměstím. Přečti si, z čeho se síla počítá, a to zmenši.",
                       "The Great Library is north, past the square. Read what the power is computed from and shrink it."),
    "librarian.done": ("Katalogy jsou volné. Za městem leží Bažina Skupin, kde se řádky skládají do skupin a sčítají.",
                       "The catalogues are free. Beyond the city lies the Swamp of Groups, where rows are gathered into groups and added up."),
    "witch.start": ("Kdo se brodí mou bažinou? Jsem Runa. Hydra v tůni má hlav celou tabulku a kdo je neumí spočítat po skupinách, toho spolkne. Chceš se to naučit?",
                    "Who wades through my swamp? I'm Runa. The Hydra in the pool has a whole table of heads, and it swallows anyone who can't count them by groups. Will you learn?"),
    "witch.help": ("Ukážu ti GROUP BY a HAVING. Pak pomoz rybáři, obchodníkovi, runaři a převozníkovi. Úkoly máš v deníku (J).",
                   "I'll show you GROUP BY and HAVING. Then help the fisher, the trader, the runesmith and the ferryman. Your tasks are in the journal (J)."),
    "witch.ready": ("Jsi připraven. Hydra číhá v tůni na severu. Její kouzla sčítají skupiny řádků. Zachyť je (F) a změň, které řádky nebo skupiny se počítají.",
                    "You're ready. The Hydra lurks in the northern pool. Its spells add up groups of rows. Catch them (F) and change which rows or groups count."),
    "witch.boss": ("Tůň je na severu. Když v tabulce žádný řádek není, SUM nevrátí nulu, ale NULL.",
                   "The pool is to the north. When the table has no rows, SUM does not return zero but NULL."),
    "witch.done": ("Hydra je pryč a bažina dýchá. Dál na jihu se otevírá Propast Ukazatelů, kde se řádky z jedné tabulky odkazují do druhé.",
                   "The Hydra is gone and the swamp breathes. The Abyss of Pointers opens to the south, where rows of one table point into another."),
    "warden.start": ("Stůj na kraji, poutníku. Jsem Vesna a hlídám Propast Ukazatelů. Dole žije Stín Dangling, kterému se líbí odkazy vedoucí do prázdna. Naučíš se tabulky spojovat bezpečně?",
                     "Stay by the edge, traveller. I'm Vesna, guardian of the Abyss of Pointers. Below lives Shadow Dangling, who loves references that lead nowhere. Will you learn to join tables safely?"),
    "warden.help": ("Ukážu ti JOIN a NULL. Pak pomoz kartografovi, lampáři, kovářce haldy a sběrateli. Úkoly máš v deníku (J).",
                    "I'll show you JOIN and NULL. Then help the cartographer, the lamplighter, the heap smith and the collector. Your tasks are in the journal (J)."),
    "warden.ready": ("Jsi připraven. Síň Stínu je na dně, na jihu. Jeho kouzla hledají řádky podle odkazů. Zachyť je (F) a vyprázdni tabulku nebo přesměruj výběr.",
                     "You're ready. The Shadow's Hall is at the bottom, to the south. Its spells look rows up through references. Catch them (F) and empty a table or redirect the choice."),
    "warden.boss": ("Síň je na jihu, po lávce dolů. Sleduj, který řádek kouzlo hledá a co se stane, když ho nenajde.",
                    "The hall is south, down the footbridge. Watch which row the spell looks for and what happens when it finds none."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Tříd, kde se zakládají vlastní tabulky s pravidly.",
                    "The Shadow has vanished. Beyond the abyss stands the Citadel of Classes, where you create your own tables with rules."),
    "forger.idle": ("Každý ingot má v knize svůj řádek a žádný nezůstal bez majitele.",
                    "Every ingot has its own row in the book and none is left without an owner."),
    "collector.idle": ("Bedny se vracejí samy a LEFT JOIN ukáže, která ještě chybí.",
                       "The chests come back by themselves and LEFT JOIN shows which one is still missing."),
    "castellan.start": ("Vítej v Citadele Tříd. Jsem Ilsa, kastelánka. Každý tady zakládá tabulky se svými pravidly a v trůnním sále čeká Rytíř Dědičnosti. Naučíš se je stavět?",
                        "Welcome to the Citadel of Classes. I'm Ilsa, the castellan. Everyone here creates tables with their own rules, and the Knight of Inheritance waits in the throne room. Will you learn to build them?"),
    "castellan.help": ("Ukážu ti CREATE TABLE a jeho pravidla. Pak pomoz panošovi, zbrojíři, hlasateli a učenci. Úkoly máš v deníku (J).",
                       "I'll show you CREATE TABLE and its rules. Then help the squire, the armorer, the herald and the scholar. Your tasks are in the journal (J)."),
    "castellan.ready": ("Jsi připraven. Trůnní sál je v donjonu na severu. Rytířova kouzla si nejdřív založí tabulku. Zachyť je (F) a změň výchozí hodnotu, vložený řádek nebo dotaz.",
                        "You're ready. The throne room is in the northern keep. The knight's spells create a table first. Catch them (F) and change a default value, an inserted row or the query."),
    "castellan.boss": ("Trůnní sál je v donjonu na severu. Sloupec, do kterého nikdo nic nevloží, si vezme hodnotu z DEFAULT.",
                       "The throne room is in the northern keep. A column nobody fills takes its value from DEFAULT."),
    "castellan.done": ("Rytíř padl a turnaj je tvůj. Na obzoru se tyčí Věž Dotazů, kde se dotaz schovává do dotazu.",
                       "The knight has fallen and the tournament is yours. The Tower of Queries rises on the horizon, where one query hides inside another."),
    "archmage.start": ("Vítej ve Věži Dotazů. Jsem Tobiáš. Na vrcholu sídlí Generický Mág, jehož kouzla si sílu berou z vnořených dotazů. Chceš se je naučit psát?",
                       "Welcome to the Tower of Queries. I'm Tobiáš. A Generic Mage lives at the top, and its spells take their power from nested queries. Will you learn to write them?"),
    "archmage.help": ("Ukážu ti vnořený dotaz a UNION. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni. Úkoly máš v deníku (J).",
                      "I'll show you a nested query and UNION. Then help the apprentice, the enchantress, the golem smith and the oracle. Your tasks are in the journal (J)."),
    "archmage.ready": ("Jsi připraven. Schody na vrchol jsou na severu. Jeho kouzla skládají dotazy do sebe. Zachyť je (F) a změň, co vnitřní dotaz vrací.",
                       "You're ready. The stairs to the top are north. Its spells stack queries inside queries. Catch them (F) and change what the inner query returns."),
    "archmage.boss": ("Vrchol je na severu. Nejdřív si spočítej vnitřní dotaz a teprve potom ten vnější.",
                      "The peak is north. Work out the inner query first and only then the outer one."),
    "archmage.done": ("Mág padl a Věž je volná. Teď zbývá jen Jádro, kde se data mění a špatná změna nejde vzít zpátky.",
                      "The mage has fallen and the Tower is free. Only the Core remains, where data changes and a wrong change cannot be taken back."),
    "apprentice.idle": ("Jeden vnořený dotaz a mám odpověď pro všechny hole najednou.",
                        "One nested query and I have the answer for every staff at once."),
    "enchanter.idle": ("Dotazy poslouchají a kouzla stojí v řadě od nejsilnějšího.",
                       "The queries obey and the spells stand in a row from the strongest."),
    "keeper.start": ("Došel jsi až do Jádra, kouzelníku. Jsem jeho Strážce. Za mnou sídlí Undefined Behavior, tvor, který roste z dat, jež někdo změnil bez rozmyslu. Než k němu sestoupíš, nauč se měnit řádky.",
                     "You have reached the Core, mage. I am its Keeper. Behind me lives Undefined Behavior, a creature that grows out of data someone changed without thinking. Before you go down, learn to change rows."),
    "keeper.help": ("Ukážu ti INSERT, UPDATE a DELETE. Pak pomoz poutnici, ladičce, kronikáři a hlídce. Úkoly máš v deníku (J).",
                    "I'll show you INSERT, UPDATE and DELETE. Then help the pilgrim, the debugger, the chronicler and the sentinel. Your tasks are in the journal (J)."),
    "keeper.ready": ("Jsi připraven. Jádro je na jihu, za předsíní. Jeho kouzla si data nejdřív změní a pak je sečtou. Zachyť je (F) a uprav INSERT nebo DELETE.",
                     "You're ready. The Core is south beyond the antechamber. Its spells change data first and then add it up. Catch them (F) and edit the INSERT or DELETE."),
    "keeper.boss": ("Jádro je na jihu. DELETE bez WHERE smaže všechno a prázdná tabulka nemá ani součet. To jsou jeho slabiny.",
                    "The Core is south. A DELETE without WHERE removes everything, and an empty table has no sum. Those are its weak spots."),
    "keeper.done": ("Undefined Behavior je spoután a 1. dějství je u konce. Za Bránou Skriptů tě čekají celé skripty, kde na sebe navazuje víc příkazů.",
                    "Undefined Behavior is bound and Act 1 is over. Beyond the Script Gate await whole scripts where one statement builds on another."),
    "debugger.idle": ("Moje síť už chytá jen vadné řádky a dobré nechá projít.",
                      "My net now catches only the bad rows and lets the good ones through."),
    "sentinel.idle": ("Kroky sedí a prázdná hlídka se ohlásí nulou.",
                      "The steps add up and an empty watch reports zero."),
    "gatekeeper.start": ("Stůj, kouzelníku. Za touto branou už nestačí jeden dotaz. Tady se píšou celé skripty, které tabulky založí, naplní a teprve potom vypíšou výsledek. Začni v kovárně.",
                         "Halt, mage. Beyond this gate a single query is not enough. You write whole scripts that create tables, fill them and only then print the result. Start at the forge."),
    "gatekeeper.ready": ("Umíš napsat víc příkazů za sebou, založit tabulku a naplnit ji dotazem. Teď zkouška: skript, který vytřídí vadné záznamy a sečte ty dobré.",
                         "You can write several statements in a row, create a table and fill it with a query. Now the trial: a script that sorts out bad records and totals the good ones."),
    "gatekeeper.boss": ("Zkouška čeká v deníku (J). Mysli i na to, že dobrý záznam nemusí být žádný.",
                        "The trial is in your journal (J). Remember that there may be no good record at all."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Tabulek, kde se z jedné velké tabulky stavějí menší a provázané.",
                        "The gate is open. Beyond it lies the City of Tables, where one big table is split into smaller linked ones."),
    "forgemaster.idle": ("Výheň hoří a tvé skripty běží příkaz po příkazu.",
                         "The forge burns and your scripts run statement by statement."),
    "linker.idle": ("Spojovací sloupce konečně sedí. Spojil jsem je.",
                    "The linking columns finally match. I joined them."),
    "courier.idle": ("Zásilky jsou v tabulce a žádná se neposílá dvakrát.",
                     "The parcels are in the table and none is sent twice."),
    "mayor.start": ("Vítej ve Městě Tabulek! Jsem starostka Ota. Každá čtvrť tu má svou tabulku a ulice mezi nimi jsou klíče a REFERENCES. Pomůžeš nám, aby si čtvrti rozuměly?",
                    "Welcome to the City of Tables! I'm Mayor Ota. Every district here has its own table, and the streets between them are keys and REFERENCES. Will you help the districts understand each other?"),
    "mayor.ready": ("Umíš založit provázané tabulky a schovat dotaz do pohledu. Teď zkouška: městská statistika z jednoho velkého soupisu.",
                    "You can create linked tables and keep a query in a view. Now the trial: city statistics from one big register."),
    "mayor.boss": ("Zkouška čeká v deníku (J). Každou čtvrť založ jen jednou a ulicím dej její id.",
                   "The trial is in your journal (J). Create each district only once and give the streets its id."),
    "mayor.done": ("Město má svou knihu v pořádku. Za branou na východě začínají Sklady Přehledů, kde se řádky porovnávají mezi sebou.",
                   "The city's book is in order. The Report Warehouses begin to the east, where rows are compared with one another."),
    "notary.idle": ("Každý údaj je zapsaný jen jednou a ostatní na něj odkazují.",
                    "Every fact is written down once and the rest refer to it."),
    "watchman.idle": ("Brána pouští jen řádky, které splní pravidla tabulky.",
                      "The gate only lets through rows that satisfy the table's rules."),
    "quartermaster.start": ("Vítej ve Skladech Přehledů. Jsem Mira, správkyně skladů. Ukážu ti, jak spočítat pořadí a průběžný součet, aniž by se řádky ztratily. Jdeš do toho?",
                            "Welcome to the Report Warehouses. I'm Mira, their keeper. I'll show you how to compute rankings and running totals without losing any rows. Are you in?"),
    "quartermaster.ready": ("Víš, kdy seskupit a kdy použít okno. Teď zkouška: nejprodávanější zboží z každé police.",
                            "You know when to group and when to use a window. Now the trial: the best-selling goods of every shelf."),
    "quartermaster.boss": ("Zkouška čeká v deníku (J). Pořadí počítej pro každou polici zvlášť a nezapomeň na shody.",
                           "The trial is in your journal (J). Rank each shelf separately and do not forget ties."),
    "quartermaster.done": ("Přehledy sedí do posledního řádku. Na jihu dýmá Kovárna Transakcí, kde se změny dějí buď celé, nebo vůbec.",
                           "The reports are right to the last row. The Transaction Forge smokes to the south, where changes happen completely or not at all."),
    "dispatcher.idle": ("Fronta odsýpá a díky LAG každý vidí, kdo byl před ním.",
                        "The queue is moving. Thanks to LAG everyone sees who was ahead of them."),
    "accountant.idle": ("Průběžné součty sedí a knihy jsou v pořádku.",
                        "The running totals add up and the books are in order."),
    "memsmith.start": ("Vítej v Kovárně Transakcí. Jsem Brok. Tady se nic nedělá napůl: buď se zapíše všechno, nebo nic. Naučíš se to?",
                       "Welcome to the Transaction Forge. I'm Brok. Nothing is done by halves here: either everything is written or nothing. Will you learn it?"),
    "memsmith.ready": ("Umíš začít, potvrdit i vrátit transakci. Teď zkouška: noční převody v pokladnici.",
                       "You can begin, commit and roll back a transaction. Now the trial: the night transfers of the treasury."),
    "memsmith.boss": ("Zkouška čeká v deníku (J). Rozhoduj podle zůstatků ze začátku noci, ne podle těch už změněných.",
                      "The trial is in your journal (J). Decide by the balances at the start of the night, not by the already changed ones."),
    "memsmith.done": ("Výheň chladne a ani zlaťák se neztratil. Na kopci nad kovárnou zasedá Soud Triggerů, kde databáze hlídá pravidla sama.",
                      "The forge is cooling and not one coin went missing. Up the hill sits the Court of Triggers, where the database guards its rules itself."),
    "melter.idle": ("Když se tavba nepovede, ROLLBACK vrátí rudu na sklad.",
                    "When a melt fails, ROLLBACK returns the ore to the stock."),
    "jeweler.idle": ("Z jedné pokladny ubylo a v druhé přibylo. Vždycky obojí.",
                     "One chest went down and the other went up. Always both."),
    "assayer.idle": ("Zůstatek nikdy neklesne pod nulu, CHECK ho nepustí.",
                     "A balance never drops below zero, CHECK will not allow it."),
    "judge.start": ("Ticho v soudní síni. Jsem soudkyně Lex. Tady o pravidla nikdo neprosí, spouštějí se sama. Trigger udělá svou práci po každé změně. Chceš se to naučit?",
                    "Silence in court. I'm Judge Lex. Nobody has to ask for the rules here, they fire on their own. A trigger does its work after every change. Will you learn it?"),
    "judge.ready": ("Umíš změnu zapsat do deníku, odmítnout i tiše zahodit. Teď zkouška: soudní protokol, který nejde obejít.",
                    "You can log a change, reject it and silently drop it. Now the trial: a court record nobody can get around."),
    "judge.boss": ("Zkouška čeká v deníku (J). Zapisuj jen skutečné změny.",
                   "The trial is in your journal (J). Record only real changes."),
    "judge.done": ("Rozsudek: tvůj skript obstál. Za soudem je Dílna Kontrol, kde se hledají chyby v datech a píšou zkoušky.",
                   "Verdict: your script stands. Beyond the court is the Workshop of Checks, where you hunt for faults in data and write tests."),
    "recorder.idle": ("Každá změna má v deníku svůj řádek.",
                      "Every change has its own row in the log."),
    "advocate.idle": ("Námitka zapsána. RAISE řekl i proč.",
                      "Objection recorded. RAISE even said why."),
    "bailiff.idle": ("Spisy se zapisují samy, já jen zamykám.",
                     "The files write themselves, I just lock up."),
    "toolmaster.start": ("Vítej v Dílně Kontrol. Jsem Ida. Stroje se tu nespravují kladivem, ale kontrolními dotazy a zkouškami. Kdo je umí, nehádá. Začneme?",
                         "Welcome to the Workshop of Checks. I'm Ida. Machines are not fixed with hammers here but with check queries and tests. Those who can write them don't guess. Shall we?"),
    "toolmaster.ready": ("Umíš závadu najít a napsat testy, které ji odhalí. Teď zkouška: testy pro výpočet dopravného.",
                         "You can find a fault and write tests that expose it. Now the trial: tests for the delivery fee calculation."),
    "toolmaster.boss": ("Zkouška čeká v deníku (J). Otestuj hranice váhy, obě varianty členství i liché ceny.",
                        "The trial is in your journal (J). Test the weight boundaries, both kinds of membership and odd prices."),
    "toolmaster.done": ("Stroj běží a testy ho hlídají. Za dílnou je Akademie Dotazů, kde se z malých kroků skládají velké dotazy.",
                        "The machine runs and the tests stand guard. Beyond the workshop is the Academy of Queries, where big queries are built from small steps."),
    "mechanic.idle": ("Kontrolní dotaz nevrací nic a to je ta nejlepší zpráva.",
                      "The check query returns nothing, and that is the best news there is."),
    "inspector.idle": ("Žádná hodnota mimo meze, žádný osamělý odkaz. Tak to má být.",
                       "No value out of bounds, no orphaned reference. That is how it should be."),
    "dean.start": ("Vítej v Akademii Dotazů. Jsem děkanka Moderna. Dlouhý dotaz tu dělíme na pojmenované kroky přes WITH. Chceš se přidat?",
                   "Welcome to the Academy of Queries. I'm Dean Moderna. We split a long query into named steps with WITH. Will you join?"),
    "dean.ready": ("Píšeš čitelné dotazy. Zkouška: cena lektvaru, který se skládá z dalších lektvarů.",
                   "You write readable queries. The trial: the price of a potion made of other potions."),
    "dean.boss": ("Zkouška čeká v deníku (J). Kusy se po cestě dolů násobí.",
                  "The trial is in your journal (J). The quantities multiply on the way down."),
    "dean.done": ("Výpočet sedí do poslední byliny. Zbývá poslední zkouška: Mistrovské dílo. Až budeš připraven, Rada mágů tě čeká.",
                  "The sum is right down to the last herb. One trial remains: the Masterwork. When you are ready, the Council of mages awaits you."),
    "lecturer.idle": ("Co spočítá jeden krok ve WITH, ten další už jen použije.",
                      "What one step in WITH computes, the next one simply uses."),
    "examiner.idle": ("Čistý a čitelný dotaz. Takhle se to dělá.",
                      "A clean, readable query. That is how it's done."),
    "grandmaster.start": ("Došel jsi až do Síně Mistrů. Rada tě vyslechne, ale titul Arcimág SQL se nedává za slova. Předložíš Mistrovské dílo?",
                          "You have reached the Hall of Masters. The Council will hear you, but the title SQL Archmage isn't given for words. Will you present a Masterwork?"),
    "grandmaster.ready": ("Tabulky s pravidly i hlídání hlasů máš. Teď celé dílo korunuj pohledy, které ukážou výsledky a účast.",
                          "You have the tables with their rules and the guarded voting. Now crown the work with views that show results and attendance."),
    "grandmaster.boss": ("Dílo čeká v deníku (J). Nezapomeň na zasedání bez hlasů a na členy, kteří nehlasovali.",
                         "The work is in your journal (J). Don't forget meetings without votes and members who never voted."),
    "grandmaster.done": ("Rada uznává tvé Mistrovské dílo. Zvládni celý Strom Znalostí a ke jménu získáš titul Arcimág SQL. Tabule Mistrů už nabízí nové výzvy.",
                         "The Council accepts your Masterwork. Master the whole Tree of Knowledge and your name will carry the title SQL Archmage. The Masters' Board has new challenges."),
}


# ---------------------------------------------------------------- úvod s Adou

HLAVA = "INSERT INTO actions (action, element, power)\n"


def strela(element, power):
    return "%sVALUES ('shoot', '%s', %s);" % (HLAVA, element, power)


def uvod(data):
    data["final_spell"]["code"] = HLAVA + "SELECT 'shoot', 'fire', sila\nFROM (SELECT 5 AS sila);\n"
    for s in data["steps"]:
        if "spell" in s:
            s["spell"]["code"] = strela("fire", 3) + "\n"
        match s["id"]:
            case "first_scroll":
                s["ada"] = pair("Tohle je kouzlo. Je to jen text, návod, co má magie udělat. Říká: přidej do tabulky actions jednu střelu. Postav se na zlatou značku čelem k terči a stiskni {key:cast_1}.",
                                "This is a spell. It is just text, instructions for the magic. It says: add one shot to the table actions. Stand on the golden mark facing the target and press {key:cast_1}.")
            case "number":
                s["template"] = strela("fire", "[[3]]") + "\n"
                s["show"] = pair("VALUES ('shoot', 'fire', 10);", "VALUES ('shoot', 'fire', 10);")
            case "element":
                s["template"] = strela("[[fire]]", 10) + "\n"
                s["ada"] = pair("Slova v kouzle mají význam. Text v apostrofech 'fire' je element. Přepiš fire na ice a kouzlo ulož.",
                                "Words have meaning. The text 'fire' in apostrophes is the element. Change fire to ice and save the spell.")
                s["goal"] = pair("Sešli ledovou střelu ('ice').", "Cast an ice bolt ('ice').")
                s["help"] = pair("Ve zlatém okénku přepiš fire na ice, apostrofy nech být. Pak Ctrl+S, Esc a {key:cast_1}.",
                                 "In the golden box change fire to ice and leave the apostrophes. Then Ctrl+S, Esc and {key:cast_1}.")
                s["show"] = pair("VALUES ('shoot', 'ice', 10);", "VALUES ('shoot', 'ice', 10);")
                s["solution"]["holes"] = ["ice"]
            case "first_error":
                s["template"] = HLAVA + "VALUES ('shoot', 'ice', 10[[)]];\n"
                s["ada"] = pair("Teď něco rozbij naschvál. Smaž poslední závorku ) před středníkem a podívej se, co ti editor řekne. Nic se nestane, slibuju.",
                                "Now break something on purpose. Delete the last ) before the semicolon and see what the editor says. Nothing bad will happen, I promise.")
                s["goal"] = pair("Smaž závorku, přečti si chybu a pak ji zase dopiš.", "Delete the parenthesis, read the error, then add it back.")
                s["on_error"] = pair("Vidíš? Editor ukáže, kde chyba je. Každá otevřená závorka potřebuje svou zavírací. Teď ji zase dopiš.",
                                     "See? The editor shows where the error is. Every opening parenthesis needs a closing one. Now add it back.")
                s["help"] = pair("Závorka je ve zlatém okénku. Smaž ji (Backspace), počkej na hlášku a napiš ) zpátky.",
                                 "The parenthesis is in the golden box. Delete it (Backspace), wait for the message and type ) again.")
                s["trigger"]["code"] = "syntax"
                s["solution"]["holes_sequence"] = [[""], [")"]]
            case "predict":
                for option, power in zip(s["predict"]["options"], ["4 + 4", "3 * 2"]):
                    option["code"] = strela("fire", power)
            case "boxes":
                s["variables"] = False
                s["template"] = HLAVA + "SELECT 'shoot', 'ice', [[10]]\nFROM (SELECT [[5]] AS sila);\n"
                s["ada"] = pair("V mé dílně jsou krabičky se štítky. V dotazu je krabička pojmenovaný sloupec: SELECT 5 AS sila udělá sloupec „sila“ s číslem 5. Napiš místo čísla 10 jeho jméno.",
                                "My workshop is full of labelled boxes. In a query a box is a named column: SELECT 5 AS sila makes a column 'sila' holding 5. Write its name instead of 10.")
                s["goal"] = pair("Použij sloupec sila jako sílu střely a kouzlo sešli.", "Use the column sila as the shot power and cast the spell.")
                s["help"] = pair("V prvním okénku přepiš 10 na sila, bez apostrofů. V druhém můžeš změnit 5 na jiné číslo.",
                                 "In the first box replace 10 with sila, without apostrophes. In the second you may change 5 to another number.")
                s["show"] = pair("SELECT 'shoot', 'ice', sila\nFROM (SELECT 7 AS sila);", "SELECT 'shoot', 'ice', sila\nFROM (SELECT 7 AS sila);")
                s["done"] = pair("Výborně. Sloupec má jméno a to jméno napíšeš všude, kde chceš jeho hodnotu.",
                                 "Great. A column has a name, and you write that name wherever you want its value.")
                s["trigger"]["code_regex"] = r"(?i)'shoot'\s*,\s*'\w+'\s*,\s*sila\b"
                s["solution"]["holes"] = ["sila", "7"]
            case "own_line":
                s["template"] = HLAVA + "[[]]\n"
                s["ada"] = pair("Teď napíšeš celý řádek sám. První řádek říká, kam a do kterých sloupců se vkládá. Ty dopiš hodnoty: slovo VALUES a za ním v závorce druh, živel a síla.",
                                "Now write a whole line yourself. The first line says where the row goes and into which columns. You add the values: the word VALUES and then the kind, the element and the power in parentheses.")
                s["goal"] = pair("Dopiš řádek VALUES (…);, který vystřelí.", "Add a VALUES (…); line that shoots.")
                s["help"] = pair("Hodnoty jdou ve stejném pořadí jako sloupce nad nimi: action, element, power. Texty patří do apostrofů, číslo ne. Na konci je středník.",
                                 "The values follow the order of the columns above them: action, element, power. Texts go in apostrophes, the number does not. A semicolon comes last.")
                s["show"] = pair("VALUES ('shoot', 'fire', 8);", "VALUES ('shoot', 'fire', 8);")
                s["done"] = pair("Tvůj první vlastní řádek. Zapiš si ho do paměti i do grimoáru.", "Your first own line. Put it in your memory and your grimoire.")
                s["trigger"]["code_regex"] = r"(?is)insert\s+into\s+actions.+'shoot'"
                s["solution"]["holes"] = ["VALUES ('shoot', 'fire', 8);"]
            case "parsons":
                s["ada"] = pair("Vítr mi rozfoukal svitek. Seřaď řádky kouzla myší: klikni na řádek v zásobě a táhni ho na správné místo. Pozor, dva řádky jsou falešné.",
                                "The wind scattered my scroll. Put the lines of the spell in order with the mouse: click a line in the pool and drag it into place. Careful, two lines are fake.")
                s["goal"] = pair("Seřaď řádky tak, aby kouzlo fungovalo.", "Order the lines so the spell works.")
                s["help"] = pair("Nejdřív INSERT INTO, pak SELECT a nakonec FROM. Jeden falešný řádek končí středníkem moc brzy, druhý nedal sloupci jméno.",
                                 "INSERT INTO comes first, then SELECT and finally FROM. One fake line ends with a semicolon too early, the other leaves the column without a name.")
                s["show"] = pair("INSERT INTO …  →  SELECT 'shoot', 'ice', sila  →  FROM (SELECT 6 AS sila);",
                                 "INSERT INTO …  →  SELECT 'shoot', 'ice', sila  →  FROM (SELECT 6 AS sila);")
                s["done"] = pair("Svitek je celý. Takhle vypadá příkaz: kam se vkládá, co se vybírá, odkud, a na konci středník.",
                                 "The scroll is whole. This is how a statement looks: where to insert, what to select, from where, and a semicolon at the end.")
                s["parsons"]["lines"] = ["INSERT INTO actions (action, element, power)", "SELECT 'shoot', 'ice', sila", "FROM (SELECT 6 AS sila);"]
                s["parsons"]["distractors"] = ["SELECT 'shoot', 'ice', sila;", "FROM (SELECT 6);"]
                s["solution"]["order"] = [0, 1, 2]
            case "hack":
                s["help"] = pair("Kouzlo zraní podle sloupce damage. Kolik poškození tě nezraní?", "The spell hurts by the column damage. How much damage won't hurt you?")
                s["show"] = pair("Na označeném řádku změň damage = 10 na damage = 0.", "On the marked line change damage = 10 to damage = 0.")
                s["solution"]["hack_replace"] = ["damage = 10", "damage = 0"]
            case "build":
                s["ada"] = pair("U Oltáře Sebe určíš, jaký mág budeš. Rozděl prvních 10 bodů: příkaz UPDATE zapíše čísla do tabulky stats a vpravo hned vidíš výsledek.",
                                "At the Altar of Self you decide what kind of mage you'll be. Split your first 10 points: an UPDATE writes numbers into the table stats and you see the result on the right.")
                s["help"] = pair("Oltář svítí fialově vpravo od věže. Změň čísla u hp, speed a dalších sloupců a klikni „Vtělit build“.",
                                 "The altar glows purple east of the tower. Change the numbers for hp, speed and the other columns, then apply the build.")
    data["skip_test"] = [
        {"q": pair("Co udělá  SELECT jmeno FROM hraci WHERE body > 5;", "What does  SELECT jmeno FROM hraci WHERE body > 5;  do?"),
         "options": [pair("Vypíše jména hráčů, kteří mají víc než 5 bodů", "Prints the names of players with more than 5 points"),
                     pair("Smaže hráče s 5 body a méně", "Deletes the players with 5 points or fewer"),
                     pair("Nastaví všem 5 bodů", "Sets everyone's points to 5")], "correct": 0},
        {"q": pair("Kolik v SQL vrátí  SELECT 7 / 2;", "What does  SELECT 7 / 2;  return in SQL?"),
         "options": ["3.5", "3", "4"], "correct": 1},
        {"q": pair("Jak najdeš řádky, kde ve sloupci dar chybí hodnota?", "How do you find rows where the column dar has no value?"),
         "options": ["WHERE dar = NULL", "WHERE dar IS NULL", "WHERE dar = ''"], "correct": 1},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division", "modulo"],
                            "concepts": ["variables", "integer_division", "modulo"]}
    return data


# ---------------------------------------------------------------- příručka

# anglický nadpis v guidebook.json -> (cs, en[, kód[, (nadpis cs, nadpis en)]])
PRIRUCKA = {
    "Quests, map and bosses": ("Mluv s postavami a v deníku sleduj aktivní úkoly. Napiš zadaný dotaz nebo skript, spusť testy a řešení odevzdej. Mapa vede k cílům aktivních úkolů. Hlavní úkol tě dovede k bossovi a postup odemyká další oblasti a možnosti.",
                               "Talk to characters and track active quests in the journal. Write the query or script, run the tests and submit it. The map guides you to objectives. The main quest leads to the boss and unlocks more areas and abilities."),
    "Progress and what I know": ("Strom Znalostí (K) má záložku Postup a co umím. U zamčené věci je napsané, ve kterém regionu se ji naučíš a kterého bosse musíš porazit. Níže je každý region: kolik úkolů máš hotových, které pojmy jsou zvládnuté, seznámené nebo neznámé, rozpracované úkoly, boss a co jeho porážka odemkne.",
                                 "The Tree of Knowledge (K) has a Progress tab. A locked item says in which region you learn it and which boss you must beat. Below is every region: how many tasks are done, which concepts are mastered, familiar or unknown, unfinished tasks, the boss and what defeating it unlocks."),
    "Language phases": ("Fáze hry určuje, co smíš v kouzlech dělat se světem: které akce do tabulky actions vložíš a které sloupce tabulek uvidíš. Fázi zvýší porážka bosse regionu 1 až 7. Samotné příkazy SQL zamčené nejsou, učíš se je v úkolech postupně.",
                        "The game phase decides what your spells may do with the world: which actions you may insert into the table actions and which table columns you see. Beating the boss of regions 1 to 7 raises the phase. SQL statements themselves are not locked; you learn them gradually in the tasks."),
    "Regions and bosses": ("1. dějství: Vesnice Proměnných (Strážce Typů), Les Podmínek (Dvouhlavý Vlk), Smyčkové hory (Lavinový Golem), Město Funkcí (Archivář), Bažina Skupin (Hydra), Propast Ukazatelů (Stín Dangling), Citadela Tříd (Rytíř Dědičnosti), Věž Dotazů (Generický Mág) a Jádro (Undefined Behavior). 2. dějství: Brána Skriptů, Město Tabulek, Sklady Přehledů, Kovárna Transakcí, Soud Triggerů, Dílna Kontrol, Akademie Dotazů a Finále 2: Mistrovské dílo. Boss tě pustí dál, až budeš seznámený s hlavními pojmy regionu. Co chybí, ukáže Postup.",
                           "Act 1: Village of Variables (Type Guardian), Forest of Conditions (Two-headed Wolf), Loop Mountains (Avalanche Golem), City of Functions (Archivist), Swamp of Groups (Hydra), Abyss of Pointers (Shadow Dangling), Citadel of Classes (Knight of Inheritance), Tower of Queries (Generic Mage) and the Core (Undefined Behavior). Act 2: Script Gate, City of Tables, Report Warehouses, Transaction Forge, Court of Triggers, Workshop of Checks, Academy of Queries and Finale 2: the Masterwork. A boss lets you through once you know the region's main concepts. The Progress tab shows what is missing."),
    "Exploration and both acts": ("Přibliž se ke zkušenostem a výstroji po poražených nestvůrách. Ve venkovních oblastech hledej opevněné tábory. Čtyři místní strážci mají vlastní slabiny a hlídají truhlu. V prvním dějství se učíš na kouzlech a dotazech. Druhé přidává celé skripty, které zakládají tabulky a mění v nich data.",
                                  "Walk up to experience and gear dropped by enemies. Look for fortified camps outdoors. Four local guards have their own weaknesses and protect a chest. Act One teaches through spells and queries. Act Two adds whole scripts that create tables and change the data in them."),
    "Where to find more help": ("V deníku najdeš Kodex s odemčenými vysvětleními pojmů SQL. Strom Znalostí ukazuje, které pojmy už máš procvičené.",
                                "The journal's Codex contains unlocked explanations of SQL concepts. The Tree of Knowledge tracks the concepts you have practised."),
    "Settings and accessibility": ("V pauze v Nastavení najdeš obtížnost, hlasitost hudby a zvuků, celou obrazovku, VSync, kvalitu grafiky (Výkon, Vyvážená, Vysoká), vzdálenost a výšku kamery, jazyk a velikost písma editoru, kódu v grimoáru a textu dialogů od 12 do 80 px. Dialogy mohou běžet okamžitě nebo postupně. Pomoct může čitelné písmo, syntaxe pro barvoslepé a kontrastní téma. SQL běží přímo ve hře.",
                                   "Pause and open Settings for difficulty, music and sound volume, fullscreen, VSync, graphics quality (Performance, Balanced, High), camera distance and height, language and font size of the editor, grimoire code and dialogue text from 12 to 80 px. Dialogue can appear instantly or gradually. The readable font, colourblind syntax and high-contrast theme can help. SQL runs inside the game."),
    "Kinds of tasks": ("Kódový úkol: napiš dotaz nebo skript, spusť testy, odevzdej. Skládačka: seřaď řádky kódu. Ukázka: spusť hotový kód a sleduj, co dělá. Úprava: změň kousek hotového kódu. Předpověz: řekni, co dotaz vypíše. Hack: přepiš zachycené kouzlo. Boj a rozhovor: dojdi, poraz nebo promluv.",
                       "Code task: write a query or script, run the tests, submit. Parsons: put code lines in order. Demo: run finished code and watch. Modify: change part of finished code. Predict: say what a query prints. Hack: rewrite a captured spell. Combat and talk: go, defeat or speak."),
    "Codex and Tree of Knowledge": ("Kodex v deníku má vysvětlení pojmů SQL s příklady. Nové záznamy se odemykají úkoly. Strom Znalostí (K) ukazuje pojmy po regionech: šedý neznámý, jantarový seznámen, zelený zvládnutý. Pojem je zvládnutý po 3 úlohách bez třetí nápovědy. Kliknutím na pojem uvidíš, na co navazuje, a otevřeš Kodex. Celý zvládnutý strom dá titul Arcimág SQL.",
                                    "The journal's Codex explains SQL concepts with examples; tasks unlock new entries. The Tree of Knowledge (K) shows concepts by region: grey unknown, amber familiar, green mastered. A concept is mastered after 3 tasks without the third hint. Click a concept to see what it builds on and open the Codex. Mastering the whole tree earns the title SQL Archmage."),
    "Editor helpers": ("Najeď myší na slovo v kódu a uvidíš, co znamená. Paleta dílků nabízí příkazy, které už znáš. Chyba ukáže řádek, vysvětlení a jak ji opravit. Historie pokusů vrátí dřívější verzi.",
                       "Hover over a word in the code to see what it means. The snippet palette offers statements you already know. An error shows the line, an explanation and how to fix it. The attempt history brings back an earlier version."),
    "Level and experience": ("XP dostáváš za úkoly a nestvůry. Na úroveň 2 potřebuješ 100 XP, pak 150, 225, 340 a dál víc, nejvyšší je úroveň 13. Každá úroveň dá přímý bod do statistik, 2 body dovedností a víc bodů pro tabulku stats.",
                             "You gain XP from tasks and monsters. Level 2 needs 100 XP, then 150, 225, 340 and more; the cap is level 13. Each level gives a direct stat point, 2 skill points and more points for the table stats."),
    "Chests and locks": ("Dřevěná truhla se otevře hned. Železná a zlatá mají zámek: napiš dotaz nad tabulkou vstup, který projde testy. Prokletá truhla vypustí vlnu nepřátel. Truhla po bossovi dává zaručeně lepší kořist. Strážené truhly otevřeš, až padnou strážci.",
                         "A wooden chest opens at once. Iron and golden ones are locked: write a query over the table vstup that passes the tests. A cursed chest releases a wave of enemies. The chest after a boss always gives better loot. Guarded chests open once the guards fall."),
    "Camps": ("Ve venkovních oblastech je 24 táborů s truhlou. Každý má úkol: Rituál (vypni ho dotazem, stráže ale zůstanou), Poplašný zvon (zazvoní a přivolá dva bandity, poraz je), Zajatec (poraz stráže a osvoboď ho, dá ti klíč) nebo Doprovod karavany (dva kupci musí dojít živí, nepřátele můžeš porazit i zpomalit). Táboroví nepřátelé mají vlastní taktiky, viz Bestiář.",
              "There are 24 camps with a chest outdoors. Each has an objective: Ritual (switch it off with a query, the guards stay), Alarm bell (it rings and calls two bandits, defeat them), Prisoner (defeat the guards and free them for a key) or Caravan escort (two merchants must arrive alive; defeat or slow the enemies). Camp enemies have their own tactics, see the Bestiary."),
    "The smith and ore": ("Rudu najdeš v truhlách, za průzkumné pečeti a za opravy porouchaných věcí. Kovář vylepší nasazenou róbu (nebo hůlku, když róbu nemáš) o jednu vzácnost. Stojí to 2 rudy za každou úroveň a programátorskou výzvu: uprav tabulku incoming tak, aby se poškození snížilo o 25 %.",
                          "You find ore in chests, for survey seals and for repairing broken things. The smith raises your equipped robe (or wand, if you have no robe) by one rarity. It costs 2 ore per level and a coding challenge: change the table incoming so that the damage drops by 25 %."),
    "Rings": ("Máš dva sloty. Každý prsten dostává události jako zásah, zabití nestvůry, úskok nebo přesný zásah do slabiny nepřítele ('precise_hit'). Podmínkou WHERE si vyber, na kterou odpoví. Při 'shield_block' můžeš vložit akci 'recover_mana' se silou 4. Hra vrátí nejvýš 4 many jednou za 2 s.",
              "You have two slots. Each ring receives events such as a hit, a kill, a dash or a precise hit on a weakness ('precise_hit'). Use a WHERE condition to choose which to answer. On 'shield_block' you can insert the action 'recover_mana' with power 4. The game refunds at most 4 mana every 2 seconds."),
    "How gear code works": ("Každý programovatelný kus výbavy má jeden skript, který hra spustí sama: róba při zásahu, kápě před zásahem kouzlem bosse, rukavice při seslání, boty při úskoku, amulet čtyřikrát za sekundu a prsten při každé události. Akce ve výbavě (střela, léčení, štít) stojí manu stejně jako v kouzlech. Když na ně many nemáš, neprovedou se. Kód, který udělá víc kroků, než předmět dovolí, předmět přehřeje a 3 sekundy pak nefunguje.",
                            "Each programmable gear piece has one script the game runs on its own: the robe on a hit, the hood before a boss spell, the gloves on cast, the boots on dash, the amulet four times a second and the ring on every event. Actions cost mana as they do in spells. Without mana they don't happen. Code taking more steps than the item allows overheats it for 3 seconds."),
    "The variables you get": ("Skript výbavy dostane připravené tabulky. me je tvůj mág. incoming je zásah, spell je letící kouzlo bosse nebo tvoje kouzlo u rukavic, tick.dt je čas od minulého volání amuletu a event.name je událost prstenu. Tabulky incoming a spell mají jeden řádek, který upravíš příkazem UPDATE. Nic si nepamatují, při každém volání vzniknou znovu.",
                              "Gear scripts get prepared tables. me is your mage. incoming is the hit, spell is the flying boss spell, or your own spell for gloves, tick.dt is the time since the last amulet call and event.name is the ring event. The tables incoming and spell have one row that you change with UPDATE. They remember nothing and are built anew on every call."),
    "What me (Mage) can do": ("Tabulka me má od začátku sloupce x, y, face_x, face_y a level. Od fáze 2 i hp, max_hp, mana a max_mana. Akce vkládáš do tabulky actions: od začátku 'shoot' (2 many + síla), od fáze 2 'heal' (vyléčí power životů, nejvýš 100, za polovinu many), od fáze 3 'shield' (power a seconds, za polovinu síly v maně) a od fáze 5 'dash' (dx a dy, 5 many). 'recover_mana' funguje jen v prstenu při 'shield_block'.",
                              "The table me has the columns x, y, face_x, face_y and level from the start, and hp, max_hp, mana and max_mana from phase 2. You insert actions into the table actions: from the start 'shoot' (2 mana plus power), from phase 2 'heal' (restores power health, at most 100, for half as much mana), from phase 3 'shield' (power and seconds, for half the power in mana) and from phase 5 'dash' (dx and dy, 5 mana). 'recover_mana' only works in a ring on 'shield_block'."),
    "Types Damage, Spell, Vec2, Element and Event": (
        "Tabulka incoming má sloupce amount (kolik ubere), element, critical a pierce. Tabulka spell má hit, damage, element a target. Směr zapisuješ do sloupců dx a dy. Element je text malými písmeny, třeba 'fire', a událost prstenu také, třeba 'hit'. Porovnáš je pomocí =.",
        "The table incoming has the columns amount (how much it takes), element, critical and pierce. The table spell has hit, damage, element and target. A direction is written in the columns dx and dy. An element is lowercase text such as 'fire', and so is a ring event such as 'hit'. Compare them with =.",
        None, ("Tabulky zásahu a kouzla, elementy a události", "Tables of hits and spells, elements and events")),
    "Robe: onHit": ("Spustí se při každém zásahu. Uprav sloupec incoming.amount. Můžeš snížit poškození jen od určitého elementu, nebo víc, když máš málo životů. Hra nedovolí snížit víc, než je strop vzácnosti, a Magie snížení zesílí.",
                    "Runs on every hit. Change the column incoming.amount. You can soften only one element, or more when your health is low. The game never lets you exceed the rarity cap, and Magic strengthens the reduction.",
                    "UPDATE incoming\nSET amount = amount / 2\nWHERE element = 'fire';"),
    "Hood: onSpellIncoming": ("Spustí se těsně předtím, než tě zasáhne kouzlo bosse. Uprav spell.damage. Silná kouzla třeba ztlum o pevnou část. Strop snížení platí i tady.",
                              "Runs just before a boss spell hits you. Change spell.damage. You might soften strong spells by a fixed amount. The reduction cap applies here too.",
                              "UPDATE spell\nSET damage = damage - 6\nWHERE damage > 20;"),
    "Gloves: onCast": ("Spustí se při seslání tvého kouzla. Uprav spell.damage. Výsledek může být nejvýš dvojnásobek původní síly, nejméně 0. Hodí se na podmínky jako „když mám hodně many, přidej“.",
                       "Runs when you cast a spell. Change spell.damage. The result is between 0 and twice the original power. Good for conditions like 'when I have lots of mana, add more'.",
                       "UPDATE spell\nSET damage = damage + 3\nWHERE (SELECT mana > max_mana / 2 FROM me);"),
    "Boots: onDash": ("Spustí se při každém úskoku (Shift). Typicky krátký štít (od fáze 3) nebo léčení (od fáze 2). Akce stojí manu.",
                      "Runs on every dash (Shift). Typically a short shield (phase 3) or a heal (phase 2). Actions cost mana.",
                      "INSERT INTO actions (action, power, seconds)\nVALUES ('shield', 6, 1.0);"),
    "Amulet: onTick": ("Spustí se čtyřikrát za sekundu, tick.dt je 0,25. Hlídá stav: léčí, když jsou životy nízko, nebo vypisuje hodnoty akcí 'print'. Pozor, akce stojí manu při každém volání, takže dej podmínku, jinak manu rychle vyčerpáš.",
                       "Runs four times a second, tick.dt is 0.25. It can watch your state: heal when health is low, or print values with the action 'print'. Actions cost mana every call, so add a condition or you'll drain your mana.",
                       "INSERT INTO actions (action, power)\nSELECT 'heal', 2 FROM me\nWHERE hp < max_hp / 3;"),
    "Ring: onEvent and mana": ("Prsten dostane každou událost a podmínkou WHERE si vybereš, na kterou odpoví. Manu prsten vyrobit neumí, s jedinou výjimkou: při 'shield_block' (tvůj štít zachytil zásah) vrátí akce 'recover_mana' nejvýš 4 many jednou za 2 sekundy. Událost 'low_hp' přijde jednou, když klesneš pod 30 % životů. Nová přijde, až se nad 30 % vrátíš.",
                               "The ring receives every event and a WHERE condition chooses which to answer. It can't create mana, with one exception: on 'shield_block' (your shield caught a hit) the action 'recover_mana' returns at most 4 mana every 2 seconds. 'low_hp' arrives once when you fall below 30 % health, and again only after you've risen above it.",
                               code("""
                                   INSERT INTO actions (action, power)
                                   SELECT 'recover_mana', 4 FROM event WHERE name = 'shield_block';
                                   INSERT INTO actions (action, power)
                                   SELECT 'heal', 15 FROM event WHERE name = 'low_hp';
                               """)),
    "Ring: attack after an event": ("Prsten může i střílet. Třeba po každém zabití vystřel ohnivou ránu, nebo po přesném zásahu přidej druhou střelu. Když nevyplníš cíl ani směr, střela letí, kam se díváš.",
                                    "A ring can shoot too. For example fire a bolt after every kill, or add a second shot after a precise hit. Without a target or a direction the shot flies where you are looking.",
                                    code("""
                                        INSERT INTO actions (action, element, power)
                                        SELECT 'shoot', 'fire', 4 FROM event WHERE name = 'enemy_killed';
                                        INSERT INTO actions (action, element, power)
                                        SELECT 'shoot', 'arcane', 3 FROM event WHERE name = 'precise_hit';
                                    """)),
    "Common gear mistakes": ("UPDATE nebo INSERT bez WHERE proběhne pokaždé. Element, který ještě neumíš, editor odmítne a napíše, kde ho odemkneš. Akce v amuletu bez podmínky vyčerpá manu. Dotaz, který prochází mnoho řádků, předmět přehřeje. Akce 'recover_mana' mimo prsten nebo mimo 'shield_block' je chyba.",
                             "An UPDATE or INSERT without WHERE runs every time. Using an element you don't have (the editor says where to unlock it). An amulet action without a condition drains mana. A query that walks through many rows overheats the item. The action 'recover_mana' outside a ring or outside 'shield_block' is an error."),
    "Write your first shot": ("Otevři grimoár, vyber odemčený slot a vlož střelu do tabulky actions. Bez cíle a směru letí tam, kam je postava otočená. Kouzlo ulož a sešli klávesou zobrazenou u slotu. Uložení zároveň přepíše export grimoar.sql.",
                              "Open the grimoire, pick an unlocked slot and insert a shot into the table actions. Without a target or direction it flies where your character looks. Save the spell and cast it with the key shown on the slot. Saving also rewrites the grimoar.sql export.",
                              strela("fire", 10)),
    "Power, mana and spell type": ("Přehled v grimoáru ukazuje cenu many, typ kouzla, dobu obnovení a limit kódu. Strop základní síly střely závisí na hůlce. Grimoár ukáže aktuální limit a zablokuje uložení, pokud suchý běh odhalí překročení. Při seslání se síla znovu ověří. Začni Reflexem s jednou akcí. Postupem odemykáš Rituál (akce z více řádků), Velký rituál (spojení dvou zdrojů řádků) a Prastaré kouzlo (WITH RECURSIVE).",
                                   "The grimoire shows the mana cost, spell type, cooldown and code limit. The base shot power is capped by your wand. The grimoire shows the current limit and blocks saving if a dry run exceeds it. Power is checked again when casting. Start with a Reflex of one action. Later you unlock the Ritual (actions from several rows), the Grand Ritual (two row sources joined) and the Ancient Spell (WITH RECURSIVE)."),
    "Practice range and stepping": ("V grimoáru otevři Střelnici a vyzkoušej rozpracovaný kód proti uloženému. Nastav vzdálenost, odolnost a startovní manu. V knize úkolů klikni na Přehrát tento případ krok za krokem, pokud viditelný test selže. Editor ukáže, které příkazy proběhly.",
                                    "Open the Practice Range in the grimoire and try your draft against the saved spell. Set distance, toughness and starting mana. In the quest book, click Replay this case step by step when a visible test fails. The editor shows which statements ran."),
    "Boss encounters": ("Když hra nabídne hackování (F), můžeš ve zvláštním editoru přepsat zachycené kouzlo bosse. Hra se zastaví. Měnit smíš cokoliv, jen se musíš vejít do Hack Points. Kód s chybou ti vybuchne v rukou. Strážce Typů má Typový štít: tvoje kouzla mu ubírají jen pětinu poškození. Rozbité kouzlo se jen zruší. Štít zlomí jen odraz: změň target = 'player' na target = 'guardian'. Samotná změna cíle nestačí: pojistka vrací kouzlo na tebe, dokud v kódu neopravíš i chybu z látky oblasti. Kouzlo se vrátí, ubere Strážci svou sílu a na 3,5 s ho omráčí. Dvojitý náboj se odrazí jen oslabený na nejvýš 40.",
                        "When the game offers a hack (F) you can rewrite the caught boss spell in a special editor. The game stops. You may change anything as long as it fits your Hack Points. Broken code explodes in your hands. The Type Guardian has a Type Shield: your spells deal it just a fifth of the damage. A broken spell simply fizzles. Only a reflection breaks the shield: change target = 'player' to target = 'guardian'. Changing the target alone is not enough: a safeguard returns the spell to you until you also fix the mistake from the region's topic. The spell returns, hits the Guardian with its power and stuns it for 3.5 s. The double charge only reflects when weakened to 40 or less."),
    "Spell types": ("Typ určí hra podle toho, co kód při běhu udělá. Reflex: nejvýš 3 akce z jednotlivých řádků, obnovení 0,5 s. Rituál (od fáze 3): jeden INSERT … SELECT vloží akce z aspoň 2 řádků, síla ×1,6, až 12 akcí, obnovení 3 s. Velký rituál: akce ze spojení dvou zdrojů řádků, třeba CROSS JOIN, síla ×1,9, až 20 akcí, obnovení 5 s. Prastaré kouzlo (od fáze 4): akce z WITH RECURSIVE do hloubky aspoň 3, síla ×2,5, až 30 akcí, obnovení 12 s, nejvýš 2× za boj.",
                    "The game decides the type from what the code does when it runs. Reflex: at most 3 actions from single rows, 0.5 s cooldown. Ritual (phase 3): one INSERT … SELECT inserts actions from at least 2 rows, power x1.6, up to 12 actions, 3 s cooldown. Grand Ritual: actions from two joined row sources, such as CROSS JOIN, power x1.9, up to 20 actions, 5 s cooldown. Ancient Spell (phase 4): actions from WITH RECURSIVE at least 3 deep, power x2.5, up to 30 actions, 12 s cooldown, at most twice a fight.",
                    code("""
                        INSERT INTO actions (action, element, power)
                        SELECT 'shoot', 'fire', sila
                        FROM (SELECT 4 AS sila UNION ALL SELECT 5 UNION ALL SELECT 6);
                    """)),
    "Unsaved spells and export": ("Grimoár si pamatuje rozepsaný kód každého slotu zvlášť. Můžeš přepnout na jiný slot, zavřít grimoár (Esc) a vrátit se, kód tam bude. Rozepsaná verze se ukládá i s hrou. Uložit (Ctrl+S) kouzlo uloží do slotu a zároveň exportuje všechna kouzla do grimoar.sql. Vrátit uložené zahodí rozepsané změny a vrátí poslední uloženou verzi.",
                                  "The grimoire keeps each slot's draft. Switch slots, close the grimoire (Esc) and come back, the code is still there. Drafts are saved with your game. Save (Ctrl+S) stores the spell in the slot and exports every spell to grimoar.sql. Restore drops the draft and returns the last saved version."),
    "Scrolls: what you can call": ("Od začátku: akce 'shoot' a 'print', tabulka enemies s nejbližším nepřítelem, sloupce x, y, face_x, face_y a level v me a funkce RANDOM_BETWEEN. Fáze 2: sloupce hp, max_hp, mana a max_mana a akce 'heal'. Fáze 3: akce 'wait' a 'shield' a tabulka world. Fáze 5: enemies obsahuje všechny nepřátele a přibývá akce 'dash'. Fáze 7: akce 'summon'. Co ještě nemáš, editor odmítne.",
                                  "From the start: the actions 'shoot' and 'print', the table enemies with the nearest enemy, the columns x, y, face_x, face_y and level in me and the function RANDOM_BETWEEN. Phase 2: the columns hp, max_hp, mana and max_mana and the action 'heal'. Phase 3: the actions 'wait' and 'shield' and the table world. Phase 5: enemies holds every enemy and the action 'dash' is added. Phase 7: the action 'summon'. The editor rejects what you don't have yet.",
                                  code("""
                                      INSERT INTO actions (action, element, target, power)
                                      SELECT 'shoot', 'shadow', id, 8
                                      FROM enemies
                                      WHERE hp < 20
                                      ORDER BY distance LIMIT 1;
                                  """)),
    "Lightning": ("Blesk přeskočí na další blízké nepřátele. Každý další zásah je slabší.",
                  "Lightning chains to nearby enemies. Each further hit is weaker.",
                  strela("lightning", 10)),
    "Mixing elements": ("Reakce fungují od začátku. Zasáhni nepřítele jedním elementem a do 4 sekund jiným. Když třeba zasáhneš Ledem a pak Ohněm, vznikne Pára. Nejjednodušší jsou dvě střely za sebou v jednom kouzle, jako v příkladu. Oheň + Blesk = Plazma, Led + Blesk = Supravodič a další, všechny uvidíš ve Stromu dovedností (N). Reakce násobí poškození a mohou vybuchnout, zapálit zem nebo omráčit.",
                        "Reactions work from the start. Hit an enemy with one element and then another within 4 seconds. Ice then fire makes Steam, for instance. The easiest way is two shots in one spell, as in the example. Fire + Lightning = Plasma, Ice + Lightning = Superconductor and more, all shown in the Skill Tree (N). Reactions multiply damage and may explode, ignite the ground or stun.",
                        HLAVA + "VALUES ('shoot', 'ice', 5),\n       ('shoot', 'fire', 5);"),
    "Weaknesses and area damage": ("Slabinu nepřítele najdeš ve sloupci enemies.weakness. Můžeš ho dát rovnou do sloupce element. Na skupiny zkus řetězový Blesk, Výbuch ohně nebo reakci s plošným účinkem.",
                                   "An enemy's weakness is in the column enemies.weakness. You can put it straight into the column element. Against groups try chain lightning, a fire explosion or an area reaction."),
    "A locked element in code": ("Když do kouzla nebo výbavy napíšeš element, který ještě neumíš (třeba 'poison' na začátku hry), editor nebo zkušební běh to oznámí a ukáže, kde ho ve Stromu dovedností odemkneš. Kouzlo s ním nejde použít. Stejně tak tě hra upozorní na akce a sloupce, které ještě neznáš.",
                                 "If you write an element you don't have yet (like 'poison' at the start), the editor or the dry run tells you and shows where to unlock it in the Skill Tree. A spell with it cannot be used. The game also flags actions and columns you don't know yet."),
    "Stats in C++": ("Na stejné kartě můžeš upravit body v tabulce stats. Zkus předvolbu tank, běžec nebo mág a sleduj cenu a výsledky. Body pro build mají vlastní rozpočet, vyšší hodnoty stojí víc a všechny statistiky mají strop. Schválený build aktivuj tlačítkem Vtělit build.",
                     "On the same tab you can edit the points in the table stats. Try the tank, runner or mage preset and watch the cost and results. Build points have their own budget, higher values cost more and every stat has a cap. Activate an approved build with Apply build.",
                     "UPDATE stats\nSET hp = 1, speed = 0, magic = 0, mana = 0, regen = 0;",
                     ("Statistiky v SQL", "Stats in SQL")),
    "Gear with code": ("Róba: tabulka incoming při zásahu. Kápě: tabulka spell před zásahem kouzlem bosse. Rukavice: tabulka spell při seslání. Boty: akce při úskoku. Amulet: tabulka tick pravidelně. Prsten: tabulka event. Vzácnější předmět smí delší kód a víc kroků. Snížení poškození má strop podle vzácnosti (20 až 80 %).",
                       "Robe: the table incoming on a hit. Hood: the table spell before a boss spell. Gloves: the table spell on cast. Boots: actions on dash. Amulet: the table tick repeatedly. Ring: the table event. Rarer items allow longer code and more steps. Damage reduction is capped by rarity (20 to 80 %).",
                       "INSERT INTO actions (action, power)\nSELECT 'heal', 5 FROM event WHERE name = 'low_hp';"),
    "Ring events": ("'low_hp' (málo životů), 'enemy_killed' (zabitá nestvůra), 'mana_empty' (došla mana), 'hit' (zásah tebe), 'cast' (seslání), 'dash' (úskok), 'level_up' (nová úroveň), 'shield_block' (štít zachytil zásah, 'recover_mana' vrátí nejvýš 4 many za 2 s) a 'precise_hit' (zásah do slabiny nepřítele, nejvýš 4× za sekundu).",
                    "'low_hp' (low health), 'enemy_killed' (monster killed), 'mana_empty' (out of mana), 'hit' (you were hit), 'cast' (cast), 'dash' (dash), 'level_up' (new level), 'shield_block' (your shield caught a hit, 'recover_mana' returns at most 4 mana per 2 s) and 'precise_hit' (hit on an enemy weakness, at most 4 times a second)."),
    "Familiar (owl)": ("Citadela Tříd odemkne přivolání pomocníka. Kouzlo vloží akci 'summon' (10 many) a založí trigger AFTER INSERT ON ticks. Hra pak trigger spouští 4× za sekundu po dobu 15 sekund. Tabulka state patří sově a přežije mezi voláními, takže si v ní můžeš pamatovat počty. Poloha sovy je v tabulce owl. Sova umí jen 'shoot' a 'print' a střela potřebuje target, nebo dx a dy.",
                       "The Citadel of Classes unlocks summoning a familiar. The spell inserts the action 'summon' (10 mana) and creates a trigger AFTER INSERT ON ticks. The game then fires the trigger 4 times a second for 15 seconds. The table state belongs to that owl and survives between calls, so you can keep counts in it. The owl's position is in the table owl. The owl can only 'shoot' and 'print', and a shot needs a target or dx and dy.",
                       code("""
                           INSERT INTO actions (action) VALUES ('summon');

                           CREATE TRIGGER sova AFTER INSERT ON ticks
                           BEGIN
                               INSERT OR IGNORE INTO state VALUES ('ticks', 0);
                               UPDATE state SET value = value + 1 WHERE key = 'ticks';
                               INSERT INTO actions (action, element, power, dx, dy)
                               SELECT 'shoot', 'arcane', 5, 1, 0 FROM state
                               WHERE key = 'ticks' AND value % 4 = 0;
                           END;
                       """)),
    "Act 2: a real compiler": ("Od Brány Skriptů píšeš celé skripty. Příkazy se oddělují středníkem a provádějí se po řadě, takže si můžeš tabulku založit, naplnit, změnit a nakonec vypsat. Testy připraví vstupní tabulky a porovnávají výsledek. Skripty běží přímo ve hře.",
                               "From the Script Gate on you write whole scripts. Statements are separated by semicolons and run in order, so you can create a table, fill it, change it and finally print it. Tests prepare the input tables and compare the result. The scripts run inside the game.",
                               code("""
                                   CREATE TABLE platne (kg INTEGER);
                                   INSERT INTO platne SELECT kg FROM zasilky WHERE kg > 0;
                                   SELECT COUNT(*) FROM platne;
                               """), ("2. dějství: celé skripty", "Act 2: whole scripts")),
    "What Act 2 covers": ("Brána Skriptů: víc příkazů za sebou. Město Tabulek: provázané tabulky a pohledy. Sklady Přehledů: okenní funkce. Kovárna Transakcí: BEGIN, COMMIT a ROLLBACK. Soud Triggerů: triggery. Dílna Kontrol: kontrolní dotazy a zkoušky. Akademie Dotazů: WITH a rekurze. Finále: evidence Rady z několika propojených dílů.",
                          "Script Gate: several statements in a row. City of Tables: linked tables and views. Report Warehouses: window functions. Transaction Forge: BEGIN, COMMIT and ROLLBACK. Court of Triggers: triggers. Workshop of Checks: check queries and tests. Academy of Queries: WITH and recursion. Finale: the Council register made of linked parts."),
}


def fill(s):
    for key, (cs, en) in REPLIKY.items():
        s.say(key, cs, en)
    for heading, data in PRIRUCKA.items():
        s.guide_section(heading, *data)
    s.prologue(uvod)
