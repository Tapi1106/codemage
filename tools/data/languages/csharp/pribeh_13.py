"""Velký turnaj Sedmi praporů, oblast 13: Paměťová kovárna."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

SILVIE = person("Trenérka Silvie Jestřábová", "Coach Sylvie Hawke", "npc_ada")


def fill(c):
    c.main("r13_main", ("Dvě stejné zbraně", "Two Identical Weapons"),
        ("V kovárně, kde se nic nekuje dvakrát, se kuje dvakrát: jedna zbraň pro zápasníka a druhá, křehká, pro jeho soupeře. Mistr Brok ukáže, čím se liší kopie od originálu, "
         "a Silvie tvrdí, že to pozná po zvuku. Pomoz kovárně, než finále začne s lepenkou.",
         "In a forge where nothing is forged twice, something is forged twice: one weapon for the fighter and a brittle one for their opponent. Master Brok will show how a copy differs from the original "
         "and Sylvie says she can tell by the sound. Help the forge before the final is fought with cardboard."))

    c.chain(13, SILVIE, ("Poznám meč podle zvuku a lháře podle toho, jak se dívá stranou.", "I can tell a sword by its sound and a liar by the way they look sideways."), [
        cache(("Formy v tajné skříni", "The Moulds in the Secret Box"),
            ("Ve skříni za výhní leží dvě formy na stejný meč, jedna lepší a jedna horší. Stráží ji golem a zámek chce, abys ukázal, že úprava kopie nezmění originál. Otevři.",
             "In a box behind the forge lie two moulds for one sword, one good and one poor. A golem guards it and the lock wants proof that changing the copy leaves the original alone. Open it."),
            ("Dvě formy. Jedna má prasklinu přesně tam, kde se meč láme. To není chyba kovářská, to je objednávka.",
             "Two moulds. One is cracked just where a sword would break. That is no smith's mistake, that is an order."),
            enemy="golem", guards=1, goal=("Tajná skříň", "The secret box"), own=task(("Vrať kopii meče s ostřím o 1 ostřejším, původní meč se nesmí změnit.", "Return a copy of the sword with its edge one sharper, leaving the original unchanged."),
                entry="Ostrejsi",
                starter=code("""
                    int Ostrejsi(int ostri)
                    {
                        var mec = new Mec { Ostri = ostri };
                        var kopie = mec;
                        kopie.Ostri += 1;
                        return mec.Ostri;
                    }
                    class Mec { public int Ostri; }
                """),
                solution=code("""
                    int Ostrejsi(int ostri)
                    {
                        var mec = new Mec { Ostri = ostri };
                        var kopie = new Mec { Ostri = mec.Ostri };
                        kopie.Ostri += 1;
                        return mec.Ostri;
                    }
                    class Mec { public int Ostri; }
                """),
                tests=[show([5], 5), show([10], 10), hide([0], 0)])),
        hunt(("Kovář stínů", "The Smith of Shades"),
            ("Kdosi vyrábí zbraně v noci, když kovárna spí. Ten někdo nesnáší konkurenci a mě. Zastav ho a jeho pomocníky, a uvidíš, na čí objednávku pracoval.",
             "Somebody makes weapons at night while the forge sleeps. That somebody cannot abide competition, or me. Stop them and their helpers and you will see whose order they worked to."),
            ("V zástěře měl objednávku s usměvavou pečetí. Takže máme výrobce, prodejce i kupce. Chybí soud.",
             "In the apron lay an order with a smiling seal. So we have maker, seller and buyer. Only the court is missing."),
            enemy="bandit", count=2, champion=("Noční kovář", "The Night Smith"), strength=3.0, goal=("Noční výheň", "The night forge")),
        defend(("Zkouška zvuku", "The Test of Sound"),
            ("Poslechneme si meče, pravý zvoní a falešný žbluňkne. Během zkoušky budou Pankrácovi lidé chtít hlučet. Ubraň kovadlinu.",
             "We shall hear the swords, the true one rings and the false one plops. During the test Pancras's people will want to make noise. Defend the anvil."),
            ("Zvoní jen jeden. Druhý udělal pluf. To se neposuzuje, to se zapisuje. A já už vím, komu jsem tuhle práci dluhovala.",
             "Only one rings. The other went plop. That is not judged, it is recorded. And now I know whom I owed this work to."),
            object="event_forge_blocks", prompt=("Postavit se ke kovadlině", "Take your stand by the anvil"), waves=[("bandit", 3), ("golem", 2), ("bandit", 4)],
            goal=("Kovadlina", "The anvil")),
    ], guild=True)

    c.chain(13, person("Tavič Sebestián", "Sebastian the Smelter", "npc_smith"),
        ("Kov si představuju jako kaši, jen mnohem teplejší.", "I think of metal as porridge, only much hotter."), [
        riddle(("Dvě jména, jedna slitina", "Two Names, One Alloy"),
            ("Mám dvě karty o téže slitině a nechápu, proč se změnila i ta, na kterou jsem nesahal. Vysvětli mi, co program vypíše.",
             "I have two cards for the same alloy and cannot see why the one I never touched changed too. Explain what the program prints."),
            by=person("Tavič Sebestián", "Sebastian the Smelter", "npc_smith"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
var a = new Kov(5);
var b = a with { Vaha = 8 };
Console.WriteLine($"{a.Vaha} {b.Vaha}");

record Kov(int Vaha);
""",
            answers=["5 8", "8 8", "5 5", "8 5"],
            hint=("Slovo with vytvoří nový záznam, ten starý nechá být.", "The word with makes a new record and leaves the old one be."),
            why=("Vznikl nový záznam s vahou osm, původní má pořád pět.", "A new record with weight eight was made, the original still has five."),
            thanks=("Takže pět a osm. Ta první je v bezpečí a druhá se roztaví.", "So five and eight. The first is safe and the second gets melted.")),
        repair(("Kmen u pece", "The Trunk by the Furnace"),
            ("Kmen se opřel o pec a učeň kouzlí, ale jeho kopie seznamu je jen jiné jméno téhož seznamu. Pomoz mu.",
             "A trunk leans against the furnace and my apprentice is casting, but his copy of a list is just another name for the same list. Help him."),
            by=person("Učeň Antoš", "Tony the Apprentice", "npc_villager"), obstacle="log", prompt=("Opravit Antošovo kouzlo", "Fix Tony's spell")),
        gather(("Ukradené ingoty", "Stolen Ingots"),
            ("Ingoty na finálové zbraně zmizely a někdo je po cestě pustil. Posbírej je, ať nemusíme kovat z lžic.",
             "The ingots for the final's weapons are gone and somebody dropped them on the way. Gather them so we need not forge from spoons."),
            ("Čtyři kousky stejné váhy, pátý jiný. Jeden byl vyměněn za měděný jádro. Tak proto ten meč praskal.",
             "Four pieces of the same weight, a fifth different. One was swapped for a copper core. So that is why the sword cracked."),
            object="crystal_1", prompt=("Sebrat ingot", "Pick up the ingot"), count=4, goal=("Rozsypané ingoty", "Scattered ingots")),
    ])

    c.chain(13, person("Klenotnice Jolanta", "Jolanta the Jeweller", "npc_merchant"),
        ("Každý kámen si prohlížím proti slunci i ve sklepě.", "I hold every stone to the sun and then in the cellar."), [
        delivery(("Zlatý lem pro rukavici", "A Gold Hem for a Glove"),
            ("Kdosi u mě objednal zlatý lem na starou rukavici a zaplatil, ale nevyzvedl. Zanes ho trenérce, jestli to není její. Sama mi to neřekne.",
             "Someone ordered a gold hem for an old glove and paid but never collected. Take it to the coach, in case it is hers. She will not tell me herself."),
            to=person("Trenérka Silvie", "Coach Sylvie", "npc_ada"), prompt=("Předat lem", "Hand over the hem"),
            found=("Silvie: Můj lem na mou rukavici. Objednala jsem ho před třiceti lety a zapomněla si pro něj. Neptej se.",
                   "Sylvie: My hem for my glove. I ordered it thirty years ago and forgot to collect it. Do not ask.")),
        repair(("Balvan u klenotnictví", "The Boulder by the Jeweller's"),
            ("Balvan zahradil mé dveře. Zkoušeč kouzlí, ale pořád si myslí, že struct se předá jako odkaz. Spravit to.",
             "A boulder blocks my door. My assayer is casting, but still thinks a struct is passed as a reference. Set him straight."),
            by=person("Zkoušeč Konrád", "Conrad the Assayer", "npc_elder"), obstacle="rock_big", prompt=("Opravit Konrádovo kouzlo", "Fix Conrad's spell")),
    ])

    c.chain(13, person("Měšečník Radek", "Radek the Bellows Boy", "npc_villager"),
        ("Do výhně dmychám do rytmu písničky, co nemá konec.", "I pump the bellows to a song that has no end."), [
        cache(("Zámek na měchu", "The Lock on the Bellows"),
            ("Někdo mi schoval náhradní kůži na měch do skříňky a skřeti se do ní zakousli. Bez ní výheň vyhasne a finále bude bez mečů. Zažeň je.",
             "Somebody hid my spare bellows leather in a box and goblins have sunk their teeth into it. Without it the forge goes cold and the final has no swords. Chase them off."),
            ("Kůže je celá. Dmychám a zpívám, tentokrát s koncem.", "The leather is whole. I pump and sing, and this time the song ends."),
            enemy="goblin", guards=3, goal=("Skříňka s kůží", "The leather box")),
        scout(("Stopa masti", "A Trace of Liniment"),
            ("Ráno smrdí celá kovárna koňskou mastí a na lavičce je kulatý důlek. Silvie tvrdí, že tu nebyla. Jdi se podívat sám, já mlčím.",
             "The whole forge reeks of horse liniment this morning and there is a round dent in the bench. Sylvie says she was not here. Look for yourself, I say nothing."),
            ("Takže tu byla a ptala se, jestli umím kovat i pro zápasníka, který nechce být poznán. Říkal jsem ti to tajně, neznáš mě.",
             "So she was here, asking if I can forge for a fighter who does not wish to be known. I told you in secret, you do not know me."),
            object="bench", prompt=("Prohlédnout lavičku", "Inspect the bench"),
            found=("Na lavici je zbytek koňské masti a opřená hůl, kterou někdo zapomněl.", "There is a smear of liniment on the bench and a forgotten walking stick propped beside it."),
            goal=("Lavička v kovárně", "The forge bench")),
    ])

    c.chain(13, person("Uhlíř Bohuslav", "Bruno the Charcoal Burner", "npc_elder"),
        ("Uhlí pálím v noci a ve dne ho počítám.", "I burn charcoal by night and count it by day."), [
        repair(("Vůz s uhlím", "The Charcoal Cart"),
            ("Vůz s uhlím uvízl před výhní a bez něj finále nebude mít meče. Můj vnuk kouzlí a ukládá si do zálohy tentýž seznam, co předtím. Pomoz mu.",
             "The charcoal cart is stuck before the forge, and without it the final has no swords. My grandson is casting and keeps his backup as the very same list. Help him."),
            by=person("Vnuk Kristián", "Christian the Grandson", "npc_villager"), obstacle="cart", prompt=("Opravit Kristiánovo kouzlo", "Fix Christian's spell")),
        hunt(("Vlci u milíře", "Wolves at the Kiln"),
            ("Vlci se nahrnuli k milíři, protože je teplo, a roztahali mi pytle. Vyžeň je, dřív než vyhoří celý les.",
             "Wolves have crowded to the kiln for warmth and dragged my sacks about. Chase them off before the whole woods burn."),
            ("Pytle mám zpátky a milíř kouří, jak má. Takový dým je pro mě nejlepší zprávou.", "I have my sacks back and the kiln smokes as it should. That smoke is the best news there is."),
            enemy="wolf", count=3, champion=("Vlk Sazíř", "The Soot Wolf"), strength=2.8, goal=("Milíř", "The kiln")),
        gather(("Rozházené uhlí", "Scattered Charcoal"),
            ("Po té rvačce leží uhlí všude a mokne. Posbírej ho, ať výheň do rána nevyhasne.",
             "After the scuffle charcoal lies everywhere and is getting wet. Collect it so the forge does not die by morning."),
            ("Dost na celé finále a ještě na čaj. Ten si dám.", "Enough for the whole final and a cup of tea besides. I shall have it."),
            object="woodpile", prompt=("Sebrat uhlí", "Pick up the charcoal"), count=3, goal=("Rozsypané uhlí", "Spilt charcoal")),
    ])
