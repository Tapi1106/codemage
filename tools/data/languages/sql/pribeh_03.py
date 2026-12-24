"""Kancelář ztracených záznamů, oblast 3: zmizela celá salaš U Tří sosen. V noci na neděli."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
ONDREJ = person("Bača Ondřej", "Andrew the Head Shepherd", "npc_elder")


def fill(s):
    s.main("r3_main", ("Lavinový Golem nad salaší", "The Avalanche Golem above the Fold"),
        ("Horský mudrc Orm tě naučí kouzla, která se opakují. Pomoz horníkovi, pastevkyni, staviteli mostů a strážci průsmyku. "
         "Kancelář mezitím hledá celou salaš, o které neví ani sousedi. Pak vystoupej na vrchol za Lavinovým Golemem, který sype kamení na cestu k ní.",
         "The mountain sage Orm will teach you spells that repeat. Help the miner, the shepherdess, the bridge builder and the pass guard. "
         "Meanwhile the Office is searching for a whole sheep fold that even the neighbours have forgotten. Then climb to the summit for the Avalanche Golem, which showers stones on the road to it."))
    s.main("r3_boss", ("Kameny bez konce", "Stones without End"),
        ("Golem valí kameny pořád dokola. Stiskni F a opakování mu rozbij. Buď ať neproběhne ani jednou, nebo ať neskončí nikdy. "
         "Nekonečné počítání hra zastaví a celé kouzlo se rozsype.",
         "The golem rolls stones over and over. Press F and break the repetition. Either it never runs even once, or it never ends. "
         "The game stops endless counting and the whole spell falls apart."))

    s.chain(3, OTYLIE, ("Druhé brýle se mi v horách mlží. Nebo je to mlha v knize.", "My second pair of spectacles fogs up in the hills. Or else the fog is in the book."), [
        scout(("Prostřený stůl", "The Laid Table"),
            ("Po hajném přišla sýrařka. Jejího dodavatele nikdo nezná, a přitom kolem salaše U Tří sosen pořád bečí ovce. Zaklepej a podívej se dovnitř, "
             "já zatím v archivu hledám, kdo na ten hřeben psal.",
             "After the gamekeeper came the cheesemaker. Nobody knows her supplier, yet sheep still bleat around the Three Pines fold. Knock and look inside, "
             "while I search the archive for whoever wrote about that ridge."),
            ("O jednu misku víc, než je lidí u stolu. Ten bledý s nimi jedl. Nevypadá to, že by jim chtěl ublížit. Spíš se pozval na večeři.",
             "One more bowl than there are people at the table. The pale man ate with them. It does not look as if he meant them harm. More as if he invited himself to supper."),
            object="bench", prompt=("Prohlédnout stůl u salaše", "Inspect the table at the fold"),
            found=("Na lavici u stolu stojí pět mísek pro čtyři lidi. U páté je bílý prach a pergamenová lodička.",
                   "Five bowls stand on the table by the bench for four people. By the fifth lie white dust and a parchment boat."),
            goal=("Salaš U Tří sosen", "The Three Pines fold")),
        gather(("Zvonce se jmény", "Bells with Names"),
            ("Ovce se rozběhly a nesou na krku zvonce. Na každém je vypálené něco, co by mělo stačit jako důkaz. "
             "Posbírej zvonce, které spadly, a přečti mi, co na nich stojí.",
             "The sheep have scattered with bells round their necks. Something is branded on each one that ought to be proof enough. "
             "Gather the bells that fell off and read me what they say."),
            ("Zvonce mluví jasně. Salaš patří Ondřejovi a Zuzaně, ovce se jmenují Bělka a Strakatá a nikdy je neprodali.",
             "The bells speak plainly. The fold belongs to Andrew and Susanna, the ewes are called Snowy and Speckle and were never sold."),
            object="event_bell", prompt=("Zvednout zvonec", "Pick up the bell"), notes=[
                ("Na zvonci stojí: Bělka, salaš U Tří sosen.", "The bell says: Snowy, Three Pines fold."),
                ("Druhý: Strakatá, Ondřejova, ta, co kouše.", "The second: Speckle, Andrew's, the one that bites."),
                ("Třetí má dole vyryto: Zuzaně k svatbě.", "The third is engraved: to Susanna on her wedding day."),
                ("Čtvrtý je celý od bílého prachu a bez jména.", "The fourth is dusted white all over and has no name.")]),
        delivery(("Dopis pro baču", "A Letter for the Shepherd"),
            ("Ondřej se dívá na svůj vlastní stůl, jako by tam nebyl doma. Napsala jsem mu pár řádek o něm, ať je čte nahlas. Odnes mu je.",
             "Andrew stares at his own table as if he did not live there. I have written him a few lines about himself to read aloud. Take them over."),
            to=ONDREJ, prompt=("Přečíst mu, kdo je", "Read him who he is"),
            found=("Ondřej: Zuzano, to jsme my! Ten bledý u stolu broukal ukolébavku, spi, spi a uprostřed mlčel. To bylo v noci na neděli, mám to zářezem na holi.",
                   "Andrew: Susanna, that is us! The pale man at the table hummed a lullaby, hush, hush, and went quiet in the middle. It was Saturday night, I cut it on my stick.")),
        defend(("Noc u salaše", "A Night at the Fold"),
            ("Salaš, o které nikdo neví, nikdo nehlídá, a vlci to čichají. Zapal oheň u ohrady a vydrž s ní do rána. Ondřej už neví, kde má vidle.",
             "A fold nobody knows about has nobody watching it, and the wolves can smell that. Light a fire by the pen and hold out till morning. Andrew no longer knows where his pitchfork is."),
            ("Zářez na holi a jeho vzpomínka sedí. Noc na neděli si zapamatuj. Do královských knih se dá jen s klíčem a klíčníci sedí ve Městě.",
             "The notch on his stick agrees with his memory. Remember Saturday night. The royal books only open with a key, and the keyholders live in the City."),
            object="torch", prompt=("Zapálit oheň a bránit ohradu", "Light the fire and guard the pen"),
            waves=[("wolf", 2), ("wolf", 3), ("goblin", 2)], goal=("Ohrada u salaše", "The pen at the fold")),
    ], guild=True)

    s.chain(3, person("Horský vůdce Ctibor", "Stibor the Mountain Guide", "npc_guard"),
        ("Vodím lidi přes hory. Hlavně zpátky.", "I lead people over the mountains. Mainly back again."), [
        trial(("Tři runy na hřebeni", "Three Runes on the Ridge"),
            ("Na hřebeni stojí tři runy a svítí v mlze pocestným. Po lavině se rozladily. Každá potřebuje o jeden pulz víc než ta před ní. Seřiď je.",
             "Three runes stand on the ridge and light the way for travellers in fog. The avalanche knocked them out of tune. Each needs one more pulse than the one before it. Set them right."),
            ("Seřídit tři runy", "Tune the three runes"),
            task(("Tabulka runy má sloupec pulzy, jeden řádek pro každou runu. Vypiš, kolik pulzů dohromady je potřeba nabít.",
                  "The table runy has the column pulzy (pulses), one row per rune. Print how many pulses must be charged altogether."),
                starter="SELECT pulzy\nFROM runy;\n",
                solution="SELECT SUM(pulzy)\nFROM runy;\n",
                tests=[show_rows({"runy": table("pulzy", [1], [2], [3])}, [[6]]),
                       show_rows({"runy": table("pulzy", [4], [5])}, [[9]]),
                       hide_rows({"runy": table("pulzy", [7])}, [[7]], "jediná runa")])),
        cache(("Lano v puklině", "The Rope in the Crack"),
            ("Jisticí lano mám v truhle ve skalní puklině a kozorožci tam nebydlí, tam bydlí skřeti. Zažeň je a otevři zámek, ať můžu pocestné zase tahat nahoru.",
             "My safety rope is in a chest in a crack in the rock, and no ibex live there, goblins do. Chase them out and open the lock, so I can haul travellers up again."),
            ("Lano celé, uzly drží. Ostatně jeden pocestný mi povídal, že viděl bledého člověka, jak si dolů pomáhá po mém laně.",
             "Rope whole and knots holding. One traveller did tell me about a pale man climbing down on it."),
            enemy="goblin", guards=2, goal=("Skalní puklina", "The crack in the rock")),
    ])

    s.chain(3, person("Sýrařka Běta", "Betty the Cheesemaker", "npc_baker"),
        ("Na hrnec mléka čekám už týden. Sýr se sám neudělá.", "I have waited a week for a pail of milk. Cheese does not make itself."), [
        riddle(("Tři nejlepší ovce", "The Three Best Ewes"),
            ("Ovce, co dávají nejvíc mléka, chci jmenovat jako první. Dcera to napsala na tabulku, jenže počítá od konce. Co jí vyjde?",
             "I want to name the ewes that give the most milk first. My daughter wrote it on a slate, only she counts from the far end. What does she get?"),
            by=person("Dcera Verunka", "Daughter Vera", "npc_villager"),
            question=("Co dotaz vypíše?", "What does the query print?"),
            code="SELECT jmeno FROM ovce\nORDER BY mleko DESC\nLIMIT 1;",
            tables={"ovce": table("jmeno mleko", ["Bělka", 3], ["Strakatá", 7], ["Kudrna", 5])},
            answers=["Strakatá", "Bělka", "Kudrna", "7"],
            hint=("DESC řadí od největšího. LIMIT vezme jen kousek od začátku.", "DESC sorts from the largest. LIMIT takes only a piece from the front."),
            why=("Od největšího stojí první Strakatá se sedmi. Vypisuje se jméno, ne číslo.", "Sorted from largest, Speckle with seven comes first. It prints the name, not the number."),
            thanks=("Strakatá! Ta kouše, ale dojí za tři. Jdu si pro vědro.", "Speckle! She bites, but she milks for three. Off to fetch a pail.")),
        repair(("Vůz se sýry", "The Cheese Cart"),
            ("Vůz se sýry uvázl napříč stezkou a hrozí, že sýry začnou zrát na místě. Učeň ho chce odkouzlit, ale něco tam má špatně.",
             "The cheese cart is stuck across the path and the cheeses threaten to ripen on the spot. My apprentice wants to spell it away, but something is off."),
            by=person("Sýrařčin učeň Štěpán", "The cheesemaker's apprentice Stephen", "npc_villager"), obstacle="cart", prompt=("Opravit Štěpánovo kouzlo", "Fix Stephen's spell")),
    ])

    s.chain(3, person("Havíř Lubomír", "Lubomir the Miner", "npc_smith"),
        ("V dole je tma a ticho. To mi vyhovuje, dokud ticho nechrápe.", "It is dark and quiet down the mine. That suits me, as long as the quiet does not snore."), [
        cache(("Lampa v závalu", "The Lamp in the Rubble"),
            ("Po lavině mi v ústí štoly zůstala bedna s lampami. Sedí kolem ní kostlivci a zámek chce vědět, kolik lamp ještě má olej a kolik ho je dohromady. Pusť mě k ní.",
             "After the avalanche a chest of lamps was left at the mouth of the gallery. Skeletons sit round it and the lock wants to know how many lamps still have oil and how much there is altogether. Get me to it."),
            ("Lampy svítí. V té druhé někdo nechal lístek: Díky za oheň, zapsal jsem si tě. Kdo si mě zapisuje, to nevím.",
             "The lamps burn. Somebody left a slip in the second one: Thanks for the fire, I have written you down. Who writes me down, I do not know."),
            enemy="skeleton", guards=2,
            own=task(("Tabulka lampy má sloupce cislo a olej. Vypiš počet lamp, ve kterých je olej (víc než 0), a součet jejich oleje.",
                      "The table lampy (lamps) has the columns cislo (number) and olej (oil). Print how many lamps have oil in them (more than 0) and the sum of that oil."),
                starter="SELECT COUNT(*), SUM(olej)\nFROM lampy;\n",
                solution="SELECT COUNT(*), SUM(olej)\nFROM lampy\nWHERE olej > 0;\n",
                tests=[show_rows({"lampy": table("cislo olej", [1, 4], [2, 0], [3, 3])}, [[2, 7]]),
                       show_rows({"lampy": table("cislo olej", [1, 5], [2, 1], [3, 2])}, [[3, 8]]),
                       hide_rows({"lampy": table("cislo olej", [1, 0], [2, 6])}, [[1, 6]], "jedna lampa je prázdná")]),
            goal=("Ústí štoly", "The gallery mouth")),
        hunt(("Kamenný strýc", "Stone Uncle"),
            ("Z lomu vylezl golem a sedl si na koleje. Vozík neprojede a já nemám čím. Rozsyp ho.",
             "A golem has climbed out of the quarry and sat down on the rails. The cart cannot get past and I have no way to do it. Break him up."),
            ("Koleje volné. A v jeho drobtech ležel kus pergamenu s křížkem. Dám ho tvé inspektorce.",
             "The rails are clear. And among his crumbs lay a scrap of parchment with a cross on it. I will give it to your inspector."),
            enemy="golem", count=1, champion=("Kamenný Strýc", "Stone Uncle"), strength=2.0, goal=("Koleje u lomu", "The rails by the quarry")),
    ])

    s.chain(3, person("Mostařka Hedvika", "Hedwig the Bridge Woman", "npc_ada"),
        ("Každé prkno si pamatuje, kdo na něm stál.", "Every plank remembers who stood on it."), [
        repair(("Trám na mostě", "The Beam on the Bridge"),
            ("Na můstku leží spadlý trám a nikdo na druhou stranu. Můj syn zkouší kouzlo na zvedání, ale trám jen nadskočí a zas spadne. Oprav mu to.",
             "A fallen beam lies on the footbridge and nobody gets across. My son is trying a lifting spell, but the beam only hops and drops again. Fix it for him."),
            by=person("Hedvičin syn Patrik", "Hedwig's son Patrick", "npc_villager"), obstacle="log", prompt=("Opravit synovo kouzlo", "Fix her son's spell")),
        scout(("Jméno vyryté do prkna", "A Name Cut in a Plank"),
            ("Na starém mostku je vyrytý dlouhý řádek jmen a u jednoho je čerstvý bílý poprašek. Ohledej ho, ať vím, jestli ho mám nechat vyrytý.",
             "A long row of names is cut into the old footbridge and one of them has a fresh white dusting. Look at it, so I know whether to leave it carved."),
            ("Takže Zuzana. Zuzanu na prkně nechám a do knihy ji pak někdo vrátí, že ano?",
             "Susanna, then. I will leave Susanna on the plank and somebody will put her back in the book, yes?"),
            object="mooring_post", prompt=("Přečíst vyrytá jména", "Read the carved names"),
            found=("Mezi jmény je i Zuzana. Pod ní čerstvé drobty pergamenu.", "Among the names is Susanna. Under it, fresh crumbs of parchment."),
            goal=("Starý mostek", "The old footbridge")),
    ])

    s.chain(3, person("Trubač Florián", "Florian the Horn Blower", "npc_messenger"),
        ("Troubím, když jde lavina. Potom troubím ještě jednou pro jistotu.", "I blow when an avalanche comes. Then once more to be sure."), [
        gather(("Roztroušené krystaly", "Scattered Crystals"),
            ("Ozvěnu mi dělají krystaly na skalách a lavina je shodila. Bez nich troubím do prázdna. Posbírej je.",
             "Crystals on the rocks give my horn its echo, and the avalanche knocked them off. Without them I blow into nothing. Gather them up."),
            ("Ozvěna je zpátky a vrací mi tři jména najednou. Jedno z nich je Zuzana. Ozvěna asi nečte knihy.",
             "The echo is back and returns three names at once. One of them is Susanna. Echoes apparently do not read books."),
            object="crystal_1", prompt=("Vzít krystal", "Take the crystal"), count=4, goal=("Spadlé krystaly", "Fallen crystals")),
        delivery(("Sýr bačovi", "Cheese for the Shepherd"),
            ("Sousedé bačovi nepřinesli svatební dárek, protože si nepamatují, že se ženil. Vezmi od Běty hrudku a dones ji Ondřejovi, ať ví, že mu ho někdo dluží.",
             "The neighbours have brought the shepherd no wedding gift because they do not remember he ever married. Take a lump of cheese and give it to Andrew, so he knows somebody owes him."),
            to=ONDREJ, prompt=("Předat sýr", "Hand over the cheese"),
            found=("Ondřej: Sýr! Takže mě někdo má rád. Sednu si s ním k tomu pátému talíři a budu čekat, jestli ten bledý přijde.",
                   "Andrew: Cheese! So somebody likes me. I will sit with it by that fifth plate and see whether the pale man comes.")),
    ])
