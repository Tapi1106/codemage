"""Putovní divadlo Jiskra, oblast 16: Akademie. Konec vzniká nahlas a Ignác se přijde tajně poslechnout."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")


def fill(js):
    js.main("r16_main", ("Konec z mnoha hlav", "An Ending from Many Heads"),
        ("Akademie za Dílnou učí, že staré se dá přepsat tak, aby se líp četlo, a my potřebujeme konec, který se líp hraje. Děkanka Moderna ti ukáže, jak skládat malé kousky do velkých, "
         "a studenti i učitelé přinesou každý po jedné větě. Ignác prý nepřijde, sám to říkal.",
         "The Academy beyond the Workshop teaches that old things can be rewritten to read better, and we need an ending that plays better. Dean Moderna shows you how to build big things out of small pieces, "
         "and students and teachers each bring one line. Ignác says he will not come, he told us himself."))

    js.chain(16, BARA, ("Konec máme skoro hotový, jen ještě potřebujeme, aby ho někdo řekl, a taky aby neutekl.",
                        "The ending is nearly done, we only need someone to say it, and for it not to run away."), [
        gather(("Věty od cizích lidí", "Lines from Strangers"),
            ("Vyzvala jsem celou Akademii, ať napíšou po větě, a lístky nám vítr odnesl k cestě. Posbírej je a čti je nahlas. Co rozesměje Kašpara, bereme. Co rozesměje Vendelína, ne, ten se směje všemu.",
             "I asked the whole Academy to write a line each and the wind blew the slips down by the road. Gather them up and read them aloud. We keep anything that makes Kaspar laugh. Wendel doesn't count, he laughs at everything."),
            ("Tři věty a jedna otázka! Z toho se, no, dá udělat konec, jestli to nedej bože nebude moc dlouhé.",
             "Three lines and one question! From that, well, we can make an ending, provided it does not run too long, heaven forbid."),
            object="find_papers", prompt=("Sebrat lístek se větou", "Pick up the line slip"), notes=[
                ("Docentův lístek: A pekař se omluvil hvězdě, že spal.", "The lecturer's slip: And the baker said sorry to the star for dozing."),
                ("Studentčin lístek: Král si sundal korunu a šel mýt nádobí.", "A student's slip: The king took off his crown and went to do the dishes."),
                ("Kuchařčin lístek: Potom všichni dostali polévku.", "The cook's slip: Then everyone got soup."),
                ("Prázdný lístek s podpisem I. O. a jednou otázkou: A já?", "A blank slip signed I. O. with one question: And me?")],
            goal=("Lístky s větami u cesty", "Slips with lines by the road")),
        scout(("Kdo sedí v poslední řadě", "Who Sits in the Back Row"),
            ("Zkoušíme venku a někdo sedí na poslední lavičce, i když ještě nemáme hrát pro diváky. Podívej se tam potichu, ať ho nevylekáme. On se totiž, no, bojí potlesku.",
             "We're rehearsing outdoors and someone's sitting on the last bench, though we aren't open to an audience yet. Have a quiet look so we don't frighten him. He's, well, he's afraid of applause."),
            ("Je to Ignác. Sedí a drží prázdný lístek. Nepíše, poslouchá, a to se ještě nestalo.",
             "It is Ignác. He sits holding a blank slip. He is not writing, he is listening, and that has never happened."),
            object="bench", prompt=("Prohlédnout poslední lavičku", "Check the last bench"),
            found=("V poslední řadě sedí muž v kabátě z plakátů, na klíně tužku a potichu si opakuje: nevím.",
                   "In the back row sits a man in a poster coat, a pencil on his knee, softly repeating: I do not know."),
            goal=("Poslední lavička u polí", "Last bench by the fields")),
        defend(("Zkouška, co se nepředvídá", "An Unforeseeable Rehearsal"),
            ("Ignácovy škrtnuté repliky ožily a tváří se jako kostlivci a vlci. Chtějí nás přerušit dřív, než zazní ta, kterou on nezná. Ubraň čtecí pult, ať ji dořekneme.",
             "Ignác's crossed-out lines came alive as skeletons and wolves. They want to interrupt before they hear the one he doesn't know. Guard the reading stand so we can finish it."),
            ("Dořekli jsme ji! Ignác řekl: Tohle jsem nenapsal. Potom se zvedl a řekl, že na premiéře bude sedět. A že si nevezme tužku.",
             "We said it! Ignác said: I did not write that. Then he rose and said he would sit in at the premiere. And that he would leave his pencil at home."),
            object="event_lectern", prompt=("Zahájit zkoušku a bránit pult", "Start the rehearsal and guard the stand"),
            waves=[("skeleton", 4), ("wolf", 3), ("skeleton", 5)], goal=("Čtecí pult u polí", "Reading stand by the fields")),
    ], guild=True)

    js.chain(16, person("Kolejní kuchařka Marcela Vařečka", "Marcie Ladle the College Cook", "npc_baker"),
        ("Polévku naleju každému, kdo stojí déle než vteřinu.", "I pour soup for anyone who stands still longer than a second."), [
        hunt(("Vlci u sudu se zásobami", "Wolves at the Provisions Barrel"),
            ("Vlci se dostali k sudu se zásobami a největší má na krku moji zástěru. Bez zásob nebude polévka a hladový student nenapíše ani větu. Vyžeň je.",
             "Wolves got to the provisions barrel and the biggest is wearing my apron round its neck. Without provisions there's no soup, and hungry students won't write a line. Drive them off."),
            ("Sudy jsou zase moje a zástěra celá, až na jednu díru. Tu si nechám na památku.",
             "The barrels are mine again and my apron is intact, apart from one hole. I'll keep it as a memento."),
            enemy="wolf", count=4, champion=("Zástěrový Vlk", "The Apron Wolf"), strength=3.4, object="barrel", goal=("Sudy se zásobami", "Provisions barrels")),
        delivery(("Polévka pro zkoušku", "Soup for the Rehearsal"),
            ("Zkouška trvá od rána a nikdo nejedl. Vezmi hrnec Kašparovi, než se herci začnou hádat hlady. Jestli tě zastaví vědec, dej mu lžíci a pokračuj.",
             "They've been rehearsing since morning and nobody's eaten. Take the pot to Kaspar before the actors get hungry enough to argue. If a scholar stops you, give them a spoonful and carry on."),
            to=person("Kašpar v aule", "Kaspar in the Hall", "npc_villager"), prompt=("Podat hrnec", "Hand over the pot"),
            found=("Kašpar: Polévka! Dneska poprvé mluvím s plnou pusou a je to nádhera.", "Kaspar: Soup! For the first time I am talking with my mouth full and it is marvellous.")),
    ])

    js.chain(16, person("Student Jáchym Proč", "Joachim Why the Student", "npc_messenger"),
        ("Proč? Ptám se i na to, proč se ptám.", "Why? I even ask why I ask."), [
        riddle(("Která funkce dřív", "Which Function First"),
            ("Složil jsem dvě funkce do jedné a teď se ptám, proč mi vychází jiné číslo, než jsem chtěl. Proč? Přečti si to a řekni, co doopravdy vypadne.",
             "I have joined two functions into one and now I ask why the number is not the one I meant. Why? Read it and tell me what truly comes out."),
            by=person("Spolužačka Zita", "Zita the Classmate", "npc_villager"),
            question=("Pořád mi vrtá hlavou, která funkce se volá první. Co program vypíše?", "I still can't tell which function is called first. What does the program print?"),
            code="""
