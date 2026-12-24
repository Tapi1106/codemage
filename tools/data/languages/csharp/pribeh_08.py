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
            ("Losování do posledního kola leží v truhle pod schody a golemí stráž ji nechce pustit. Zámek chce nejlepší skóre z řady, abys viděl, proti komu se jde. Otevři ji.",
             "The draw for the last round lies in a chest under the stairs and a golem guard will not give it up. The lock wants the best score in a row, so you see whom you face. Open it."),
            ("Soupeř: maskovaný zápasník Nikdo. To jméno se mi nelíbí. A nejvíc se mi nelíbí, že ho píšou rukou, která se mi třese.",
             "Your opponent: the masked fighter Nobody. I do not care for that name. Least of all that it is written in a hand that shakes like mine."),
            enemy="golem", guards=1, found=("V truhle je los se jménem Nikdo a k němu žlutý lístek s prohrou tvého jména.", "The chest holds the draw with the name Nobody and a yellow slip betting on your loss."),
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
            ("Po schodech někdo v noci vyšel až nahoru, a za každým krokem zůstal malý kulatý důlek. Jdi se na to podívat. Já tam neměla být, ale nezeptal se mě nikdo.",
             "Someone climbed all the way up in the night, leaving a little round dent after every step. Go and look. I was not meant to be there, but nobody asked me."),
            ("Kulaté důlky… Spousta lidí chodí o holi. Spousta. Nezdržuj se tím a pojď trénovat.",
             "Round dents… lots of people walk with a stick. Lots. Never mind it and come and train."),
            object="rune_stone_2", prompt=("Prohlédnout schody", "Inspect the stairs"),
            found=("Na schodech jsou kulaté důlky a kapka koňské masti na zábradlí.", "Round dents on the stairs and a drop of horse liniment on the rail."),
            goal=("Schodiště Věže", "The Tower stair")),
        hunt(("Zkouška před Orlem", "The Eagle's Test"),
            ("Než tě pustím na vrchol, ukaž mi, že umíš bojovat v jednom kuse. Po chodbách se potulují Kamenní učedníci a jejich mistr, který nikdy neprohrál ve vlastní hlavě.",
             "Before I let you to the summit, show me you can fight in one go. Stone Apprentices roam the halls, with a master who has never lost, inside his own head."),
            ("Dobrá rána. Stojíš líp než já v nejlepší sezoně. To už je taková nespravedlnost, že ji nevyslovím.",
             "Well struck. You stand better than I did in my best season. So unfair that I will not say it."),
            enemy="golem", count=2, champion=("Mistr z kamene", "The Stone Master"), strength=2.8, goal=("Chodby Věže", "The Tower halls")),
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
            answers=["2 14", "2 10", "4 24", "3 21"],
            hint=("Nejdřív vyber čísla dělitelná dvěma, teprve potom je spočítej a sečti.", "First pick the numbers divisible by two, only then count and add them."),
            why=("Sudá jsou čtyřka a desítka: jsou dvě a dávají čtrnáct.", "The even ones are four and ten: two of them, adding to fourteen."),
            thanks=("Čtrnáct. To je přesně tolik, kolik ode mě chtějí za opravu knihovny.", "Fourteen. That is exactly what they want for mending the library.")),
        gather(("Listy z turnajové kroniky", "Pages of the Tourney Chronicle"),
            ("Vítr otevřel okno a rozfoukal kroniku po celém patře. Posbírej listy, jinak kronika tvrdí, že turnaj vyhrála slepice.",
             "The wind opened a window and blew the chronicle across the floor. Gather the pages or the chronicle will say a hen won the tourney."),
            ("Všech čtyři. Na jednom je před třiceti lety psáno: šampionka odchází, protože vyhrála, když neměla. Zajímavé.",
             "All four. One page from thirty years ago says: the champion retires, because she won when she should not have. Curious."),
            object="event_lectern", prompt=("Sebrat list", "Pick up the page"), count=4, goal=("Rozfoukané listy", "Blown pages")),
        delivery(("Poselství Tobiášovi", "Word to Tobias"),
            ("Vyřiď arcimágovi, že jsem našel v kronice poslední turnaj a že skončil prodejem výsledků. Řekni to potichu.",
             "Tell the archmage that I found the last tourney in the chronicle and it ended with results being sold. Say it quietly."),
            to=person("Učeň arcimága Jindřich", "Henry the Archmage's Pupil", "npc_villager"), prompt=("Předat zprávu", "Pass the word"),
            found=("Jindřich: Mistr to ví. Říká, že za tím byl muž s úsměvem a brýlemi. A že ho tehdy nikdo neposlouchal.",
                   "Henry: The master knows. He says a smiling man with spectacles was behind it, and nobody listened to him then.")),
    ])

    c.chain(8, person("Golemák Arnošt", "Ernest the Golem Maker", "npc_smith"),
        ("Golemy oslovuju jménem a oni mi neodpovídají, a právě za to je mám rád.", "I call my golems by name and they never answer, which is why I like them."), [
        repair(("Balvan u dílny", "The Boulder by the Workshop"),
            ("Balvan se skutálel před dílnu a golem si ho neumí podat. Učeň kouzlí, ale jeho funkce si půjčila proměnnou a ta se mezitím změnila. Pomoz mu.",
             "A boulder has rolled in front of the workshop and the golem cannot manage it. The apprentice is casting, but his function borrowed a variable that has changed since. Help him."),
            by=person("Učeň Benedikt", "Benedict the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Benediktovo kouzlo", "Fix Benedict's spell")),
        defend(("Cvičný golem na útěku", "The Practice Golem on the Loose"),
            ("Cvičný golem, co má soutěžícím dávat rány, se vzbudil a přivolal kamarády. Ubraň dílnu, než z mé práce zbude jen hromada kamení.",
             "The practice golem that is meant to spar with competitors has woken and called its friends. Defend the workshop before my work is a pile of rubble."),
            ("Golem sedí a mlčí. Dobrý golem. Příště ho zavážu k noze, dřív, než dostane nápady.",
             "The golem sits silent. Good golem. Next time I shall tie it by the foot before it gets ideas."),
            object="event_forge_blocks", prompt=("Uzavřít dílnu a bránit ji", "Shut the workshop and defend"), waves=[("golem", 1), ("skeleton", 3), ("golem", 2)],
            goal=("Golemova dílna", "The golem workshop")),
    ])

    c.chain(8, person("Věštkyně Kamila", "Camilla the Seer", "npc_monk"),
        ("Budoucnost vidím jen při lungách a pouze o svačině.", "I see the future only in a brew of tea and only at snack time."), [
        cache(("Věštecká skříňka", "The Seeing Box"),
            ("Mé věštecké kameny spí v skříňce a hlídá je hmyz. Bez nich nevidím, kdo lže o výsledcích, a to je teď práce, na kterou se stojí fronta.",
             "My seeing stones sleep in a box guarded by insects. Without them I cannot see who lies about results, and there is a queue for that job now."),
            ("Vidím! Muž s brýlemi prodává, co ještě nebylo, a kupují to ti, co chtějí vyhrát bez boje. Za to jsem chtěla zlaťák.",
             "I see! A man with spectacles sells what has not happened yet, and those who want to win without fighting buy it. I wanted a gold coin for that."),
            enemy="bug", guards=3, goal=("Věštecká skříňka", "The seeing box")),
        repair(("Trám v čajovně", "The Beam in the Tea Room"),
            ("V čajovně spadl trám na konvici a hosté čekají. Sousedka na něj kouzlí a zapomněla, že seřadit znamená seřadit, ne obrátit. Pomoz jí.",
             "A beam fell onto the teapot in the tea room and guests are waiting. My neighbour is casting and forgot that sorting is not reversing. Help her."),
            by=person("Sousedka Doubravka", "Dora next door", "npc_villager"), obstacle="log", prompt=("Opravit Doubravčino kouzlo", "Fix Dora's spell")),
    ])

    c.chain(8, person("Hodinář Florián", "Florian the Clockmaker", "npc_merchant"),
        ("Hodiny natahuju tak, aby šly všechny o minutu napřed. Ať nikdo nepřijde pozdě.", "I wind all my clocks a minute fast so nobody is ever late."), [
        scout(("Zastavené hodiny", "The Stopped Clock"),
            ("Věžní hodiny se zastavily přesně ve chvíli, kdy začalo losování. To se za třicet let nestalo. Jdi se na ciferník podívat.",
             "The tower clock stopped exactly when the draw began. It has not done that in thirty years. Go and look at the face."),
            ("Zaražené kolečko a v něm útržek sázkového lístku. Někdo chtěl, aby losování šlo pomaleji. Proč, to nevím, ale vyčistím to.",
             "A jammed wheel with a torn betting slip in it. Somebody wanted the draw to go slower. Why I cannot say, but I shall clean it out."),
            object="event_bell", prompt=("Zkontrolovat ciferník", "Check the clock face"),
            found=("Mezi zuby kola vězí žlutý útržek s číslem Nikda.", "A yellow scrap with the name Nobody is jammed between the cogs."),
            goal=("Věžní hodiny", "The tower clock")),
        gather(("Vypadlá kolečka", "Fallen Cogs"),
            ("Z hodin při zásahu vypadla kolečka. Najdi je na chodníku, jinak budou hodiny ukazovat jen ráno.",
             "Some cogs fell from the clock in the struggle. Find them on the walkway or the clock will show only mornings."),
            ("Tři kolečka, všechna mosazná. Jedno přebývá. Takové hodiny jsem nikdy neměl, tak tady někdo stavěl jiné.",
             "Three cogs, all brass. One is spare. I never made a clock that needs it, so somebody has been building another."),
            object="crate", prompt=("Sebrat kolečko", "Pick up the cog"), count=3, goal=("Chodník pod věží", "The walk below the tower")),
        hunt(("Rušitelé losování", "Draw Wreckers"),
            ("Skupina lapků chce losovací bubny rozbít a rozdat soupeře po svém. Zastav je, než se losování promění v bitku.",
             "A band of thugs wants to smash the draw drums and hand out opponents as they please. Stop them before the draw turns into a brawl."),
            ("Bubny stojí a losy jsou poctivé. Aspoň tyto. O zítřku se nesází, dokud je nenatáhnu.",
             "The drums stand and the draw is fair. This one at least. Nobody bets on tomorrow until I have wound them."),
            enemy="bandit", count=3, champion=("Bubeník Zlomil", "Drum Breaker"), strength=2.6, goal=("Losovací bubny", "The draw drums")),
    ])
