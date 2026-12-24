"""Putovní divadlo Jiskra, oblast 4: Funkcionální Město. V knihovně se najde první přepsaný scénář."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")
SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r4_main", ("Katalog, který ztratil hry", "The Catalogue That Lost Its Plays"),
        ("Stopa lahvičky vede do Funkcionálního Města, kde Archivář zamkl kouzla do nekonečných katalogů. Knihovnice Lexa tě naučí skládat kouzla z menších kouzel, "
         "a když pomůžeš cechům města, pustí nás mezi regály se starými hrami.",
         "The trail of the bottle leads to the Functional City, where the Archivist has locked spells into endless catalogues. Librarian Lexa teaches you to build spells out of smaller spells, "
         "and once you have helped the city's guilds she lets us in among the shelves of old plays."))
    js.main("r4_boss", ("Archivář škrtá repliky", "The Archivist Crosses Out Lines"),
        ("Archivář útočí třemi funkcemi. V editoru kouzel (F) zkus změnit počet polic pro svazky, uložit návratovou hodnotu oslab zpátky do damage nebo zadat funkci uder vlastní násobek.",
         "The Archivist attacks with three functions. In the spell editor (F), try changing the shelf count passed to svazky, storing the result of oslab back in damage, or passing your own multiplier to uder."))

    js.chain(4, BARA, ("Musíme ještě do knihovny, do cechu, na trh a potom… no, ještě kam!",
                       "We still have to go to the library, the guild, the market and then… well, wherever!"), [
        delivery(("Prosba o archiv", "A Request for the Archive"),
            ("Kašpar nemluví a my hledáme, kdo mu vzal hlas. Vosk na zátce měl oponu a v knihovně prý mají staré divadelní svazky. Dones pomocníkovi archivu prosbu, ať nás pustí dovnitř, než se sama přihlásím a, no, mluvím dlouho.",
             "Kaspar cannot speak and we want to know who took his voice. The wax on the stopper had a curtain on it and the library is said to keep old theatre volumes. Take our request to the archive's helper before I go myself and, well, talk for hours."),
            to=person("Pomocník archivu Lumír", "Lumir, Archive Helper", "npc_teacher"), prompt=("Předat prosbu", "Hand over the request"),
            found=("Lumír: Divadelní svazky? Knihovník je schoval do truhly. Najdeš ji u cesty. A někdo v nich v noci hodně listoval.", "Lumir: The theatre books? The librarian put them in a chest by the road. Someone spent a long time leafing through them last night.")),
        cache(("Archivářova truhla u cesty", "The Archivist's Chest by the Road"),
            ("Truhlu se starými hrami obsadili brouci a prokousávají se papírem. Archivář ji zamkl na součet svazků na regálech. Otevři ji dřív, než z Karkulky zbude jen popis lesa.",
             "Beetles have taken over the chest of old plays and they're chewing through the paper. The archivist set its lock to the total number of books on the shelves. Open it before all that's left of Red Riding Hood is a description of the woods."),
            ("Tady je, naše hra O pekaři a hvězdě, jenže přeškrtaná a přepsaná cizí rukou. Na okrajích jsou malé opony, jedna za druhou.",
             "Here it is, our play of the baker and the star, only crossed out and rewritten in a strange hand. Little curtains in the margins, one after another."),
            enemy="bug", guards=3, found=("Ve svazku chybí jméno autora. Kde mělo být, je vyříznutý obdélník.", "The volume has no author's name. Where it should be, a neat rectangle has been cut out."),
            prompt=("Spočítat svazky na zámku", "Count the volumes on the lock"), goal=("Truhla se starými hrami", "Chest of old plays"),
            own=task(("Na prvním regálu jsou 3 svazky, na každém dalším o 2 víc. Vrať, kolik svazků je na n regálech dohromady. Pro 0 regálů je to 0.",
                      "The first shelf holds 3 volumes, each next one 2 more. Return how many volumes are on n shelves altogether. For 0 shelves it is 0."),
                entry="svazky",
                starter="function svazky(n) {\n    if (n <= 1) { return 0; }\n    return 2 * n + 1 + svazky(n - 1);\n}\n",
                solution="function svazky(n) {\n    if (n <= 0) { return 0; }\n    return 2 * n + 1 + svazky(n - 1);\n}\n",
                tests=[show([1], 3), show([2], 8), hide([0], 0), hide([4], 24)])),
        riddle(("Která replika zazní", "Which Line Comes Out"),
            ("Šeptal porovnal obě verze hry a vypsal si, co by teď měla říct každá postava. Jenže jeho papírek se tváří jako program. Zkontroluj, co z něj vyleze, než to začneme zkoušet.",
             "Whisper has compared both versions and written down what each character should say now. Only his slip of paper looks like a program. Check what comes out of it before we rehearse."),
            by=SEPTAL,
            question=("Šeptám pořád stejně potichu. Co program vypíše?", "I whisper as softly as ever. What does the program print?"),
            code="""