const dvakrat = (x) => x * 2;
const plus = (x) => x + 3;
const slozit = (f, g) => (x) => f(g(x));
console.log(slozit(dvakrat, plus)(5));
""",
            answers=["16", "13", "10", "8"],
            hint=("Složená funkce spustí nejdřív tu vnitřní a teprve její výsledek dá té vnější.", "The composed function runs the inner one first and feeds its result to the outer one."),
            why=("Ano. Nejdřív se přičtou tři, vyjde osm, a to se pak zdvojnásobí na šestnáct.", "Yes. First three is added to make eight, then that is doubled to sixteen."),
            thanks=("Šestnáct. Proč? Protože vnitřní jde první. To si konečně zapíšu bez otazníku.", "Sixteen. Why? Because the inner one goes first. At last I can write that down without a question mark.")),
        gather(("Rozsypané otázky", "Scattered Questions"),
            ("Vysypaly se mi kartičky s otázkami, na které nikdo nezná odpověď. Proč? Nevím. Posbírej je, než je nějaký zkoušející zodpoví a zkazí.",
             "My cards with questions nobody can answer have spilled. Why? I do not know. Gather them before an examiner answers them and ruins everything."),
            ("Jsou všechny. A jedna je navíc: Proč mě nikdo nepochválil? Tu napsal někdo jiný, proč ji mám v kapse?",
             "All of them. And one extra: Why did nobody praise me? Somebody else wrote that, why is it in my pocket?"),
            object="find_papers", prompt=("Sebrat kartičku", "Pick up the card"), count=4, goal=("Kartičky s otázkami", "Question cards")),
    ])

    js.chain(16, person("Zahradník Melichar Kopr", "Melchior Dill the Gardener", "npc_merchant"),
        ("Záhony popisuju cedulkami. Cedulky popisuju taky.", "I label my beds with signs. I label the signs too."), [
        repair(("Kmen přes zahradní cestu", "The Trunk across the Garden Walk"),
            ("Starý ořech spadl přes cestu k záhonům a nikdo se nedostane k bylinám. Syn ho zkouší odklidit kouzlem, ale něco v něm spletl a nic se neděje. Pomůžeš mu?",
             "An old walnut fell across the path to the beds and nobody can reach the herbs. My son tries to clear it with a spell but he got something in it wrong and nothing happens. Will you help him?"),
            by=person("Syn Šimon", "Simon the Son", "npc_villager"), obstacle="log", prompt=("Opravit Šimonovo kouzlo", "Fix Simon's spell")),
        cache(("Semenná truhla se záhony", "The Seed Chest of Beds"),
            ("V truhle mám soupis všech záhonů a golemové na ní sedí, že jsou taky záhony. Zámek chce jeden seznam všech rostlin ze všech záhonů, bez vnořených seznamů. Zažeň je.",
             "My chest holds the register of every bed and golems sit on it claiming to be beds themselves. The lock wants one list of all the plants from every bed, with no lists inside. Drive them off."),
            ("Soupis je celý. Jeden záhon mám navíc, je prázdný. Tam zasadím větu, co nikdo nečeká.",
             "The register is complete. There is one bed too many, an empty one. I shall plant the unexpected line there."),
            enemy="golem", guards=2, prompt=("Spojit seznamy na zámku", "Join the lists on the lock"), goal=("Semenná truhla", "The seed chest"),
            own=task(("Dostaneš záhony a každý z nich má seznam rostlin. Vrať jeden seznam všech rostlin za sebou. Bez záhonů vrať prázdný seznam.",
                      "You get beds and each has a list of plants. Return one list of all plants in order. With no beds return an empty list."),
                entry="rostliny",
                starter="function rostliny(zahony) {\n    return zahony.map((z) => z.rostliny);\n}\n",
                solution="function rostliny(zahony) {\n    return zahony.flatMap((z) => z.rostliny);\n}\n",
                tests=[show([[{"rostliny": ["mrkev", "kopr"]}, {"rostliny": ["mak"]}]], ["mrkev", "kopr", "mak"]),
                       show([[{"rostliny": ["máta"]}]], ["máta"]), hide([[]], []), hide([[{"rostliny": []}]], [])])),
    ])

    js.chain(16, person("Profesorka výslovnosti Vlastimila Hláska", "Professor Vera Vowel", "npc_teacher"),
        ("Každé slovo vyslovím zvlášť. Ano. Zvlášť.", "I pronounce every word on its own. Yes. On its own."), [
        riddle(("Role poskládané z dvojic", "Roles Built from Pairs"),
            ("Moje žačka skládá role z dvojic a tvrdí, že šašek nemá žádnou repliku. Vyslov nahlas, co doopravdy vypadne, ať to slyší i Echo.",
             "My pupil builds the roles from pairs and claims the jester has no line at all. Say aloud what really comes out, so Echo hears it too."),
            by=person("Žačka Dorka", "Dora the Pupil", "npc_villager"),
            question=("Co program napíše o šaškovi a o počtu rolí?", "What does the program write about the jester and the number of roles?"),
            code="""
