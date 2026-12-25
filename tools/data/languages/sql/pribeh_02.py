"""Kancelář ztracených záznamů, oblast 2: v lese chybí hajný, pozná ho jen jeho pes."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
SIMON = person("Hajný Šimon", "Simon the Gamekeeper", "npc_guard")


def fill(s):
    s.main("r2_main", ("Dvouhlavý Vlk a prázdná hájovna", "The Two-Headed Wolf and the Empty Lodge"),
        ("Hraničářka Vela hlídá Les Podmínek a teď hlídá i hájovnu, o které neví, komu patří. Lesní lidé potřebují kouzla, která se umí rozhodnout. "
         "Až jim pomůžeš, postav se Dvouhlavému Vlkovi na severovýchodní mýtině. Vyje do noci a hajný, který by ho odehnal, v žádné knize není.",
         "Ranger Vela guards the Forest of Conditions, and now she also guards a lodge whose owner she cannot name. The forest folk need spells that can make up their minds. "
         "Once you have helped them, face the Two-Headed Wolf in the north-eastern clearing. It howls all night, and the gamekeeper who would drive it off is in no book."))
    s.main("r2_boss", ("Dvě hlavy, dvě podmínky", "Two Heads, Two Conditions"),
        ("Každá hlava Dvouhlavého Vlka sesílá kouzlo s jinou podmínkou. Stiskni F a podmínku mu pokaz. Ze slova „a“ udělej „nebo“ a naopak, "
         "škrtni zápor, nebo posuň meze rozsahu. Pokažené kouzlo vlka omráčí.",
         "Each head of the Two-Headed Wolf casts with a different condition. Press F and break the condition. Turn an and into an or and the other way round, "
         "strike out a not, or move the limits of a range. A broken spell stuns the wolf."))

    s.chain(2, OTYLIE, ("Na hrnku mi zůstal otisk mouky. Odkud asi?", "There is a floury print on my mug. I wonder where that came from."), [
        gather(("Stopy u hájovny", "Traces at the Lodge"),
            ("Po Prokopovi je tu druhá zpráva. Posel Matěj ji má opsanou na levém rukávu: v lese čeká pes a nikdo neví na koho. Čti, co po tom člověku zbylo. "
             "Lidi si ho nepamatují, ale věci ano.",
             "After Prokop comes a second report. Matthew the messenger has copied it onto his left sleeve: a dog is waiting in the forest and nobody knows for "
             "whom. Read what the man left behind. "
             "People do not remember him, but things do."),
            ("Miska, zářezy, lodička a bílý prach. Druhá stejná lodička ve stejném týdnu není náhoda, to je podpis.",
             "A bowl, notches, a boat and white dust. A second identical boat in one week is no accident. It is a signature."),
            object="event_stump", prompt=("Prohlédnout pařez", "Look over the stump"), notes=[
                ("Na pařezu stojí psí miska a na ní vyryto: Broček, patří Šimonovi.", "A dog bowl stands on a stump, carved: Brock, belongs to Simon."),
                ("Do kůry jiného pařezu jsou vyryté zářezy a u každého Š., obchůzka po obchůzce.", "Notches cut into the bark of another stump, each marked S., one "
                "patrol after another."),
                ("V dutém pařezu leží lodička z pergamenu a na ní bílý prach.", "In a hollow stump lies a parchment boat dusted white.")],
            goal=("Pařezy po hajném", "The stumps a keeper left")),
        delivery(("Miska se jménem", "A Bowl with a Name"),
            ("Pes ví, kdo to je, jen to neumí říct. Vezmi jeho misku a dones ji tomu chlapovi, co posedává pod stromy a tvrdí, že tu jen náhodou odpočívá.",
             "The dog knows who he is, it just cannot say. Take its bowl to the man sitting under the trees, who claims he is only resting there by chance."),
            to=SIMON, prompt=("Podat mu misku a říct jméno", "Hand him the bowl and say the name"),
            found=("Šimon: Broček. Šimon. To druhé jsem už málem pustil z hlavy. U ohně mi seděl bledý člověk a pískal si ukolébavku. V půlce pokaždé zmlkl, jako by nevěděl slova.",
                   "Simon: Brock. Simon. I had nearly let go of the second one. A pale man sat at my fire whistling a lullaby. Halfway through he always stopped, as "
                   "if he did not know the words.")),
        hunt(("Les bez hajného", "A Forest without a Keeper"),
            ("Vlci pochopili, že les nikdo nehlídá, a stahují se čím dál blíž. Šimon by je odehnal, jenže mu nikdo nevěří, že na to má právo. Udělej to za něj.",
             "The wolves have worked out that nobody keeps the forest and they are closing in. Simon would see them off, but nobody believes he has the right. Do it for him."),
            ("Dva vymazaní, dvě lodičky. A z hor mi píše sýrařka, že jí někdo nenosí mléko, ale neví kdo.",
             "Two erased, two boats. And a cheesemaker writes from the mountains that somebody is not bringing her milk, only she does not know who."),
            enemy="wolf", count=3, champion=("Šedý Pytlák", "The Grey Poacher"), strength=1.8, goal=("Smečka v lese", "The pack in the forest")),
    ], guild=True)

    s.chain(2, person("Strážce stezky Ludvík", "Louis the Path Keeper", "npc_guard"),
        ("Pouštím každého, kdo pozdraví. Vlci nezdraví.", "I let through anyone who says good day. Wolves never do."), [
        trial(("Runa na stezce", "The Rune on the Path"),
            ("Od té doby, co nemáme hajného, chodí vlci po stezce jako po vlastní. Postavil jsem u stezky runu. Má zadržet vlky a pustit všechny ostatní, i psy a babky.",
             "Since we lost the gamekeeper the wolves stroll the path as if they owned it. I have set a rune by the path. It should stop wolves and let everyone "
             "else by, dogs and grannies included."),
            ("Seřídit hlídací runu", "Tune the warding rune"),
            task(("Tabulka prichozi má sloupce kdo (jméno) a druh (vlk, pocestný, pes a další). Vypiš jména těch, které má runa zadržet, tedy vlků.",
                  "The table prichozi has the columns kdo (name) and druh (kind: vlk, pocestný, pes and so on). Print the names of those the rune must stop, the wolves."),
                starter="SELECT kdo\nFROM prichozi;\n",
                solution="SELECT kdo\nFROM prichozi\nWHERE druh = 'vlk';\n",
                tests=[show_rows({"prichozi": table("kdo druh", ["Šedák", "vlk"], ["Anežka", "pocestný"])}, [["Šedák"]]),
                       show_rows({"prichozi": table("kdo druh", ["Broček", "pes"], ["Tlapa", "vlk"], ["Zuby", "vlk"])}, [["Tlapa"], ["Zuby"]]),
                       hide_rows({"prichozi": table("kdo druh", ["Vít", "pocestný"], ["Ryk", "pes"])}, [], "žádný vlk")])),
        repair(("Kláda za runou", "The Log past the Rune"),
            ("Runa je hotová, jenže za ní leží kláda přes cestu a pocestní se prodírají lesem. Syn na ni zkouší kouzlo. Zatím jen kvílí.",
             "The rune is done, but a log lies across the path past it and travellers have to push through the trees. My son has a spell for it. So far it only whines."),
            by=person("Ludvíkův syn Kuba", "Louis's son Jake", "npc_villager"), obstacle="log", prompt=("Opravit Kubovo kouzlo", "Fix Jake's spell")),
    ])

    s.chain(2, person("Houbařka Tereza", "Theresa the Mushroom Picker", "npc_villager"),
        ("Vždycky jednu bedlu dám stranou. Jenže pro koho?", "I always set one parasol mushroom aside. But who for?"), [
        gather(("Houby pro neznámého", "Mushrooms for a Stranger"),
            ("Každý čtvrtek nesu košík na hájovnu, tak to mám v zápisníku. Dneska mi cestou vypadal. Sesbírej houby, ať mám co nést, i když nevím komu.",
             "Every Thursday I carry a basket to the lodge, it says so in my notebook. Today it spilled on the way. Gather the mushrooms so I have something to "
             "take, even if I do not know to whom."),
            ("Plný košík. Postavím ho na práh hájovny a počkám, kdo přijde. Pes vrtí ocasem, to je dobré znamení.",
             "A full basket. I will put it on the lodge doorstep and wait to see who comes. The dog is wagging, that is a good sign."),
            object="find_mushroom", prompt=("Sebrat houby", "Pick up the mushrooms"), count=4, goal=("Rozsypaný košík", "The spilled basket")),
        riddle(("Jedlé a s koncovkou", "Edible and Ending Right"),
            ("Vnučka má na tabulce všechny houby a chce jen ty jedlé, které končí na -ka. Jestli její dotaz plete, otráví nás. Co vypíše?",
             "My granddaughter has all the mushrooms on a slate and wants only the edible ones ending in -ka. If her query gets it wrong, she will poison us. What does it print?"),
            by=person("Vnučka Klárka", "Granddaughter Clara", "npc_ada"),
            question=("Co se vypíše?", "What gets printed?"),
            code="SELECT jmeno FROM houby\nWHERE jedla = 1 AND jmeno LIKE '%ka';",
            tables={"houby": table("jmeno jedla", ["liška", 1], ["muchomůrka", 0], ["hřib", 1])},
            answers=["liška", "muchomůrka", "hřib", "liška|1"],
            hint=("Musí platit obě podmínky naráz. Procento na začátku znamená cokoli před koncovkou.", "Both conditions must hold at once. The percent sign at the "
            "front means anything before the ending."),
            why=("Liška je jedlá a končí na ka. Muchomůrka taky končí na ka, jenže jedlá není.", "The chanterelle is edible and ends in ka. The death cap ends in ka "
            "too, but it is not edible."),
            thanks=("Tak dneska žádná muchomůrka. Babička bude ráda, že mě zase může chválit.", "No death caps today, then. Grandma will be glad to praise me again.")),
        cache(("Košík v dutině", "The Basket in the Hollow"),
            ("V dutém buku mi někdo nechal schovaný košík s papírem. Hlídá ho skřet, co si myslí, že houby jsou zlato. Otevři truhlu vedle, v ní je druhý vzkaz.",
             "Somebody has left a basket with a note hidden in a hollow beech. A goblin guards it, convinced mushrooms are gold. Open the chest beside it, the second note is inside."),
            ("Na papírku stojí „Děkuju za houby. Š.“ Tak Š. Takže to nejsem blázen.",
             "The note says \"Thank you for the mushrooms. S.\" So it is S. I am not mad after all."),
            enemy="goblin", guards=2, goal=("Dutý buk", "The hollow beech")),
    ])

    s.chain(2, person("Uhlíř Radim", "Radim the Charcoal Burner", "npc_smith"),
        ("Milíř hlídám tři noci v kuse. Spím ve stoje a docela mi to jde.", "I have watched the kiln three nights running. I sleep on my feet and I am rather good at it."), [
        repair(("Vůz s uhlím v příkopu", "The Charcoal Cart in the Ditch"),
            ("Vůz s uhlím se převrátil a leží napříč cestou. Vnučka na něj má kouzlo z loňska, jenže letos ho nechce poslechnout. Spravíš jí ho?",
             "The charcoal cart has tipped over and lies across the road. My granddaughter has last year's spell for it, but this year it will not listen. Can you mend it for her?"),
            by=person("Uhlířova vnučka Jůlinka", "The burner's granddaughter Julie", "npc_ada"), obstacle="cart", prompt=("Opravit Jůlinčino kouzlo", "Fix Julie's spell")),
        cache(("Kasička u milíře", "The Cashbox by the Kiln"),
            ("Kasičku s tržbou mi obsadili lapkové a zámek chce vědět, kdo u mě za uhlí zaplatil aspoň tři měďáky. Zažeň je a zámek rozhýbej.",
             "Bandits are sitting on my cashbox and the lock wants to know who paid me at least three coppers for charcoal. Drive them off and free the lock."),
            ("Všechny drobné tu jsou. I jeden měďák se zářezem, takovými platil hajný. Tak řekněme, že někdo.",
             "All the change is here. Even a notched copper, the kind the gamekeeper paid with. Well, somebody did."),
            enemy="bandit", guards=2,
            own=task(("Tabulka kasa má sloupce jmeno, zbozi a medaky. Vypiš jmeno každého, kdo koupil zboží 'uhlí' a zaplatil aspoň 3 měďáky.",
                      "The table kasa (cashbox) has the columns jmeno (name), zbozi (goods) and medaky (coppers). Print the jmeno of everyone who bought 'uhlí' and "
                      "paid at least 3 coppers."),
                starter="SELECT jmeno\nFROM kasa\nWHERE zbozi = 'uhlí';\n",
                solution="SELECT jmeno\nFROM kasa\nWHERE zbozi = 'uhlí' AND medaky >= 3;\n",
                tests=[show_rows({"kasa": table("jmeno zbozi medaky", ["Šimon", "uhlí", 3], ["Tereza", "houby", 5], ["Alois", "uhlí", 1])}, [["Šimon"]]),
                       show_rows({"kasa": table("jmeno zbozi medaky", ["Justýna", "uhlí", 7], ["Ludvík", "uhlí", 2], ["Tereza", "uhlí", 4])},
                                 [["Justýna"], ["Tereza"]]),
                       hide_rows({"kasa": table("jmeno zbozi medaky", ["Alois", "dřevo", 9])}, [], "nikdo uhlí nekoupil")]),
            goal=("Kasička", "The cashbox")),
    ])

    s.chain(2, person("Řezbář Alois", "Aloysius the Woodcarver", "npc_elder"),
        ("Vyřezávám jen to, co dobře znám. Teď mám v ruce psa, který vypadá smutně.", "I only carve what I know well. Just now I have a dog in my hands that looks sad."), [
        scout(("Rozdělaná řezba", "The Unfinished Carving"),
            ("Na pařezu jsem nechal řezbu a nevím, čí podobu jsem začal. Má hajnickou čepici a psa u nohy. Dojdi se na ni podívat a řekni mi, koho ti připomíná.",
             "I left a carving on a stump and I cannot say whose likeness I had started. It wears a keeper's cap and has a dog at its feet. Go and look and tell me "
             "whom it brings to mind."),
            ("Takže hajný. Já si žádného nepamatuju, ale ruce zřejmě ano. Dořežu ho, až uvidím, komu ta čepice sedí.",
             "A gamekeeper, then. I do not remember him, but my hands do. I will finish him once I see whom that cap fits."),
            object="event_stump", prompt=("Obejít řezbu", "Walk round the carving"),
            found=("Figurka má na hlavě hajnickou čepici a v ruce drží psí misku. Obličej je zatím hladký.",
                   "The figure wears a keeper's cap and holds a dog bowl. Its face is still smooth."), goal=("Pařez s řezbou", "The stump with the carving")),
        delivery(("Sošku na práh", "A Figure for the Doorstep"),
            ("Než mu udělám obličej, chci, aby ten člověk viděl, že ho někdo vyřezává. Odnes sošku hajnému a řekni mu, že příští týden přijde na nos.",
             "Before I give him a face I want the man to see that somebody is carving him. Take the figure to the keeper and tell him the nose is due next week."),
            to=SIMON, prompt=("Ukázat sošku", "Show him the figure"),
            found=("Šimon: To jsem já? Tak dlouhé uši nemám. Ale ať mi ten člověk klidně kouká na nos, dneska mi to stojí za to.",
                   "Simon: Is that me? My ears are not that long. But let the man stare at my nose as long as he likes, today it is worth it.")),
        cache(("Dláta pod kořenem", "Chisels under the Root"),
            ("Dláta mám v truhle pod kořenem a v noci se k ní nastěhovaly slizy. Ostří jim nevadí, jsou celé ze šlemu. Vyžeň je a otevři zámek.",
             "My chisels are in a chest under a root, and last night some slimes moved in beside it. Blades do not bother them, they are slime all through. Get rid "
             "of them and open the lock."),
            ("Suché a ostré. Tak nos bude mít hajný jako břitvu.",
             "Dry and sharp. So the keeper's nose will come out like a razor."),
            enemy="slime", guards=2, goal=("Truhla pod kořenem", "The chest under the root")),
    ])

    s.chain(2, person("Proutkařka Justýna", "Justine the Dowser", "npc_monk"),
        ("Proutek se hýbe, když je voda. Nebo když lžu.", "The twig moves when there is water. Or when I lie."), [
        defend(("Studánka U tří smrků", "The Spring of Three Spruces"),
            ("Proutek se mi stočil ke studánce, o kterou se vždycky někdo staral. Teď ji nikdo nečistí a vlci si z ní udělali pítko. Ubraň ji, ať ji stihnu vyčistit.",
             "My twig has swung to a spring that somebody always looked after. Nobody cleans it now and the wolves drink from it. Hold it while I clear it out."),
            ("Voda je zase čistá a na dně ležel klíč od hájovny. Hajný ho tam schovával a zapomněl na to. Zanesu mu ho k večeři.",
             "The water is clear again and the key to the lodge lay at the bottom. The keeper hid it there and forgot. I will take it to him at supper."),
            object="banner_0", prompt=("Zatlouct proutek a bránit studánku", "Plant the twig and guard the spring"),
            waves=[("wolf", 2), ("slime", 3)], goal=("Studánka", "The spring")),
        repair(("Kámen cestou k prameni", "The Stone on the Way to the Source"),
            ("Na cestě k prameni leží balvan a nikdo si tudy nedojde pro vodu. Moje teta na to má staré kouzlo, jen ho čte pozpátku. Narovnej jí ho.",
             "A boulder sits on the way to the source and nobody can fetch water past it. My aunt has an old spell for it, only she reads it backwards. Straighten it out."),
            by=person("Teta Agáta", "Auntie Agatha", "npc_ada"), obstacle="rock_big", prompt=("Opravit Agátino kouzlo", "Fix Agatha's spell")),
    ])
