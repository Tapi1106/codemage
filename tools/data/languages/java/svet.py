"""Java ve světě, Adin prolog a průvodce herním API."""
import re

from kit import code, pair


def fill(lang):
    for key, cs, en in DIALOGY:
        lang.say(key, cs, en)
    for heading, cs, en, *options in PRIRUCKA:
        lang.guide_section(heading, cs, en, *options)
    lang.prologue(prolog)


DIALOGY = (
    ("elder.ready",
     "Výborně. Strážce Typů hlídá pevnost na severu a jeho štít tlumí zásahy. Stiskni F a na označeném řádku změň `Target cil = t` na `Target cil = strazce`. Odraz ho omráčí a pak můžeš udeřit naplno.",
     "Good. The Type Guardian watches the northern fort and his shield softens hits. Press F and change `Target cil = t` to `Target cil = strazce` on the marked line. The reflection stuns him so you can strike at full power."),
    ("librarian.help",
     "Ukážu ti vlastní metody. Pak pomoz písaři, alchymistce, poslovi a architektovi. Úkoly máš v deníku (J).",
     "I'll show you how to write your own methods. Then help the scribe, alchemist, messenger and architect. Your tasks are in the journal (J)."),
    ("librarian.ready",
     "Archivář sídlí ve Velké knihovně na severu. Otevři jeho kouzlo klávesou F. U katalogu zvaž počet polic, u úderu rozhoduje také typ argumentu.",
     "The Archivist lives in the Great Library to the north. Open his spell with F. In the catalogue, look at the shelf count. For the strike, the argument type also matters."),
    ("witch.help",
     "Ukážu ti pole, seznam `ArrayList` a text. Pak pomoz rybáři, obchodníkovi, runaři a převozníkovi. Úkoly máš v deníku (J).",
     "I'll show you arrays, `ArrayList` and strings. Then help the fisher, trader, runesmith and ferryman. Your tasks are in the journal (J)."),
    ("witch.ready",
     "Hydra číhá v tůni na severu. Otevři její kouzlo klávesou F. Hlavy útočí podle pole čísel, jed se počítá ze znaků textu a rány drží seznam. Každý útok můžeš oslabit na jiném místě.",
     "The Hydra lurks in the northern pool. Open its spell with F. The heads strike by an array of numbers, the poison is counted from the characters of a text and the blows are kept in a list. Each attack has a different weak point in its code."),
    ("witch.boss",
     "Tůň je na severu. Počet hlav zjistíš z `length` a počet znaků jedu přes `length()`.",
     "The pool is to the north. Read the number of heads with `length` and the length of the poison hiss with `length()`."),
    ("witch.done",
     "Hydra je pryč. Na jihu se otevírá Propast Odkazů. Tam uvidíš, jak dvě jména ukazují na stejnou věc.",
     "The Hydra is gone. The Abyss of References opens to the south. There you will see two names point to the same thing."),
    ("warden.start",
     "Stůj na kraji, poutníku. Jsem Vesna a hlídám Propast Odkazů. Dole žije Stín. Rád dá jednomu objektu dvě jména a čeká, kdo se v tom ztratí. Chceš to zkusit?",
     "Stop at the edge, traveller. I am Vesna and I guard the Abyss of References. The Shadow lives below. It loves to give one object two names and waits to see who gets lost. Will you try?"),
    ("warden.help",
     "Ukážu ti dvě proměnné s odkazem na stejné pole. Pak pomoz kartografovi, lampáři, kovářce a sběrateli. Úkoly máš v deníku (J).",
     "I'll show you two variables referring to the same array. Then help the cartographer, lamplighter, smith and collector. Your tasks are in the journal (J)."),
    ("warden.ready",
     "Síň Stínu je na dně na jihu. Otevři jeho kouzlo klávesou F. Podívej se, které pole opravdu čte a jestli porovnává text, nebo odkazy.",
     "The Shadow's hall is at the bottom to the south. Open its spell with F. See which array it really reads and whether it compares text or references."),
    ("warden.boss",
     "Síň je po lávce dolů. Dva řetězce můžou vypadat stejně a přitom být různé objekty.",
     "Cross the footbridge down to the hall. Two strings can look identical while being separate objects."),
    ("forger.idle",
     "Každý nový ingot má vlastní formu. Oprava kopie mi teď nepřepisuje vzor.",
     "Each new ingot has its own mould. Touching up the copy now leaves the master intact."),
    ("collector.idle",
     "Ke stejné bedně vedou dvě cedulky. Co na bednu napíšu, najdu přes kteroukoli z nich.",
     "Two labels lead to the same crate. Whatever I write on it, I find through either of them."),
    ("castellan.ready",
     "Trůnní sál je v donjonu na severu. Zjisti, kterou metodu Rytíř přepisuje, jak staví pancíř a za co se dá vyměnit kopí. Jeho kouzlo otevřeš klávesou F.",
     "The throne room is in the northern keep. Look at which method the Knight overrides, how he constructs his armour and what could replace his spear. Open his spell with F."),
    ("castellan.boss",
     "Trůnní sál je v donjonu na severu. Když proměnná typu předka odkazuje na potomka, rozhoduje o volané metodě skutečný objekt.",
     "The throne room is in the northern keep. When a base reference points to a subclass object, the actual object decides which method runs."),
    ("castellan.done",
     "Rytíř padl a turnaj je tvůj. Na obzoru stojí Věž Algoritmů. Čekají tě tam generické typy, lambdy a proudy.",
     "The Knight fell and the tourney is yours. The Tower of Algorithms stands on the horizon. Generic types, lambdas and streams await."),
    ("archmage.start",
     "Vítej ve Věži Algoritmů. Jsem Tobiáš. Generický Mág nahoře skládá kouzla z proudů a generických typů. Chceš si to zkusit?",
     "Welcome to the Tower of Algorithms. I'm Tobias. The Generic Mage above us builds spells from streams and generic types. Want to try?"),
    ("archmage.help",
     "Ukážu ti lambdu a proud hodnot. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni. Úkoly máš v deníku (J).",
     "I'll show you a lambda and a stream of values. Then help the apprentice, enchanter, golem smith and oracle. Your tasks are in the journal (J)."),
    ("archmage.ready",
     "Schody na vrchol jsou na severu. Otevři kouzlo klávesou F. Zkus změnit násobek lambdy nebo vyber proudem méně run.",
     "The steps to the top are to the north. Open the spell with F. Try changing the lambda's multiplier or using the stream to accept fewer runes."),
    ("archmage.boss",
     "Vrchol je na severu. Lambda přijímá hodnotu, filtr vybírá hodnoty a až součet spouští zpracování proudu.",
     "The summit is to the north. A lambda takes a value, a filter selects values, and the sum starts processing the stream."),
    ("archmage.done",
     "Věž je volná. Teď zbývá Jádro. Tam se naučíš, co udělat, když přeruší kouzlo výjimka.",
     "The tower is free. Now only the Core remains. There you'll learn what to do when an exception interrupts a spell."),
    ("apprentice.idle",
     "Typ v závorkách mi hlídá, jaké údaje patří do které schránky.",
     "The type in angle brackets tells me which data belong in each box."),
    ("keeper.start",
     "Došel jsi do Jádra. Jsem jeho strážce. Tvor za mnou používá výjimky, aby přerušil běh kouzel. Nauč se je zachytit a zkus ho zastavit.",
     "You've reached the Core. I guard it. The creature behind me uses exceptions to interrupt spells. Learn to catch them and try to stop it."),
    ("keeper.not_ready",
     "Chrám ti děkuje. Stvůru v Jádru zdoláš, až ovládneš: {missing}. Strom Znalostí (K) ti poradí.",
     "The temple thanks you. To take on the creature in the Core, learn: {missing}. The Tree of Knowledge (K) will guide you."),
    ("keeper.ready",
     "Jádro je na jihu za předsíní. Jeho kouzla mají pojistky pro chybné argumenty a indexy. Otevři je klávesou F a použij je proti němu.",
     "The Core lies south beyond the antechamber. Its spells handle invalid arguments and indices. Open them with F and use those safeguards against it."),
    ("keeper.boss",
     "Jádro je na jihu. Když běh vyvolá výjimku, hledej, co vrátí odpovídající `catch`.",
     "The Core is to the south. When execution throws an exception, look for the result of the matching `catch`."),
    ("keeper.done",
     "Jádro se uklidnilo a první dějství končí. Za Bránou Programů tě čekají samostatné programy v Javě.",
     "The Core has settled and Act One is over. Standalone Java programs await beyond the Program Gate."),
    ("gatekeeper.start",
     "Stůj, kouzelníku. Za Bránou Programů budeš psát příkazy od prvního přečteného řádku po poslední výpis. Dones kováři zprávu a začni v kovárně.",
     "Stop, mage. Beyond the Program Gate you will write commands from the first line read to the last line printed. Take the smith a message and start at the forge."),
    ("gatekeeper.ready",
     "Vstup už umíš načíst a převést na čísla. Teď zkouška: otevři knihu průjezdů, započítej povolené vozy a vypiš výsledek.",
     "You can read input and turn it into numbers. For your trial, open the passage ledger, count the permitted carts and print the result."),
    ("gatekeeper.boss",
     "Zkouška čeká v deníku (J). Vyzkoušej konec knihy bez vozů a povoz přesně na hranici nosnosti.",
     "The trial is in the journal (J). Try an empty ledger and a cart exactly at the weight limit."),
    ("gatekeeper.done",
     "Brána je otevřená. Za ní leží Město Rozhraní, kde se cechy učí pracovat podle společné dohody.",
     "The gate is open. Beyond it lies the City of Interfaces, where guilds learn to work by a shared agreement."),
    ("forgemaster.idle",
     "Nýty jsou spočítané po tuctech. Zbytky jsem přidal k příští várce.",
     "The rivets have been counted by the dozen. I put the leftovers with the next batch."),
    ("linker.idle",
     "Vím, co přijde v každém řádku. Díky tomu celý výpis drží pohromadě.",
     "I know what each line should contain. That keeps the whole report together."),
    ("mayor.start",
     "Vítej v Městě Rozhraní. Jsem starostka Ota. Dohodneme, jak má vypadat výpočet mýta. Každý cech si pak může počítat podle sebe. Pomůžeš?",
     "Welcome to the City of Interfaces. I'm Mayor Ota. We'll agree how a toll calculation should be called. Each guild can then price its own service. Will you help?"),
    ("mayor.ready",
     "Přepravny už mají společnou dohodu. Zkouška prověří, jestli podle hmotnosti vybereš správnou přepravnu a spočítáš mýto.",
     "The carriers now share a contract. The trial checks whether you can choose a carrier by weight and total the toll."),
    ("mayor.boss",
     "Zkouška čeká v deníku (J). Obě přepravny umějí vypočítat cenu. Rozhodni, kdy zavolat kterou.",
     "The trial is in the journal (J). Both carriers can calculate a price. Decide which one to call for each parcel."),
    ("mayor.done",
     "Cechy spolupracují. Za východní branou jsou Sklady Kolekcí, kde záleží na tom, jak přehledně držíš data.",
     "The guilds are working together. The Collection Warehouses lie beyond the eastern gate, where the way you organise data matters."),
    ("notary.idle",
     "Číslo a význam pečeti už se mi v knize nepomíchají.",
     "Seal numbers and meanings will stay straight in my ledger now."),
    ("watchman.idle",
     "Při každé obchůzce sáhnu pro stejný výpočet času.",
     "I use the same time calculation on every patrol."),
    ("quartermaster.start",
     "Ve Skladech Kolekcí není radno míchat pořadník s evidencí. Jsem Mira, správkyně skladů. Ukážu ti množinu, mapu a frontu. Jdeš do toho?",
     "At the Collection Warehouses, a queue and a register do different jobs. I'm Mira, the quartermaster. I'll show you a set, a map and a queue. Shall we start?"),
    ("quartermaster.ready",
     "Evidence už drží. Teď zkouška: ve špičce se na rampě nesmí ztratit pořadí ani obsluhovat jeden vůz dvakrát za sebou bez dalšího příjezdu.",
     "The register is in order. Now for the trial: keep the order at the loading bay even at rush hour, and only serve a cart again if it returns."),
    ("quartermaster.boss",
     "Zkouška čeká v deníku (J). Vyzkoušej opakovaný příjezd během čekání a návrat po obsloužení.",
     "The trial is in the journal (J). Test a repeat arrival while a cart is waiting and a return after it has been served."),
    ("quartermaster.done",
     "Sklady odbavují povozy. Na jihu dýmá Kovárna Kopií. Tam se naučíš zachovat původní měření, i když se pracovní návrh mění.",
     "The warehouses are serving carts. The Copy Forge is smoking in the south. There you'll learn to keep the original readings while a working draft changes."),
    ("memsmith.start",
     "Vítej v Kovárně Kopií. Jsem Brok. Uchováváme předlohy, zatímco zkoušíme další odlitky. Chceš vidět, kdy je potřeba vytvořit kopii?",
     "Welcome to the Copy Forge. I'm Brok. We keep the original moulds while trying new casts. Want to see when you need to make a copy?"),
    ("memsmith.ready",
     "Umíš podržet původní záznam. Teď porovnej dvě sady hmotností před opravou a po ní.",
     "You can preserve an original record. Now compare two sets of weights, before and after the corrections."),
    ("memsmith.boss",
     "Zkouška čeká v deníku (J). Úbytek má záporné znaménko. Do počtu započítej jen kusy, které ztěžkly.",
     "The trial is in the journal (J). A loss has a negative sign. Count only items that grew heavier."),
    ("memsmith.done",
     "Výheň chladne a původní záznamy jsou v bezpečí. Nad kovárnou zasedá Soud Výjimek.",
     "The furnace is cooling and the original records are safe. The Court of Exceptions sits above the forge."),
    ("jeweler.idle",
     "Když vylepším návrh spony, starý otisk zůstane tak, jak byl.",
     "When I improve a clasp design, the old impression stays as it was."),
    ("assayer.idle",
     "Původní měření můžu kdykoli vytáhnout z truhly.",
     "I can pull the original readings from the chest whenever I need them."),
    ("judge.boss",
     "Kniha čeká v deníku (J). Jedna chyba dovolí číst dál, druhá spis uzavře. Truhla se zapečetí v obou případech.",
     "The ledger is in the journal (J). One error lets you read on, the other closes the case. The chest is sealed either way."),
    ("judge.done",
     "Rozsudek: tvůj program obstál. Za soudem je Dílna Nástrojů. Tam se naučíš, jak testem odhalit slabé místo.",
     "Verdict: your program passed. The Tool Workshop lies beyond the court. There you'll learn to expose a weak point with a test."),
    ("bailiff.idle",
     "Desky se zavřou, i když zápis přeruší chyba.",
     "The folder closes even when an error interrupts the entry."),
    ("toolmaster.start",
     "Vítej v Dílně Nástrojů. Jsem Ida. Když se stroj zadrhne, vyberu zkušební vstup a sleduju skutečný výsledek. Zkusíš to?",
     "Welcome to the Tool Workshop. I'm Ida. When a machine jams, I choose a test input and watch the actual result. Will you try?"),
    ("toolmaster.ready",
     "Tvoje zkoušky už našly chyby v dílně. Teď prověř nový posuv a oba jeho dorazy.",
     "Your checks have found faults in the workshop. Now test the new feed and both its stops."),
    ("toolmaster.boss",
     "Stroj čeká v deníku (J). Vyzkoušej, co se stane, když posuv dojede na doraz a pak se kousek vrátí.",
     "The machine is in the journal (J). Check what happens when the feed reaches a stop and then backs away a little."),
    ("toolmaster.done",
     "Posuv běží a testy ho hlídají. Za dílnou je Akademie Javy. Řeší tam výběr a přehledy z větších seznamů.",
     "The feed runs and the tests keep watch. The Java Academy lies beyond the workshop. They use larger lists to select and summarise data."),
    ("dean.start",
     "Vítej v Akademii Javy. Jsem děkanka Moderna. Ze zápisů našich výprav chceme získat přehled, podle kterého se dá rozhodovat. Přidáš se?",
     "Welcome to the Java Academy. I'm Dean Moderna. We want to turn our expedition logs into a report we can make decisions from. Will you join?"),
    ("dean.ready",
     "Umíš zpracovat měření i poznat správnou skupinu. Teď zkouška: najdi obor s nejvíc platnými minutami pozorování.",
     "You can process readings and find their group. Now for the trial: find the subject with the most valid observation minutes."),
    ("dean.boss",
     "Přehled čeká v deníku (J). Při shodě minut rozhoduje jméno oboru.",
     "The report is in the journal (J). If the times are equal, the subject name decides."),
    ("dean.done",
     "Výpravy mají grant. Zbývá Mistrovské dílo. Až budeš připraven, Rada mágů tě čeká.",
     "The expeditions have their grant. The Masterwork remains. When you're ready, the Council of Mages awaits."),
    ("lecturer.idle",
     "Výběr a sečtení výšek teď čtu ve svitku v pořadí, v jakém dávají smysl.",
     "The scroll now lists filtering and summing the heights in the order that makes sense."),
    ("student.idle",
     "V záznamu mám vždycky správný štítek u správné výšky.",
     "The right label stays with the right height in a record."),
    ("grandmaster.start",
     "Došel jsi do Síně Mistrů. Rada tě vyslechne, ale titul Arcimág Javy získáš až za hotovou práci. Předložíš Mistrovské dílo?",
     "You've reached the Hall of Masters. The Council will hear you, but the title of Java Archmage takes a finished piece of work. Will you present your Masterwork?"),
    ("grandmaster.ready",
     "Lístky a výběr dvora máš připravené. Teď je spoj do veřejného přehledu a přidej počet odmítnutých lístků.",
     "You have the slips and yard selection ready. Now combine them into a public report and count the rejected slips."),
    ("grandmaster.done",
     "Rada uznává tvé Mistrovské dílo. Až ovládneš celý Strom Znalostí, poneseš titul Arcimág Javy. Na Tabuli Mistrů tě čekají nové výzvy.",
     "The Council accepts your Masterwork. Master the whole Tree of Knowledge to earn the title of Java Archmage. New challenges await on the Masters' Board."),
    ("artisan.idle",
     "Záznamy už drží tvar a výběr dvora je připravený. Teď z nich sestav vývěsku.",
     "The records are in order and the yard selection is ready. Now turn them into a notice."),
)