const dvojice = [["kral", "vládne"], ["sasek", "směje se"]];
const role = Object.fromEntries(dvojice);
console.log(`${role.sasek} ${Object.keys(role).length}`);
""",
            answers=["směje se 2", "vládne 2", "směje se 1", "undefined 2"],
            hint=("Každá dvojice udělá jeden klíč s hodnotou. Klíče spočítá funkce Object.keys.", "Each pair makes one key with a value. Object.keys counts the keys."),
            why=("Ano. Ze dvou dvojic vzniknou dvě role a šašek se směje.", "Yes. Two pairs make two roles and the jester laughs."),
            thanks=("Smě-je se. Dvě. Ano. Teď to slyší i Echo.", "Lau-ghing. Two. Yes. Now Echo hears it too.")),
        repair(("Balvan přes nádvoří", "A Boulder Across the Courtyard"),
            ("Na nádvoří leží balvan a překáží tam, kde cvičíme výslovnost. Asistent ho zkouší kouzlem odsunout, ale něco popletl a balvan se ani nehne. Pomůžeš mu?",
             "A boulder lies in the courtyard where we practise pronunciation. My assistant is trying to move it with a spell, but he got something wrong and it won't budge. Can you help him?"),
            by=person("Asistent Gabriel", "Gabriel the Assistant", "npc_monk"), obstacle="rock_big", prompt=("Opravit Gabrielovo kouzlo", "Fix Gabriel's spell")),
    ])

    js.chain(16, person("Školník Eduard Klika", "Edward Latch the Caretaker", "npc_guard"),
        ("Každé dveře zavřu dvakrát. Po druhém zavření to teprve platí.", "I shut every door twice. Only the second time counts."), [
        cache(("Truhla se zámky od auly", "The Hall Lock Chest"),
            ("Náhradní zámky od auly leží v truhle, u které se válí slizi a lepí. Bez nich nemůžu zavřít dveře ani jednou. Zažeň je a otevři.",
             "The spare locks to the hall lie in a chest that slimes are sprawling and sticking on. Without them I cannot shut a door even once. Drive them off and open it."),
            ("Zámky jsou tu. Dveře do auly zavřu dvakrát, jako vždycky. Jen ještě zkontroluju, že uvnitř nikdo nezůstal.",
             "The locks are here. I'll shut the hall doors twice, as always. First I'll check I haven't left anyone inside."),
            enemy="slime_blue", guards=3, goal=("Truhla se zámky", "The lock chest")),
        defend(("Noční hlídka u čtenářské lampy", "Night Watch by the Reading Lamp"),
            ("Vlci se ženou za světlem a u hlídkové lampy mám hromádku lístků s větami. Ubraň ji, než je vlci sežerou a já budu muset zkoušet, co si pamatuju.",
             "Wolves are coming for the light and I've left a pile of written lines by the watch lamp. Guard it before the wolves eat the lot and I have to find out what I remember."),
            ("Lístky jsou v bezpečí. Schovám je do auly a dveře zkontroluju dvakrát, však mě znáš.",
             "The slips are safe. I'll put them in the hall and check the doors twice. You know me."),
            object="lantern_post", prompt=("Rozsvítit hlídkovou lampu", "Light the watch lamp"), waves=[("wolf", 3), ("wolf", 4)], goal=("Hlídka u lampy", "Watch lamp")),
    ])
