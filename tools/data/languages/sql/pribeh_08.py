"""Kancelář ztracených záznamů, oblast 8: pod dohledem mizí ze záznamů hvězdář Augustin i kupec Norbert."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
NORBERT = person("Kupec Norbert Váha", "Norbert Scales the Merchant", "npc_merchant")
KRYSPIN = person("Kreslíř map Kryšpín", "Crispin the Mapmaker", "npc_teacher")


def fill(s):
    s.main("r8_main", ("Věž, kde se hlídá celou noc", "The Tower of the Long Watch"),
        ("Arcimág Tobiáš střeží Věž a na jejím vrcholu sídlí Generický Mág, jehož kouzla pasují na cokoli. Kancelář tu chce udělat věc, "
         "která se ještě nezkoušela: na jednu noc posadí všechny čtyři klíčníky k jedné lucerně a bude je hlídat. Pomoz učencům Věže a nauč se ptát tabulky na to, co je v jiné.",
         "Archmage Tobias guards the Tower, and at its top lives the Generic Mage whose spells fit anything. The Office means to try something never tried: "
         "for one night all four keyholders will sit round one lantern under watch. Help the Tower's scholars and learn to ask one table about another."))
    s.main("r8_boss", ("Mág, který pasuje všude", "The Mage that Fits Everywhere"),
        ("Generický Mág si sílu půjčuje poddotazem: největší číslo z tabulky, runy ze seznamu a vzor, do kterého se vejde cokoli. Stiskni F a rozbij je. Uber mu to "
        "největší číslo, vyškrtni runu ze seznamu, nebo vzoru vnuť menší vstup.",
         "The Generic Mage borrows his power through subqueries: the largest number in a table, runes from a list and a pattern that takes anything. Press F and "
         "break them. Take away that largest number, strike a rune off the list, or feed the pattern a smaller input."))

    s.chain(8, OTYLIE, ("Nejhorší na hlídání je, že se hlídá i sám hlídač. Proto piju čaj.", "The worst thing about a watch is that the watcher watches too. Hence the tea."), [
        defend(("Noc čtyř klíčníků", "The Night of Four Keyholders"),
            ("Kolek, Váha, Pečetní a Kruh dnes spí kolem jedné lucerny a žádný se od ní nesmí hnout. Kostlivé stráže Věže ale v noci obcházejí a myslí si, že jsou to zloději. "
             "Nepusť je k nim.",
             "Peg, Scales, Seal and Circle are sleeping round one lantern tonight and none may leave it. But the tower's skeleton guards walk at night and take them for thieves. "
             "Keep them off."),
            ("Ráno nikdo nechybí, všichni čtyři chrápali. Zapisuju si: nikdo z nich se celou noc nehnul z místa. A teď jdeme zjistit, co se v knihách změnilo.",
             "By morning nobody is missing, all four snored through. I note it down: not one of them stirred all night. Now we find out what has changed in the books."),
            object="lantern_post", prompt=("Rozsvítit lucernu a hlídat spáče", "Light the lantern and guard the sleepers"),
            waves=[("skeleton", 3), ("skeleton", 2), ("golem", 1)], goal=("Nocleh klíčníků", "Where the keyholders sleep")),
        scout(("Katalog hvězd", "The Star Catalogue"),
            ("Ráno přiběhla stráž Věže, že kolem věže chodí nějaký blázen a tvrdí, že je hvězdář. Ten blázen je Augustin. Podívej se do hvězdného katalogu, co tam z něj zbylo.",
             "This morning a tower guard came running about some madman wandering round the tower and claiming to be the astronomer. The madman is Augustine. See what is "
             "left of him in the star catalogue."),
            ("U jeho hvězd chybí objevitel. Augustin seděl s námi celou noc, takže se sám vyškrábat nemohl. Jeden klíčník venku z podezření.",
             "His stars have lost their discoverer. Augustine sat with us all night, so he could not have scraped himself. One keyholder cleared."),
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
        delivery(("Krabička pro kreslíře map", "A Box for the Mapmaker"),
            ("Odnes krabičku tomu, co posedává venku a tvrdí, že tu kreslí mapy. Nikdo mu to nevěří, ale čočky mu sedí do lupy.",
             "Take the box to the man sitting outside who says he draws maps here. Nobody believes him, but the lenses fit his glass."),
            to=KRYSPIN, prompt=("Předat krabičku", "Hand over the box"),
            found=("Kryšpín: Moje čočky! Vidíš, ty mi věříš. A skrz ně vidím na své mapě bílé místo u Jádra, které tam předevčírem nebylo.",
                   "Crispin: My lenses! You see, you believe me. And through them I see a white patch on my map by the Core that was not there the day before yesterday.")),
    ])

    s.chain(8, person("Holubářka Vlasta", "Vlasta the Pigeon Keeper", "npc_villager"),
        ("Holubi nosí zprávy, které nikdo jiný číst nesmí. Ani já.", "Pigeons carry messages nobody else may read. Not even me."), [
        repair(("Kámen k holubníku", "The Stone on the Loft Path"),
            ("Balvan se svalil na cestu k holubníku a já se k holubům nedostanu. Bratr na něj zkouší kouzlo a kouzlo jen cuká.",
             "A boulder has rolled onto the way to the loft and I cannot get to my pigeons. My brother is trying a spell on it, and the spell merely twitches."),
            by=person("Vlastin bratr Přemek", "Vlasta's brother Prem", "npc_villager"), obstacle="rock_big", prompt=("Opravit Přemkovo kouzlo", "Fix Prem's spell")),
        cache(("Zrní v truhle", "Grain in the Chest"),
            ("Zrní mi hlídají brouci a sami ho jedí. To není hlídání. Zažeň je a truhlu otevři, ať holubi nemají hlad.",
             "Beetles are guarding my grain and eating it too. That is not guarding. Chase them off and open the chest, so my pigeons do not starve."),
            ("Zrní zachráněno. A na dně byl holubí vzkaz bez podpisu: Nehledejte mě, jen jsem chtěl vědět, jak se jmenujete všichni.",
             "Grain saved. At the bottom lay a pigeon message with no signature: Do not look for me, I only wanted to know all your names."),
            enemy="bug", guards=3, goal=("Truhla se zrním", "The grain chest")),
    ])

    s.chain(8, person("Nosič Rupert", "Rupert the Porter", "npc_merchant"),
        ("Nahoru dvě stě schodů, dolů dvě stě jedna. Jeden se vždycky ztratí.", "Two hundred stairs up, two hundred and one down. One always goes missing."), [
        repair(("Knihy cestou k věži", "Books Bound for the Tower"),
            ("Vůz s knihami uvízl cestou k věži a já ho neunesu. Známá čarodějka mi půjčila kouzlo, ale v něm se něco zpřeházelo.",
             "A cart of books is stuck on the way to the tower and I cannot carry it. A mage I know lent me a spell, but something in it got shuffled."),
            by=person("Kouzelnice Líba", "Mage Libby", "npc_ada"), obstacle="cart", prompt=("Opravit Líbino kouzlo", "Fix Libby's spell")),
        hunt(("Bronzový strážník", "The Bronze Watchman"),
            ("Cestou ke schodům se probudil bronzový golem a nepouští nikoho, koho nemá v seznamu. A v seznamu už nikdo není. Poraz ho, než mi ztuhnou nohy.",
             "A bronze golem has woken on the way to the stairs and lets through nobody who is not on his list. And nobody is left on it. Beat him before my legs seize up."),
            ("Strážník spí. Na jeho seznamu byla jen bílá místa. Buď už nikoho nezná, nebo jsme všichni vyškrábaní.",
             "The watchman sleeps. His list held nothing but blank patches. Either he knows nobody any more, or we have all been scraped."),
            enemy="golem", count=1, champion=("Bronzový Strážník", "The Bronze Watchman"), strength=3.0, goal=("Cesta ke schodům", "The way to the stairs")),
    ])

    s.chain(8, person("Strážný observatoře Bořivoj", "Borivoy the Observatory Guard", "npc_guard"),
        ("Vyhazuju jen ty, co sem nepatří. Proč se mi teda nechce?", "I only throw out those who do not belong. So why do I hate doing it?"), [
        delivery(("Deka pro vyhozeného", "A Blanket for the Outcast"),
            ("Toho kreslíře map jsem vyhodil a od té doby mě hryže svědomí, i když nevím proč. Odnes mu deku, ale neříkej, že je ode mě.",
             "I threw that mapmaker out and my conscience has been gnawing ever since, though I cannot say why. Take him a blanket, but do not say it is from me."),
            to=KRYSPIN, prompt=("Dát mu deku", "Give him the blanket"),
            found=("Kryšpín: Deka od Bořivoje, že? Deset let jsme spolu po večerech hráli kostky. On si to nepamatuje, já jo. Vyřiď mu, že prohrává.",
                   "Crispin: A blanket from Borivoy, is it? For ten years we played dice of an evening. He does not remember, I do. Tell him he is losing.")),
        repair(("Kláda cestou k věži", "The Log on the Tower Path"),
            ("Na cestu k věži spadla kláda a já přes ni skáču jako koza. Dcera na ni má kouzlo a to jí pořád píská do uší.",
             "A log fell across the path to the tower and I hop over it like a goat. My daughter has a spell for it and it keeps whistling in her ears."),
            by=person("Bořivojova dcera Kačka", "Borivoy's daughter Kate", "npc_ada"), obstacle="log", prompt=("Opravit Kaččino kouzlo", "Fix Kate's spell")),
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
                      "The table zakaznici (customers) has the column jmeno, the table objednavky (orders) has the column kdo (who). Print the customers with at "
                      "least one order, each once only."),
                starter="SELECT jmeno\nFROM zakaznici, objednavky\nWHERE objednavky.kdo = zakaznici.jmeno;\n",
                solution="SELECT jmeno\nFROM zakaznici\nWHERE EXISTS (\n    SELECT 1 FROM objednavky\n    WHERE objednavky.kdo = zakaznici.jmeno);\n",
                tests=[show_rows({"zakaznici": table("jmeno", ["Anna"], ["Vít"]), "objednavky": table("kdo", ["Anna"], ["Anna"])}, [["Anna"]]),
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
