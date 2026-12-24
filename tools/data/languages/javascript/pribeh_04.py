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
        ("Archivář útočí funkcemi: katalogem, který volá sám sebe, kopiemi místo originálů a kletbou ve více verzích. Rozbij jeho kouzla (F): "
         "pošli funkci jiné číslo, dej jí originál místo opisu (nebo naopak), anebo zavolej jinou verzi téhle kletby.",
         "The Archivist attacks with functions: a catalogue that calls itself, copies instead of originals and a curse with several versions. Break his spells (F): "
         "pass the function another number, hand it the original instead of a copy (or the other way round), or call another version of the curse."))

    js.chain(4, BARA, ("Musíme ještě do knihovny, do cechu, na trh a potom… no, ještě kam!",
                       "We still have to go to the library, the guild, the market and then… well, wherever!"), [
        delivery(("Prosba o archiv", "A Request for the Archive"),
            ("Kašpar nemluví a my hledáme, kdo mu vzal hlas. Vosk na zátce měl oponu a v knihovně prý mají staré divadelní svazky. Dones pomocníkovi archivu prosbu, ať nás pustí dovnitř, než se sama přihlásím a, no, mluvím dlouho.",
             "Kaspar cannot speak and we want to know who took his voice. The wax on the stopper had a curtain on it and the library is said to keep old theatre volumes. Take our request to the archive's helper before I go myself and, well, talk for hours."),
            to=person("Pomocník archivu Lumír", "Lumir, Archive Helper", "npc_teacher"), prompt=("Předat prosbu", "Hand over the request"),
            found=("Lumír: Divadelní svazky? Ty jsou v truhle pod lékárenskými regály. A někdo je v noci hodně listoval.", "Lumir: Theatre volumes? They are in the chest below the apothecary shelves. And somebody was leafing through them a lot last night.")),
        cache(("Svazek pod regálem", "The Volume under the Shelf"),
            ("Truhla se starými hrami je obsazená brouky, kteří se prokousávají papírem. Zámek drží Archivářův počet svazků na regálech. Otevři ji dřív, než z Karkulky zbude jen popis lesa.",
             "Beetles have taken over the chest of old plays and are chewing through the paper. The lock holds the Archivist's count of volumes on the shelves. Open it before nothing is left of Red Riding Hood but a description of a wood."),
            ("Tady je, naše hra O pekaři a hvězdě, jenže přeškrtaná a přepsaná cizí rukou. Na okrajích jsou malé opony, jedna za druhou.",
             "Here it is, our play of the baker and the star, only crossed out and rewritten in a strange hand. Little curtains in the margins, one after another."),
            enemy="bug", guards=3, found=("Ve svazku chybí jméno autora. Kde mělo být, je vyříznutý obdélník.", "The volume has no author's name. Where it should be, a neat rectangle has been cut out."),
            prompt=("Spočítat svazky na zámku", "Count the volumes on the lock"), goal=("Truhla pod regálem", "The chest under the shelf"),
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
            ("Nesl jsem pozvánky na vaše představení a průvan je rozfoukal po náměstí. Posbírej je dřív, než je najde kašna. Na jedné je napsáno jméno, které neznám.",
             "I was carrying invitations to your show and a draught scattered them across the square. Gather them before the fountain finds them. One bears a name I do not know."),
            ("Mám je všechny. Na té divné nestojí jméno, jen čáry, jako když někdo píše a zapomene, co psal.",
             "I have them all. The odd one carries no name, only strokes, as though somebody wrote and forgot what."),
            object="crate", prompt=("Sebrat obálku", "Pick up the envelope"), count=4, goal=("Rozházené obálky", "Scattered envelopes")),
        defend(("Schody k radnici", "The Town Hall Steps"),
            ("Skřeti mi na schodech k radnici vyskakují za balíky. Beru schody po dvou a oni mi je stejně berou po třech. Ubraň je, než doručím pozvánku starostovi.",
             "Goblins leap out at my parcels on the town hall steps. I take them two at a time and they still take them three at a time. Hold the steps while I deliver the mayor's invitation."),
            ("Pozvánka doručena. Starosta říká, že přijde, jen si musí vzpomenout na vlastní jméno.",
             "Invitation delivered. The mayor says he will come, he only needs to remember his own name."),
            object="bench", prompt=("Bránit schody", "Guard the steps"), waves=[("goblin", 2), ("goblin", 3)], goal=("Schody u lavičky", "The steps by the bench")),
    ])

    js.chain(4, person("Malíř plakátů Augustin Štětec", "Augustine Brush the Sign Painter", "npc_villager"),
        ("Podepisuju i chleba, co namažu. Zvyk.", "I sign even the bread I butter. Habit."), [
        gather(("Plakáty, co se přemalovaly", "Posters That Repainted Themselves"),
            ("Maluju jim plakáty na vaše představení a ráno na nich stojí jiný název a žádný podpis. Sundej je z nároží, ať vím, kolik práce mám předělat.",
             "I paint posters for your show and by morning they carry another title and no signature. Take them off the corners so I know how much I must redo."),
            ("Tři plakáty a na všech stejná řada: hraje se O nikom. Já takhle nepíšu, mně by to nikdo nedovolil.",
             "Three posters and all with the same row: now playing, About Nobody. I never write like that, nobody would let me."),
            object="banner_2", prompt=("Sundat plakát", "Take down the poster"), count=3, goal=("Nároží s plakáty", "Corners with posters")),
        riddle(("Dvě počítadla v dílně", "Two Counters in the Workshop"),
            ("Učeň mi počítá plakáty dvěma počítadly a tvrdí, že obě ukazují totéž. Přečti jeho program a rozhodni, kdo z nás se plete. Já se hádat nebudu, mám mokrou barvu.",
             "My apprentice counts posters with two counters and claims both show the same. Read his program and settle which of us is wrong. I will not argue, my paint is wet."),
            by=person("Učeň Vilém", "Will the Apprentice", "npc_villager"),
            question=("Vilém čeká dvě stejná čísla. Co vypíše program?", "Will expects two equal numbers. What does the program print?"),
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
            why=("Ano. Každé zavolání továrny udělá novou proměnnou, takže a napočítalo tři a b teprve jedno.",
                 "Yes. Every call to the factory makes a new variable, so a has counted three and b only one."),
            thanks=("Takže to nejsou dvojčata, jen bratři. Půjdu mu to vysvětlit a on mi nebude věřit.", "So they are not twins, only brothers. I shall explain it to him and he will not believe me.")),
    ])

    js.chain(4, person("Hodinářka Vlasta Pérová", "Vlasta Spring the Clockmaker", "npc_ada"),
        ("Natahuju si hodinky uprostřed věty. Jinak by se zastavily.", "I wind my watch in the middle of a sentence. Otherwise it would stop."), [
        scout(("Orloj, který deklamuje", "The Clock That Recites"),
            ("Náš orloj od včerejška neodbíjí hodiny, ale repliky. Já jsem ho seřídila i tak, že jde dopředu o tři minuty, ale tohle není ozubení. Podívej se, co ho napovídá.",
             "Since yesterday our astronomical clock has struck lines instead of hours. I have even set it three minutes fast, but this is no gearwork. Go and see who is prompting it."),
            ("Malá lístečková schránka za ciferníkem? Tu jsem tam nedala. Vyndám ji a orloj bude zase mlčet jako slušný stroj.",
             "A little note box behind the face? I never put that there. I shall take it out and the clock will be silent again like a decent machine."),
            object="event_bell", prompt=("Prohlédnout orloj", "Inspect the clock"),
            found=("Za ciferníkem visí kapsička s lístky, na každém jedna věta a na rubu malá opona.",
                   "Behind the face hangs a little pouch of slips, each with one sentence and a small curtain on the back."),
            goal=("Orlojní věž", "The clock tower")),
        repair(("Vůz s orlojními závažími", "The Cart of Clock Weights"),
            ("Vůz se závažími uvízl na mostku a nedá se pohnout. Můj synek ho chce odsunout kouzlem, ale ono jen zacinká a zhasne a nikdo neví proč. Spravíš to?",
             "A cart of weights is stuck on the little bridge and will not budge. My lad wants to move it with a spell, but it only tinkles and goes out, and nobody knows why. Will you fix it?"),
            by=person("Synek Honzík", "Little Johnny", "npc_villager"), obstacle="cart", prompt=("Opravit Honzíkovo kouzlo", "Fix Johnny's spell")),
    ])

    js.chain(4, person("Knihař Oldřich Hřbet", "Oliver Spine the Bookbinder", "npc_elder"),
        ("Ke knize nejdřív přičichnu. Pak teprve čtu.", "I sniff a book first. Only then do I read."), [
        hunt(("Knihomolové v dílně", "Bookworms in the Bindery"),
            ("Do dílny se nastěhovali brouci a sežrali mi hřbety dvou kronik. Ten největší si sedí na lisu a chutná mu i lepidlo. Vyžeň je, než dojde na vaše scénáře.",
             "Beetles have moved into the bindery and eaten the spines of two chronicles. The biggest one sits on the press and even enjoys the glue. Drive them out before they reach your scripts."),
            ("Zbylo lepidlo a jeden hřbet. A pod lisem ležel papírek se jménem, kterému vypadla polovina písmen.",
             "Glue and one spine are left. And under the press lay a scrap with a name, half its letters fallen off."),
            enemy="bug", count=4, champion=("Lepidlový Žrout", "Glueguzzler"), strength=2.0, object="event_lectern", goal=("Knihařská dílna", "The bindery")),
        cache(("Truhlička s lepidlem", "The Glue Chest"),
            ("Dobré lepidlo mám zamčené v truhličce, ale brouci ji obsadili a zámek se zadřel. Bez lepidla nemůžu svázat ani tvůj program k představení.",
             "My good glue is locked in a chest, but beetles have taken it over and the lock has jammed. Without glue I cannot even bind your programme."),
            ("Lepidlo teče jako med. Svážu vám program a podepíšu ho, ať vidí, že na něm někdo dělal.",
             "The glue runs like honey. I shall bind your programme and sign it, so people can see somebody worked on it."),
            enemy="bug", guards=2, goal=("Truhlička s lepidlem", "The glue chest")),
    ])

    js.chain(4, person("Preclíkářka Růžena Solná", "Rose Salt the Pretzel Seller", "npc_baker"),
        ("Solím i vodu, co piju. Jinak nechutná.", "I salt even the water I drink. Otherwise it has no taste."), [
        repair(("Sud před stánkem", "The Barrel before the Stall"),
            ("Rohož před stánkem mi zavalil kmen z pouliční stavby. Kamarádka se to pokouší odsunout kouzlem, ale kmen se ani nehne. Pomoz jí.",
             "A trunk from the building works has blocked the mat before my stall. My friend keeps trying to move it with a spell, but the trunk will not budge. Help her."),
            by=person("Kamarádka Lída", "Lida the Friend", "npc_villager"), obstacle="log", prompt=("Opravit Lídino kouzlo", "Fix Lida's spell")),
        defend(("Stánek s preclíky", "The Pretzel Stall"),
            ("Před představením jsou lidi hladoví a slizi taky. Ubraň mi stánek, ať mají diváci co chroupat, až zapomenou, proč vlastně přišli.",
             "Before a show the people are hungry and so are the slimes. Hold my stall so the audience has something to crunch when they forget why they came."),
            ("Preclíků jsem prodala celý koš a nikdo se neptal na název hry. Aspoň sůl nikdo nezapomněl.",
             "I sold a whole basket of pretzels and nobody asked the title of the play. At least nobody forgot the salt."),
            object="bench", prompt=("Bránit stánek", "Guard the stall"), waves=[("slime", 3), ("slime_blue", 2), ("slime", 4)],
            goal=("Stánek na náměstí", "The stall on the square")),
    ])
