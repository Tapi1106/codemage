"""Bratrstvo Hlubiny, oblast 6: na římse nad Propastí ožije strážní stroj Čtrnáctka (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
MATYAS = person("Provazník Matyáš", "Matthias the Ropemaker", "npc_merchant")
BRONKA = person("Kovářka Broňka", "Bronwen the Smith", "npc_smith")


def fill(c):
    c.main("r6_main", ("Strážce na římse", "The Watcher on the Ledge"),
        ("Šachta číslo 6 je vytesaná do stěny Propasti Ukazatelů a Toník v ní prý viděl rytíře, který nehýbe ani očima. Strážkyně Vesna "
         "hlídá římsy a neradí ani kamínek do prázdna. Nauč se ukazovat bezpečně, pomoz lidem z říms a postav se Stínu.",
         "Shaft number 6 is cut into the wall of the Abyss of Pointers, and Tony says a knight stands in it without moving so much as an eye. "
         "Warden Vesna watches the ledges and lets not even a pebble point into nothing. Learn to point safely, help the ledge folk and face the Shade."))
    c.main("r6_boss", ("Stín z prázdna", "The Shade from Nowhere"),
        ("Stín Dangling hlídá hrdlo šachty a kouzlí ukazateli na místa, kde už nic není. Rozbij mu kouzlo klávesou F. Přesměruj ukazatel, "
         "vyprázdni pole na haldě, nebo přesuň vlastnictví úderu jinam. Bez čeho ukazovat, Stín zhasne.",
         "The Shade guards the mouth of the shaft and casts through pointers to places where nothing is left. Break its spell with F. Redirect the pointer, "
         "empty the array on the heap, or move ownership of the blow somewhere else. With nothing left to point at, the Shade goes out."))

    c.chain(6, TONIK, ("Ten rytíř má na prsou číslo čtrnáct. Říkám mu Čtrnáctka, aby neměl smutek.", "That knight has fourteen painted on its chest. I call it Fourteen so it is not lonely."), [
        repair(("Kámen na římse", "A Stone on the Ledge"),
            ("K rytíři vede úzká římsa a v půlce na ní sedí balvan. Zkusil jsem na něj kouzlo, které ukazuje, kam s ním. Ukázalo na mě. Spravíš mi ho?",
             "A narrow ledge leads to the knight, and a boulder sits halfway along it. I tried a spell that points out where to put it. It pointed at me. Will you mend it?"),
            by=TONIK, obstacle="rock_big", prompt=("Opravit Toníkovo kouzlo", "Fix Tony's spell")),
        cache(("Skříňka na zádech", "The Box on Its Back"),
            ("Čtrnáctka má na zádech zamčenou skříňku a v ní stav, buď spí, nebo je vzhůru. Aby se probudila, musí kouzlo ten stav opravdu změnit, "
             "a ne jen jeho kopii. Otevři skříňku a zkus to. Kostlivci kolem asi nejsou z cechu.",
             "Fourteen carries a locked box on its back, and inside sits its state, asleep or awake. To wake it, the spell must change the state itself, "
             "not merely a copy. Open the box and try. I doubt the skeletons loitering around belong to the guild."),
            ("Zacinkalo to v ní! Koukej, zvedá hlavu. Říká, že její stav je odteď jedna a že s tím nesouhlasil.",
             "Something chimed inside it! Look, it is raising its head. It says its state is now one and that it never agreed to that."),
            enemy="skeleton", guards=2, prompt=("Probudit Čtrnáctku", "Wake Fourteen"),
            own=task(("Stav je číslo, které leží tam, kam míří ukazatel. 0 znamená spí, 1 bdí. Přepiš ho na 1 a vrať, jaký byl předtím.",
                      "The state is a number that lives where the pointer points. 0 means asleep, 1 awake. Change it to 1 and return what it was before."),
                entry="probud",
                starter="int probud(int *stav) {\n    int puvodni = *stav;\n    int novy = *stav;\n    novy = 1;\n    return puvodni;\n}\n",
                solution="int probud(int *stav) {\n    int puvodni = *stav;\n    *stav = 1;\n    return puvodni;\n}\n",
                tests=[{"args": [[0]], "expect_args": [[1]], "visible": True}, {"args": [[1]], "expect_args": [[1]], "visible": True},
                       {"args": [[7]], "expect_args": [[1]], "visible": False}]),
            goal=("Čtrnáctka", "Fourteen")),
        defend(("Probouzení trvá", "Waking Takes a While"),
            ("Čtrnáctka se ještě zapíná a kostlivci z propasti to slyší. Zazvoň na zvonec na římse a nepusť je k ní, dokud nebude mít otevřené oči.",
             "Fourteen is still booting up and the skeletons from the abyss can hear it. Ring the bell on the ledge and keep them off until its eyes are open."),
            ("Vstala a řekla: „ROZKAZ: stroj se nesmí zastavit ani zrychlit.“ Pak spočítala lůžka a zeptala se: „Kde je pět kamenů?“ Zatím jsem jí nic nevysvětlil.",
             "It stood up and said: \"ORDER: the machine must neither stop nor speed up.\" Then it counted the beds and asked: \"Where are five stones?\" I have explained nothing to it yet."),
            object="event_bell", prompt=("Zazvonit a bránit Čtrnáctku", "Ring the bell and guard Fourteen"),
            waves=[("skeleton", 2), ("skeleton", 3), ("skeleton", 2)],
            found=("Čtrnáctka se narovnává, z hledí mu proudí modré světlo a poprvé se ozve: „ROZKAZ PŘIJAT.“",
                   "Fourteen straightens, blue light pours from its visor, and for the first time it says: \"ORDER ACCEPTED.\""),
            goal=("Probouzející se rytíř", "The waking knight")),
    ], guild=True)

    c.chain(6, person("Kartografka Hedvika", "Hedda the Mapmaker", "npc_teacher"),
        ("Okraj propasti kreslím červeně. Kdo jde po červené, spadne jen na mapě.", "I draw the edge of the abyss in red. Walk the red line and you only fall on the map."), [
        scout(("Římsa, která není na mapě", "A Ledge Off the Map"),
            ("Po otřesech přibyla nad propastí římsa, o které žádná moje mapa neví. Jdi ji obhlédnout. Stačí, když se vrátíš po stejné cestě.",
             "Since the tremors a ledge has appeared above the abyss that none of my maps know. Go and look it over. Just come back the same way."),
            ("Nová římsa a na ní staré lano? Ten, kdo ji použil, ji vlastně objevil první. Stejně ji pojmenuju po sobě.",
             "A new ledge with an old rope on it? Whoever used it found it first, then. I shall still name it after myself."),
            object="mountain_cairn", prompt=("Obhlédnout novou římsu", "Survey the new ledge"),
            found=("Na římse je hromádka kamínků a k ní uvázané lano, které někdo nedávno přeřízl.",
                   "A small cairn stands on the ledge with a rope tied to it, lately cut through."),
            goal=("Nová římsa", "The new ledge")),
        gather(("Značky na okraji", "Markers on the Rim"),
            ("Otřesy mi poshazovaly výstražné pochodně. Posbírej je z okraje, než se někdo vydá k šachtě po tmě.",
             "The tremors have knocked my warning torches down. Gather them off the rim before somebody heads for the shaft in the dark."),
            ("Čtyři pochodně, všechny zpátky. Jednu si nechám na mapování, do té nejtmavší části.",
             "Four torches, all recovered. I shall keep one for surveying the darkest part."),
            object="torch", prompt=("Zvednout pochodeň", "Pick up the torch"), count=4, goal=("Okraj propasti", "The rim of the abyss")),
    ])

    c.chain(6, person("Lampář Florián", "Florian the Lamplighter", "npc_monk"),
        ("Moje lampa se jmenuje Jitřenka. Dneska mi neodpověděla, asi se urazila.", "My lamp is called Daystar. It did not answer today, it must be sulking."), [
        repair(("Vůz s olejem", "The Oil Cart"),
            ("Vůz s olejem do lamp stojí přesně tam, kde má být cesta. Zkusil jsem na něj jedno kouzlo, ale vůz se tvářil, že tu není. Opravíš mi ho?",
             "The cart of lamp oil stands precisely where the path ought to be. I tried a spell on it, and the cart pretended not to be there. Can you mend it for me?"),
            by=person("Lampář Florián", "Florian the Lamplighter", "npc_monk"), obstacle="cart",
            prompt=("Opravit Floriánovo kouzlo", "Fix Florian's spell")),
        defend(("Noc bez lamp", "A Night without Lamps"),
            ("Kostlivci sfoukávají lampy jednu po druhé a bez světla se po římsách nedá chodit. Rozsviť hlavní lucernu a ubraň ji až do rána.",
             "Skeletons blow out the lamps one after another, and without light nobody can walk the ledges. Light the main lantern and hold it till morning."),
            ("Jitřenka svítí a neuráží se. Kostlivci mi zfoukli jen jednu a tu jsem stejně chtěl dolít.",
             "Daystar shines and has given up sulking. The skeletons blew out only one lamp, and I meant to refill that one anyway."),
            object="lantern_post", prompt=("Rozsvítit lucernu a bránit ji", "Light the lantern and defend it"),
            waves=[("skeleton", 2), ("skeleton", 3)], goal=("Hlavní lucerna", "The main lantern")),
    ])

    c.chain(6, MATYAS, ("Za každý slib uvážu uzel. Na lanu mám už metr slibů.", "I tie a knot for every promise. I have a whole yard of promises on this rope."), [
        riddle(("Dvě čísla, jeden uzel", "Two Numbers, One Knot"),
            ("Učím se uzlovat i v kódu. Jeden konec lana a jeden ukazatel a nevím, který z nich za kterým táhne.",
             "I am learning to knot in code as well. One end of rope and one pointer, and I cannot tell which pulls which."),
            by=MATYAS, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int lano = 5;
    int *uzel = &lano;
    int kopie = lano;
    *uzel += 2;
    printf("%d %d", lano, kopie);
}
""",
            answers=["7 5", "5 5", "7 7", "5 7"],
            hint=("Zjisti, které z jmen ukazuje na původní lano a které dostalo jen číslo.", "Find which name points at the original rope and which only received a number."),
            why=("Ukazatel míří na lano, takže zápis přes něj změní lano. Kopie dostala hodnotu dřív a o změně neví.",
                 "The pointer aims at the rope, so writing through it changes the rope. The copy got its value earlier and knows nothing of the change."),
            thanks=("Takže uzel táhne originál a kopie si visí bokem. Lana jsou na tom stejně.",
                    "So the knot pulls the original and the copy just hangs off to one side. Ropes are much the same.")),
        delivery(("Lano pro kovářku", "A Rope for the Smith"),
            ("Broňka potřebuje nové lano na měch a slíbila mi za něj háky. Lano je hotové, uzel na něm je taky. Dones jí ho.",
             "Bronwen needs a new rope for her bellows and has promised me hooks for it. The rope is ready, and so is the knot. Take it to her."),
            to=BRONKA, prompt=("Předat lano", "Hand over the rope"),
            found=("Broňka: Pevné lano a poctivý uzel. Háky mu pošlu zítra. Na slib si ten uzel nechá.",
                   "Bronwen: A sound rope and an honest knot. I shall send the hooks tomorrow. He can leave the knot on for the promise.")),
    ])

    c.chain(6, BRONKA, ("Každý kus železa vracím na tu hromadu, odkud jsem ho vzala. Jinak mi haldu nikdo nezkontroluje.",
                        "I put every scrap of iron back on the pile I took it from. Otherwise nobody can check my heap."), [
        repair(("Balvan u výhně", "A Boulder by the Forge"),
            ("Kus skály se utrhl a přistál mi přímo před výhní. Tovaryš na něj zkusil kouzlo a balvan se urazil. Najdeš mi v tom chybu?",
             "A lump of rock broke off and landed right in front of my forge. My journeyman tried a spell on it and the boulder took offence. Can you find the fault?"),
            by=person("Tovaryš Kryštof", "Christopher the Journeyman", "npc_villager"), obstacle="rock_big",
            prompt=("Opravit Kryštofovo kouzlo", "Fix Christopher's spell")),
        cache(("Bedna s polotovary", "The Chest of Blanks"),
            ("Ze skladu mi zmizela truhla s polotovary a teď leží pod skalou a hlídají ji lapkové. Myslí si, že když ji nevrátí, nikdo si nevšimne. Já si všimnu.",
             "A chest of iron blanks vanished from my store, and now it lies under a crag with bandits standing guard. They think if they never return it, nobody will notice. I will."),
            ("Všechny kusy na místě. Jen na víku je vyřezané V. D. To nejsou moje iniciály.",
             "Every piece is there. Only the lid has V.D. carved into it. Those are not my initials."),
            enemy="bandit", guards=2, goal=("Truhla pod skalou", "The chest below the crag")),
    ])

    c.chain(6, person("Sběratel Leopold", "Leopold the Collector", "npc_elder"),
        ("Ozvěny chytám do sklenic. Některé jsou po létech ještě teplé.", "I catch echoes in jars. Some are still warm years later."), [
        cache(("Sklenice s ozvěnou", "The Jar with an Echo"),
            ("Na dně propastní průrvy mám schovanou skříňku s nejstarší ozvěnou. Od rána z ní slizové slízávají prach. Odežeň je a otevři ji.",
             "At the bottom of a cleft I keep a box with my oldest echo. Since morning something has been licking the dust off it, namely slimes. Drive them off and open it."),
            ("Ozvěna je celá. Zavolala „vrátíme“, a to jsem tam nikdy neuložil. Někdo ji přepsal.",
             "The echo is whole. It called \"we will return\", which I never put in there. Somebody has written over it."),
            enemy="slime_blue", guards=2, goal=("Skříňka v průrvě", "The box in the cleft")),
        hunt(("Ozvěny, které kousají", "Echoes That Bite"),
            ("Kostlivec, který říká, co slyšel, mi přestává připadat jako zábava, když ho slyší celá smečka. Zbav mě ho i s kumpány.",
             "A skeleton that repeats what it has heard stops being fun once a whole pack can hear it. Rid me of it and its cronies."),
            ("Ticho. Takové, že slyším jen ten stroj pod námi. Ani ten nikdy nic nevrací, jen tiká.",
             "Silence. So deep I hear only the machine below us. That never returns anything either, it just ticks."),
            enemy="skeleton", count=4, champion=("Ozvěnář", "The Echoer"), strength=2.5, goal=("Kostnaté ozvěny", "The bony echoes")),
    ])