const replika = (kdo, sloveso = "mlčí") => `${kdo} ${sloveso}`;
const prvni = replika("Pekař");
const druha = replika("Král", "zpívá");
console.log(`${prvni} a ${druha}`);
""",
            answers=["Pekař mlčí a Král zpívá", "Pekař undefined a Král zpívá", "Pekař mlčí a Král mlčí", "Pekař a Král zpívá"],
            hint=("Podívej se, co dostane šipková funkce, když ji zavoláš bez druhého argumentu.", "See what the arrow function gets when you call it without the second argument."),
            why=("Ano. Chybějící argument si vezme výchozí hodnotu a král dostane to, co mu pošleš.", "Yes. A missing argument takes the default value and the king gets whatever you pass him."),
            thanks=("Takže pekař mlčí odjakživa jen proto, že mu někdo nic neřekl. To je ale smutné.", "So the baker has always been silent only because nobody told him anything. How sad.")),
    ], guild=True)

    js.chain(4, person("Poslíček Filip Běžný", "Philip Dash the Courier", "npc_messenger"),
        ("Stát umím, ale nerad. Nohy mi pak usnou.", "I can stand still but I dislike it. My legs fall asleep."), [
        gather(("Obálky na větru", "Envelopes in the Wind"),
            ("Nesl jsem pozvánky na vaše představení a vítr je rozfoukal k vodě. Posbírej je dřív, než uplavou. Na jedné je cosi, co vypadá jako jméno, ale nedokážu to přečíst.",
             "I was carrying invitations to your show and the wind blew them towards the water. Gather them before they float away. One has what looks like a name on it, but I can't read it."),
            ("Mám je všechny. Na té divné nestojí jméno, jen čáry, jako když někdo píše a zapomene, co psal.",
             "I have them all. The odd one carries no name, only strokes, as though somebody wrote and forgot what."),
            object="find_letter", prompt=("Sebrat obálku", "Pick up the envelope"), count=4, goal=("Rozházené obálky", "Scattered envelopes")),
        defend(("Pozvánka na cestě k radnici", "An Invitation for the Town Hall"),
            ("Skřeti mi na cestě k radnici skáčou po brašně. Položím ji na lavičku a oběhnu je. Ubraň ji, než z ní vyndám pozvánku pro starostu.",
             "Goblins keep jumping at my satchel on the way to the town hall. I'll set it on the bench and circle round them. Guard it until I can get the mayor's invitation out."),
            ("Pozvánka doručena. Starosta říká, že přijde, jen si musí vzpomenout na vlastní jméno.",
             "Invitation delivered. The mayor says he will come, he only needs to remember his own name."),
            object="bench", prompt=("Bránit brašnu na lavičce", "Guard the satchel on the bench"), waves=[("goblin", 2), ("goblin", 3)], goal=("Lavička s brašnou", "Bench with the satchel")),
    ])

    js.chain(4, person("Malíř plakátů Augustin Štětec", "Augustine Brush the Sign Painter", "npc_villager"),
        ("Podepisuju i chleba, co namažu. Zvyk.", "I sign even the bread I butter. Habit."), [
        gather(("Plakáty, co se přemalovaly", "Posters That Repainted Themselves"),
            ("Maluju vám plakáty a ráno na nich stojí jiný název a žádný podpis. Vítr je roznesl kolem cesty. Posbírej je, ať vím, co všechno mám předělat.",
             "I paint your posters, then in the morning there's a different title on them and no signature. The wind has scattered them by the road. Gather them so I know how much work I have to redo."),
            ("Tři plakáty a na všech stejný řádek: hraje se O nikom. Takhle nepíšu. A už vůbec si po sobě nemažu podpis.",
             "Three posters, all with the same line: Now playing, A Play About Nobody. I don't write like that, and I certainly don't rub out my signature."),
            object="find_papers", prompt=("Sebrat plakát", "Pick up the poster"), count=3, goal=("Plakáty u cesty", "Posters by the road")),
        riddle(("Dvě počítadla v dílně", "Two Counters in the Workshop"),
            ("Učeň mi počítá plakáty dvěma počítadly a tvrdí, že obě ukazují totéž. Přečti jeho program a rozhodni, kdo z nás se plete. Já se hádat nebudu, mám mokrou barvu.",
             "My apprentice counts posters with two counters and claims both show the same. Read his program and settle which of us is wrong. I will not argue, my paint is wet."),
            by=person("Učeň Vilém", "Will the Apprentice", "npc_villager"),
            question=("Vilém tvrdí, že obě počítadla ukážou totéž. Co vypíše program?", "Vilem says both counters show the same number. What does the program print?"),
            code="""
