"""Velký turnaj Sedmi praporů, oblast 5: Bažina Polí."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

VAVRINEC = person("Rytíř Vavřinec Blýskavý", "Sir Lawrence Gleam", "npc_knight")


def fill(c):
    c.main("r5_main", ("Zbroj, která rezne přes noc", "Armour that Rusts Overnight"),
        ("V bažině se nekoná žádné klání o prapor, protože se soutěžícím před zápasem kazí výzbroj: řemeny praskají, helmy mají díry, štíty jsou z prkýnek. "
         "Čarodějnice Runa dává soutěži půl dne. Pomoz lidem z bažiny a potom se postav Hydře v tůni.",
         "No banner bout is held in the swamp, because competitors' gear spoils before the bouts: straps snap, helmets have holes and shields turn out to be planks. "
         "Witch Runa gives the tourney half a day. Help the swamp folk, then face the Hydra in the pool."))
    c.main("r5_boss", ("Hydra, hlava za hlavou", "Hydra, Head by Head"),
        ("Hydra sčítá kousnutí z pole, sílu jedu odvozuje z délky textu a další ránu ze dvou položek seznamu. Při sesílání stiskni F. Vynuluj položky v poli, vyprázdni text jedu nebo nastav obě hodnoty v seznamu na nulu.",
         "The Hydra adds up bites from an array, takes its venom strength from a string's length and combines two list entries for another strike. Press F while it casts. Set the array entries to zero, empty the venom string or set both strikes in the list to zero."))

    c.chain(5, VAVRINEC, ("Blatem jdu jen po špičkách, jinak by mi zašlo brnění.", "I tiptoe through the mire or my armour would dim."), [
        scout(("Přeřezané řemeny", "Cut Straps"),
            ("Ráno jsem našel přilbu v mokré trávě a podbradník byl napůl přeříznutý. Ten se sám od sebe takhle neutrhne. Prohlédni přilbu, ať mám kromě svého slova i svědka.",
             "I found my helmet in the wet grass this morning with the chinstrap cut halfway through. It wouldn't tear like that on its own. Inspect the helmet so it's more than just my word."),
            ("Řez rovný jako z dílny. A u stojanu žlutý lístek se jménem, které jsem raději neviděl. Nebudu to komentovat. Slunce mi svítí.",
             "A clean cut, workshop quality. And by the stand a yellow slip with a name I would rather not have seen. I shall not comment. The sun is in my eyes."),
            object="find_helmet", prompt=("Prohlédnout přilbu", "Inspect the helmet"),
            found=("Podbradník je napůl naříznutý, aby povolil až při zápase. Vedle se válí žlutý lístek.",
                   "The chinstrap is cut halfway through, so it would give way during the bout. A yellow slip lies beside it."),
            goal=("Vavřincova přilba s řemenem", "Sir Lawrence's helmet and strap")),
        cache(("Záložní zbroj", "Spare Gear"),
            ("Náhradní zbroj jsem uložil do truhly v bažině. Teď se kolem ní plazí slizy. Zažeň je a spočítej pro zámek, kolik kusů zbroje zůstalo nepoškozených.",
             "I put my spare armour in a chest in the marsh. Slimes are oozing all over it now. Drive them off and tell the lock how many pieces of armour are still intact."),
            ("Dost na celé družstvo, když se nezaváže helma a tlumočník bude běhat bosý. A na spodku jsou Vavřincovy vlastní náhradní řemeny, ty se hodí.",
             "Enough for a whole team, if nobody ties their helmet and the interpreter goes barefoot. And at the bottom are my own spare straps, which will serve."),
            enemy="slime_blue", guards=3, prompt=("Sečíst celé kusy", "Count the whole pieces"), goal=("Truhla s náhradní zbrojí", "The spare armour chest"),
            own=task(("Vrať, kolik čísel v řadě je nula, tedy kolik kusů zbroje je nepoškozených.", "Return how many numbers in the row are zero, meaning how many pieces of gear are undamaged."),
                entry="Cele",
                starter=code("""
                    int Cele(int[] skody)
                    {
                        int pocet = 0;
                        for (int i = 1; i < skody.Length; i++)
                            if (skody[i] == 0) pocet++;
                        return pocet;
                    }
                """),
                solution=code("""
                    int Cele(int[] skody)
                    {
                        int pocet = 0;
                        for (int i = 0; i < skody.Length; i++)
                            if (skody[i] == 0) pocet++;
                        return pocet;
                    }
                """),
                tests=[show([[0, 3, 0]], 2), show([[1, 0, 0]], 2), hide([[0]], 1), hide([[5, 5]], 0)])),
    ], guild=True)

    c.chain(5, person("Převozník Hubert", "Hubert the Ferryman", "npc_smith"),
        ("Bidlo si leštím víc než ostatní boty.", "I polish my pole more than the others polish their boots."), [
        repair(("Pramice s výzbrojí", "The Gear Barge"),
            ("Balvan zatarasil cestu od vody. Pramice může přirazit, ale přes kámen štíty neodneseme. Učeň na něj zkouší kouzlo a balvan se jen hlouběji noří do bláta. Poraď mu.",
             "A boulder has blocked the path up from the water. The barge can land, but we can't carry the shields past that rock. My apprentice keeps casting at it and it just sinks deeper into the mud. Give him a hand."),
            by=person("Učeň Kuba", "Jake the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kubovo kouzlo", "Fix Jake's spell")),
        riddle(("Kolik štítů nese pramice", "How Many Shields on the Barge"),
            ("Kordula chce seznam štítů a já mám jen tenhle program na prkně. Buď počítá správně, anebo mi vlnka zase něco připsala. Co vypíše?",
             "Cordula wants a list of shields and all I have is this program on a plank. Either it counts right or a wave has added something. What does it print?"),
            by=person("Převozník Hubert", "Hubert the Ferryman", "npc_smith"),
            question=("Které dvě hodnoty se objeví ve výpisu štítů?", "Which two values appear in the shield tally?"),
            code="""
