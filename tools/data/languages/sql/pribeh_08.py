"""Kancelář ztracených záznamů, oblast 8: pod dohledem mizí ze záznamů hvězdář Ota i kupec Norbert."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
NORBERT = person("Kupec Norbert Váha", "Norbert Scales the Merchant", "npc_merchant")
OTA = person("Hvězdář Ota Kruh", "Otto Circle the Astronomer", "npc_teacher")


def fill(s):
    s.main("r8_main", ("Věž, kde se hlídá celou noc", "The Tower of the Long Watch"),
        ("Arcimág Tobiáš střeží Věž a na jejím vrcholu sídlí Generický Mág, jehož kouzla pasují na cokoli. Kancelář tu chce udělat věc, "
         "která se ještě nezkoušela: na jednu noc posadí všechny čtyři klíčníky do jedné místnosti a bude je hlídat. Pomoz učencům Věže a nauč se ptát tabulky na to, co je v jiné.",
         "Archmage Tobias guards the Tower, and at its top lives the Generic Mage whose spells fit anything. The Office means to try something never tried: "
         "for one night all four keyholders will sit in one room under watch. Help the Tower's scholars and learn to ask one table about another."))
    s.main("r8_boss", ("Mág, který pasuje všude", "The Mage that Fits Everywhere"),
        ("Generický Mág kouzlí jedním vzorem pro cokoli, kouzlem s půjčenou hodnotou a runami z knihy run. Stiskni F a rozbij je. Vnuť vzoru jiný druh hodnoty, "
         "změň půjčenou hodnotu, nebo hledej runu, která v knize není.",
         "The Generic Mage casts one pattern for anything, a spell with a borrowed value and runes from a rune book. Press F and break them. Force a different kind of value on the pattern, "
         "change the borrowed value, or look up a rune the book does not hold."))

    s.chain(8, OTYLIE, ("Nejhorší na hlídání je, že se hlídá i sám hlídač. Proto piju čaj.", "The worst thing about a watch is that the watcher watches too. Hence the tea."), [
        defend(("Noc čtyř klíčníků", "The Night of Four Keyholders"),
            ("Kolek, Váha, Pečetní a Kruh spí dnes ve věži v jedné místnosti a žádný nesmí ven. Kostlivé stráže Věže ale v noci obcházejí a myslí si, že jsou to zloději. "
             "Nepusť je k nim.",
             "Peg, Scales, Seal and Circle sleep in one room in the tower tonight and none may leave. But the tower's skeleton guards walk at night and take them for thieves. "
             "Keep them off."),
            ("Ráno nikdo nechybí, všichni čtyři chrápali. Zapisuju si: nikdo z nich nebyl celou noc na chodbě. A teď jdeme zjistit, co se v knihách změnilo.",
             "By morning nobody is missing, all four snored through. I note it down: not one of them was in the corridor all night. Now we find out what has changed in the books."),
            object="lantern_post", prompt=("Rozsvítit lucernu a hlídat dveře", "Light the lantern and guard the door"),
            waves=[("skeleton", 3), ("skeleton", 2), ("golem", 1)], goal=("Dveře noclehárny", "The dormitory door")),
        scout(("Katalog hvězd", "The Star Catalogue"),
            ("Ráno přiběhla stráž Věže, že po observatoři chodí nějaký blázen a tvrdí, že je hvězdář. Ten blázen je Ota. Podívej se do hvězdného katalogu, co tam z něj zbylo.",
             "This morning a tower guard came running about some madman wandering the observatory and claiming to be the astronomer. The madman is Otto. See what is left of him in the star catalogue."),
            ("U jeho hvězd chybí objevitel. Ota seděl s námi celou noc, takže se sám vyškrábat nemohl. Jeden klíčník venku z podezření.",
             "His stars have lost their discoverer. Otto sat with us all night, so he could not have scraped himself. One keyholder cleared."),
            object="event_lectern", prompt=("Nalistovat hvězdný katalog", "Leaf through the star catalogue"),
            found=("Vedle hvězdy „Kruhova lucerna“ stojí jen bílá skvrna a lodička. Stráž už o hvězdáři Kruhovi neslyšela.",
                   "Beside the star called Circle's Lantern there is only a white patch and a boat. The guard has never heard of Circle the astronomer."),
            goal=("Katalog hvězd", "The star catalogue")),
        riddle(("Čí je krám", "Whose Shop It Is"),
            ("Můj učedník mě ráno nechtěl pustit do krámu, prý krám patří někomu jinému. Mám tu včerejší a dnešní seznam majitelů. Kdo mi z něj vypadl?",
             "My own boy would not let me into my shop this morning, he says it belongs to somebody else. Here are yesterday's and today's list of owners. Who has dropped out?"),
            by=NORBERT,
            question=("Co dotaz vypíše?", "What does the query print?"),
            code="SELECT jmeno FROM vcera\nEXCEPT\nSELECT jmeno FROM dnes;",
            tables={"vcera": table("jmeno", ["Kolek"], ["Váha"], ["Kruh"]), "dnes": table("jmeno", ["Kolek"], ["Kruh"])},
            answers=["Váha", "Kolek", "Kruh", "NULL"],
            hint=("EXCEPT nechá jen to, co je v první tabulce a v druhé ne.", "EXCEPT keeps only what is in the first table and not in the second."),
            why=("Kolek a Kruh jsou v obou seznamech. Váha jen ve včerejším.", "Peg and Circle are on both lists. Scales is only on yesterday's."),
            thanks=("Váha. To jsem já. Celou noc jsem chrápal vedle tebe, takže já to nebyl. A učedník mi dluží omluvu.",
                    "Scales. That is me. I snored beside you all night, so it was not me. And my boy owes me an apology.")),
    ], guild=True)

    s.chain(8, person("Brusič čoček Arnold", "Arnold the Lens Grinder", "npc_elder"),
        ("Čočka nelže, jen všechno otočí.", "A lens does not lie, it only turns everything upside down."), [
        gather(("Rozsypané čočky", "Scattered Lenses"),
            ("Mám hotovou objednávku čoček a nevím, pro koho je. Stráž mi je v noci vysypala. Posbírej je, jsou z křišťálu, ať nepopraskají.",
             "I have a finished order of lenses and no idea whom it is for. A guard spilled them in the night. Gather them, they are crystal, do not let them crack."),
            ("Čočky celé. Na krabičce je napsáno: pro nové hvězdy. Kdo si je objednal, se dozvím, až přijde pro ně.",
             "Lenses whole. The box says: for the new stars. Who ordered them, I will know when he calls."),
            object="crystal_0", prompt=("Vzít čočku", "Take the lens"), count=4, goal=("Rozsypané čočky", "The scattered lenses")),
        delivery(("Krabička na observatoř", "A Box to the Observatory"),
            ("Odnes krabičku tomu, co sedí před observatoří a tvrdí, že je hvězdář. Nikdo mu to nevěří, ale čočky sedí na jeho dalekohled.",
             "Take the box to the man sitting outside the observatory who claims to be the astronomer. Nobody believes him, but the lenses fit his telescope."),
            to=OTA, prompt=("Předat krabičku", "Hand over the box"),
            found=("Ota: Moje čočky! Vidíš, ty mi věříš. A já v nich vidím bílou hvězdu nad Jádrem, která tam předevčírem nebyla.",
                   "Otto: My lenses! You see, you believe me. And through them I see a white star above the Core that was not there the day before yesterday.")),
    ])

    s.chain(8, person("Holubářka Vlasta", "Vlasta the Pigeon Keeper", "npc_villager"),
        ("Holubi nosí zprávy, které nikdo jiný číst nesmí. Ani já.", "Pigeons carry messages nobody else may read. Not even me."), [
        repair(("Kámen před holubníkem", "The Stone before the Loft"),
            ("Balvan se svalil před holubník a holubi nemůžou dovnitř. Bratr na něj zkouší kouzlo a kouzlo jen cuká.",
             "A boulder has rolled before the loft and the pigeons cannot get in. My brother is trying a spell on it, and the spell merely twitches."),
            by=person("Vlastin bratr Jiřík", "Vlasta's brother Georgie", "npc_villager"), obstacle="rock_big", prompt=("Opravit Jiříkovo kouzlo", "Fix Georgie's spell")),
        cache(("Zrní v truhle", "Grain in the Chest"),
            ("Zrní mi hlídají brouci a sami ho jedí. To není hlídání. Zažeň je a truhlu otevři, ať holubi nemají hlad.",
             "Beetles are guarding my grain and eating it too. That is not guarding. Chase them off and open the chest, so my pigeons do not starve."),
            ("Zrní zachráněno. A na dně byl holubí vzkaz bez podpisu: Nehledejte mě, jen jsem chtěl vědět, jak se jmenujete všichni.",
             "Grain saved. At the bottom lay a pigeon message with no signature: Do not look for me, I only wanted to know all your names."),
            enemy="bug", guards=3, goal=("Truhla se zrním", "The grain chest")),
    ])

    s.chain(8, person("Nosič Rupert", "Rupert the Porter", "npc_merchant"),
        ("Nahoru dvě stě schodů, dolů dvě stě jedna. Jeden se vždycky ztratí.", "Two hundred stairs up, two hundred and one down. One always goes missing."), [
        repair(("Vůz pod schodištěm", "The Cart below the Stairs"),
            ("Vůz s knihami uvízl pod schody a já ho neunesu. Známá čarodějka mi půjčila kouzlo, ale v něm se něco zpřeházelo.",
             "A cart of books is stuck below the stairs and I cannot carry it. A mage I know lent me a spell, but something in it got shuffled."),
            by=person("Kouzelnice Líba", "Mage Libby", "npc_ada"), obstacle="cart", prompt=("Opravit Líbino kouzlo", "Fix Libby's spell")),
        hunt(("Bronzový strážník", "The Bronze Watchman"),
            ("Na schodišti se probudil bronzový golem a nepouští nikoho, koho nemá v seznamu. A v seznamu už nikdo není. Poraz ho, než mi ztuhnou nohy.",
             "A bronze golem has woken on the stairs and lets through nobody who is not on his list. And nobody is left on it. Beat him before my legs seize up."),
            ("Strážník spí. Na jeho seznamu byla jen bílá místa. Buď už nikoho nezná, nebo jsme všichni vyškrábaní.",
             "The watchman sleeps. His list held nothing but blank patches. Either he knows nobody any more, or we have all been scraped."),
            enemy="golem", count=1, champion=("Bronzový Strážník", "The Bronze Watchman"), strength=3.0, goal=("Schodiště", "The stairway")),
    ])

    s.chain(8, person("Strážný observatoře Bořivoj", "Boris the Observatory Guard", "npc_guard"),
        ("Vyhazuju jen ty, co sem nepatří. Proč se mi teda nechce?", "I only throw out those who do not belong. So why do I hate doing it?"), [
        delivery(("Deka pro vyhozeného", "A Blanket for the Outcast"),
            ("Toho hvězdáře jsem vyhodil a od té doby mě hryže svědomí, i když nevím proč. Odnes mu deku, ale neříkej, že je ode mě.",
             "I threw that astronomer out and my conscience has been gnawing ever since, though I cannot say why. Take him a blanket, but do not say it is from me."),
            to=OTA, prompt=("Dát mu deku", "Give him the blanket"),
            found=("Ota: Deka od Bořivoje, že? Deset let jsme spolu po večerech hráli kostky. On si to nepamatuje, já jo. Vyřiď mu, že prohrává.",
                   "Otto: A blanket from Boris, is it? For ten years we played dice of an evening. He does not remember, I do. Tell him he is losing.")),
        repair(("Kláda u brány věže", "The Log at the Tower Gate"),
            ("Ke dveřím věže spadla kláda a já přes ni skáču jako koza. Dcera na ni má kouzlo a to jí pořád píská do uší.",
             "A log fell by the tower door and I hop over it like a goat. My daughter has a spell for it and it keeps whistling in her ears."),
            by=person("Bořivojova dcera Bětuška", "Boris's daughter Bessie", "npc_ada"), obstacle="log", prompt=("Opravit Bětuščino kouzlo", "Fix Bessie's spell")),
    ])

    s.chain(8, person("Knihvazačka Ráchel", "Rachel the Bookbinder", "npc_ada"),
        ("Vážu knihy na věčnost. Na jedné jsem si zkoušela nůž.", "I bind books for eternity. I tried my knife on one."), [
        cache(("Kniha s přezkami", "The Book with Clasps"),
            ("Knihu objednávek mi zamkli do bedny skřeti, co se prý chtějí naučit číst. Zámek pustí jen ty, kdo u mě mají aspoň jednu objednávku. Zažeň je.",
             "Goblins have locked my order book in a chest, supposedly to learn to read. The lock lets through only those with at least one order with me. Chase them off."),
            ("Kniha je zpátky. Jedna objednávka má bílou skvrnu místo jména, a k tomu vazbu z obyčejného plátna. Zaplaceno bochníkem.",
             "The book is back. One order has a white patch instead of a name, bound in plain linen. Paid for with a loaf."),
            enemy="goblin", guards=3, found=("V knize je objednávka zaplacená chlebem a vedle vyškrábané jméno.",
                "In the book there is an order paid for in bread, with the name scraped away beside it."),
            own=task(("Tabulka zakaznici má sloupec jmeno, tabulka objednavky má sloupec kdo. Vypiš zákazníky, kteří mají aspoň jednu objednávku, každého jen jednou.",
                      "The table zakaznici (customers) has the column jmeno, the table objednavky (orders) has the column kdo (who). Print the customers with at least one order, each once only."),
                starter="SELECT jmeno\nFROM zakaznici, objednavky\nWHERE objednavky.kdo = zakaznici.jmeno;\n",
                solution="SELECT jmeno\nFROM zakaznici\nWHERE EXISTS (\n    SELECT 1 FROM objednavky\n    WHERE objednavky.kdo = zakaznici.jmeno);\n",
                tests=[show_rows({"zakaznici": table("jmeno", ["Ota"], ["Vít"]), "objednavky": table("kdo", ["Ota"], ["Ota"])}, [["Ota"]]),
                       show_rows({"zakaznici": table("jmeno", ["Eva"], ["Jan"]), "objednavky": table("kdo", ["Jan"], ["Eva"])}, [["Eva"], ["Jan"]]),
                       hide_rows({"zakaznici": table("jmeno", ["Hana"]), "objednavky": table("kdo", ["Jan"])}, [], "nikdo neobjednal")]),
            goal=("Bedna s knihou", "The chest with the book")),
        scout(("Zkušební řez", "The Test Cut"),
            ("Na pultu jsem zkoušela nůž na staré desce. A teď tam vidím řezy, které nejsou moje. Koukni, ať vím, kdo mi brousil nůž.",
             "I tried my knife on an old board at the counter. Now I see cuts there that are not mine. Look, so I know who has been sharpening my blade."),
            ("Tahy pořád stejné, jedním pohybem a bez roztržení. Ten člověk se s knihami mazlí. Ať si s nimi pohraje jinde.",
             "Strokes always the same, one motion and no tearing. The man handles books tenderly. Let him be tender elsewhere."),
            object="bench", prompt=("Prohlédnout řezy", "Examine the cuts"),
            found=("Na desce jsou rovné, čisté řezy. Na hraně ulpěl bílý prach.",
                   "Straight clean cuts run across the board, with white dust on the edge."),
            goal=("Pracovní pult", "The workbench")),
    ])
