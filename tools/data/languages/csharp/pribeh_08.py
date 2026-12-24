"""Velký turnaj Sedmi praporů, oblast 8: Věž."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

SILVIE = person("Trenérka Silvie Jestřábová", "Coach Sylvie Hawke", "npc_ada")


def fill(c):
    c.main("r8_main", ("Prapor Orla", "The Eagle Banner"),
        ("Sedmý a poslední kvalifikační prapor vlaje nad Věží, kde platí, že rozhodčí bere každou zbraň a každou disciplínu. Arcimág Tobiáš pouští dovnitř jen ty, kdo umí "
         "zápas připravit pro libovolného soupeře. Pomoz učencům Věže a vyzvi Generického Mága na vrcholu.",
         "The seventh and last qualifying banner flies over the Tower, where the referee accepts any weapon and any discipline. Archmage Tobias lets in only those who can "
         "prepare a bout for any opponent. Help the scholars of the Tower and challenge the Generic Mage at the top."))
    c.main("r8_boss", ("Soupeř pro každého", "An Opponent for Anyone"),
        ("Generický Mág je věžové kolo turnaje a kouzlí tvarem, do kterého se vejde jakýkoli typ, krátkou funkcí s půjčenou proměnnou a runami ze slovníku. "
         "Když ho chytíš při seslání, rozbij kouzlo klávesou F: vnuť tvaru jiný typ, změň půjčenou proměnnou, anebo hledej runu, která ve slovníku není.",
         "The Generic Mage is the tower round of the tourney. He casts with a shape that fits any type, a short function with a borrowed variable and runes from a dictionary. "
         "Catch him casting and break the spell with F: force another type on the shape, change the borrowed variable or look up a rune that is not in the dictionary."))

    c.chain(8, SILVIE, ("Ta věž má pět set schodů a já s holí. Nahoru jdu jen jednou a pomalu.", "This tower has five hundred steps and I have a stick. I climb it once, slowly."), [
        cache(("Pořadí soupeřů", "The Order of Opponents"),
            ("Losování do posledního kola leží v truhle v lese a golemí stráž ji nechce pustit. Zámek chce nejlepší skóre z řady a pak se dozvíme, proti komu se jde. Otevři ji.",
             "The draw for the last round lies in a chest in the woods and a golem guard will not give it up. The lock wants the best score in a row, and then we learn whom you face. Open it."),
            ("Soupeř: maskovaný zápasník Nikdo. To jméno se mi nelíbí. A nejvíc se mi nelíbí, že ho někdo napsal roztřesenou rukou. Jako tou mojí.",
             "Your opponent: the masked fighter Nobody. I do not care for that name. Least of all that somebody wrote it in a shaky hand. Like mine."),
            enemy="golem", guards=1, found=("V truhle je los se jménem Nikdo a žlutý lístek se sázkou na tvoji prohru.",
                                            "The chest holds a lot drawn in Nobody's name and a yellow slip with a wager on your defeat."),
            goal=("Truhla s losy", "The draw chest"), own=task(("Vrať nejvyšší skóre v řadě, pro prázdnou řadu nulu.", "Return the highest score in the row, zero for an empty row."),
                entry="Nejlepsi",
                starter=code("""
                    int Nejlepsi(int[] body) => body.Length > 0 ? body.Min() : 0;
                """),
                solution=code("""
                    int Nejlepsi(int[] body) => body.Length > 0 ? body.Max() : 0;
                """),
                tests=[show([[3, 9, 4]], 9), show([[7, 2]], 7), hide([[]], 0), hide([[5]], 5)])),
        scout(("Stopa hole", "The Mark of a Stick"),
            ("Na kraji cesty jsem zahlédla v měkké zemi malé kulaté důlky. Vedou ke kameni, o který se tam někdo opřel. Prohlédni ho, mně už koleno nedovolí dřepnout.",
             "I spotted little round dents in the soft ground by the road. They lead to a stone someone stopped and leant on. Have a look. My knee is past crouching down."),
            ("Kulaté důlky… Spousta lidí chodí o holi. Spousta. Nezdržuj se tím a pojď trénovat.",
             "Round dents… lots of people walk with a stick. Lots. Never mind it and come and train."),
            object="rock", prompt=("Prohlédnout kámen u stop", "Inspect the stone by the tracks"),
            found=("U kamene jsou kulaté důlky a na jeho horní hraně zůstala kapka koňské masti.",
                   "There are round dents by the stone and a drop of horse liniment along its top edge."),
            goal=("Kámen u kulatých stop", "The stone by the round prints")),
        hunt(("Zkouška před Orlem", "The Eagle's Test"),
            ("Než tě pustím na vrchol, ukaž mi, že umíš bojovat v jednom kuse. Podél cesty se potulují Kamenní učedníci a jejich mistr, který nikdy neprohrál ve vlastní hlavě.",
             "Before I let you to the summit, show me you can fight in one go. Stone Apprentices roam the roadside, with a master who has never lost, inside his own head."),
            ("Dobrá rána. Stojíš líp než já v nejlepší sezoně. To už je taková nespravedlnost, že ji nevyslovím.",
             "Well struck. You stand better than I did in my best season. So unfair that I will not say it."),
            enemy="golem", count=2, champion=("Mistr z kamene", "The Stone Master"), strength=2.8, goal=("Stanoviště Kamenných učedníků", "The Stone Apprentices' post")),
    ], guild=True)

    c.chain(8, person("Učenec Ladislav", "Ladislas the Scholar", "npc_teacher"),
        ("Poznámky píšu do okraje knihy, kde už není místo, tak přes text.", "I write notes in the margin where there is no room left, so over the text."), [
        riddle(("Kolik je sudých skóre", "How Many Even Scores"),
            ("Vymyslel jsem, jak rychle přehlédnout tabulku bodů. Než to předám rozhodčím, řekni mi, co to vypíše.",
             "I have devised a quick way to look over a table of scores. Before I hand it to the referees, tell me what it prints."),
            by=person("Učenec Ladislav", "Ladislas the Scholar", "npc_teacher"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int[] body = { 4, 7, 10, 3 };
var sude = body.Where(b => b % 2 == 0);
Console.WriteLine($"{sude.Count()} {sude.Sum()}");
""",
            answers=["2 14", "4 24", "2 11", "14 2"],
            hint=("Nejdřív vyber čísla dělitelná dvěma, teprve potom je spočítej a sečti.", "First pick the numbers divisible by two, only then count and add them."),
            why=("Sudá jsou čtyřka a desítka: jsou dvě a dávají čtrnáct.", "The even ones are four and ten: two of them, adding to fourteen."),
            thanks=("Čtrnáct. To je přesně tolik, kolik ode mě chtějí za opravu knihovny.", "Fourteen. That is exactly what they want for mending the library.")),
        gather(("Listy z turnajové kroniky", "Pages of the Tourney Chronicle"),
            ("Vítr mi vytrhl z ruky listy kroniky. Posbírej je, než někam zapadnou. Z toho, co mi zůstalo, to vypadá, že poslední turnaj vyhrála slepice.",
             "The wind snatched the chronicle pages right out of my hands. Gather them before they blow out of sight. From what I've got left, it looks as though a hen won the last tourney."),
            ("Všech čtyři. Na jednom je před třiceti lety psáno: šampionka odchází, protože vyhrála, když neměla. Zajímavé.",
             "All four. One page from thirty years ago says: the champion retires, because she won when she should not have. Curious."),
            object="find_papers", prompt=("Sebrat list", "Pick up the page"), count=4, goal=("Rozfoukané listy", "Blown pages")),
        delivery(("Poselství Tobiášovi", "Word to Tobias"),
            ("Vyřiď arcimágovi, že jsem našel v kronice poslední turnaj a že skončil prodejem výsledků. Řekni to potichu.",
             "Tell the archmage that I found the last tourney in the chronicle and it ended with results being sold. Say it quietly."),
            to=person("Učeň arcimága Jindřich", "Henry the Archmage's Pupil", "npc_villager"), prompt=("Předat zprávu", "Pass the word"),
            found=("Jindřich: Mistr to ví. Říká, že za tím byl muž s úsměvem a brýlemi. A že ho tehdy nikdo neposlouchal.",
                   "Henry: The master knows. He says a smiling man with spectacles was behind it, and nobody listened to him then.")),
    ])

    c.chain(8, person("Golemák Arnošt", "Ernest the Golem Maker", "npc_smith"),
        ("Golemy oslovuju jménem a oni mi neodpovídají, a právě za to je mám rád.", "I call my golems by name and they never answer, which is why I like them."), [
        repair(("Balvan na cestě do dílny", "A Boulder on the Workshop Track"),
            ("Balvan se skutálel na cestu do dílny a golem si ho neumí podat. Učeň kouzlí, ale balvan se pokaždé vrátí na stejné místo. Pomoz mu.",
             "A boulder has rolled onto the workshop track and the golem cannot manage it. The apprentice is casting, but the boulder returns to the same spot every time. Help him."),
            by=person("Učeň Benedikt", "Benedict the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Benediktovo kouzlo", "Fix Benedict's spell")),
        defend(("Cvičný golem na útěku", "The Practice Golem on the Loose"),
            ("Cvičný golem se utrhl a přilákal další. Drž je dál od bedny s díly, nebo si budu muset svého příštího žáka vytesat znovu od paty.",
             "The practice golem broke loose and attracted more of its kind. Keep them away from my crate of parts or I'll have to carve my next pupil from the feet up."),
            ("Golem sedí a mlčí. Dobrý golem. Příště ho zavážu k noze, dřív, než dostane nápady.",
             "The golem sits silent. Good golem. Next time I shall tie it by the foot before it gets ideas."),
            object="crate", prompt=("Bránit součástky", "Defend the spare parts"), waves=[("golem", 1), ("skeleton", 3), ("golem", 2)],
            goal=("Bedna s díly pro golema", "The golem parts crate")),
    ])

    c.chain(8, person("Věštkyně Kamila", "Camilla the Seer", "npc_monk"),
        ("Budoucnost vidím jen při lungách a pouze o svačině.", "I see the future only in a brew of tea and only at snack time."), [
        cache(("Věštecká skříňka", "The Seeing Box"),
            ("Mé věštecké kameny spí v skříňce a hlídá je hmyz. Bez nich nevidím, kdo lže o výsledcích, a to je teď práce, na kterou se stojí fronta.",
             "My seeing stones sleep in a box guarded by insects. Without them I cannot see who lies about results, and there is a queue for that job now."),
            ("Vidím! Muž s brýlemi prodává, co ještě nebylo, a kupují to ti, co chtějí vyhrát bez boje. Za to jsem chtěla zlaťák.",
             "I see! A man with spectacles sells what has not happened yet, and those who want to win without fighting buy it. I wanted a gold coin for that."),
            enemy="bug", guards=3, goal=("Věštecká skříňka", "The seeing box")),
        repair(("Kmen v cestě čajovníkům", "A Fallen Tree on the Tea Run"),
            ("Na cestě, kudy mi nosí čaj, spadl kmen. Hosté čekají a sousedka na něj kouzlí, ale on se jen převalí na druhý bok. Pomoz jí, konvice už je horká.",
             "A tree has fallen across the road my tea comes down. The guests are waiting and my neighbour keeps casting, but it just rolls onto its other side. Help her, the kettle's already hot."),
            by=person("Sousedka Doubravka", "Dora next door", "npc_villager"), obstacle="log", prompt=("Opravit Doubravčino kouzlo", "Fix Dora's spell")),
    ])

    c.chain(8, person("Hodinář Florián", "Florian the Clockmaker", "npc_merchant"),
        ("Hodiny natahuju tak, aby šly všechny o minutu napřed. Ať nikdo nepřijde pozdě.", "I wind all my clocks a minute fast so nobody is ever late."), [
        scout(("Zvon, který umlkl", "The Bell That Fell Silent"),
            ("Můj zvon měl ohlašovat losování, ale ani se neozval. Před chvílí ještě fungoval. Zkus se podívat na jeho závěs, jestli do něj někdo něco nestrčil.",
             "My bell was meant to announce the draw, but it never rang. It was working a moment ago. See if someone wedged anything in the hanger."),
            ("Zaražené kolečko a v něm útržek sázkového lístku. Někdo chtěl, aby losování šlo pomaleji. Proč, to nevím, ale vyčistím to.",
             "A jammed wheel with a torn betting slip in it. Somebody wanted the draw to go slower. Why I cannot say, but I shall clean it out."),
            object="event_bell", prompt=("Zkontrolovat závěs zvonu", "Check the bell hanger"),
            found=("Do závěsu zvonu někdo nacpal žlutý lístek, aby se zvon nepohnul.",
                   "Someone wedged a yellow slip into the bell's hanger to stop it moving."),
            goal=("Umlčený zvon", "The silenced bell")),
        gather(("Vypadlá kolečka", "Fallen Cogs"),
            ("Když jsem šel spravit zvon, roztrhla se mi brašna s ozubenými kolečky. Posbírej je u cesty, jinak si zítra věž sama odbije poledne, kdy se jí zachce.",
             "My bag of cogs split on the way to fix the bell. Gather them by the road or the tower will strike noon whenever it feels like it tomorrow."),
            ("Tři kolečka, všechna mosazná. Jedno přebývá. Takové hodiny jsem nikdy neměl, tak tady někdo stavěl jiné.",
             "Three cogs, all brass. One is spare. I never made a clock that needs it, so somebody has been building another."),
            object="find_gear", prompt=("Sebrat kolečko", "Pick up the cog"), count=3, goal=("Rozsypaná kolečka u cesty", "Spilt cogs by the road")),
        hunt(("Rušitelé losování", "Draw Wreckers"),
            ("Skupina lapků chce losovací bubny rozbít a rozdat soupeře po svém. Zastav je, než se losování promění v bitku.",
             "A band of thugs wants to smash the draw drums and hand out opponents as they please. Stop them before the draw turns into a brawl."),
            ("Bubny stojí a losy jsou poctivé. Aspoň tyto. O zítřku se nesází, dokud je nenatáhnu.",
             "The drums stand and the draw is fair. This one at least. Nobody bets on tomorrow until I have wound them."),
            enemy="bandit", count=3, champion=("Bubeník Zlomil", "Drum Breaker"), strength=2.6, goal=("Losovací bubny", "The draw drums")),
    ])
