"""Kancelář ztracených záznamů, oblast 10: past na písaře. Do nové knihy přibude řádek bez jména jako pozvánka."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")


def fill(s):
    s.main("r10_main", ("Brána a prázdný řádek", "The Gate and the Empty Line"),
        ("Za Jádrem stojí Brána Překladače a za ní už se nepředstírá nic: co se napíše, to se opravdu stane. Kancelář tu poprvé nebude knihu prohlížet, ale založí novou. "
         "Strážkyně Brány tě pustí dál, až ti půjde celý skript od začátku do konce.",
         "Beyond the Core stands the Compiler Gate, and past it nothing is pretence: what gets written really happens. Here, for the first time, the Office will not "
         "read a book but start one. "
         "The Gatekeeper lets you through once you can run a whole script from beginning to end."))

    s.chain(10, OTYLIE, ("Na samotáře se nestaví klec. Postaví se mu židle.", "You do not build a cage for a lonely man. You set out a chair."), [
        cache(("Pozvánka bez jména", "An Invitation without a Name"),
            ("Písař maže lidi, aby s ním někdo seděl. Tak mu nabídneme místo dřív. Založ novou knihu, zapiš do ní hosty a na konec jeden řádek beze jména. "
             "Čisté listy jsou v bedně u Brány a lapkové na ní sedí.",
             "The Scribe scrapes people so that somebody will sit with him. So we offer him a place first. Start a new book, write the guests in and leave one last line with no name. "
             "The clean pages are in a chest by the Gate and bandits are sitting on it."),
            ("Zapsáno. Do té knihy se nevejde nikdo jiný než ten, kdo jméno nemá. Teď počkáme do noci.",
             "Written. Nobody fits that line but somebody who has no name. Now we wait for nightfall."),
            enemy="bandit", guards=3, found=("Nová kniha leží na pultu. Pod hosty je jeden řádek: jméno prázdné, stav volné místo.",
                "The new book lies on the counter. Below the guests is one line: name empty, note: a free place."),
            own=task(("Založ tabulku kniha se sloupci jmeno a stav. Zapiš do ní všechny z tabulky hoste se stavem zapsán a potom jeden řádek s jménem NULL a stavem volné místo.",
                      "Create a table kniha with the columns jmeno (name) and stav (state). Write everyone from the table hoste into it with the state zapsán, then "
                      "one row with a NULL name and the state volné místo."),
                starter="CREATE TABLE kniha (jmeno TEXT, stav TEXT);\nINSERT INTO kniha (jmeno, stav)\nSELECT jmeno, 'zapsán' FROM hoste;\n",
                solution="CREATE TABLE kniha (jmeno TEXT, stav TEXT);\nINSERT INTO kniha (jmeno, stav)\nSELECT jmeno, 'zapsán' FROM hoste;\nINSERT INTO kniha "
                "(jmeno, stav)\nVALUES (NULL, 'volné místo');\n",
                tests=[show_rows({"hoste": table("jmeno", ["Prokop"])}, [["Prokop", "zapsán"], [None, "volné místo"]], check="SELECT jmeno, stav FROM kniha"),
                       show_rows({"hoste": table("jmeno", ["Šimon"], ["Zuzana"])}, [["Šimon", "zapsán"], ["Zuzana", "zapsán"], [None, "volné místo"]], check="SELECT "
                       "jmeno, stav FROM kniha"),
                       hide_rows({"hoste": table("jmeno")}, [[None, "volné místo"]], "žádní hosté", check="SELECT jmeno, stav FROM kniha")]),
            goal=("Bedna s čistými listy", "The chest of clean pages")),
        defend(("Noc u knihy", "A Night by the Book"),
            ("Lapkové se doslechli, že máme čerstvou knihu, a chtějí si v ní zapsat jména, která si vymyslí a prodají. Ty hlídej, ať knihu nikdo neotevře, dokud nepřijde on.",
             "Bandits have heard we have a fresh book and want to write in made-up names to sell. Keep guard so that nobody opens it before he comes."),
            ("Kniha čistá a nikdo cizí v ní není. Tedy kromě toho, kdo tu byl, zatímco jsme bojovali.",
             "The book is clean and no stranger is in it. Except whoever came by while we were fighting."),
            object="lantern_post", prompt=("Rozsvítit nad knihou a hlídat", "Light the lamp over the book and keep watch"),
            waves=[("bandit", 3), ("bandit", 2), ("goblin", 3)], goal=("Pult s novou knihou", "The counter with the new book")),
        scout(("Lodička mezi listy", "A Boat between the Pages"),
            ("Ten kluk s popsanými rukávy, prý Matěj, viděl v noci u pultu bílou lucernu. Podívej se do nové knihy, co tam ten někdo nechal.",
             "The lad with the written sleeves, who says he is Matthew, saw a white lantern at the counter in the night. Look into the new book and see what was left there."),
            ("Otázka místo škrabky. Poprvé nám odpověděl. Napíšu mu, že to místo patří tomu, kdo ho potřebuje.",
             "A question instead of a scraper. For the first time he has answered us. I shall write back that the place belongs to whoever needs it."),
            object="event_lectern", prompt=("Otevřít novou knihu", "Open the new book"),
            found=("V knize nic nepřibylo ani neubylo, jen u prázdného řádku leží lodička a na ní křídou: Komu to místo patří?",
                   "Nothing was added or removed, but by the empty line lies a boat with chalked words: Whom is this place for?"),
            goal=("Pult s knihou", "The counter with the book")),
    ], guild=True)

    s.chain(10, person("Mýtný Radovan", "Radovan the Toll Keeper", "npc_merchant"),
        ("Počítám, kdo projde. Včera mi vyšel o jednoho navíc.", "I count who goes by. Yesterday I got one too many."), [
        riddle(("Tabulka pocestných", "The Table of Travellers"),
            ("Učeň mi sepsal skript, kterým počítá, kolik lidí prošlo bránou. Než ho strčím výběrčímu, pověz mi, co vypíše.",
             "My apprentice has written a script that counts how many went through the gate. Before I show it to the collector, tell me what it prints."),
            by=person("Učeň Vašek", "Apprentice Wally", "npc_villager"),
            question=("Co se vypíše?", "What gets printed?"),
            code="CREATE TABLE brana (kdo TEXT);\nINSERT INTO brana VALUES ('vůz'), ('posel'), (NULL);\nSELECT COUNT(*), COUNT(kdo) FROM brana;",
            answers=["3|2", "3|3", "2|2", "2|3"],
            hint=("Hvězdička počítá řádky, jméno sloupce jen vyplněné hodnoty.", "The star counts rows, a column name counts only filled values."),
            why=("Řádky jsou tři, ale jeden pocestný nemá jméno, takže sloupec kdo má jen dva záznamy.", "There are three rows, but one traveller has no name, so "
            "the column kdo holds only two."),
            thanks=("Tři prošli, dva se představili. Toho třetího zapíšu jako Někoho.", "Three went by, two gave their names. I shall put the third down as Somebody.")),
        repair(("Kláda u mýta", "The Log at the Toll"),
            ("Kláda spadla přes cestu, kde vybírám mýto, a fronta roste. Syn ji chce odkouzlit a kláda mu jen mává větví.",
             "A log has landed across the road where I take the toll and the queue grows. My son is trying to spell it away and it only waves a branch at him."),
            by=person("Radovanův syn Miloš", "Radovan's son Miles", "npc_villager"), obstacle="log", prompt=("Opravit Milošovo kouzlo", "Fix Miles's spell")),
    ])

    s.chain(10, person("Kolářka Marta", "Martha the Wheelwright", "npc_smith"),
        ("Kulaté kolo, rovné účty. To druhé se mi nedaří.", "A round wheel and straight accounts. I am better at the first."), [
        repair(("Vůz bez kola", "A Cart without a Wheel"),
            ("Vůz bez kola se zasekl na cestě k bráně. Kamarádka ho zvedá kouzlem, ale kouzlo má díru a vůz padá.",
             "A cart without a wheel is stuck on the way to the gate. My friend is lifting it with a spell, but the spell has a hole and the cart drops."),
            by=person("Kovářka Ludiše", "Ludmilla the Smith", "npc_smith"), obstacle="cart", prompt=("Opravit Ludišino kouzlo", "Fix Ludmilla's spell")),
        gather(("Špice po kraji", "Spokes about the Place"),
            ("Náklad špic se mi rozsypal po celé cestě. Bez nich nevykoulím ani jedno kolo. Posbírej je.",
             "A load of spokes has scattered all over the road. I cannot roll out a single wheel without them. Gather them."),
            ("Všechny jsou tu. Na jedné je vyrytý podpis: Pro vůz toho, co má jen lucernu. Komu jsem to kola dělala?",
             "All here. One has words carved in it: For the cart of the man with only a lantern. Whose wheels did I make?"),
            object="woodpile", prompt=("Sebrat špice", "Pick up the spoke"), count=4, goal=("Rozsypané špice", "The scattered spokes")),
    ])

    s.chain(10, person("Kovářský učeň Jonáš", "Jonas the Smith's Boy", "npc_smith"),
        ("Mistr říká, že kováři se nepletou. Proto mě neučí.", "My master says smiths never err. That is why he does not teach me."), [
        hunt(("Struska a její čeleď", "Slag and his Household"),
            ("Skřeti si z vysypané strusky udělali hrad a jeden z nich mu kraluje. Mistr po mně chce, abych je vyhnal, a já mám jen kladivo. Pomoz mi.",
             "Goblins have built a castle of the slag heap and one is its king. My master wants me to drive them out and all I have is a hammer. Help me."),
            ("Hrad z trosek rozebrán. Na trůnu ležel otisk bochníku, ještě teplý. Tady se někdo stravuje.",
             "The slag castle is in pieces. On the throne lay the print of a loaf, still warm. Somebody eats here."),
            enemy="goblin", count=4, champion=("Struska", "Slag"), strength=3.2, goal=("Halda strusky", "The slag heap")),
        delivery(("Kladivo mistrovi", "A Hammer for the Master"),
            ("Mistr si nechal kladivo u brány a kovář bez kladiva je jen chlap s rukama. Dones mu ho, ať mi nevynadá.",
             "My master left his hammer at the gate and a smith without a hammer is just a man with hands. Take it to him, so he does not shout at me."),
            to=person("Mistr kovář Tvrdík", "Master Smith Hardy", "npc_smith"), prompt=("Vrátit kladivo", "Return the hammer"),
            found=("Tvrdík: Kladivo! Dej ho sem. A vyřiď učni, že od zítra bude kovat on. Mě bolí záda.",
                   "Hardy: My hammer! Hand it here. And tell the boy he forges from tomorrow. My back hurts.")),
    ])

    s.chain(10, person("Pekařka Jiřina", "Georgina the Pretzel Seller", "npc_baker"),
        ("Preclíky jsou kulaté dokola, aby se nesnědly dřív, než se koupí.", "Pretzels are twisted all round so nobody eats them before paying."), [
        delivery(("Preclíky pro strážkyni", "Pretzels for the Gatekeeper"),
            ("Strážkyně Brány tu stojí od rána a pro nikoho neuhne. Upekla jsem jí pytlík preclíků. Dones je, než zvlhnou.",
             "The Gatekeeper has stood here since morning and moves for nobody. I baked her a bag of pretzels. Take them before they go soft."),
            to=person("Strážkyně Brány", "Gatekeeper", "npc_knight"), prompt=("Předat preclíky", "Hand over the pretzels"),
            found=("Strážkyně: Preclíky! Jeden ti nechávám. A vyřiď Jiřině, že v noci tu chodí někdo bledý a o preclíky si řekl tak pěkně, až mi bylo líto.",
                   "Gatekeeper: Pretzels! I will leave you one. And tell Georgina that somebody pale walks here at night and asked for a pretzel so nicely that I felt sorry.")),
        cache(("Truhla na mouku", "The Flour Chest"),
            ("Skřeti mi hlídají truhlu s moukou, jako by byla jejich. Zámek zamrzl, protože na něj syčela sůva. Zažeň je a rozmraz ho.",
             "Goblins guard my flour chest as if it were theirs. The lock froze because an owl hissed at it. Chase them off and thaw it."),
            ("Mouka je bílá a suchá. Nasypu ti i do kapsy, je na pytlík preclíků dost.",
             "The flour is white and dry. I will put some in your pocket too, there is enough for a bag of pretzels."),
            enemy="goblin", guards=2, goal=("Truhla s moukou", "The flour chest")),
    ])

    s.chain(10, person("Strážný Bartoš", "Bart the Gate Guard", "npc_guard"),
        ("Kdo nemá jméno, neprojde. Až na jednoho, toho jsem pustil.", "No name, no passing. Except one, I let him by."), [
        scout(("Zářez na kůlu", "The Notch on the Post"),
            ("V noci mi prošel kolem brány někdo, koho nemám v žádné listině. Udělal jsem si zářez do kůlu u cesty, ale nevím, jestli to nebylo ve snu. Koukni.",
             "Somebody in no list of mine walked past the gate last night. I cut a notch in a post by the road, but I cannot say I did not dream it. Have a look."),
            ("Zářez tu je, takže to nebyl sen. A pod ním drobná lodička, jako by mi ji dal za to, že jsem se neptal dál.",
             "The notch is there, so it was no dream. And beneath it a small boat, as if he had paid me for asking nothing more."),
            object="mooring_post", prompt=("Prohlédnout kůl", "Check the post"),
            found=("Na kůlu je čerstvý zářez a pod ním zastrčená pergamenová lodička.",
                   "A fresh notch marks the post, with a parchment boat tucked under it."),
            goal=("Kůl se zářezem", "The notched post")),
        repair(("Balvan před branou", "The Boulder before the Gate"),
            ("Na cestu k bráně spadl balvan a vozy neprojedou. Kamarád na něj čaruje a balvan se jen uraženě kroutí.",
             "A boulder fell on the road to the gate and no cart can pass. My mate is casting at it and the boulder only squirms in offence."),
            by=person("Bartošův kamarád Libor", "Bart's mate Lionel", "npc_guard"), obstacle="rock_big", prompt=("Opravit kamarádovo kouzlo", "Fix the mate's spell")),
    ])
