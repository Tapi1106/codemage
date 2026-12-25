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
            ("Ve skříni mezi stromy leží dvě formy na stejný meč, jedna lepší a jedna horší. Stráží ji golem a zámek chce důkaz, že úprava kopie nezmění originál. Otevři.",
             "In a box among the trees lie two moulds for one sword, one good and one poor. A golem guards it and the lock wants proof that changing the copy leaves the original alone. Open it."),
            ("Dvě formy. Jedna má prasklinu přesně tam, kde se meč láme. To není chyba kovářská, to je objednávka.",
             "Two moulds. One is cracked just where a sword would break. That is no smith's mistake, that is an order."),
            enemy="golem", guards=1, goal=("Tajná skříň", "The secret box"), own=task(("Vyrob kopii meče a naostři ji o 1. Pak vrať ostří původního meče: to se nesmí změnit.", "Make a copy of the sword and sharpen it by 1. Then return the edge of the original sword: it must not change."),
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
            enemy="bandit", count=2, champion=("Noční kovář", "The Night Smith"), strength=3.0, goal=("Stopa po nočním kováři", "The night smith's trail")),
        defend(("Zkouška zvuku", "The Test of Sound"),
            ("Položíme oba meče na zkušební bloky a poslechneme si je. Ocel zvoní, padělek jen dutě klapne. Drž od bloků Pankrácovy lidi, ať nám do té zkoušky nemluví.",
             "We'll set both swords on the testing blocks and listen. Steel rings and a fake just clacks. Keep Pancras's people away from the blocks so we can hear for ourselves."),
            ("Zvoní jen jeden. Druhý udělal pluf. To se neposuzuje, to se zapisuje. A já už vím, komu jsem tuhle práci dluhovala.",
             "Only one rings. The other went plop. That is not judged, it is recorded. And now I know whom I owed this work to."),
            object="event_forge_blocks", prompt=("Bránit zkušební bloky", "Guard the testing blocks"), waves=[("bandit", 3), ("golem", 2), ("bandit", 4)],
            goal=("Bloky ke zkoušce mečů", "The sword testing blocks")),
    ], guild=True)

    c.chain(13, person("Tavič Sebestián", "Sebastian the Smelter", "npc_smith"),
        ("Kov si představuju jako kaši, jen mnohem teplejší.", "I think of metal as porridge, only much hotter."), [
        riddle(("Dvě jména, jedna slitina", "Two Names, One Alloy"),
            ("Mám kartu o slitině a zkouším z ní udělat kopii s jinou váhou. Než ji použiju, řekni mi, jestli jsem změnil i původní kartu. Co program vypíše?",
             "I have a card describing an alloy and I'm making a copy with a different weight. Before I use it, tell me whether I changed the original card as well. What does the program print?"),
            by=person("Tavič Sebestián", "Sebastian the Smelter", "npc_smith"),
            question=("Jaké dvě váhy program vypíše?", "Which two weights does the program print?"),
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
        repair(("Kmen na cestě k peci", "A Fallen Tree on the Furnace Run"),
            ("Kmen zatarasil cestu k peci. Učeň na něj kouzlí, ale zatím jen ohřívá kůru. Pomoz mu, než ten kmen doopravdy chytne.",
             "A fallen tree has blocked the way to the furnace. My apprentice keeps casting at it, but so far he's only warming the bark. Help him before it actually catches fire."),
            by=person("Učeň Antoš", "Tony the Apprentice", "npc_villager"), obstacle="log", prompt=("Opravit Antošovo kouzlo", "Fix Tony's spell")),
        gather(("Ztracené kusy vsázky", "The Missing Pieces of Charge"),
            ("Ze zásilky kovu na finálové zbraně někdo vytrousil kusy vsázky. Posbírej je, ať je můžu roztavit a nemusím shánět kov po lžících.",
             "Someone dropped pieces of the metal charge for the final's weapons. Gather them so I can melt them down. I'd rather not have to make up the weight with spoons."),
            ("Čtyři kusy vypadají stejně, ale jeden je lehčí. Někdo mezi ně přimíchal jiný kov. Ještě že jsme tu vsázku neroztavili celou.",
             "The four pieces look alike, but one is lighter. Someone slipped a different metal in. I'm glad we didn't melt the whole lot down."),
            object="find_shards", prompt=("Sebrat kus kovu", "Pick up the metal fragment"), count=4, goal=("Poztrácený kov", "The scattered metal")),
    ])

    c.chain(13, person("Klenotnice Jolanta", "Jolanta the Jeweller", "npc_merchant"),
        ("Každý kámen si prohlížím proti slunci i ve sklepě.", "I hold every stone to the sun and then in the cellar."), [
        delivery(("Zlatý lem pro rukavici", "A Gold Hem for a Glove"),
            ("Kdosi u mě objednal zlatý lem na starou rukavici a zaplatil, ale nevyzvedl. Zanes ho trenérce, jestli to není její. Sama mi to neřekne.",
             "Someone ordered a gold hem for an old glove and paid but never collected. Take it to the coach, in case it is hers. She will not tell me herself."),
            to=person("Trenérka Silvie", "Coach Sylvie", "npc_ada"), prompt=("Předat lem", "Hand over the hem"),
            found=("Silvie: Můj lem na mou rukavici. Objednala jsem ho před třiceti lety a zapomněla si pro něj. Neptej se.",
                   "Sylvie: My hem for my glove. I ordered it thirty years ago and forgot to collect it. Do not ask.")),
        repair(("Zkoušeč a balvan v cestě", "The Assayer and the Boulder"),
            ("Balvan zahradil cestu k mým dveřím. Zkoušeč kouzlí a je přesvědčený, že chyba je v balvanu. Pomoz mu ji najít.",
             "A boulder blocks the way to my door. My assayer is casting and is convinced the fault lies with the boulder. Set him straight."),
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
            ("Na lavičce nedaleko polí zůstala koňská mast. Silvie se k ní nehlásí. Podívej se, jestli tam po ní nezbylo i něco jiného. Já jsem ti nic neřekl.",
             "There's horse liniment on a bench near the fields. Sylvie won't claim it. See if anything else was left there. You didn't hear it from me."),
            ("Takže tu byla a ptala se, jestli umím kovat i pro zápasníka, který nechce být poznán. Říkal jsem ti to tajně, neznáš mě.",
             "So she was here, asking if I can forge for a fighter who does not wish to be known. I told you in secret, you do not know me."),
            object="bench", prompt=("Prohlédnout lavičku", "Inspect the bench"),
            found=("Na lavici je zbytek koňské masti a opřená hůl, kterou někdo zapomněl.", "There is a smear of liniment on the bench and a forgotten walking stick propped beside it."),
            goal=("Lavička se stopou masti", "The bench with the liniment stain")),
    ])

    c.chain(13, person("Uhlíř Bohuslav", "Bruno the Charcoal Burner", "npc_elder"),
        ("Uhlí pálím v noci a ve dne ho počítám.", "I burn charcoal by night and count it by day."), [
        repair(("Zapadlé uhlí pro finále", "Charcoal for the Final"),
            ("Vůz s uhlím uvízl cestou k výhni a bez něj finále nebude mít meče. Můj vnuk kouzlí, ale vůz se jen zhoupne a zapadne o kus hlouběji. Pomoz mu.",
             "The charcoal cart is stuck on its way to the forge, and without it the final has no swords. My grandson is casting, but the cart only rocks and sinks a little deeper. Help him."),
            by=person("Vnuk Kristián", "Christian the Grandson", "npc_villager"), obstacle="cart", prompt=("Opravit Kristiánovo kouzlo", "Fix Christian's spell")),
        hunt(("Vlci a uhlířovy pytle", "Wolves and the Burner's Sacks"),
            ("Vlci mi cestou od milíře roztahali pytle. Jeden se v nich vyválel tak důkladně, že jsem ho málem nepoznal. Vyžeň je, než mi uhlí roztahají načisto.",
             "Wolves dragged my sacks away from the charcoal kiln. One rolled in them so thoroughly I barely recognised it. Drive them off before they scatter the rest of my charcoal."),
            ("Smečka utekla. Teď abych prošel, kudy mi ty pytle roznesla.", "The pack's gone. Now I'd better see where they dragged those sacks."),
            enemy="wolf", count=3, champion=("Vlk Sazíř", "The Soot Wolf"), strength=2.8, goal=("Místo vlčího nájezdu", "The spot raided by wolves")),
        gather(("Pytlíky s uhlím u polí", "Charcoal Sacks by the Fields"),
            ("Vlci mi rozvlekli pytlíky s uhlím k polím a teď mi tam vlhnou. Seber je, ať mám čím přiložit, než výheň do rána vyhasne.",
             "The wolves dragged my charcoal sacks towards the fields and they're getting damp. Gather them up so I can feed the forge before it goes cold overnight."),
            ("Dost na celé finále a ještě na čaj. Ten si dám.", "Enough for the whole final and a cup of tea besides. I shall have it."),
            object="find_pouch", prompt=("Zvednout pytlík s uhlím", "Pick up the charcoal sack"), count=3, goal=("Rozsypané uhlí", "Spilt charcoal")),
    ])
