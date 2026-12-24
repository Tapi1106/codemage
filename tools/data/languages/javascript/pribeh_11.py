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
        gather(("Lampičky mezi stromy", "Little Lamps Between the Trees"),
            ("Vendelín se ztratil potmě a já ho neumím zavolat, umím jen opakovat. Posbírej mezi stromy lampičky, ať je před sebou uvidí v řadě. Řekne-li já, já řeknu já, a najde nás.",
             "Wendel got lost in the dark and I can't call him. I only know how to repeat things. Gather the little lamps among the trees so he can see them in a line. If he says me, I'll say me, and he'll find us."),
            ("Čtyři světla v řadě. A z tmy se ozvalo: já. Tak jsem řekla: já. A on šel za mým hlasem.",
             "Four lights in a row. And out of the dark came: me. So I said: me. And he walked after my voice."),
            object="event_lantern", prompt=("Sebrat lampičku", "Pick up the little lamp"), count=4, goal=("Lampičky v lese", "Little lamps in the woods")),
        scout(("Komu patří ten hlas", "Whose Voice Is It"),
            ("Vendelín se zastavil u cesty, protože od vody někdo taky říká já. Podívej se, kdo to je. Já zůstanu tady a budu mu odpovídat.",
             "Wendel stopped by the road because someone by the water is saying me as well. Go and see who it is. I'll stay here and answer him."),
            ("Cizí hlas v lahvičce. Někdo ji tam postavil, aby Vendelín chodil dokola. To nebylo hezké.",
             "Someone else's voice in a bottle. Someone put it there to send Wendel round in circles. That wasn't kind."),
            object="find_bottle", prompt=("Prohlédnout lahvičku", "Inspect the bottle"),
            found=("U cesty stojí zapečetěná lahvička s nápisem Hlas, hrdina hry. Zevnitř se ozývá tiché já.",
                   "A sealed bottle by the road is labelled Voice, hero of the play. A quiet me comes from inside."),
            goal=("Lahvička u cesty", "Bottle by the road")),
        defend(("Cesta zpátky", "The Way Back"),
            ("Vendelín jde za mým hlasem a za ním jdou kostlivci. Bojí se je vidět a já je vidím za něj. Ubraň uličku, než se k nám dostane, ať se neotáčí.",
             "Wendel follows my voice and skeletons follow him. He is afraid to see them and I see them for him. Hold the lane until he reaches us, so he does not turn round."),
            ("Je tady. Říká: to jsem já. A potom mi poví, že za soupeřovým jevištěm jsou sklady plné lahví se jmény. Tohle už říkám za sebe: půjdeme tam pro Kašparův hlas.",
             "He's here. He says: it's me. Then he tells me there are storerooms full of labelled bottles behind the rival stage. This part is mine: we're going there for Kaspar's voice."),
            object="lantern_post", prompt=("Zapálit lampu a bránit uličku", "Light the lamp and hold the lane"),
            waves=[("skeleton", 3), ("bandit", 2), ("skeleton", 4)], goal=("Ulička za náměstím", "The lane beyond the square")),
    ], guild=True)

    js.chain(11, person("Archivářka Božena Záložková", "Bozena Bookmark the Archivist", "npc_teacher"),
        ("Do všeho dávám záložku. I do chleba, abych věděla, kde jsem skončila.", "I bookmark everything. Even bread, to know where I stopped."), [
        repair(("Balvan přes cestu se spisy", "The Boulder in the Archivist's Way"),
            ("Ze svahu se skutálel balvan. Chtěla jsem tudy nést spisy, jenže s náručí plnou papírů ho neobejdu. Pomocníkovo kouzlo se rozsype hned na prvním slově. Pomoz mu.",
             "A boulder rolled down the slope. I meant to carry the records this way, but I can't get round it with an armful of papers. My assistant's spell falls apart on the first word. Help him."),
            by=person("Pomocník Kryšpín", "Crispin the Assistant", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kryšpínovo kouzlo", "Fix Crispin's spell")),
        cache(("Truhlice se spisy o čtvrtích", "The Chest of Quarter Files"),
            ("V truhlici leží smlouvy mezi čtvrtěmi. Zámek chce u záznamu jméno a ulici. Když ulice chybí, má tam být „neznámá“. A ještě jsou u truhlice kostlivci, takže ti to neusnadní.",
             "The chest contains agreements between the quarters. The lock wants the name and street for a record. If the street is missing, it expects ‘neznámá’, meaning unknown. And the skeletons at the chest won't make it easy."),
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
            ("Než jsem stihl roznést poštu, zafoukalo a dopisy se rozutekly k vodě. Posbírej je. V každém je nějaká dohoda a já nechci vysvětlovat, že za její porušení může vítr.",
             "Before I could deliver the post, a gust sent the letters flying towards the water. Gather them up. Each one contains an agreement and I don't want to explain that the wind broke it."),
            ("Mám je. Na jednom stojí pro Vendelína, bez ulice. Nechám ho u divadelního vozu, tam ho snad najde.",
             "I've got them. One is for Wendel and has no street on it. I'll leave it by the theatre cart. He might find it there."),
            object="find_letter", prompt=("Sebrat dopis", "Pick up the letter"), count=5, goal=("Rozházené dopisy", "Scattered letters")),
        delivery(("Zásilka pro strážníka", "A Parcel for the Watchman"),
            ("Strážník ve vedlejší čtvrti čeká na nové kabáty pro divadelní stráž. Dones mu balík, než se z nich stanou rekvizity. Jestli tě pozná po botách, neboj, pozná tak každého.",
             "The watchman of the next quarter awaits new coats for the theatre's watch. Take him the parcel before they become props. If he knows you by your boots, fear not, he knows everyone that way."),
            to=person("Strážník Bořivoj", "Watchman Boris", "npc_guard"), prompt=("Předat balík", "Hand over the parcel"),
            found=("Bořivoj: Kabáty! Konečně. Dnes v noci jsem hlídal jen v košili a stíny mi nadávaly.", "Boris: Coats! At last. Last night I kept watch in my shirtsleeves and the shadows were rude to me.")),
    ])

    js.chain(11, person("Kartáčnice Naďa Štětinová", "Nadia Bristle the Brush Maker", "npc_villager"),
        ("Všechno nejdřív vykartáčuju. I kočku, i poklad.", "I brush everything first. The cat and the treasure too."), [
        defend(("Bedna hotových kartáčů", "A Crate of Finished Brushes"),
            ("Kartáče na kostýmy už mám v bedně a brouci si z nich chtějí udělat hnízdo. Postav se k bedně, ať mi z nich nezbude jen holé dřevo.",
             "The costume brushes are packed in a crate, and the beetles want to nest in them. Stand by the crate so I'm not left with bare wooden handles."),
            ("Kartáče jsou celé. Jeden brouk chtěl odejít s mým nejlepším, ale vykartáčovala jsem ho.",
             "The brushes are whole. One beetle wanted to leave with my best one, so I brushed him."),
            object="crate", prompt=("Bránit bednu s kartáči", "Guard the crate of brushes"), waves=[("bug", 4), ("bug", 3), ("bug", 4)], goal=("Bedna s kartáči", "Crate of brushes")),
        hunt(("Slizký nájemník", "The Slimy Lodger"),
            ("V soudku mám žíně na kartáče a rozlezli se kolem něj slizové, co se sami tváří jako kartáče. Jeden je tak velký, že mu říkám pan domácí. Vyžeň je.",
             "There's horsehair for brushes in my barrel and it's surrounded by slimes pretending to be brushes themselves. One is so big I call him the landlord. Drive them off."),
            ("U soudku je konečně prázdno a žíně jsou čisté. Pan domácí odešel bez nájmu.",
             "The barrel's finally clear and the horsehair is clean. The landlord left without paying rent."),
            enemy="slime_blue", count=3, champion=("Pan Domácí", "Mr Landlord"), strength=3.0, object="barrel", goal=("Soudek se žíněmi", "Barrel of horsehair")),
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
        cache(("Klíče od jevištní opony", "Keys to the Stage Curtain"),
            ("Klíče od jeviště jsou ve skříňce, ke které se přistěhovali brouci. Bez nich zůstane opona zamčená i v den premiéry. Vyžeň je a otevři ji.",
             "The stage keys are in a box that beetles have moved into. Without them the curtain stays locked even on the night. Drive them out and open it."),
            ("Klíče mám. Jeden patří k podkroví, kde Vendelín může svítit, kdy chce.",
             "I have the keys. One belongs to the attic, where Wendel may light up whenever he likes."),
            enemy="bug", guards=2, goal=("Schránka s divadelními klíči", "Box of theatre keys")),
    ])
