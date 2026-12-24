"""Putovní divadlo Jiskra, oblast 11: Město hlaviček. Vendelín zůstane ve tmě a Echo ho vyvede."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

ECHO = person("Loutka Echo", "Echo the Puppet", "npc_ada")


def fill(js):
    js.main("r11_main", ("Tma mezi čtvrtěmi", "Dark between the Quarters"),
        ("Cizí lampa zhasla a Vendelín někde v Městě hlaviček stojí potmě. Starostka Ota potřebuje, aby čtvrti mluvily přes jasně dané dohody a skládaly se do jednoho celku, "
         "a my potřebujeme, aby měl kdo rozsvítit. Pomoz jí, než najdeme cestu dál.",
         "The rival lamp has gone out and Wendel stands somewhere in the Headers City in the dark. Mayor Ota needs her quarters to speak through clear agreements and fit together into one whole, "
         "and we need somebody to light the way. Help her while we find the road on."))

    js.chain(11, ECHO, ("Vendelín se bojí tmy. Já se jí nebojím. Já se jí opakuju.", "Wendel fears the dark. I do not fear it. I repeat it."), [
        gather(("Lampičky po náměstích", "Little Lamps across the Squares"),
            ("Vendelín se ztratil potmě a já ho neumím zavolat, umím jen opakovat. Posbírej po náměstích lampičky, ať je před sebou uvidí jako řetěz. Řekne-li já, já řeknu já, a najde nás.",
             "Wendel is lost in the dark and I cannot call him, I can only repeat. Gather the little lamps from the squares so he sees them ahead like a chain. When he says me, I will say me, and he will find us."),
            ("Čtyři světla v řadě. A z tmy se ozvalo: já. Tak jsem řekla: já. A on šel za mým hlasem.",
             "Four lights in a row. And out of the dark came: me. So I said: me. And he walked after my voice."),
            object="event_lantern", prompt=("Sebrat lampičku", "Pick up the little lamp"), count=4, goal=("Lampičky po náměstích", "Lamps across the squares")),
        scout(("Komu patří ten hlas", "Whose Voice Is It"),
            ("Vendelín se zastavil v průjezdu, protože z druhé strany někdo také říká já. Podívej se, kdo to je. Já zůstanu, abych říkala já dál.",
             "Wendel has stopped in an archway because somebody else is saying me from the other side. See who it is. I shall stay and go on saying me."),
            ("Ozvěna z prázdné lahve. Někdo ji postavil na práh, aby Vendelín chodil dokola. To nebylo hezké.",
             "An echo out of an empty bottle. Somebody set it on the threshold so Wendel would walk in circles. That was not kind."),
            object="barrel", prompt=("Prohlédnout průjezd", "Look through the archway"),
            found=("Na prahu stojí voskem zapečetěná lahev s nápisem Hlas, hrdina hry. Uvnitř se něco tiše ozývá.",
                   "A wax-sealed bottle labelled Voice, the Play's Hero stands on the threshold. Something murmurs faintly inside."),
            goal=("Temný průjezd", "The dark archway")),
        defend(("Cesta zpátky", "The Way Back"),
            ("Vendelín jde za mým hlasem a za ním jdou kostlivci. Bojí se je vidět a já je vidím za něj. Ubraň uličku, než se k nám dostane, ať se neotáčí.",
             "Wendel follows my voice and skeletons follow him. He is afraid to see them and I see them for him. Hold the lane until he reaches us, so he does not turn round."),
            ("Je tady. Říká: to jsem já. A potom: za soupeřovým jevištěm jsou sklady plné lahví se jmény. To neopakuju po nikom, to říkám za sebe.",
             "He is here. He says: it is me. Then: behind the rival stage lie storerooms full of bottles with names on. I repeat that after nobody, I say it for myself."),
            object="lantern_post", prompt=("Zapálit lampu a bránit uličku", "Light the lamp and hold the lane"),
            waves=[("skeleton", 3), ("bandit", 2), ("skeleton", 4)], goal=("Ulička za náměstím", "The lane beyond the square")),
    ], guild=True)

    js.chain(11, person("Archivářka Božena Záložková", "Bozena Bookmark the Archivist", "npc_teacher"),
        ("Do všeho dávám záložku. I do chleba, abych věděla, kde jsem skončila.", "I bookmark everything. Even bread, to know where I stopped."), [
        repair(("Balvan před spisovnou", "The Boulder before the Records Room"),
            ("Z vyšší ulice sjel balvan a zavalil vchod do spisovny. Můj pomocník ho zkouší kouzlem odsunout, ale kouzlo se rozsype hned na prvním slově. Pomoz mu.",
             "A boulder slid down from the upper street and blocked the records room. My helper tries to move it with a spell, but the spell falls apart at the very first word. Help him."),
            by=person("Pomocník Kryšpín", "Crispin the Assistant", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kryšpínovo kouzlo", "Fix Crispin's spell")),
        cache(("Truhlice se spisy o čtvrtích", "The Chest of Quarter Files"),
            ("V truhlici leží spisy, které čtvrti uzavřely mezi sebou. Zámek chce popsat záznam jménem a ulicí, a kde ulice chybí, má stát neznámá. Kostlivci ji hlídají.",
             "The chest holds the agreements the quarters made between themselves. The lock wants a record described by name and street, and where there is no street it says unknown. Skeletons guard it."),
            ("Spisy jsou v pořádku. Na jednom je záložka, kterou jsem nedala, a u ní otisk opony.",
             "The files are in order. One has a bookmark I did not put there, with a curtain print beside it."),
            enemy="skeleton", guards=2, prompt=("Popsat záznam na zámku", "Describe the record on the lock"), goal=("Spisová truhlice", "The file chest"),
            own=task(("Dostaneš záznam se jménem a ulicí. Vrať text „jméno, ulice“. Když ulice chybí, napiš místo ní „neznámá“.",
                      "You get a record with a name and a street. Return the text \"name, street\". If the street is missing write \"neznámá\" instead."),
                entry="popis",
                starter="function popis(zaznam) {\n    const { jmeno, ulice } = zaznam;\n    return `${jmeno}, ${ulice}`;\n}\n",
                solution="function popis(zaznam) {\n    const { jmeno, ulice = \"neznámá\" } = zaznam;\n    return `${jmeno}, ${ulice}`;\n}\n",
                tests=[show([{"jmeno": "Ema", "ulice": "Dlouhá"}], "Ema, Dlouhá"), show([{"jmeno": "Ota"}], "Ota, neznámá"),
                       hide([{"jmeno": "Jan", "ulice": "U Brány"}], "Jan, U Brány")])),
    ])

    js.chain(11, person("Poštmistr Jindřich Obálka", "Henry Envelope the Postmaster", "npc_messenger"),
        ("Adresy čtu odzadu. Tak si jich všimnu dřív než lidí.", "I read addresses backwards. Then I notice them before people."), [
        gather(("Dopisy, co se rozsypaly", "Letters Spilled"),
            ("Než jsem stihl roznést poštu, zafoukalo a dopisy se rozutekly do tří čtvrtí. Posbírej je, každý má na sobě jinou dohodu, kterou by někdo nedodržel.",
             "Before I could deliver the post a gust sent the letters scattering through three quarters. Collect them, each carries a different agreement that somebody would otherwise break."),
            ("Mám je. Na jednom stojí pro Vendelína, bez ulice. Tak mu ho dám osobně, až přestane být potmě.",
             "I have them all. One is addressed to Wendel, with no street. I shall give it to him in person once he is out of the dark."),
            object="crate", prompt=("Sebrat dopis", "Pick up the letter"), count=5, goal=("Rozházené dopisy", "Scattered letters")),
        delivery(("Zásilka pro strážníka", "A Parcel for the Watchman"),
            ("Strážník ve vedlejší čtvrti čeká na nové kabáty pro divadelní stráž. Dones mu balík, než se z nich stanou rekvizity. Jestli tě pozná po botách, neboj, pozná tak každého.",
             "The watchman of the next quarter awaits new coats for the theatre's watch. Take him the parcel before they become props. If he knows you by your boots, fear not, he knows everyone that way."),
            to=person("Strážník Bořivoj", "Watchman Boris", "npc_guard"), prompt=("Předat balík", "Hand over the parcel"),
            found=("Bořivoj: Kabáty! Konečně. Dnes v noci jsem hlídal jen v košili a stíny mi nadávaly.", "Boris: Coats! At last. Last night I kept watch in my shirtsleeves and the shadows were rude to me.")),
    ])

    js.chain(11, person("Kartáčnice Naďa Štětinová", "Nadia Bristle the Brush Maker", "npc_villager"),
        ("Všechno nejdřív vykartáčuju. I kočku, i poklad.", "I brush everything first. The cat and the treasure too."), [
        defend(("Dílna s kartáči", "The Brush Workshop"),
            ("Kartáče na kostýmy mám hotové, a brouci si z nich chtějí udělat hnízdo. Postav se do dveří, ať mi nezbude jen holé dřevo.",
             "My costume brushes are finished and beetles mean to nest in them. Stand in the doorway so I am not left with bare wood."),
            ("Kartáče jsou celé. Jeden brouk chtěl odejít s mým nejlepším, ale vykartáčovala jsem ho.",
             "The brushes are whole. One beetle wanted to leave with my best one, so I brushed him."),
            object="crate", prompt=("Bránit dílnu", "Defend the workshop"), waves=[("bug", 4), ("bug", 3), ("bug", 4)], goal=("Kartáčnická dílna", "The brush workshop")),
        hunt(("Slizký nájemník", "The Slimy Lodger"),
            ("Ve sklepě mám žíně na kartáče a usadili se tam slizi, co se tváří, že jsou sami kartáče. Jeden je z nich tak velký, že mu říkají pan domácí. Vyžeň je.",
             "I keep horsehair for brushes in the cellar and slimes have settled there pretending to be brushes themselves. One is so big they call him the landlord. Drive them out."),
            ("Sklep je prázdný a žíně čisté. Pan domácí odešel bez nájmu.",
             "The cellar is empty and the hair clean. The landlord left without his rent."),
            enemy="slime_blue", count=3, champion=("Pan Domácí", "Mr Landlord"), strength=3.0, object="barrel", goal=("Sklep se žíněmi", "The horsehair cellar")),
    ])

    js.chain(11, person("Kameník Dušan Kvádr", "Duncan Block the Stonemason", "npc_smith"),
        ("Měřím nohama. Levá je o kus delší, tak měřím pravou.", "I measure with my feet. The left is longer so I use the right."), [
        repair(("Kmen od lešení", "The Scaffold Trunk"),
            ("Od lešení se svalil kmen a leží přes cestu mezi čtvrtěmi. Bratr ho zkouší kouzlem uzvednout, ale pořád mu to sklouzne a nic se nepohne. Pomoz mu.",
             "A beam from the scaffolding has fallen across the road between the quarters. My brother tries to lift it with a spell but it keeps slipping and nothing moves. Help him."),
            by=person("Bratr Radovan", "Radovan the Brother", "npc_villager"), obstacle="log", prompt=("Opravit Radovanovo kouzlo", "Fix Radovan's spell")),
        riddle(("Jak rozdělit sbor", "How to Split the Chorus"),
            ("Vaše zpěvačka si rozděluje sbor programem na vedoucího a ostatní, ale já jí nevěřím, že se jí nikdo neztratil. Přečti si to, než jí postavím jeviště podle počtu hlav.",
             "Your singer splits the chorus by program into a leader and the rest, but I doubt that nobody got lost. Read it before I build her stage to the head count."),
            by=person("Zpěvačka Rozárie", "Rosaria the Singer", "npc_ada"),
            question=("Kolik lidí zbude ve sboru a kdo povede?", "Who leads, and how many are left in the chorus?"),
            code="""
