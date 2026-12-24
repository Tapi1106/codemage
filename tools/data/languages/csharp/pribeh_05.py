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
        ("Hydra útočí celými řadami: hlava za hlavou, jed z řetězce a útoky ze seznamu. Když ji chytíš při seslání, rozbij kouzlo klávesou F: "
         "změň meze cyklu, vyprázdni řetězec, anebo nech kouzlo sáhnout mimo řadu.",
         "The Hydra attacks with whole rows: head after head, poison from a string and strikes from a list. Catch it casting and break the spell with F: "
         "change the bounds of the loop, empty the string or make the spell reach outside the row."))

    c.chain(5, VAVRINEC, ("Blatem jdu jen po špičkách, jinak by mi zašlo brnění.", "I tiptoe through the mire or my armour would dim."), [
        scout(("Přeřezané řemeny", "Cut Straps"),
            ("Ráno jsem si šel pro brnění a řemeny byly napůl přeříznuté. Nepraskly, někdo je nařízl. Prohlédni stojan se zbrojí, ať to neslyším jen od sebe.",
             "I went for my armour this morning and the straps were half sliced through. They did not snap, someone cut them. Inspect the armour stand so it is not only my word."),
            ("Řez rovný jako z dílny. A u stojanu žlutý lístek se jménem, které jsem raději neviděl. Nebudu to komentovat. Slunce mi svítí.",
             "A clean cut, workshop quality. And by the stand a yellow slip with a name I would rather not have seen. I shall not comment. The sun is in my eyes."),
            object="event_stump", prompt=("Prohlédnout stojan", "Inspect the stand"),
            found=("Řemeny jsou naříznuté přesně napůl, aby vydržely do zápasu. Vedle leží žlutý lístek.", "The straps are cut exactly half through, to last until the bout. A yellow slip lies beside them."),
            goal=("Stojan se zbrojí", "The armour stand")),
        cache(("Záložní zbroj", "Spare Gear"),
            ("Záložní zbroj leží v truhle u tůně a žáby si z ní udělaly bazén. Zámek se otevře, jen když sečteš, kolik kusů zbylo celých. Zažeň slizy a otevři ji.",
             "The spare gear sits in a chest by the pool and the frogs have made a bath of it. The lock opens only if you total how many pieces are still whole. Chase off the slimes and open it."),
            ("Dost na celé družstvo, když se nezaváže helma a tlumočník bude běhat bosý. A na spodku jsou Vavřincovy vlastní náhradní řemeny, ty se hodí.",
             "Enough for a whole team, if nobody ties their helmet and the interpreter goes barefoot. And at the bottom are my own spare straps, which will serve."),
            enemy="slime_blue", guards=3, prompt=("Sečíst celé kusy", "Count the whole pieces"), goal=("Truhla u tůně", "The chest by the pool"),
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
            ("Do cesty k přívozu se skutálel balvan a pramice s náhradními štíty nemůže přistát. Můj učeň na něj kouzlí, ale balvan se jen hlouběji zavrtává do bláta. Poraď mu.",
             "A boulder has rolled across the path to the ferry and the barge with spare shields cannot land. My apprentice is casting at it, but the boulder only digs deeper into the mud. Advise him."),
            by=person("Učeň Kuba", "Jake the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kubovo kouzlo", "Fix Jake's spell")),
        riddle(("Kolik štítů nese pramice", "How Many Shields on the Barge"),
            ("Kordula chce seznam štítů a já mám jen tenhle program na prkně. Buď počítá správně, anebo mi vlnka zase něco připsala. Co vypíše?",
             "Cordula wants a list of shields and all I have is this program on a plank. Either it counts right or a wave has added something. What does it print?"),
            by=person("Převozník Hubert", "Hubert the Ferryman", "npc_smith"),
            question=("Co program vypíše?", "What does the program print?"),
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
            ("Vem vzkaz rybáři u tůně, ať dnes nechodí blíž. Hydra má hlad a turnajový hluk ji vytáčí.",
             "Take a message to the fisher by the pool to keep back today. The Hydra is hungry and the tourney noise annoys her."),
            to=person("Rybářka Liběna", "Fisher Libby", "npc_villager"), prompt=("Předat vzkaz", "Pass the message"),
            found=("Liběna: Nechodím, jen chytám. Ale viděla jsem v noci loďku se zbrojí, které nepatřila, a veslaři se usmívali.",
                   "Libby: I am not going, only fishing. But I saw a boat in the night with gear that did not belong to it, and the rowers were smiling.")),
    ])

    c.chain(5, person("Prodejkyně bylin Viktorie", "Victoria the Herb Seller", "npc_merchant"),
        ("Do každé kapsy dávám jinou bylinku, ať po čichu vím, co kde mám.", "I keep a different herb in each pocket so I can tell by smell what is where."), [
        gather(("Rozbité helmy", "Broken Helmets"),
            ("Po bažině plavou helmy s dírami, a když do nich prší, vyrůstají v nich lekníny. Posbírej je dřív, než si z nich žáby udělají domy.",
             "Helmets with holes are floating about the swamp and water lilies grow in them when it rains. Collect them before the frogs move in."),
            ("Čtyři helmy a žádná nedrží. Tenhle důkaz si nechám do soudu, bude-li nějaký.", "Four helmets and none hold water. I shall keep this evidence for court, if there is one."),
            object="barrel", prompt=("Vylovit helmu", "Fish out the helmet"), count=4, goal=("Plovoucí helmy", "Floating helmets")),
        defend(("Zbrojnice na chůdách", "The Stilted Armoury"),
            ("Zbrojnici na chůdách napadají hmyzí roje, a když ji prokoušou, spadne do bahna i s poslední výzbrojí. Ubraň ji do soumraku.",
             "Insect swarms attack the armoury on stilts, and if they chew through it, it falls into the mud with the last of the gear. Hold it until dusk."),
            ("Stojí! I když jedna chůda se trochu nahnula. Říkáme mu teď Šikmá zbrojnice a prodáváme vstupenky.",
             "Still standing! Though one stilt leans a bit. We call it the Leaning Armoury now and sell tickets."),
            object="mooring_post", prompt=("Strhnout sítě a bránit zbrojnici", "Pull the nets down and defend"), waves=[("bug", 4), ("slime", 3)],
            goal=("Zbrojnice na chůdách", "The stilted armoury")),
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
        scout(("Žáby v kotlíku", "Frogs in a Cauldron"),
            ("Žáby od rána kuňkají u staré pece, kde někdo něco tavil. Nikdo tam neměl být. Jdi se podívat, co v kotlíku zbylo, mně žáby nic neřeknou, jen ječí.",
             "Since morning the frogs have been croaking by the old kiln where someone was melting something. No one should have been there. Look at what is left in the pot, the frogs only shriek at me."),
            ("Pájka a stejná přezka jako na Vavřincově brnění. Někdo tu vyrábí přezky na zakázku, a ne nadarmo.",
             "Solder, and a buckle just like the one on Sir Lawrence's armour. Somebody is making buckles to order, and not for nothing."),
            object="event_forge_blocks", prompt=("Nahlédnout do kotlíku", "Look into the pot"),
            found=("V kotlíku tuhne olovo a kolem leží naříznuté řemeny.", "Lead is setting in the pot and half-cut straps lie around it."),
            goal=("Opuštěná pec", "The abandoned kiln")),
        defend(("Obrana žabího rybníka", "Defending the Frog Pond"),
            ("Kvůli turnaji chtějí vysušit můj rybník na parkoviště pro stany, a navíc se tam motají chamtiví goblini s vědry. Zažeň je, moje žáby soutěží taky.",
             "For the tourney they want to drain my pond to make room for tents, and greedy goblins with buckets are sniffing round. See them off, my frogs compete too."),
            ("Rybník je celý. Žáby vyhlásily remízu, to je u nich nejvyšší pocta.", "The pond is safe. The frogs have declared a draw, their highest honour."),
            object="flowerbed", prompt=("Zapískat na žáby a bránit rybník", "Whistle for the frogs and defend the pond"), waves=[("goblin", 3), ("goblin", 4)],
            goal=("Žabí rybník", "The frog pond")),
    ])