function pocitadlo() {
    let n = 0;
    return () => ++n;
}
const a = pocitadlo();
const b = pocitadlo();
a(); a();
console.log(`${a()} ${b()}`);
""",
            answers=["3 1", "4 4", "3 3", "1 1"],
            hint=("Zamysli se, jestli obě počítadla sdílejí jednu proměnnou, nebo má každé svou.",
                  "Think whether both counters share one variable or each has its own."),
            why=("Ano. Každé zavolání funkce pocitadlo založí vlastní proměnnou n. Počítadlo a tak napočítalo tři, kdežto b teprve jedno.",
                 "Yes. Each call to pocitadlo creates its own variable n. Counter a has reached three while b has only reached one."),
            thanks=("Takže to nejsou dvojčata, jen bratři. Půjdu mu to vysvětlit a on mi nebude věřit.", "So they are not twins, only brothers. I shall explain it to him and he will not believe me.")),
    ])

    js.chain(4, person("Hodinářka Vlasta Pérová", "Vlasta Spring the Clockmaker", "npc_ada"),
        ("Natahuju si hodinky uprostřed věty. Jinak by se zastavily.", "I wind my watch in the middle of a sentence. Otherwise it would stop."), [
        scout(("Zvon, který deklamuje", "The Bell That Recites"),
            ("Zvon jsem seřídila, aby odbíjel čas, jenže od včerejška místo toho odříkává repliky. Nechala jsem ho venku na zkoušku. Podívej se, kdo mu napovídá.",
             "I set the bell to strike the hour, but since yesterday it's been reciting lines instead. I left it out for a test. See who's prompting it."),
            ("Kapsička na srdci zvonu? Tu jsem tam nedala. Sundám ji a zvon bude zase jen odbíjet.",
             "A pouch on the clapper? I didn't put it there. I'll take it off and the bell can go back to striking the hour."),
            object="event_bell", prompt=("Prohlédnout zvon", "Inspect the bell"),
            found=("Na srdci zvonu visí kapsička s lístky. Na každém je věta a na rubu malá opona.",
                   "A pouch of slips hangs from the bell's clapper. Each slip has a line on it and a little curtain on the back."),
            goal=("Zvon na zkoušku", "Bell on trial")),
        repair(("Vůz s orlojními závažími", "The Cart of Clock Weights"),
            ("Vůz se závažími uvízl u vody a nedá se pohnout. Synek ho chce odsunout kouzlem, jenže to zacinká a zhasne. Spravíš mu ho?",
             "The cart with the weights is stuck by the water. My son tries to shift it with a spell, but it just chimes and fizzles. Can you fix it for him?"),
            by=person("Synek Honzík", "Little Johnny", "npc_villager"), obstacle="cart", prompt=("Opravit Honzíkovo kouzlo", "Fix Johnny's spell")),
    ])

    js.chain(4, person("Knihař Oldřich Hřbet", "Oliver Spine the Bookbinder", "npc_elder"),
        ("Ke knize nejdřív přičichnu. Pak teprve čtu.", "I sniff a book first. Only then do I read."), [
        hunt(("Knihomolové na cestách", "Bookworms on the Road"),
            ("Brouci mi vlezli do kronik, které jsem nesl svázat. Rozlezli se s nimi u cesty a největšímu chutná i lepidlo. Vyžeň je, než dojde na vaše scénáře.",
             "Beetles got into the chronicles I was carrying to bind. They've spread out with the books by the road, and the biggest one even likes the glue. Drive them off before they get to your scripts."),
            ("Zbylo lepidlo a jeden hřbet. Pod ním ležel papírek se jménem, kterému vypadla polovina písmen.",
             "There's some glue and one spine left. Under it lay a slip with a name missing half its letters."),
            enemy="bug", count=4, champion=("Lepidlový Žrout", "Glueguzzler"), strength=2.0, object="event_lectern", goal=("Brouci u kronik", "Beetles by the chronicles")),
        cache(("Truhlička s lepidlem", "The Glue Chest"),
            ("Dobré lepidlo mám zamčené v truhličce, ale brouci ji obsadili a zámek se zadřel. Bez lepidla nemůžu svázat ani tvůj program k představení.",
             "My good glue is locked in a chest, but beetles have taken it over and the lock has jammed. Without glue I cannot even bind your programme."),
            ("Lepidlo teče jako med. Svážu vám program a podepíšu ho, ať vidí, že na něm někdo dělal.",
             "The glue runs like honey. I shall bind your programme and sign it, so people can see somebody worked on it."),
            enemy="bug", guards=2, goal=("Truhlička s lepidlem", "The glue chest")),
    ])

    js.chain(4, person("Preclíkářka Růžena Solná", "Rose Salt the Pretzel Seller", "npc_baker"),
        ("Solím i vodu, co piju. Jinak nechutná.", "I salt even the water I drink. Otherwise it has no taste."), [
        repair(("Kláda před preclíkářkou", "A Log in the Pretzel Seller's Way"),
            ("Na cestu, kudy nosím preclíky, spadl kmen. Kamarádka ho zkouší nadzvednout kouzlem, ale kmen se ani nehne. Pomoz jí, ať prodám preclíky ještě teplé.",
             "A trunk fell across my route for delivering pretzels. My friend is trying to lift it with a spell, but it won't budge. Give her a hand so I can sell them while they're still warm."),
            by=person("Kamarádka Lída", "Lida the Friend", "npc_villager"), obstacle="log", prompt=("Opravit Lídino kouzlo", "Fix Lida's spell")),
        defend(("Preclíky na lavičce", "Pretzels on the Bench"),
            ("Před představením jsou lidi hladoví a slizové taky. Na lavičce mám koš preclíků. Ubraň ho, ať je diváci mají co chroupat.",
             "People are hungry before the show, and so are slimes. My basket of pretzels is on the bench. Guard it so the audience has something to nibble."),
            ("Preclíků jsem prodala celý koš a nikdo se neptal na název hry. Aspoň sůl nikdo nezapomněl.",
             "I sold a whole basket of pretzels and nobody asked the title of the play. At least nobody forgot the salt."),
            object="bench", prompt=("Bránit preclíky", "Guard the pretzels"), waves=[("slime", 3), ("slime_blue", 2), ("slime", 4)],
            goal=("Lavička s preclíky", "Bench with the pretzels")),
    ])
