"""Kancelář ztracených záznamů, oblast 15: kontrolní dotazy. Prázdná kolonka má Blažejovo razítko."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")


def fill(s):
    s.main("r15_main", ("Dílna, kde se hledají díry", "The Workshop for Finding Holes"),
        ("Mistryně Ida neopravuje stroje naslepo, nejdřív zjistí, co je na nich rozbité. S knihami je to stejné: chyba se dá najít dotazem, když víš, jak se zeptat. "
         "Nauč se psát kontrolní dotazy, které vyhledají prázdné, dvojí a nesmyslné zápisy. Někde mezi nimi je díra, ve které chybí jedno jméno.",
         "Master Ida does not repair machines blind, first she finds out what is broken. Books are the same: a fault can be found with a query if you know how to ask. "
         "Learn to write control queries that dig out empty, doubled and nonsensical entries. Somewhere among them is the hole where one name is missing."))

    s.chain(15, OTYLIE, ("Jméno se neschová navždy. Jen dlouho.", "A name cannot hide for ever. Only for a long time."), [
        cache(("Kniha z Velké vody", "The Book of the Great Flood"),
            ("Soud chce jméno a já mám jen starou knihu z Velké vody, zavřenou v truhle s Idinými nástroji. Zámek chce najít zápisy bez domu a golemové truhlu hlídají.",
             "The court wants a name and all I have is the old book of the Great Flood, locked in a chest with Ida's tools. The lock wants the entries with no "
             "house, and golems guard the chest."),
            ("Jeden řádek bez domu a u něj razítko B. K. Ten podpis znám. Má ho náš archivář.",
             "One entry with no house and beside it the stamp B. K. I know that signature. It belongs to our archivist."),
            enemy="golem", guards=2, found=("Kniha je celá vybledlá, jen jeden řádek má čerstvě modré razítko.", "The book has faded all over, only one row still "
            "has a fresh blue stamp."),
            own=task(("Tabulka zaznamy má sloupce cislo, dum a razitko. Vypiš cislo a razitko všech zápisů, kde dum chybí (NULL), seřazené podle cislo.",
                      "The table zaznamy (records) has the columns cislo, dum and razitko. Print cislo and razitko of every entry whose dum is missing (NULL), ordered by cislo."),
                starter="SELECT cislo, razitko\nFROM zaznamy\nWHERE dum = NULL\nORDER BY cislo;\n",
                solution="SELECT cislo, razitko\nFROM zaznamy\nWHERE dum IS NULL\nORDER BY cislo;\n",
                tests=[show_rows({"zaznamy": table("cislo dum razitko", [12, "u brodu", "R. S."], [14, None, "B. K."], [15, "hájek", "N. V."])},
                                 [[14, "B. K."]], ordered=True),
                       show_rows({"zaznamy": table("cislo dum razitko", [9, None, "B. K."], [3, None, "J. P."], [5, "mlýn", "B. K."])},
                                 [[3, "J. P."], [9, "B. K."]], ordered=True),
                       hide_rows({"zaznamy": table("cislo dum razitko", [1, "dolní pec", "B. K."])}, [], "žádný zápis bez domu", ordered=True)]),
            goal=("Truhla s nástroji", "The tool chest")),
        delivery(("Stará kniha pro archiváře", "The Old Book for the Archivist"),
            ("Blažej si pamatuje jen to, co orazítkoval. Odnes mu tu knihu. Ať si to přečte vlastníma očima.",
             "Blaise only remembers what he has stamped. Take him that book. Let him read it with his own eyes."),
            to=person("Archivář Blažej Kolek", "Blaise Peg the Archivist", "npc_elder"), prompt=("Otevřít knihu na té stránce", "Open the book at that page"),
            found=("Blažej: Bylo mi sedmnáct. Škrtal jsem zatopené domy a s nimi každého, kdo neměl zapsaný dům. Jeden kluk z Polna ho neměl. Chtěl jsem ho doplnit zítra.",
                   "Blaise: I was seventeen. I struck out the drowned houses and with them everyone who had no house on record. One boy from Polno had none. I meant "
                   "to add it tomorrow.")),
        scout(("Sčítací arch z Polna", "The Polno Census"),
            ("Obecní sčítání přežilo vodu, protože ho někdo schoval do máselnice. Rozlož ho na pultu a podívej se na dům u brodu.",
             "The village census survived the water because somebody hid it in a butter churn. Spread it on the bench and look for the house by the ford."),
            ("Dvě osoby, jedno jméno. Tu Rozálii z bažin znám. Prostírá pro dva a celých čtyřicet let jí nikdo neřekl proč.",
             "Two persons, one name. I know that Rosalie from the marshes. She sets the table for two and for forty years nobody has told her why."),
            object="event_lectern", prompt=("Rozložit sčítací arch", "Spread out the census sheet"),
            found=("Polno, dům u brodu: Rozálie, osob 2. Druhý řádek je prázdný.", "Polno, the house by the ford: Rosalie, persons 2. The second line is blank."),
            goal=("Sčítací pult", "The census bench")),
    ], guild=True)

    s.chain(15, person("Mistryně Ida", "Master Ida", "npc_villager"),
        ("Nejdřív najdi, co je rozbité. Pak se teprve rozčiluj.", "Find what is broken first. Only then lose your temper."), [
        repair(("Balvan na ponku", "The Boulder on the Bench"),
            ("Balvan se skutálel na ponk, který mám vytažený před dílnou, a zavalil mi poslední soustruh. Tovaryš zkouší kouzlo, ale kámen se jen převaluje z jedné "
            "nohy stolu na druhou.",
             "A boulder has rolled onto the bench I had pulled out of the workshop and buried my last lathe. My journeyman tries a spell, but the stone only rolls "
             "from one table leg to the other."),
            by=person("Tovaryš Hubert", "Journeyman Hubert", "npc_guard"), obstacle="rock_big", prompt=("Opravit Hubertovo kouzlo", "Fix Hubert's spell")),
        riddle(("Kontrola, co nic nenajde", "The Check that Finds Nothing"),
            ("Čtyřicet let pouštím tuhle kontrolu a pokaždé je čisto. Buď v knihách nikdy nic nechybělo, nebo se ptám špatně.",
             "I have run this check for forty years and it always comes up clean. Either nothing was ever missing from the books, or I am asking badly."),
            by=person("Idin učeň Benda", "Ida's apprentice Ben", "npc_villager"),
            question=("Co se vypíše?", "What does it print?"),
            code="CREATE TABLE zapisy(jmeno TEXT, dum TEXT);\nINSERT INTO zapisy VALUES ('Jan', '3'), ('Eva', NULL);\nSELECT COUNT(*) FROM zapisy WHERE dum = NULL;",
            answers=["0", "1", "2", "NULL"],
            hint=("Zeptej se, co vyjde, když porovnáš cokoli s NULL rovnítkem.", "Ask what you get when you compare anything with NULL using an equals sign."),
            why=("Rovnost s NULL není nikdy pravda, ani u Evy. Chybějící hodnota se hledá přes IS NULL.",
                 "Equality with NULL is never true, not even for Eva. A missing value is found with IS NULL."),
            thanks=("Nula. A mistryně si čtyřicet let myslela, že má knihy v pořádku.", "Zero. And for forty years the master thought her books were in order.")),
    ])

    s.chain(15, person("Nástrojařský učeň Dalibor", "Darren the Toolmaker's Boy", "npc_villager"),
        ("Každý nástroj má svoje místo. Akorát to místo nikdo neví.", "Every tool has its place. It is just that nobody knows where."), [
        gather(("Rozházené nářadí", "Scattered Tools"),
            ("Pohádali jsme se s tovaryšem a nářadí pak lítalo vzduchem. Než to mistryně zjistí, musí být zpátky v bednách.",
             "The journeyman and I had a row and tools went flying. They have to be back in the crates before the master finds out."),
            ("Všechno je. A jedna škrabka na pergamen má v rukojeti vypálené N. V. Norbert prodává spoustu takových. Tuhle někdo koupil za bochník.",
             "All here. And one parchment scraper has N. S. burnt into the handle. Norbert sells plenty of them. This one was bought for a loaf."),
            object="find_tools", prompt=("Sbalit nářadí", "Pack up the tools"), count=5, goal=("Rozházené nářadí", "The scattered tools")),
        repair(("Kláda pro pilu", "The Log for the Saw"),
            ("Kláda pro pilu se vzpříčila přes cestu a pila od rána zahálí. Sestra na ni zkouší kouzlo, ale kláda jen couvá zpátky.",
             "A log meant for the saw has wedged across the path and the saw has stood idle since morning. My sister tries a spell, but the log only backs up again."),
            by=person("Daliborova sestra Lucka", "Darren's sister Lucy", "npc_villager"), obstacle="log", prompt=("Opravit Lucčino kouzlo", "Fix Lucy's spell")),
    ])

    s.chain(15, person("Hodinářka Libuše", "Libby the Clockmaker", "npc_elder"),
        ("Hodiny nikdy nelžou. Jen každé říkají něco jiného.", "Clocks never lie. Each one just says something different."), [
        cache(("Truhla s pérkami", "The Chest of Springs"),
            ("Truhlu s pérkami mi obsadili slizové a pérka v nich plavou jako nudle v polévce. Vyžeň je a otevři ji.",
             "Slimes have taken over my chest of springs and the springs swim in them like noodles in soup. Drive them out and open it."),
            ("Pérka sice lepí, ale jsou. Ten nejdelší natáhnu a hodiny půjdou tak rovně, že se jich leknu.",
             "The springs are sticky but here. I shall wind the longest and the clocks will run so straight it will frighten me."),
            enemy="slime_blue", guards=4, goal=("Truhla s pérkami", "The spring chest")),
        delivery(("Budík pro pošťačku", "An Alarm Clock for the Postwoman"),
            ("Tonička zaspala už třikrát a pošta leží. Opravila jsem jí budík, odnes jí ho. Ať ho postaví daleko od postele.",
             "Toni has overslept three times and the post piles up. I have mended her alarm clock, take it to her. Tell her to set it far from the bed."),
            to=person("Pošťačka Tonička", "Toni the Postwoman", "npc_messenger"), prompt=("Předat budík", "Hand over the alarm clock"),
            found=("Tonička: Zvoní? Zvoní! A na dně krabice je papírová lodička. Ta tam taky patří?",
                   "Toni: Does it ring? It rings! And there is a paper boat at the bottom of the box. Does that belong there?")),
        scout(("Dvanáct v devět večer", "Twelve at Nine in the Evening"),
            ("Zvon od našich nejstarších hodin odbíjí v devět večer dvanáct. Jdi si poslechnout, jestli mám závadu v hodinách, nebo v uších.",
             "The bell of our oldest clock strikes twelve at nine in the evening. Go and listen whether the fault is in the clock or in my ears."),
            ("Nechám je bít. Někdo si k nim brouká, a to jim sluší víc než správný čas.",
             "I will let it strike. Somebody hums along to it, and that suits it better than the right time."),
            object="event_bell", prompt=("Poslechnout odbíjení", "Listen to the striking"),
            found=("Hodiny odbíjejí dvanáct a mezi údery někdo brouká ukolébavku s mezerou uprostřed.",
                   "The clock strikes twelve and between the strokes somebody hums a lullaby with a gap in the middle."),
            goal=("Odbíjecí zvon", "The striking bell")),
    ])

    s.chain(15, person("Hlídač Mojmír", "Morris the Watchman", "npc_guard"),
        ("Hlídám dílnu a sebe. Sebe o něco méně pečlivě.", "I guard the workshop and myself. Myself a little less carefully."), [
        hunt(("Rozbitý stroj na nohou", "The Broken Machine on Legs"),
            ("Z hromady starého železa se poskládal golem, kulhá na jednu stranu a mlátí do všeho, co stojí. Jeho dva bratři mu pomáhají.",
             "A golem has put itself together out of scrap iron. It limps to one side and clouts anything that stands. Two of its brothers help."),
            ("Zase hromada železa. Tentokrát ji zalezu šrouby po kusech, ať se nám neskládá sama.",
             "A heap of iron again. This time I will screw it down piece by piece, so it cannot build itself."),
            enemy="golem", count=3, champion=("Rozbitý Pepa", "Broken Joe"), strength=3.7, goal=("Hromada železa", "The scrap heap")),
        defend(("Vlci za hranicí dříví", "Wolves behind the Woodpile"),
            ("Smečka si zvykla spát za hranicí dříví, které mistryně suší, a ona chce ráno štípat bez vlků. Zapal lucernu a zůstaň u dříví.",
             "A pack has got used to sleeping behind the wood the master is seasoning, and she wants to split it without wolves come morning. Light the lamp and stay by the woodpile."),
            ("Vlci šli. Jeden si odnesl rukavici a já mu ji přeju.",
             "The wolves left. One took a glove with him and he is welcome to it."),
            object="woodpile", prompt=("Zapálit lucernu a bránit dříví", "Light the lamp and guard the wood"),
            waves=[("wolf", 3), ("wolf", 4), ("wolf", 5)], goal=("Hranice dříví", "The woodpile")),
    ])
