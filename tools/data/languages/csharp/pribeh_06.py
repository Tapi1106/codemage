"""Velký turnaj Sedmi praporů, oblast 6: Propast ukazatelů."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

LOJZIK = person("Panoš Lojzík", "Louie the Squire", "npc_villager")


def fill(c):
    c.main("r6_main", ("Prapor Netopýra", "The Bat Banner"),
        ("Vyřazovací boje začínají nad propastí, kde disciplína zní rovnováha: kdo ukazuje na soupeře, musí vědět, že tam ještě stojí. Strážkyně Vesna hlídá římsy "
         "a sir Vavřinec má vyhrát s přehledem. Pomoz lidem z říms a potom sestup za Stínem, který číhá v hlubině.",
         "The knockout rounds begin above the abyss, where the discipline is balance: if you point at an opponent, you had better know he is still standing there. Warden Vesna watches the ledges "
         "and Sir Lawrence is expected to win easily. Help the people of the ledges, then go down after the Shadow lurking below."))
    c.main("r6_boss", ("Stín za praporem", "The Shadow behind the Banner"),
        ("Stín je propastné kolo turnaje. Útočí ranami přes odkazy: ránou přes adresu, zásobou ran uloženou stranou a úderem, který smí držet jen jeden. "
         "Když ho chytíš při seslání, rozbij kouzlo klávesou F: přesměruj odkaz jinam, vyprázdni zásobu ran, anebo předej držení úderu někomu jinému.",
         "The Shadow is the abyss round of the tourney. It strikes through links: a wound aimed by address, a store of wounds kept aside and a blow that only one may hold. "
         "Catch it casting and break the spell with F: point the link elsewhere, empty the store of wounds or hand the blow to someone else."))

    c.chain(6, LOJZIK, ("Účet od Tří žejdlíků mi došel, teď píšu na ubrousek.", "My bill from the Three Tankards is full, I now write on a napkin."), [
        scout(("Co zbylo po souboji", "What the Bout Left Behind"),
            ("Vavřinec prohrál dřív, než jsem si stihl ořezat tužku, a přitom měl vyhrát. U vody po souboji zbyl kus žlutého papíru. Přečti ho, třeba zjistíme, proč ten zápas skončil tak rychle.",
             "Sir Lawrence lost before I could sharpen my pencil, and he was the favourite. There's a scrap of yellow paper by the water where they fought. Read it and see if it tells us why the bout ended so quickly."),
            ("Takže nic. Lana jsou napjatá, prkna celá. Vavřinec prohrál dobrovolně, a to je nejhorší zpráva, kterou jsem kdy psal na ubrousek.",
             "So nothing. Ropes taut, planks whole. Sir Lawrence lost on purpose, the worst news I ever wrote on a napkin."),
            object="find_papers", prompt=("Přečíst žlutý lístek", "Read the yellow slip"),
            found=("Na lístku je Vavřincovo jméno a pod ním jediné slovo: prohra.",
                   "The slip bears Sir Lawrence's name and a single word beneath it: loss."),
            goal=("Kotva visutého mostu", "The bridge anchor")),
        gather(("Sázkové lístky z římsy", "Betting Slips on the Ledges"),
            ("Po zápase se rozletěly mezi krystaly lístky. Když je všechny seberu, uvidím, kolik lidí vsadilo na Vavřincovu prohru ještě před zápasem. Pomoz mi.",
             "After the bout slips scattered among the crystals. If I gather them all I shall see how many staked on Sir Lawrence losing before it began. Help me."),
            ("Čtyři lístky, všechny na prohru, všechny s razítkem usměvavé tváře. To razítko znám. Pankrác se usmívá i když prohrává, a teď prý nikdy.",
             "Four slips, all on a loss, all stamped with a smiling face. I know that stamp. Pancras smiles even when he loses, and apparently he never does now."),
            object="find_papers", prompt=("Sebrat lístek", "Pick up the slip"), notes=[
                ("Na prvním lístku stojí „prohra“ a čas před začátkem zápasu.", "The first slip says ‘loss’ and gives a time before the bout began."),
                ("Lístek zaklíněný v trhlině skály, čerstvě vytištěný.", "A slip wedged in a crack, freshly printed."),
                ("Na rubu dalšího lístku zůstal otisk prstu od inkoustu.", "There's an inky fingerprint on the back of another slip."),
                ("Poslední lístek někdo místo podpisu opatřil usměvavou tváří.", "Someone drew a smiling face on the last slip in place of a signature.")],
            goal=("Poletující lístky", "Fluttering slips")),
        defend(("Výsledky pod stráží", "Results under Guard"),
            ("Kdosi se chce zmocnit výsledkové tabule, aby ji přepsal. Když zmizí, nikdo nezjistí, kdo vsadil na co. Ubraň ji, než z ní někdo strhne listinu.",
             "Somebody wants to seize the results board and rewrite it. If it disappears nobody will know who staked what. Guard it before someone tears the results down."),
            ("Tabule je moje a čísla na ní také. Ta Vavřincova zůstane prohra, ale pod ní teď mám i důkaz.",
             "The board is mine and so are its numbers. Sir Lawrence's line stays a loss, but beneath it I now have proof."),
            object="notice_board", prompt=("Postavit se k tabuli", "Take your stand by the board"), waves=[("skeleton", 2), ("bandit", 2), ("skeleton", 3)],
            goal=("Výsledková tabule", "The results board")),
    ], guild=True)

    c.chain(6, person("Lampář Vincenc", "Vincent the Lamplighter", "npc_elder"),
        ("Lampy rozsvěcím od nejvyšší, abych na konci neměl tmu pod nohama.", "I light the highest lamp first so I do not end in the dark underfoot."), [
        repair(("Kámen pod lucernou", "The Stone under the Lantern"),
            ("Na stezku se skutálel balvan a nedostanu se k lampám. Syn mého bratra na něj zkouší kouzlo, ale to se ptá na lampu, která neexistuje. Pomoz mu.",
             "A boulder has rolled onto the path and I cannot reach the lamps. My nephew is trying a spell, but it asks for a lamp that does not exist. Help him."),
            by=person("Synovec Vít", "Vitus", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vítovo kouzlo", "Fix Vitus's spell"),
            own=task(("Vrať jméno lampy, a když žádná není (null), vrať „tma“.", "Return the lamp's name, and if there is none (null) return \"tma\"."),
                entry="Jmeno",
                starter=code("""
                    string Jmeno(string lampa)
                    {
                        return lampa ?? "lampa";
                    }
                """),
                solution=code("""
                    string Jmeno(string lampa)
                    {
                        return lampa ?? "tma";
                    }
                """),
                tests=[show([None], "tma"), show(["Severka"], "Severka"), hide([""], "")])),
        hunt(("Brouci v lucernách", "Beetles in the Lanterns"),
            ("Brouci se nastěhovali do lamp a zhasínají je. Když zhasne poslední, spadne někdo z turnajových hostů do hlubiny. Vyžeň je, i jejich tlustého strýce.",
             "Beetles have moved into my lamps and keep putting them out. If the last goes dark, a tourney guest falls into the deep. Drive them off, fat uncle and all."),
            ("Lampy svítí. Ta nejvyšší nejjasněji, protože jsem ji zapálil první.", "The lamps are lit. The highest the brightest, because I lit it first."),
            enemy="bug", count=3, champion=("Strýček z lucerny", "Uncle Lantern"), strength=2.4, goal=("Lucernová římsa", "The lantern ledge")),
    ])

    c.chain(6, person("Kartografka Rozálie", "Rosalie the Mapmaker", "npc_monk"),
        ("Na mapě si nejdřív nakreslím, kde bych nechtěla spadnout.", "On a map I first mark where I would rather not fall."), [
        riddle(("Kopie mapy", "A Copy of the Map"),
            ("Vavřinec chtěl mapu trasy a já mu ji dala, ale pak jsme oba tvrdili, že ta druhá je špatně. Vypiš, co vlastně program ukáže.",
             "Sir Lawrence wanted a map of the course and I gave him one, then we both claimed the other's was wrong. Tell me what the program shows."),
            by=person("Kartografka Rozálie", "Rosalie the Mapmaker", "npc_monk"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
var moje = new List<int> { 1, 2, 3 };
var jeho = moje;
jeho.Add(4);
Console.WriteLine($"{moje.Count} {jeho.Count}");
""",
            answers=["4 4", "3 4", "3 3", "4 3"],
            hint=("Ptej se, kolik je tu seznamů: jeden, nebo dva?", "Ask how many lists there are here: one or two?"),
            why=("Obě jména ukazují na tentýž seznam, takže přírůstek vidí oba.", "Both names point to the same list, so the addition shows in both."),
            thanks=("Takže je to jen jedna mapa se dvěma jmény. A on chtěl, abych mu ji přepsala.", "So there is only one map under two names. And he asked me to redraw it.")),
        delivery(("Mapa rozhodčímu", "A Map for the Referee"),
            ("Dones tu mapu rozhodčímu, než se někdo rozhodne, že soutěž vede přes díru. Varoval by ho sám Vavřinec, kdyby nespal.",
             "Take this map to the referee before someone decides the course goes over a hole. Sir Lawrence would warn him if he were not asleep."),
            to=person("Rozhodčí Mojmír", "Referee Mortimer", "npc_guard"), prompt=("Předat mapu", "Hand over the map"),
            found=("Mojmír: Mapa! A tady dole je vyznačená římsa, kde se večer scházejí s usměvavým pánem. Díky, to jsem nevěděl.",
                   "Mortimer: A map! And down here is a ledge marked where people meet a smiling gentleman at dusk. Thank you, I did not know that.")),
    ])

    c.chain(6, person("Sběratel Alois", "Aloysius the Collector", "npc_merchant"),
        ("Sbírám jen věci, které spadly do propasti a zase se vrátily.", "I collect only things that fell into the abyss and came back."), [
        cache(("Schránka se vzpomínkami", "The Keepsake Box"),
            ("Zůstala mi tu schránka s prapory z dávných turnajů a hlídají ji kostlivci. Zažeň je a otevři zámek, jinak se sbírka rozpadne prachem.",
             "A box of banners from old tourneys was left out here and skeletons guard it. Chase them off and open the lock, or the collection crumbles to dust."),
            ("Praporek z prvního turnaje! A na něm jméno šampionky: S. J. Tu si pamatuju, chodila tak rovně, jak teď chodí Silvie křivě.",
             "A pennant from the first tourney! With the champion's name: S. H. I remember her, she walked as straight as Sylvie now walks crooked."),
            enemy="skeleton", guards=3, found=("Praporek nese monogram S. J. a otisk rukavice se zlatým lemem.", "The pennant bears the monogram S. H. and the print of a glove with a gold hem."),
            goal=("Zapomenutá schránka", "The forgotten box")),
        cache(("Lanový vak", "The Rope Bag"),
            ("Záložní lano k mostu je v truhle u vody a na truhle sedí zlodějíček. Kdyby lano zmizelo, z mostu se stane jen díra. Zažeň ho a otevři.",
             "The spare rope for the bridge is in a chest by the water and a thief is sitting on it. If the rope goes, the bridge is just a hole. Chase him off and open it."),
            ("Lano sedí. Zavážu ho pořádně, aby se s Vavřincem už nic nestalo.", "The rope is there. I shall tie it properly so nothing happens to Sir Lawrence again."),
            enemy="bandit", guards=2, goal=("Truhla s rezervním lanem", "The spare rope chest")),
    ])

    c.chain(6, person("Kovářka Hedviga", "Hedwig the Forger", "npc_smith"),
        ("Každý hřebík si spočítám, než ho zatluču do skály.", "I count every nail before I drive it into the rock."), [
        repair(("Kmen na skobách", "The Trunk on the Pegs"),
            ("Kmen se opřel o mé kotvy a můj tovaryš na něj kouzlí. Kmen se ale nehne a skoby pod ním už skřípou. Sprav mu kouzlo, než skoby povolí.",
             "A trunk leans on my anchor pegs and my journeyman is casting at it. But the trunk will not move and the pegs beneath it are creaking. Set it right."),
            by=person("Tovaryš Lukáš", "Luke the Journeyman", "npc_villager"), obstacle="log", prompt=("Opravit Lukášovo kouzlo", "Fix Luke's spell")),
        gather(("Skoby v hlubině", "Pegs in the Deep"),
            ("Skoby mi vypadaly z brašny mezi krystaly a bez nich lávky neudrží diváky. Posbírej je, dokud jsou na dohled, v hlubině už je nenajdu.",
             "My pegs fell out of my bag among the crystals, and without them the bridges will not hold the spectators. Gather them while they are in sight, down below I shall never find them."),
            ("Čtyři skoby a jedna cizí, kratší a naříznutá. Takovou jsem nevyrobila. Někdo mi ji tam podstrčil.",
             "Four pegs and one stranger, short and half cut. I did not make that one. Somebody slipped it in."),
            object="find_tools", prompt=("Sebrat skobu", "Pick up the peg"), count=4, goal=("Rozsypané skoby", "Scattered pegs")),
        hunt(("Zlodějíčci kotev", "Anchor Thieves"),
            ("Lapkové mi v noci vytahují skoby ze skály a prodávají je na trhu. Jejich pán nosí klíč na krku. Sejmi je, ať mosty nespadnou.",
             "Bandits pull my pegs out of the rock at night and sell them at market. Their boss wears a key round his neck. Take them down before the bridges fall."),
            ("Klíč jsem poznala, patří ke skříňce na výsledky. Tak proto se daly přepisovat.", "I know that key, it fits the results box. So that is how the results were rewritten."),
            enemy="bandit", count=2, champion=("Skobař", "The Peg Puller"), strength=2.6, goal=("Lupičský úkryt", "The thieves' hideout")),
    ])
