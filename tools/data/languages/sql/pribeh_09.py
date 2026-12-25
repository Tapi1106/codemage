"""Kancelář ztracených záznamů, oblast 9: Blažej a Judita mizí ze záznamů. Ze čtyř podezřelých nezbyl nikdo."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
BLAZEJ = person("Archivář Blažej Kolek", "Blaise Peg the Archivist", "npc_elder")
JUDITA = person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager")


def fill(s):
    s.main("r9_main", ("Jádro bez záznamu", "The Core without a Record"),
        ("Pod Věží leží chrám a v něm Jádro, kde přestávají platit pravidla, a kde sídlí Undefined Behavior. Ani o něm neexistuje žádný záznam. "
         "Strážce Jádra tě naučí poslední zbraň prvního dějství a přezkouší všechno, co umíš. Kancelář mezitím zjišťuje, koho ze čtyř klíčníků ještě mazat nezačal.",
         "Under the Tower lies a temple and in it the Core, where the rules stop applying and Undefined Behavior dwells. There is no record of it either. "
         "The Keeper of the Core will teach you the last weapon of the first act and test everything you know. Meanwhile the Office is learning which of the four "
         "keyholders has not yet been scraped."))
    s.main("r9_boss", ("Věc, o které nikdo nic nezaručuje", "The Thing Nobody Vouches For"),
        ("Undefined Behavior staví kouzla na řádcích, které do tabulky vloží a zase maže. Stiskni F a rozbij je. Vlož menší číslo, smaž rány z tabulky, nebo útok "
        "zesil tak, že ho skript sám smaže.",
         "Undefined Behavior builds its spells on rows it puts into tables and deletes again. Press F and break them. Insert a smaller number, delete the wounds "
         "from the table, or make the blow so strong that the script deletes it itself."))

    s.chain(9, OTYLIE, ("Dva jsou venku ze hry. Zbývají dva a jedna konvice.", "Two are out of the game. Two remain, and one kettle."), [
        gather(("Razítka na zemi", "Stamps on the Floor"),
            ("Druhá noc pod dohledem a ráno stráž archivu nepustila Kolka dovnitř. Že tu nikdy nepracoval. Vyhodili mu na chodbu zásuvku s razítky a otisky. "
             "Posbírej je a čti data, on je dává na všechno.",
             "Second night under watch, and this morning the archive guard would not let Peg in. He never worked there, they say. They have thrown his drawer of "
             "stamps and prints into the corridor. "
             "Gather them and read the dates, he puts one on everything."),
            ("Takže v sobotu v jedenáct stál ještě v archivu a o půlnoci u Váhy. Lhal ze studu, že kupuje pergamen bez daně. A ten poslední otisk si nepamatuje.",
             "So on Saturday at eleven he was still in the archive and at midnight at Scales's. He lied from shame at buying untaxed parchment. And the last print "
             "he does not remember at all."),
            object="find_papers", prompt=("Sebrat otisk razítka", "Pick up the stamp print"), notes=[
                ("Otisk na krajíci chleba: Přijato, sobota 23:05, B. K., archiv.", "Print on a slice of bread: Received, Saturday 23:05, B. K., archive."),
                ("Na účtence za pergamen: Přijato, sobota o půlnoci, B. K.", "Print on a receipt for parchment: Received, Saturday midnight, B. K."),
                ("Na lístečku: Opsáno v noci, strana 14, abych to napravil.", "On a scrap: Copied at night, page 14, to put it right."),
                ("Zažloutlý otisk: Vyškrtnuto po Velké vodě, B. K., učeň.", "A yellowed print: Struck out after the Great Flood, B. K., apprentice.")],
            goal=("Vysypaná zásuvka", "The emptied drawer")),
        delivery(("Pečeť bez notářky", "A Seal without a Notary"),
            ("Juditě zase nevěří nikdo její pečeť, jako by nebyla nikdy notářkou. Odnes jí ji zpátky, ať ví, že my to pořád víme.",
             "Now nobody trusts Judith's seal, as though she had never been a notary. Take it back to her, so she knows we still know."),
            to=JUDITA, prompt=("Vrátit pečeť", "Give back the seal"),
            found=("Judita: Pečeť mi nikdo nevezme, jen všichni zapomněli, co znamená. A dvě noci jsem seděla vedle tebe. Nelžu a nikoho jsem nevymazala.",
                   "Judith: Nobody can take my seal, they have only forgotten what it means. And I sat beside you both nights. I do not lie, and I have scraped nobody.")),
        riddle(("Kdo zbyl na seznamu", "Who Is Left on the List"),
            ("Váhu a Kruha už jsem škrtla. Teď mažu ty, které jsme dvě noci hlídali. Co mi na seznamu podezřelých zůstane?",
             "I have already crossed off Scales and Circle. Now I am deleting those we watched for two nights. What will be left on my list of suspects?"),
            by=OTYLIE,
            question=("Co se vypíše nakonec?", "What gets printed at the end?"),
            code="DELETE FROM podezreli\nWHERE jmeno IN (SELECT jmeno FROM hlidani);\nSELECT jmeno FROM podezreli;",
            tables={"podezreli": table("jmeno", ["Kolek"], ["Pečetní"], ["bez jména"]), "hlidani": table("jmeno", ["Kolek"], ["Pečetní"])},
            answers=["bez jména", "Kolek", "Pečetní", "NULL"],
            hint=("DELETE smaže z podezřelých jen ty, které najde v druhém seznamu.", "DELETE removes only those suspects that it finds on the other list."),
            why=("Kolek i Pečetní byli pod dohledem. Zůstal ten, kdo na druhém seznamu není.", "Peg and Seal were both under watch. What is left is the one missing "
            "from the second list."),
            thanks=("Bez jména. Žádný z klíčníků to nebyl. Hledáme někoho, kdo v knihách není vůbec, a ten klíč nepotřebuje.",
                    "No name. None of the keyholders did it. We are looking for somebody who is in no book at all, and he needs no key.")),
    ], guild=True)

    s.chain(9, person("Knotař Eduard", "Edward the Wick Maker", "npc_merchant"),
        ("Svíčky hoří, ať na ně někdo kouká, nebo ne.", "Candles burn whether anybody watches or not."), [
        repair(("Kláda před vozem s voskem", "The Log before the Wax Cart"),
            ("Na cestu, kudy vozíme vosk, spadla kláda a vůz neprojede. Učeň má na ni kouzlo, ale zatím jen očazuje mi obočí.",
             "A log has fallen across the way we bring the wax and the cart cannot pass. My apprentice has a spell for it, but so far he only singes my eyebrows."),
            by=person("Eduardův učeň Lukáš", "Edward's apprentice Luke", "npc_villager"), obstacle="log", prompt=("Opravit Lukášovo kouzlo", "Fix Luke's spell")),
        cache(("Svíčky do zásoby", "Candles for the Store"),
            ("Někdo mi platí svíčky chlebem a nechodí pro ně ve dne. Kostlivci sedí na bedně se zásobou a zámek chce nejdřív srovnané účty skladu. Zažeň je.",
             "Somebody pays for candles with bread and never calls by day. Skeletons sit on the chest holding the store and the lock wants the stock book put "
             "straight first. Chase them off."),
            ("Svíček je o tucet míň, než jsem napočítal. Ale bochníků tu leží o tucet víc. Poctivý zloděj.",
             "A dozen candles fewer than I counted. But a dozen loaves more. An honest thief."),
            enemy="skeleton", guards=3, found=("V bedně je místo svíček tucet bochníků a u nich útržek papíru: děkuju za světlo na čtení.",
                "In the chest, in place of the candles, are a dozen loaves and a scrap of paper: thank you for the light to read by."),
            own=task(("Tabulka sklad má sloupce zbozi a kusu. U zboží 'svíčka' uber 12 kusů a přidej nový řádek: 'bochník' a 12 kusů.",
                      "The table sklad (stock) has the columns zbozi (goods) and kusu (pieces). Take 12 pieces off the goods 'svíčka' and add a new row: 'bochník' with 12 pieces."),
                starter="UPDATE sklad SET kusu = kusu - 12;\nINSERT INTO sklad VALUES ('bochník', 12);\n",
                solution="UPDATE sklad SET kusu = kusu - 12\nWHERE zbozi = 'svíčka';\nINSERT INTO sklad VALUES ('bochník', 12);\n",
                tests=[show_rows({"sklad": table("zbozi kusu", ["svíčka", 40], ["knot", 100])},
                                 [["svíčka", 28], ["knot", 100], ["bochník", 12]], check="SELECT zbozi, kusu FROM sklad"),
                       show_rows({"sklad": table("zbozi kusu", ["lampa", 3], ["svíčka", 15])},
                                 [["lampa", 3], ["svíčka", 3], ["bochník", 12]], check="SELECT zbozi, kusu FROM sklad"),
                       hide_rows({"sklad": table("zbozi kusu", ["vosk", 7], ["svíčka", 12], ["olej", 20])},
                                 [["vosk", 7], ["svíčka", 0], ["olej", 20], ["bochník", 12]], "svíčky dojdou na nulu", check="SELECT zbozi, kusu FROM sklad")]),
            goal=("Bedna se svíčkami", "The candle chest")),
    ])

    s.chain(9, person("Jeskyňářka Dobromila", "Dorothea the Caver", "npc_ada"),
        ("V jeskyni není den, takže nestíhám stárnout.", "There is no day in a cave, so I never get round to ageing."), [
        hunt(("Popelavý obr", "The Ashen Giant"),
            ("Z trhliny vylezl popelavý golem a šlape mi po mapách. Poraz ho, než mi z jeskyně udělá prach.",
             "An ashen golem has climbed out of a fissure and is trampling my maps. Beat him before he turns my cave to dust."),
            ("Obr se rozsypal na drobty. Pod ním ležela pergamenová lodička, spálená na okraji. Kdo sem nosí papír?",
             "The giant has crumbled. Under him lay a parchment boat scorched at one edge. Who carries paper down here?"),
            enemy="golem", count=1, champion=("Popelavý obr", "The Ashen Giant"), strength=3.0, goal=("Trhlina", "The fissure")),
        scout(("Značky v chodbě", "Marks in the Passage"),
            ("V boční chodbě někdo čmáral uhlem. Já tam neumím číst a bojím se, že je to varování. Jdi a podívej se.",
             "Somebody has scrawled with charcoal in a side passage. I cannot read it and fear it is a warning. Go and look."),
            ("Není to varování. Jsou to jména, všechna, která tu kdo ztratil. Někdo je procvičoval, aby je neztratil úplně.",
             "No warning. They are names, every one anyone has lost down here. Somebody has been practising them so as not to lose them altogether."),
            object="rock_big", prompt=("Přečíst čmáranice", "Read the scrawl"),
            found=("Na stěně jsou dlouhé řady jmen. U každého stojí tři vykřičníky: nezapomenout.",
                   "Long rows of names cover the wall. Each has three marks after it: do not forget."),
            goal=("Boční chodba", "The side passage")),
    ])

    s.chain(9, person("Ministrantka Anděla", "Angela the Temple Girl", "npc_villager"),
        ("V chrámové matrice vidím mezery a zavírám ji rychle.", "I see gaps in the temple register and close it quickly."), [
        riddle(("Vyškrtnutí z matriky", "Crossing out the Register"),
            ("Kněz mi nařídil zapsat všechny ze Lhoty do matriky jako odstěhované. Něco jsem spletla a teď nevím, kolik lidí mám pryč. Co mi to vypíše?",
             "The priest told me to mark everyone from Lhota in the register as moved away. I have muddled something and do not know how many I now have as gone. "
             "What will this print?"),
            by=person("Starý kostelník Metoděj", "Old Sexton Methodius", "npc_elder"),
            question=("Co se vypíše?", "What gets printed?"),
            code="UPDATE matrika SET obec = 'pryč'\nWHERE obec = 'Lhota';\nSELECT COUNT(*) FROM matrika\nWHERE obec = 'pryč';",
            tables={"matrika": table("jmeno obec", ["Vít", "Lhota"], ["Ema", "Brod"], ["Jan", "Lhota"], ["Lucie", "pryč"])},
            answers=["3", "2", "1", "4"],
            hint=("Jeden už pryč byl dřív. Spočítej nejen ty, které přepsal tenhle příkaz.", "One was already marked away before. Count more than just those this statement changed."),
            why=("Přepsaní jsou dva z Lhoty a k nim Lucie, která byla pryč už dřív. Tři.", "The two from Lhota are rewritten, plus Lucie who was away already. Three."),
            thanks=("Tři odstěhovaní a dva z nich o tom nevědí. To bude muset Anděla knězi vysvětlit.", "Three moved away and two of them have no idea. Angela will "
            "have some explaining to do to the priest.")),
        repair(("Kámen u křtitelnice", "The Stone by the Font"),
            ("Ke křtitelnici spadl kus stropu a já přes něj nedosáhnu. Kamarádka na to má kouzlo, ale píše se jí v něm samo něco jiného.",
             "A bit of the ceiling has come down by the font and I cannot reach across. My friend has a spell for it, but it keeps rewriting itself."),
            by=person("Andělina kamarádka Gábina", "Angela's friend Gabby", "npc_ada"), obstacle="rock_big", prompt=("Opravit Gábinino kouzlo", "Fix Gabby's spell")),
    ])

    s.chain(9, person("Topič Hynek", "Harry the Stoker", "npc_smith"),
        ("Přikládám, dokud hoří. Hoří, dokud přikládám.", "I feed the fire while it burns. It burns while I feed it."), [
        cache(("Uhlák s háky", "The Box of Pokers"),
            ("Pohrabáče mám v bedně u pece a slizy se rozehřály a lehly si na ni. Zažeň je a otevři, než se oheň udusí.",
             "My pokers are in a box by the furnace, and slimes have warmed themselves and lain down on it. Chase them off and open it before the fire smothers."),
            ("Pohrabáče rovné, oheň dýchá. A na dně bedny ležela dětská lžíce s vyrytým E. Kdo sem nosí lžíce?",
             "Pokers straight and the fire breathing. At the bottom lay a child's spoon with an E scratched on it. Who brings spoons here?"),
            enemy="slime", guards=2, goal=("Bedna u pece", "The box by the furnace")),
        repair(("Vůz s uhlím u pece", "The Coal Cart by the Furnace"),
            ("Vůz s uhlím zarazil dveře do kotelny. Vnuk ho odkouzluje, ale vůz jen pořád couvá zpátky. Narovnej mu to.",
             "The coal cart has jammed the boiler room door. My grandson is spelling it away, but the cart keeps backing up. Set him straight."),
            by=person("Hynkův vnuk Filip", "Harry's grandson Philip", "npc_villager"), obstacle="cart", prompt=("Opravit Filipovo kouzlo", "Fix Philip's spell")),
    ])

    s.chain(9, person("Sběratel popela Mikuláš", "Nicholas the Ash Gatherer", "npc_monk"),
        ("Z popela se leccos vyčte, jen se musí zdvořile foukat.", "You can read a lot in ash, if you blow on it politely."), [
        delivery(("Ohořelý list s razítkem", "A Charred Page with a Stamp"),
            ("Z ohniště před archivem jsem vyhrabal ohořelý papír s razítkem B. K. Takhle tlačí na pero jen jeden písař. Odnes mu to, ať se podívá, co mu z minulosti shořelo.",
             "From a hearth before the archive I raked a charred page stamped B. K. Only one clerk presses his pen that hard. Take it to him, so he can see what of "
             "his past has burnt."),
            to=BLAZEJ, prompt=("Dát mu ohořelý list", "Give him the charred page"),
            found=("Blažej: To je moje mladé razítko. Kolonka se jmény je ohořelá, kolonka s domem prázdná. Ten list si nepamatuju a trne mi z něj krk.",
                   "Blaise: That is my young man's stamp. The name column is burnt, the house column empty. I do not remember this page, and it makes my neck prickle.")),
        defend(("Popel nad Jádrem", "Ash above the Core"),
            ("Nad Jádrem se zdvihá popel a bere s sebou kostlivce, co se hrabou v mé sbírce. Ubraň sklenice, než mi rozbijou tisíc let.",
             "Ash is rising over the Core and it drags up skeletons that root about in my collection. Guard the jars before they break a thousand years."),
            ("Sklenice stojí. V té nejstarší je list z jakéhosi dětského sešitu a na něm vypsané jedno písmeno pořád dokola.",
             "The jars stand. In the oldest lies a page from a child's exercise book with a single letter written over and over."),
            object="find_bottle", prompt=("Přikrýt sklenice a bránit sbírku", "Cover the jars and guard the collection"),
            waves=[("skeleton", 4), ("slime", 3), ("skeleton", 3)], goal=("Sbírka popela", "The ash collection")),
    ])