const [vedouci, ...ostatni] = ["Bára", "Kašpar", "Echo"];
console.log(`${vedouci} ${ostatni.length}`);
""",
            answers=["Bára 2", "Bára 3", "Kašpar 2", "Bára Kašpar"],
            hint=("První jméno se uloží zvlášť a tři tečky posbírají všechny, které zbyly.", "The first name is kept apart and the three dots gather everything left over."),
            why=("Ano. Bára je první a tři tečky vezmou zbytek, to jsou dvě jména.", "Yes. Barbara is first and the three dots take the rest, which is two names."),
            thanks=("Dvě ve sboru a jedna vpředu. Sedí to, jen aby se Kašpar neurazil, že nestojí v čele.", "Two in the chorus and one in front. That fits, as long as Kaspar does not take offence at not being the leader.")),
    ])

    js.chain(11, person("Domovnice Olga Klíčová", "Olga Key the Caretaker", "npc_elder"),
        ("Klíče mi cinkají, když jsem nervózní. Dnes cinkají pořád.", "My keys jingle when I am nervous. Today they never stop."), [
        riddle(("Klíč od podkroví", "The Attic Key"),
            ("Vnučka zapsala do programu, který klíč je na kroužku a jakou má barvu. Mně se zdá, že barvu nikdy nedopsala. Poradíš mi, co z toho vyjde?",
             "My granddaughter wrote down which key is on the ring and what colour it has. I suspect she never filled in the colour. Can you tell me what comes out?"),
            by=person("Vnučka Lída", "Lida the Granddaughter", "npc_villager"),
            question=("Co program vypíše o klíči?", "What does the program print about the key?"),
            code="""
