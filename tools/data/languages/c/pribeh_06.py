"""Bratrstvo Hlubiny, oblast 6: na římse nad Propastí ožije strážní stroj Čtrnáctka (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
MATYAS = person("Provazník Matyáš", "Matthias the Ropemaker", "npc_merchant")
BRONKA = person("Kovářka Broňka", "Bronwen the Smith", "npc_smith")


def fill(c):
    c.main("r6_main", ("Strážce na římse", "The Watcher on the Ledge"),
        ("Šachta číslo 6 je v Propasti Ukazatelů a Toník u ní prý viděl rytíře, který nehýbe ani očima. Strážkyně "
         "Vesna zná cestu. Nauč se pracovat s adresami, pomoz lidem u propasti a postav se Stínu.",
         "Shaft 6 lies in the Chasm of Pointers, and Tony claims he saw a knight there who didn't so much as blink. "
         "Vesna the guard knows the way. Learn to work with addresses, help the people by the chasm and face the "
         "Shade."))
    c.main("r6_boss", ("Stín z prázdna", "The Shade from Nowhere"),
        ("Stín Dangling hlídá cestu k šachtě a kouzlí pomocí ukazatelů. Klávesou F uprav jeho kouzlo. Zmenši hodnoty "
         "ve zdrojovém poli, namiř ukazatel na nulu v poli nebo mu dej adresu proměnné slaba. Každé z těch kouzel "
         "bere sílu z místa, kam ukazatel míří.",
         "The Dangling Shade guards the way to the shaft and casts using pointers. Press F to edit its spell. Reduce "
         "the values in the source array, aim the pointer at the zero in the array or give it the address of slaba. "
         "Each spell reads its power from the location the pointer points to."))

    c.chain(6, TONIK, ("Ten rytíř má na prsou číslo čtrnáct. Říkám mu Čtrnáctka, aby neměl smutek.", "That knight has fourteen painted on its chest. I call it Fourteen so it is not lonely."), [
        repair(("Balvan cestou k rytíři", "A Boulder on the Way to the Knight"),
            ("Cestu k rytíři zatarasil balvan. Zkusil jsem ho odvalit kouzlem a málem jsem odvalil sebe. Spravíš mi "
             "to kouzlo?",
             "A boulder blocks the way to the knight. I tried rolling it aside with a spell and nearly rolled myself "
             "away. Will you fix it for me?"),
            by=TONIK, obstacle="rock_big", prompt=("Opravit Toníkovo kouzlo", "Fix Tony's spell")),
        cache(("Skříňka se stavem stráže", "The Guard's Control Box"),
            ("Čtrnáctka spí a její nastavení je v zamčené skříňce. Otevři ji a přepiš stav přímo tam, kam míří "
             "ukazatel. Kostlivci kolem asi nejsou z cechu.",
             "Fourteen's asleep and her settings are in a locked box. Open it and write the new state where the "
             "pointer points. I doubt the skeletons standing round it are guild members."),
            ("Ze skříňky se ozvalo cvaknutí a někde v dálce zarachotil pancíř. Pojď, snad se probudila.",
             "The box clicked and armour rattled somewhere in the distance. Come on. She might be waking up."),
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
            ("Vstala a řekla: „ROZKAZ: stroj se nesmí zastavit ani zrychlit.“ Pak si přepočítala záznamy o kamenech. "
             "„STAV: pět kamenů chybí.“ Ke každému znala číslo šachty.",
             "She stood up and said, “ORDER: the machine must neither stop nor speed up.” Then she counted the stones "
             "in her records. “STATUS: five stones missing.” She knew each shaft number."),
            object="event_bell", prompt=("Zazvonit a bránit Čtrnáctku", "Ring the bell and guard Fourteen"),
            waves=[("skeleton", 2), ("skeleton", 3), ("skeleton", 2)],
            found=("Čtrnáctka se narovnává, z hledí jí proudí modré světlo a poprvé se ozve: „ROZKAZ PŘIJAT.“",
                   "Fourteen straightens, blue light streams from her visor and she speaks for the first time: “ORDER "
                   "RECEIVED.”"),
            goal=("Probouzející se rytíř", "The waking knight")),
    ], guild=True)

    c.chain(6, person("Kartografka Hedvika", "Hedda the Mapmaker", "npc_teacher"),
        ("Okraj propasti kreslím červeně. Kdo jde po červené, spadne jen na mapě.", "I draw the edge of the abyss in red. Walk the red line and you only fall on the map."), [
        scout(("Mohylka mimo mapu", "A Cairn off the Map"),
            ("U bahna prý někdo navršil mohylku. Žádná moje mapa ji nezná. Jdi ji obhlédnout a dej pozor, kam šlapeš.",
             "Someone's built a little cairn by the mud, or so I hear. It isn't on any of my maps. Take a look and "
             "mind where you tread."),
            ("Mohylka a přeříznuté lano? Tahle cesta už někomu posloužila. Do mapy si ji zapíšu i s tím varováním.",
             "A cairn and a cut rope? Someone's already used this route. I'll mark it on the map with a warning."),
            object="mountain_cairn", prompt=("Obhlédnout mohylku", "Inspect the cairn"),
            found=("U kamenné mohylky leží kus nedávno přeříznutého lana.",
                   "A length of freshly cut rope lies beside the cairn."),
            goal=("Mohylka u bahna", "Cairn by the mud")),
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
            why=("Ukazatel uzel míří na proměnnou lano. Zápis přes *uzel změní lano z pěti na sedm. Hodnota v kopie "
                 "zůstane pět.",
                 "The pointer uzel points to the variable lano. Writing through *uzel changes lano from five to "
                 "seven. The value in kopie stays five."),
            thanks=("Takže uzel táhne originál a kopie si visí bokem. Lana jsou na tom stejně.",
                    "So the knot pulls the original and the copy just hangs off to one side. Ropes are much the same.")),
        delivery(("Lano pro kovářku", "A Rope for the Smith"),
            ("Broňka potřebuje nové lano na měch a slíbila mi za něj háky. Lano je hotové, uzel na něm je taky. Dones jí ho.",
             "Bronwen needs a new rope for her bellows and has promised me hooks for it. The rope is ready, and so is the knot. Take it to her."),
            to=BRONKA, prompt=("Předat lano", "Hand over the rope"),
            found=("Broňka: Pevné lano a poctivý uzel. Háky mu pošlu zítra. Tenhle uzel mi říká, že sliby bere vážně.",
                   "Bronwen: A sound rope and a proper knot. I'll send his hooks tomorrow. A knot like this tells me "
                   "he takes a promise seriously.")),
    ])

    c.chain(6, BRONKA, ("Každý kus železa vracím na tu hromadu, odkud jsem ho vzala. Jinak mi haldu nikdo nezkontroluje.",
                        "I put every scrap of iron back on the pile I took it from. Otherwise nobody can check my heap."), [
        repair(("Balvan v cestě k výhni", "A Boulder on the Forge Track"),
            ("Kus skály se utrhl a zatarasil cestu, kudy mi nosí železo k výhni. Tovaryš ho z místa nedostal ani "
             "kouzlem. Najdeš mi v něm chybu?",
             "A piece of rock broke loose and blocked the route my iron takes to the forge. My apprentice couldn't "
             "shift it with a spell. Can you spot what's wrong?"),
            by=person("Tovaryš Kryštof", "Christopher the Journeyman", "npc_villager"), obstacle="rock_big",
            prompt=("Opravit Kryštofovo kouzlo", "Fix Christopher's spell")),
        cache(("Bedna s polotovary", "The Chest of Blanks"),
            ("Ze skladu mi zmizela truhla s polotovary. Teď je na dlažbě poblíž mostu a hlídají ji lapkové. Myslí si, "
             "že si toho nikdo nevšimne. Já si všimnu.",
             "A chest of blanks disappeared from my stores. It's on the paving near the bridge now, with bandits "
             "guarding it. They think nobody will notice. I will."),
            ("Všechny kusy na místě. Jen na víku je vyřezané V. D. To nejsou moje iniciály.",
             "Every piece is there. Only the lid has V.D. carved into it. Those are not my initials."),
            enemy="bandit", guards=2, goal=("Truhla poblíž mostu", "Chest near the bridge")),
    ])

    c.chain(6, person("Sběratel Leopold", "Leopold the Collector", "npc_elder"),
        ("Ozvěny chytám do sklenic. Některé jsou po létech ještě teplé.", "I catch echoes in jars. Some are still warm years later."), [
        cache(("Ozvěna pod zámkem", "An Echo under Lock"),
            ("Schoval jsem si do skříňky nejstarší ozvěnu z propasti. Od rána ze skříňky slizové slízávají prach. "
             "Odežeň je a otevři ji.",
             "I put the oldest echo from the chasm in a small chest for safekeeping. Slimes have been licking the "
             "dust off it all morning. Drive them off and open it."),
            ("Ozvěna je celá. Zavolala „vrátíme“, a to jsem tam nikdy neuložil. Někdo ji přepsal.",
             "The echo is whole. It called \"we will return\", which I never put in there. Somebody has written over it."),
            enemy="slime_blue", guards=2, goal=("Skříňka s ozvěnou", "The echo chest")),
        hunt(("Ozvěny, které kousají", "Echoes That Bite"),
            ("Kostlivec, který říká, co slyšel, mi přestává připadat jako zábava, když ho slyší celá smečka. Zbav mě ho i s kumpány.",
             "A skeleton that repeats what it has heard stops being fun once a whole pack can hear it. Rid me of it and its cronies."),
            ("Ticho. Takové, že slyším jen ten stroj pod námi. Ani ten nikdy nic nevrací, jen tiká.",
             "Silence. So deep I hear only the machine below us. That never returns anything either, it just ticks."),
            enemy="skeleton", count=4, champion=("Ozvěnář", "The Echoer"), strength=2.5, goal=("Kostnaté ozvěny", "The bony echoes")),
    ])