PRIRUCKA = (
    ("Quests, map and bosses",
     "Mluv s postavami a v deníku sleduj aktivní úkoly. Doplň kód v Javě, spusť testy a řešení odevzdej. Mapa tě dovede k cíli a hlavní úkol otevře cestu k bossovi.",
     "Talk to characters and track active quests in the journal. Complete the Java code, run its tests and submit the solution. The map guides you to your objective and the main quest opens the way to the boss."),
    ("Language phases",
     "Vesnice začíná u čísel a výrazů. V lese přibudou podmínky, v horách cykly, ve městě vlastní metody. Bažina učí pole a text, propast odkazy, citadela třídy a věž proudy. V Jádru dojde na výjimky.",
     "The village starts with numbers and expressions. The forest adds conditions, the mountains loops and the city your own methods. The swamp teaches arrays and text, the abyss references, the citadel classes and the tower streams. The Core introduces exceptions."),
    ("Regions and bosses",
     "První dějství vede od Vesnice Proměnných až do Jádra. Druhé postupuje od Brány Programů přes Město Rozhraní, Sklady Kolekcí, Kovárnu Kopií, Soud Výjimek, Dílnu Nástrojů a Akademii Javy až k Mistrovskému dílu. Strom Znalostí (K) říká, co ještě ke zkouškám potřebuješ.",
     "Act One leads from the Village of Variables to the Core. Act Two goes from the Program Gate through the City of Interfaces, Collection Warehouses, Copy Forge, Court of Exceptions, Tool Workshop and Java Academy to the Masterwork. The Knowledge Tree (K) shows what you still need for the trials."),
    ("Exploration and both acts",
     "Venku hledej opevněné tábory a posbírej zkušenosti a výbavu. Čtyři místní strážci mají různé slabiny. V prvním dějství se učíš na kouzlech, ve druhém řešíš celé programy, spolupráci tříd a testy.",
     "Look for fortified camps outside and collect experience and gear. Four local guards have different weaknesses. Act One teaches through spells. Act Two adds whole programs, classes working together and tests."),
    ("Night regions",
     "V Bažině Polí a Propasti Odkazů je noc. Ve tmě tě nestvůry vidí jen zblízka. Oheň, blesk nebo světlo tě na tři sekundy prozradí z dálky. Led, jed a stín svítí méně.",
     "The Swamp of Arrays and the Abyss of References are night regions. In darkness monsters see you only up close. Fire, lightning or light give you away from afar for three seconds. Ice, poison and shadow are dimmer."),
    ("Where to find more help",
     "V Kodexu v deníku najdeš příklady Javy. Pojmy, které sis vyzkoušel, eviduje Strom Znalostí.",
     "Find Java examples in the journal's Codex. The Knowledge Tree tracks the concepts you have practised."),
    ("Settings and accessibility",
     "V pauze upravíš obtížnost, hlasitost, obraz, kameru, jazyk i velikost písma. Pro čtení kódu si můžeš zapnout čitelné písmo, barevné rozlišení syntaxe pro barvoslepé a vysoký kontrast.",
     "Pause to adjust difficulty, volume, graphics, the camera, language and font sizes. You can enable a readable font, colourblind syntax colours and a high-contrast theme for the editor."),
    ("Kinds of tasks",
     "V ukázce spustíš hotový kód. Jinde předpovíš výpis, doplníš výraz, seřadíš řádky, opravíš chybu nebo změníš hotovou metodu. U celého programu napiš `void main()` pro vstup a výstup. V hacku můžeš změnit cokoliv, na co ti stačí Hack Points.",
     "A demonstration lets you run finished code. Other tasks ask you to predict output, fill in an expression, order lines, fix a bug or change a working method. Write `void main()` for a complete program with input and output. In a hack you can change anything your Hack Points allow."),
    ("Codex and Tree of Knowledge",
     "Kodex ukazuje příklady Javy. Strom Znalostí (K) seskupuje pojmy podle oblasti. Po třech vyřešených úlohách bez nejsilnější nápovědy je pojem zvládnutý. K opakování slouží nástěnka.",
     "The Codex shows Java examples. The Knowledge Tree (K) groups concepts by region. A concept is mastered after three solved tasks without the strongest hint. Use the noticeboard to review."),
    ("Rings",
     "Na prsteny máš v inventáři dvě místa. Prsten reaguje na události podle svého kódu. Zásah slabiny poznáš podle `Event.PRECISE_HIT`. Při `Event.SHIELD_BLOCK` můžeš použít `me.recoverMana(4)`, nejvýš jednou za dvě sekundy.",
     "You have two ring slots. A ring reacts to events according to its code. Use `Event.PRECISE_HIT` for a hit on an enemy weakness. On `Event.SHIELD_BLOCK` you can use `me.recoverMana(4)`, at most once every two seconds."),
    ("How gear code works",
     "Hra volá metodu výbavy při příslušné události. Róba reaguje na zásah, kápě na bossovo kouzlo, rukavice na seslání, boty na úskok, amulet pravidelně a prsten podle události. Léčení, štíty a střely spotřebují manu. Při překročení limitu se předmět na tři sekundy přehřeje.",
     "The game calls a gear method on the matching event. Robes react to hits, hoods to boss spells, gloves to casts and boots to dodges. Amulets run regularly and rings receive events. Heals, shields and bolts spend mana. Exceeding the step limit overheats the item for three seconds."),
    ("The variables you get",
     "Objekt `me` představuje mága. Róba přijímá `Damage`, kápě a rukavice `Spell`, amulet čas `dt` typu `double` a prsten `Event`. Místní proměnné vzniknou znovu při každém volání.",
     "The `me` object represents the mage. A robe receives `Damage`, hoods and gloves receive `Spell`, an amulet gets a `double` time `dt` and a ring gets an `Event`. Local variables are created afresh on each call."),
    ("What me (Mage) can do",
     "Metody mága voláš přes tečku. `me.facing()` vrátí směr, `me.shoot` vystřelí, `me.heal` léčí a `me.shield` chrání. Svitky odemykají další metody. `me.recoverMana` patří prstenu s událostí `Event.SHIELD_BLOCK`.",
     "Call mage methods with a dot. `me.facing()` returns the direction, `me.shoot` fires, `me.heal` heals and `me.shield` protects. Scrolls unlock more methods. Use `me.recoverMana` in a ring on `Event.SHIELD_BLOCK`."),
    ("Types Damage, Spell, Vec2, Element and Event",
     "`Damage` má údaje amount, element, critical a pierce. `Spell` nese hit, damage, element, target, speed a count. Vektor vytvoříš přes `new Vec2(x, y)`, oheň je `Element.FIRE` a běžný zásah `Event.HIT`.",
     "`Damage` carries amount, element, critical and pierce. `Spell` carries hit, damage, element, target, speed and count. Build a vector with `new Vec2(x, y)`, use `Element.FIRE` for fire and `Event.HIT` for an ordinary hit."),
    ("Robe: onHit",
     "Róba přijme zásah, může upravit poškození a vrátí `Damage`. Vzácnost určuje největší povolené snížení.",
     "The robe receives a hit, may adjust the damage and returns `Damage`. Rarity sets the reduction cap.", code("""
        Damage onHit(Damage incoming, Mage me) {
            if (incoming.element == Element.FIRE) {
                incoming.amount = incoming.amount / 2;
            }
            return incoming;
        }
     """)),
    ("Hood: onSpellIncoming",
     "Kápě upravuje přilétající kouzlo bosse. Vrať `Spell` s novou silou. Hra uplatní limit obrany podle vzácnosti.",
     "The hood adjusts an incoming boss spell. Return `Spell` with the new power. Gear rarity limits the reduction.", code("""
        Spell onSpellIncoming(Spell spell, Mage me) {
            if (spell.damage > 20) {
                spell.damage -= 6;
            }
            return spell;
        }
     """)),
    ("Gloves: onCast",
     "Rukavice dostanou tvoje kouzlo při seslání. Vrať je s upraveným poškozením mezi nulou a dvojnásobkem původní hodnoty.",
     "The gloves receive your spell on casting. Return it with adjusted damage between zero and twice the original value.", code("""
        Spell onCast(Spell spell, Mage me) {
            if (me.mana() > me.maxMana() / 2) {
                spell.damage += 3;
            }
            return spell;
        }
     """)),
    ("Boots: onDash",
     "Boty spustí metodu při úskoku. Třeba krátký štít stojí manu a potřebuje příslušný svitek.",
     "Boots run a method on a dodge. A short shield costs mana and needs its scroll.", code("""
        void onDash(Mage me) {
            me.shield(6, 1.0);
        }
     """)),
    ("Amulet: onTick",
     "Amulet se ozývá čtyřikrát za sekundu. `dt` je čas mezi voláními. Podmínka může spustit léčení jen při nízkém zdraví.",
     "The amulet calls four times per second. `dt` is the time between calls. A condition can limit healing to low health.", code("""
        void onTick(Mage me, double dt) {
            if (me.hp() < me.maxHp() / 3) {
                me.heal(2);
            }
        }
     """)),
    ("Ring: onEvent and mana",
     "Podmínkou vyber, na kterou událost prsten odpoví. Zablokovaný zásah je `Event.SHIELD_BLOCK`, jen tehdy může prsten vrátit nejvýš 4 many jednou za dvě sekundy.",
     "Use a condition to pick an event for the ring to act on. `Event.SHIELD_BLOCK` is a blocked hit and is the event on which the ring can return up to 4 mana once every two seconds.", code("""
        void onEvent(Event e, Mage me) {
            if (e == Event.SHIELD_BLOCK) {
                me.recoverMana(4);
            }
        }
     """)),
    ("Ring: attack after an event",
     "Prsten může odpovědět střelou po porážce nepřítele. Směr zjistí přes `me.facing()`.",
     "A ring can fire after an enemy falls. It reads your direction with `me.facing()`.", code("""
        void onEvent(Event e, Mage me) {
            if (e == Event.ENEMY_KILLED) {
                me.shoot(Element.FIRE, me.facing(), 4);
            }
        }
     """)),
    ("Write your first shot",
     "V grimoáru vyber volný slot a napiš metodu `cast`. `me.facing()` míří ve směru, kterým se díváš. Ulož kouzlo a sešli ho příslušnou klávesou.",
     "Choose an unlocked grimoire slot and write a `cast` method. `me.facing()` aims wherever you face. Save and cast it using the slot's key.", code("""
        void cast(Mage me, World world) {
            me.shoot(Element.FIRE, me.facing(), 10);
        }
     """)),
    ("Boss encounters",
     "Když se nabídne hack (F), hra se zastaví a ty smíš změnit cokoliv, jen hlídej počet bodů. Kód s chybou ti vybuchne v rukou. Štít Strážce Typů tlumí tvoje zásahy. Odraz provedeš změnou `Target cil = t` na `Target cil = strazce`. Samotná změna cíle nestačí: pojistka vrací kouzlo na tebe, dokud v kódu neopravíš i chybu z látky oblasti. Odražené kouzlo omráčí strážce na 3,5 sekundy, takže můžeš udeřit naplno. Dvojitý náboj se odrazí jen při síle nejvýš 40.",
     "When a hack is offered (F), the game stops and you may edit anything within your points. Broken code explodes in your hands. The Type Guardian's shield softens your hits. To reflect his spell, change `Target cil = t` to `Target cil = strazce`. Changing the target alone is not enough: a safeguard returns the spell to you until you also fix the mistake from the region's topic. A reflected spell stuns him for 3.5 seconds, giving you time to strike at full power. The Twin Charge reflects at power 40 or below."),
    ("Spell types",
     "Typ určuje skutečný běh kouzla. Reflex používá nejvýš tři akce bez cyklu. Rituál potřebuje opakované seslání v cyklu, Velký rituál vnořené cykly a Prastaré kouzlo rekurzi.",
     "Spell type depends on what the code does. A Reflex uses at most three actions without a loop. A Ritual needs repeated casting in a loop, a Grand Ritual needs nested loops and an Ancient spell needs recursion.", code("""
        void cast(Mage me, World world) {
            for (int i = 0; i < 3; i++) {
                me.shoot(Element.FIRE, me.facing(), 4);
            }
        }
     """)),
    ("Unsaved spells and export",
     "Grimoár si pamatuje rozpracovaný kód pro každý slot. Ctrl+S uloží kouzlo a obnoví soubor `grimoar.java` v exportu. Obnovit vrátí poslední uloženou verzi.",
     "The grimoire remembers draft code for each slot. Ctrl+S saves the spell and refreshes the `grimoar.java` export. Revert restores the latest saved version."),
    ("Scrolls: what you can call",
     "Svitky odemykají volání hry. `world.nearestEnemy()` vrátí nejbližšího nepřítele nebo `null`. Před použitím `e.hp()` ověř, že máš platný odkaz.",
     "Scrolls unlock game calls. `world.nearestEnemy()` returns the nearest enemy or `null`. Check that the reference is valid before calling `e.hp()`.", code("""
        void cast(Mage me, World world) {
            Enemy e = world.nearestEnemy();
            if (e != null && e.hp() < 20) {
                me.shoot(Element.FIRE, me.facing(), 8);
            }
        }
     """)),
    ("Lightning",
     "Blesk přeskočí mezi blízkými cíli. Každý skok ubere část poškození.",
     "Lightning jumps between nearby targets. Each jump deals less damage.", code("""
        void cast(Mage me, World world) {
            me.shoot(Element.LIGHTNING, me.facing(), 10);
        }
     """)),
    ("Mixing elements",
     "Zasáhni nepřítele dvěma různými elementy během čtyř sekund. Led a oheň vytvoří páru. Další reakce najdeš ve Stromu dovedností (N).",
     "Hit an enemy with two different elements within four seconds. Ice and fire create steam. Find more reactions in the Skill Tree (N).", code("""
        void cast(Mage me, World world) {
            me.shoot(Element.ICE, me.facing(), 5);
            me.shoot(Element.FIRE, me.facing(), 5);
        }
     """)),
    ("Weaknesses and area damage",
     "Jakmile máš platný odkaz na nepřítele, jeho slabinu zjistíš přes `e.weakness()`. Proti skupinám zkus řetězový blesk nebo plošnou reakci.",
     "Once you have a valid enemy reference, read its weakness with `e.weakness()`. Against groups, try chained lightning or an area reaction."),
    ("A locked element in code",
     "Jméno jako `Element.POISON` vyžaduje odemknutý element. Pořiď ho ve Stromu dovedností nebo ze svitku. Editor označí také volání, ke kterým zatím nemáš potřebný svitek.",
     "A name such as `Element.POISON` requires the unlocked element. Obtain it in the Skill Tree or from a scroll. The editor also flags calls for which you lack the scroll."),
    ("Stats in C++",
     "V oltáři uprav metodu `build()`. Vrací `Stats` v pořadí zdraví, rychlost, magie, mana a obnova many. Rozdělení platí po uložení platného sestavení.",
     "At the altar, edit `build()`. It returns `Stats` in order: health, speed, magic, mana and mana regeneration. The allocation applies after saving a valid build.", code("""
        Stats build() {
            return new Stats(3, 0, 2, 0, 0);
        }
     """), ("Statistiky v Javě", "Stats in Java")),
    ("Gear with code",
     "U vybavení otevři editor a přečti si podpis připravené metody. Róba vrací `Damage`, kápě a rukavice `Spell`. Boty, amulet a prsten vracejí `void`. Vzácnost povolí delší kód a větší počet kroků.",
     "Open the gear editor and read the supplied method signature. Robes return `Damage`, hoods and gloves return `Spell`, and boots, amulets and rings return `void`. Higher rarity permits longer code and more steps.", code("""
        void onEvent(Event e, Mage me) {
            if (e == Event.LOW_HP) {
                me.heal(5);
            }
        }
     """)),
    ("Ring events",
     "Prsten dostává například `Event.LOW_HP`, `Event.ENEMY_KILLED`, `Event.MANA_EMPTY`, `Event.HIT`, `Event.CAST`, `Event.DASH`, `Event.LEVEL_UP`, `Event.SHIELD_BLOCK` nebo `Event.PRECISE_HIT`. Příslušnou událost vyber podmínkou.",
     "Ring events include `Event.LOW_HP`, `Event.ENEMY_KILLED`, `Event.MANA_EMPTY`, `Event.HIT`, `Event.CAST`, `Event.DASH`, `Event.LEVEL_UP`, `Event.SHIELD_BLOCK` and `Event.PRECISE_HIT`. Choose an event with a condition."),
    ("Familiar (owl)",
     "V Citadele Tříd získej svitek pomocníka a zavolej `world.summon()`. Hra volá `update` čtyřikrát za sekundu po dobu 15 sekund. Sova dostává stejnou mapu `state`, takže si v ní může pamatovat počty mezi voláními. Střely stojí manu.",
     "Unlock the familiar scroll in the Citadel of Classes and call `world.summon()`. The game calls `update` four times a second for 15 seconds. The owl gets the same `state` map so it can remember counts between calls. Shots spend mana.", code("""
        void cast(Mage me, World world) {
            world.summon();
        }
        
        void update(Familiar owl, World world, Map<String, Integer> state) {
            int kroky = state.getOrDefault("kroky", 0) + 1;
            state.put("kroky", kroky);
            if (kroky % 4 == 0) {
                owl.shoot(Element.ARCANE, new Vec2(1, 0), 5);
            }
        }
     """)),
    ("Act 2: a real compiler",
     "V druhém dějství píšeš celé programy se vstupem a výstupem. `void main()` je první spuštěná metoda. `IO.readln()` načte řádek a `IO.println()` vypíše výsledek pro testy.",
     "In Act Two you write full programs with input and output. `void main()` runs first. `IO.readln()` reads a line and `IO.println()` prints a result for the tests.", code("""
        void main() {
            int mnozstvi = Integer.parseInt(IO.readln());
            IO.println(2 * mnozstvi);
        }
     """), ("Programy a konzole v Javě", "Java programs and the console")),
    ("What Act 2 covers",
     "Za Bránou Programů tě čekají rozhraní a záznamy, mapy, množiny, fronty, kopie a výjimky. V Dílně píšeš testy a v Akademii skládáš zpracování z menších kroků. Mistrovské dílo spojí čtení, kontrolu a přehled pro Radu.",
     "Beyond the Program Gate you encounter interfaces and records, maps, sets, queues, copies and exceptions. In the Workshop you write tests and at the Academy you build processing from smaller steps. The Masterwork joins reading, validation and reporting for the Council."),
)