int[] stity = { 4, 7, 2 };
var seznam = new List<int>(stity);
seznam.Add(5);
Console.WriteLine($"{seznam.Count} {stity.Length}");
""",
            answers=["4 3", "3 3", "4 4", "3 4"],
            hint=("Seznam a pole jsou dvě různé věci. Komu se přidává?", "The list and the array are two different things. Which one gets the addition?"),
            why=("Seznam je kopie pole, takže přidání čísla pole nezmění.", "The list is a copy of the array, so adding a number leaves the array alone."),
            thanks=("Takže v poli tři a na seznamu čtyři. To čtvrtý musel ukradnout někdo z mé pramice.", "So three in the array and four on the list. Somebody must have taken the fourth off my barge.")),
        delivery(("Zprávu rybáři", "Word to the Fisher"),
            ("Zanes Liběně vzkaz, ať se dnes drží dál od vody, kde se ozývá turnaj. Hydra má hlad a křik diváků ji dovede pořádně rozčílit.",
             "Take Libby a message to stay away from the water near the tourney today. The Hydra is hungry, and the noise from the crowd puts her in a foul mood."),
            to=person("Rybářka Liběna", "Fisher Libby", "npc_villager"), prompt=("Předat vzkaz", "Pass the message"),
            found=("Liběna: Zůstanu na břehu. Ale v noci jsem viděla člun plný zbroje a veslaři rozhodně nevypadali jako lidé od turnaje.",
                   "Libby: I'll stay on the bank. But last night I saw a boat full of armour and the rowers certainly didn't look like tourney officials.")),
    ])

    c.chain(5, person("Prodejkyně bylin Viktorie", "Victoria the Herb Seller", "npc_merchant"),
        ("Do každé kapsy dávám jinou bylinku, ať po čichu vím, co kde mám.", "I keep a different herb in each pocket so I can tell by smell what is where."), [
        gather(("Rozbité helmy", "Broken Helmets"),
            ("U vody se povalují samé promáčknuté přilby. Až je posbíráš, zjistím, jestli se jen pomačkaly cestou, nebo je někdo poškodil schválně.",
             "Dented helmets are strewn by the water. Gather them up and I'll see if they were knocked about in transit or damaged on purpose."),
            ("Čtyři helmy a žádná nedrží. Tenhle důkaz si nechám do soudu, bude-li nějaký.", "Four helmets and none hold water. I shall keep this evidence for court, if there is one."),
            object="find_helmet", prompt=("Sebrat promáčknutou přilbu", "Pick up the dented helmet"), count=4, goal=("Promáčknuté přilby u vody", "The dented helmets by the water")),
        defend(("Hlídka u výzbroje", "Guarding the Spare Kit"),
            ("U vody jsem schovala poslední zásobu výzbroje do bedny. Už kolem ní bzučí brouci. Jestli se prokoušou dovnitř, najdeme v ní zítra jen kousky řemenů. Pohlídej ji.",
             "I put the last of the spare kit in a chest by the water. Beetles are buzzing round it already. If they chew their way in, there'll be nothing but scraps of leather left tomorrow. Guard it for me."),
            ("Bedna drží. V jednom rohu je díra, ale ještě jí žádný brouk neproleze. Zítra ji přelepím vlastní cenovkou.",
             "The chest held. There's a hole in one corner, but you'd need a very small beetle to fit through it. I'll patch it with a price tag tomorrow."),
            object="chest_wood", prompt=("Ubránit bednu s výzbrojí", "Defend the armour chest"), waves=[("bug", 4), ("slime", 3)],
            goal=("Bedna na břehu s výzbrojí", "The armour chest by the bank")),
        hunt(("Obří sliz s brněním", "The Armoured Slime"),
            ("Jeden sliz pojídá kusy zbroje a už má v břiše celou přilbu s chocholem. Uvařil si z toho pancíř a chodí po bažině jako šampion. Ukonči mu kariéru.",
             "A slime has been eating pieces of armour and now has a whole plumed helmet in its belly. It has made a carapace of it and struts about like a champion. End its career."),
            ("Pancíř se rozpadl na kusy a jeden z nich je Vavřincův náramník. Za jeho záchranu se prý na odměnu podělí. Zatím ne.",
             "The carapace fell apart and one piece is Sir Lawrence's bracer. He says he will share a reward for it. Not yet."),
            enemy="slime", count=3, champion=("Pancéřová Bula", "Ironblob"), strength=2.2, goal=("Slizí hnízdo", "The slime nest")),
    ])

    c.chain(5, person("Runař Zbyněk", "Zbigniew the Runecarver", "npc_elder"),
        ("Každou runu si nejdřív vyryju do chleba, chyba se snáz sní.", "I carve every rune into bread first, mistakes are easier to eat."), [
        repair(("Kmen se znaky", "The Marked Trunk"),
            ("Na chodník spadl kmen s mými vyrytými runami a učedník ho nedokáže odvalit. Jeho kouzlo vždycky zasyčí, zakouří a zhasne. Narovnej mu to.",
             "A trunk with my carved runes has fallen on the walkway and my pupil cannot shift it. His spell always hisses, smokes and goes out. Set him straight."),
            by=person("Učednice Zora", "Zora the Pupil", "npc_villager"), obstacle="log", prompt=("Opravit Zořino kouzlo", "Fix Zora's spell")),
        cache(("Runové destičky", "Rune Tablets"),
            ("Runové destičky na ochranu zbroje uvízly v okované skříňce a stráží ji mrtví písaři. Bez nich zbroj pořád rezne. Zažeň je a otevři zámek.",
             "The rune tablets that guard armour are stuck in an iron box, watched by dead scribes. Without them the armour keeps rusting. Chase them off and open the lock."),
            ("Devět destiček, desátá chybí. Tu někdo prodal. Poznal bych ji, měla v rohu kousnutí z chleba.",
             "Nine tablets, the tenth missing. Somebody sold that one. I would know it, it has a bite mark in the corner from the bread."),
            enemy="skeleton", guards=2, goal=("Skříňka s destičkami", "The tablet box")),
    ])

    c.chain(5, person("Žabařka Lenka", "Lena the Frog Keeper", "npc_villager"),
        ("Žáby mi hlásí počasí a ceny sázek, ale u sázek lžou.", "My frogs report the weather and the betting odds, though about the odds they lie."), [
        scout(("Sud s olověnými odlitky", "The Barrel of Lead Castings"),
            ("Žáby od rána kuňkají kolem sudu u vody. Někdo ho tam nechal přes noc. Nahlédni dovnitř. Od žab se nic nedozvím, každá kuňká něco jiného.",
             "The frogs have been croaking around a barrel by the water all morning. Someone left it there overnight. Have a look inside. The frogs are no use to me. Each one tells a different story."),
            ("Pájka a stejná přezka jako na Vavřincově brnění. Někdo tu vyrábí přezky na zakázku, a ne nadarmo.",
             "Solder, and a buckle just like the one on Sir Lawrence's armour. Somebody is making buckles to order, and not for nothing."),
            object="barrel", prompt=("Nahlédnout do sudu s odlitky", "Look inside the casting barrel"),
            found=("V sudu jsou olověné odlitky na zatížení padělků a pár napůl naříznutých řemenů.",
                   "The barrel holds lead castings to weigh down the fakes, and several straps cut halfway through."),
            goal=("Opuštěný sud u vody", "The abandoned barrel by the water")),
        defend(("Stráž u žabího břehu", "The Frogs' Bank"),
            ("Na břehu jsem vyvěsila praporek, že tu mají žáby klid. Skřeti už si na něj brousí zuby a nesou si vědra. Vyžeň je, než mi žáby odnesou na trh.",
             "I put up a pennant by the bank to give my frogs some peace. The goblins have taken a dislike to it and they're bringing buckets. Chase them off before they cart my frogs to market."),
            ("Rybník je celý. Žáby vyhlásily remízu, to je u nich nejvyšší pocta.", "The pond is safe. The frogs have declared a draw, their highest honour."),
            object="banner_2", prompt=("Ubránit žabí praporek", "Guard the frogs' pennant"), waves=[("goblin", 3), ("goblin", 4)],
            goal=("Praporek pro žáby", "The frogs' pennant")),
    ])