const dum = { cislo: 7, klic: "zlatý" };
const { klic: k, barva = "modrá" } = dum;
console.log(`${k} ${barva}`);
""",
            answers=["zlatý modrá", "zlatý undefined", "klic modrá", "undefined modrá"],
            hint=("Dvojtečka jen přejmenuje, co se vytahuje, a výchozí hodnota platí, když tam nic není.", "The colon only renames what is taken out, and the default applies when nothing is there."),
            why=("Ano. Klíč se uloží pod jménem k a barva v objektu chybí, takže dostane výchozí modrou.", "Yes. The key is stored under the name k and the colour is missing from the object, so it gets the default blue."),
            thanks=("Zlatý a modrá! Ten klíč natřu na modro, ať má babička čím cinkat.", "Gold and blue! I shall paint that key blue, so Granny has something new to jingle.")),
        cache(("Skříňka s klíči od jeviště", "The Stage Key Box"),
            ("Klíče od jeviště jsou ve skříňce, ke které se přistěhovali brouci. Bez nich zůstane opona zamčená i v den premiéry. Vyžeň je a otevři ji.",
             "The stage keys are in a box that beetles have moved into. Without them the curtain stays locked even on the night. Drive them out and open it."),
            ("Klíče mám. Jeden patří k podkroví, kde Vendelín může svítit, kdy chce.",
             "I have the keys. One belongs to the attic, where Wendel may light up whenever he likes."),
            enemy="bug", guards=2, goal=("Skříňka s klíči", "The key box")),
    ])