def zapis_javy(text):
    text = text.replace("Mage& me", "Mage me").replace("World& world", "World world")
    return re.sub(r"Element::(\[\[)?([A-Za-z]+)",
                  lambda match: "Element." + (match[1] or "") + match[2].upper(), text)


def veta(krok, klic, cs, en):
    krok[klic] = pair((cs, en))


def prolog(data):
    data["final_spell"]["code"] = zapis_javy(data["final_spell"]["code"])
    for krok in data["steps"]:
        if "spell" in krok:
            krok["spell"]["code"] = zapis_javy(krok["spell"]["code"])
        if "template" in krok:
            krok["template"] = zapis_javy(krok["template"])
        if "show" in krok:
            krok["show"] = {lang: zapis_javy(text) for lang, text in krok["show"].items()}
        match krok["id"]:
            case "element":
                veta(krok, "ada", "Změň FIRE na ICE. Tečka odděluje typ Element od jeho hodnoty.",
                     "Change FIRE to ICE. The dot separates the Element type from its value.")
                veta(krok, "goal", "Sešli ledovou střelu (Element.ICE).", "Cast an ice bolt (Element.ICE).")
                veta(krok, "help", "Přepiš FIRE na ICE, pak kouzlo ulož a sešli.",
                     "Replace FIRE with ICE, then save and cast the spell.")
                krok["solution"]["holes"] = ["ICE"]
            case "first_error":
                krok["trigger"]["code"] = "syntax"
            case "predict":
                for option in krok["predict"]["options"]:
                    if option["code"]:
                        option["code"] = f"void cast(Mage me, World world) {{\n    {zapis_javy(option['code'])}\n}}"
            case "own_line":
                krok["solution"]["holes"] = [zapis_javy(text) for text in krok["solution"]["holes"]]
            case "parsons":
                for klic in ("lines", "distractors"):
                    krok["parsons"][klic] = [zapis_javy(text) for text in krok["parsons"][klic]]
            case "hack":
                veta(krok, "help", "Proměnná sila určuje poškození. Které číslo znamená zásah bez zranění?",
                     "The sila variable determines damage. Which number makes the hit harmless?")
                veta(krok, "show", "Změň int sila = 10; na int sila = 0;",
                     "Change int sila = 10; to int sila = 0;")
                krok["solution"]["hack_replace"] = ["int sila = 10;", "int sila = 0;"]
            case "build":
                veta(krok, "ada", "U Oltáře Sebe rozděl prvních 10 bodů. Metoda build vrací nový záznam vlastností pomocí new Stats.",
                     "At the Altar of Self allocate your first 10 points. The build method returns a new set of stats using new Stats.")
                veta(krok, "help", "Oltář svítí fialově vpravo od věže. Změň čísla v new Stats a použij sestavení.",
                     "The altar glows purple east of the tower. Change the numbers in new Stats and apply the build.")
    data["skip_test"] = [
        {"q": pair(("Kolik dá v Javě 7 / 2?", "What does 7 / 2 give in Java?")),
         "options": ["3.5", "3", "4"], "correct": 1},
        {"q": pair(("Které závorky vymezují tělo metody?", "Which brackets enclose a method body?")),
         "options": ["( )", "[ ]", "{ }"], "correct": 2},
        {"q": pair(("Jak zapíšeš ledový element?", "How do you write the ice element?")),
         "options": ["Element.ICE", "ICE.Element", "Element[ICE]"], "correct": 0},
    ]
    data["skip_unlocks"] = {
        "codex": ["variables", "integer_division", "functions_basics", "elements", "semicolon", "blocks", "hacking", "build"],
        "concepts": ["variables", "integer_division"],
    }
    return data
