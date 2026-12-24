"""Putovní divadlo Jiskra, oblast 16: Akademie. Konec vzniká nahlas a Ignác se přijde tajně poslechnout."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")


def fill(js):
    js.main("r16_main", ("Konec z mnoha hlav", "An Ending from Many Heads"),
        ("Akademie za Dílnou učí, že staré se dá přepsat tak, aby se líp četlo, a my potřebujeme konec, který se líp hraje. Děkanka Moderna ti ukáže, jak skládat malé kousky do velkých, "
         "a studenti i učitelé přinesou každý po jedné větě. Ignác prý nepřijde, sám to říkal.",
         "The Academy beyond the Workshop teaches that old things can be rewritten to read better, and we need an ending that plays better. Dean Moderna shows you how to build big things out of small pieces, "
         "and students and teachers each bring one line. Ignac says he will not come, he told us himself."))

    js.chain(16, BARA, ("Konec máme skoro hotový, jen ještě potřebujeme, aby ho někdo řekl, a taky aby neutekl.",
                        "The ending is nearly done, we only need someone to say it, and for it not to run away."), [
        gather(("Věty od cizích lidí", "Lines from Strangers"),
            ("Vyzvala jsem celou Akademii, ať napíšou po větě, a lístky skončily po celém nádvoří. Posbírej je a čti je nahlas. Co rozesměje Kašpara, bereme. Co rozesměje Vendelína, ne, ten se směje všemu.",
             "I asked the whole Academy to write one line each and the slips ended up all over the courtyard. Gather them and read them aloud. What makes Kaspar laugh we keep. What makes Wendel laugh we do not, he laughs at anything."),
            ("Tři věty a jedna otázka! Z toho se, no, dá udělat konec, jestli to nedej bože nebude moc dlouhé.",
             "Three lines and one question! From that, well, we can make an ending, provided it does not run too long, heaven forbid."),
            object="crate", prompt=("Sebrat lístek se větou", "Pick up the line slip"), notes=[
                ("Docentův lístek: A pekař se omluvil hvězdě, že spal.", "The lecturer's slip: And the baker said sorry to the star for dozing."),
                ("Studentčin lístek: Král si sundal korunu a šel mýt nádobí.", "A student's slip: The king took off his crown and went to do the dishes."),
                ("Kuchařčin lístek: Potom všichni dostali polévku.", "The cook's slip: Then everyone got soup."),
                ("Prázdný lístek s podpisem I. O. a jednou otázkou: A já?", "A blank slip signed I. O. with one question: And me?")],
            goal=("Lístky na nádvoří", "Slips in the courtyard")),
        scout(("Kdo sedí v poslední řadě", "Who Sits in the Back Row"),
            ("Zkoušíme v aule a v poslední řadě někdo sedí, a přitom jsem zamkla. Podívej se tam potichu, ať ho nevylekáme, on se totiž, no, bojí potlesku.",
             "We rehearse in the hall and someone is sitting in the back row though I locked the doors. Look quietly so we do not frighten him, he is, well, afraid of applause."),
            ("Je to Ignác. Sedí a drží prázdný lístek. Nepíše, poslouchá, a to se ještě nestalo.",
             "It is Ignac. He sits holding a blank slip. He is not writing, he is listening, and that has never happened."),
            object="bench", prompt=("Nahlédnout do poslední řady", "Peek at the back row"),
            found=("V poslední řadě sedí muž v kabátě z plakátů, na klíně tužku a potichu si opakuje: nevím.",
                   "In the back row sits a man in a poster coat, a pencil on his knee, softly repeating: I do not know."),
            goal=("Poslední řada v aule", "The back row of the hall")),
        defend(("Zkouška, co se nepředvídá", "An Unforeseeable Rehearsal"),
            ("Ignácovy škrtnuté repliky ožily a tváří se jako kostlivci a vlci. Chtějí zkoušku přerušit dřív, než zazní ta, kterou on nezná. Ubraň aulu, ať ji dořekneme.",
             "Ignac's struck out lines have come alive as skeletons and wolves. They want to stop the rehearsal before the line he does not know is spoken. Hold the hall so we can finish."),
            ("Dořekli jsme ji! Ignác řekl: Tohle jsem nenapsal. Potom se zvedl a řekl, že na premiéře bude sedět. A že si nevezme tužku.",
             "We said it! Ignac said: I did not write that. Then he rose and said he would sit in at the premiere. And that he would leave his pencil at home."),
            object="event_lectern", prompt=("Zahájit zkoušku a bránit aulu", "Start the rehearsal and guard the hall"),
            waves=[("skeleton", 4), ("wolf", 3), ("skeleton", 5)], goal=("Aula", "The great hall")),
    ], guild=True)

    js.chain(16, person("Kolejní kuchařka Marcela Vařečka", "Marcie Ladle the College Cook", "npc_baker"),
        ("Polévku naleju každému, kdo stojí déle než vteřinu.", "I pour soup for anyone who stands still longer than a second."), [
        hunt(("Vlci v kolejní spíži", "Wolves in the College Larder"),
            ("Do kolejní spíže se prodrali vlci a ten největší má na krku moji zástěru. Bez zásob nebude polévka a bez polévky nebude studentská věta. Vyžeň je.",
             "Wolves have broken into the college larder and the biggest wears my apron round its neck. No stores means no soup, and no soup means no student lines. Drive them out."),
            ("Spíž je prázdná a moje zástěra celá, až na jednu díru. Tu nechám pro vzpomínku.",
             "The larder is clear and my apron whole except for one hole. I shall keep that as a memory."),
            enemy="wolf", count=4, champion=("Zástěrový Vlk", "The Apron Wolf"), strength=3.4, object="barrel", goal=("Kolejní spíž", "The college larder")),
        delivery(("Polévka pro aulu", "Soup for the Hall"),
            ("Zkouška trvá od rána a nikdo nejedl. Vezmi hrnec do auly, než se herci začnou hádat o hlad. Jestli tě cestou zastaví vědec, dej mu lžíci a pokračuj.",
             "The rehearsal has run since morning and nobody has eaten. Take the pot to the hall before the players start quarrelling from hunger. If a scholar stops you, give him a spoon and carry on."),
            to=person("Kašpar v aule", "Kaspar in the Hall", "npc_villager"), prompt=("Podat hrnec", "Hand over the pot"),
            found=("Kašpar: Polévka! Dneska poprvé mluvím s plnou pusou a je to nádhera.", "Kaspar: Soup! For the first time I am talking with my mouth full and it is marvellous.")),
    ])

    js.chain(16, person("Student Jáchym Proč", "Joachim Why the Student", "npc_messenger"),
        ("Proč? Ptám se i na to, proč se ptám.", "Why? I even ask why I ask."), [
        riddle(("Která funkce dřív", "Which Function First"),
            ("Složil jsem dvě funkce do jedné a teď se ptám, proč mi vychází jiné číslo, než jsem chtěl. Proč? Přečti si to a řekni, co doopravdy vypadne.",
             "I have joined two functions into one and now I ask why the number is not the one I meant. Why? Read it and tell me what truly comes out."),
            by=person("Spolužačka Zita", "Zita the Classmate", "npc_villager"),
            question=("Zita tvrdí, že zná odpověď. Co vypíše program?", "Zita says she knows. What does the program print?"),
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
            object="crate", prompt=("Sebrat kartičku", "Pick up the card"), count=4, goal=("Kartičky s otázkami", "Question cards")),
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
        repair(("Balvan u přednáškové síně", "The Boulder by the Lecture Hall"),
            ("Ze střechy se sesul kámen přímo před dveře síně, kde cvičíme. Asistent ho zkouší kouzlem odsunout, ale něco v něm popletl a kouzlo nic neudělá. Pomůžeš mu?",
             "A stone slid from the roof right before the doors of the hall where we practise. My assistant tries to shift it with a spell but has muddled something in it and it does nothing. Will you help him?"),
            by=person("Asistent Gabriel", "Gabriel the Assistant", "npc_monk"), obstacle="rock_big", prompt=("Opravit Gabrielovo kouzlo", "Fix Gabriel's spell")),
    ])

    js.chain(16, person("Školník Eduard Klika", "Edward Latch the Caretaker", "npc_guard"),
        ("Každé dveře zavřu dvakrát. Po druhém zavření to teprve platí.", "I shut every door twice. Only the second time counts."), [
        cache(("Truhla se zámky od auly", "The Hall Lock Chest"),
            ("Náhradní zámky od auly leží v truhle, u které se válí slizi a lepí. Bez nich nemůžu zavřít dveře ani jednou. Zažeň je a otevři.",
             "The spare locks to the hall lie in a chest that slimes are sprawling and sticking on. Without them I cannot shut a door even once. Drive them off and open it."),
            ("Zámky jsou tu. Dveře do auly zavřu dvakrát a pak třetíkrát pro Ignáce, ať se dostane ven.",
             "The locks are here. I shall shut the hall door twice and then a third time for Ignac, so he can get out."),
            enemy="slime_blue", guards=3, goal=("Truhla se zámky", "The lock chest")),
        defend(("Noční hlídka u auly", "Night Watch at the Hall"),
            ("Vlci se chtějí dostat k lístkům s větami a sežrat je dřív, než je někdo naučí nazpaměť. Dveře zavřu dvakrát, ale potřebuju, ať je někdo ubrání. Pomůžeš?",
             "Wolves mean to get at the line slips and eat them before anyone learns them by heart. I shall shut the door twice but I need someone to hold it. Will you?"),
            ("Lístky jsou v bezpečí. A dveře zavřené dvakrát, jako vždycky.",
             "The slips are safe. And the door shut twice, as ever."),
            object="lantern_post", prompt=("Rozsvítit hlídkovou lampu", "Light the watch lamp"), waves=[("wolf", 3), ("wolf", 4)], goal=("Dveře auly", "The hall doors")),
    ])
