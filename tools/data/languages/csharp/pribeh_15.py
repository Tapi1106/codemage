"""Velký turnaj Sedmi praporů, oblast 15: Dílna nástrojů."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r15_main", ("Zbroj před finále", "Arms before the Final"),
        ("Soud uznal turnaj za platný a sázkaře poslal pryč, jenže po něm zůstaly zbraně, kterým nikdo nevěří. V Dílně nástrojů se každá zkusí, proměří a teprve pak vrátí do finále. "
         "Mistryně Ida radí nehádat, ale zkoušet. Pomoz dílně, aby na finálovém dni nic neprasklo.",
         "The court has declared the tourney valid and sent the bookmaker away, but he has left behind weapons nobody trusts. In the Tool Workshop each one is tried, measured and only then returned to the final. "
         "Master Ida advises testing instead of guessing. Help the workshop so that nothing cracks on the day."))

    c.chain(15, KORDULA, ("Paragraf šedesát: zbraň bez zkoušky je jen dlouhý předmět. Jsem na něj hrdá.", "Paragraph sixty: a weapon untested is merely a long object. I am proud of that one."), [
        cache(("Protokoly zkoušek", "The Test Records"),
            ("Zkušební protokoly leží v truhle a golemí stráž je nevydá. Zámek chce, aby zkouška zbraně prošla přesně tehdy, když má. Ta stará pouští i prasklé čepele. Oprav ji.",
             "The test records are in a chest and a golem guard will not hand them over. The lock wants the weapon test to pass exactly when it should. The old one lets cracked blades through. Mend it."),
            ("Tři meče by ve finále praskly, a já bych je byla podepsala. Paragraf šedesát bude mít dodatek.",
             "Three swords would have snapped in the final, and I would have signed for them. Paragraph sixty is getting an amendment."),
            enemy="golem", guards=1, prompt=("Opravit zkoušku zbraní", "Mend the weapon test"), goal=("Truhla s protokoly", "The records chest"),
            own=task(("Zbraň projde, jen když nemá žádnou prasklinu a váží od 2 do 5 liber včetně.", "A weapon passes only if it has no cracks and weighs from 2 to 5 pounds inclusive."),
                entry="Projde",
                starter=code("""
                    bool Projde(int praskliny, int vaha)
                    {
                        return praskliny == 0 || vaha >= 2 && vaha <= 5;
                    }
                """),
                solution=code("""
                    bool Projde(int praskliny, int vaha)
                    {
                        return praskliny == 0 && vaha >= 2 && vaha <= 5;
                    }
                """),
                tests=[show([0, 3], True), show([1, 3], False), hide([0, 5], True), hide([0, 6], False), hide([2, 9], False)])),
        gather(("Vzorky čepelí", "Blade Samples"),
            ("Z každé podezřelé zbraně jsem nechala odštípnout vzorek a učeň je vysypal. Sesbírej je, než je někdo zamete i se zkouškami.",
             "I had a sample chipped from every suspect weapon and the apprentice spilled them. Gather them before someone sweeps them up along with the test."),
            ("Čtyři vzorky, dva z lepenky natřené na stříbro. Barva byla dobrá, to se musí nechat.",
             "Four samples, two of them cardboard painted silver. The paint was good, I will give them that."),
            object="crystal_2", prompt=("Sebrat vzorek", "Pick up the sample"), count=4, goal=("Rozsypané vzorky", "Spilled samples")),
        defend(("Poslední sabotéři", "The Last Saboteurs"),
            ("Pankrác je pryč, ale jeho lidé o tom neslyšeli nebo si chtějí vyřídit poslední účet. Jdou rozbít ověřené zbraně. Nepusť je ke stojanu.",
             "Pancras is gone, but his men have not heard, or mean to settle one last account. They are coming to smash the tested weapons. Keep them from the rack."),
            ("Stojan stojí a paragraf taky. Teď už budou ve finále jen pravé zbraně. A jedna maska, o které se raději neptám.",
             "The rack stands and so does the paragraph. There will be only true weapons in the final now. And one mask I prefer not to ask about."),
            object="woodpile", prompt=("Postavit se ke stojanu", "Take your stand by the rack"), waves=[("bandit", 4), ("skeleton", 3), ("golem", 2)],
            goal=("Stojan s ověřenými zbraněmi", "The rack of tested weapons")),
    ], guild=True)

    c.chain(15, person("Kolář Oldřich", "Ulrich the Wheelwright", "npc_smith"),
        ("Kolo si nejdřív roztočím a poslouchám, jestli lže.", "I spin a wheel first and listen for whether it is lying."), [
        repair(("Vůz s kopími", "The Lance Cart"),
            ("Vůz s kopími na finále uvízl před dílnou. Můj syn kouzlí, ale cyklus mu skončí o jedno kopí dřív. Ukaž mu to.",
             "The cart of lances for the final is stuck outside the workshop. My son is casting, but his loop stops one lance early. Show him."),
            by=person("Syn Matýsek", "Little Matthew", "npc_villager"), obstacle="cart", prompt=("Opravit Matýskovo kouzlo", "Fix Matthew's spell")),
        riddle(("Loukotě na zkoušku", "Spokes on Trial"),
            ("Napsal jsem si zkoušku, co má hlídat loukotě. Než jí uvěřím, řekni mi, co vypíše.",
             "I wrote a test to keep an eye on the spokes. Before I believe it, tell me what it prints."),
            by=person("Kolář Oldřich", "Ulrich the Wheelwright", "npc_smith"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int[] loukote = { 8, 8, 7, 8 };
int chyby = 0;
for (int i = 1; i < loukote.Length; i++)
    if (loukote[i] != loukote[0]) chyby++;
Console.WriteLine($"{chyby} z {loukote.Length - 1}");
""",
            answers=["1 z 3", "1 z 4", "0 z 3", "2 z 3"],
            hint=("Cyklus začíná od druhé položky a všechny porovnává s první.", "The loop starts at the second item and compares each with the first."),
            why=("Liší se jen sedmička a porovnávají se tři položky.", "Only the seven differs, and three items are compared."),
            thanks=("Jedna vadná ze tří zkoušených. Tu jednu vyměním, a tu první jsem vlastně nezkusil. Hm.",
                    "One faulty out of three tried. I shall swap that one, and I never actually tested the first. Hm.")),
        gather(("Rozkutálená kola", "Runaway Wheels"),
            ("Kola od turnajových vozů se rozjela po dvoře. Posbírej loukoťové klíny, bez nich je kolo jen kruh s nadějí.",
             "The wheels of the tourney carts have rolled off across the yard. Gather the wedges, without them a wheel is only a hopeful circle."),
            ("Všechny tři klíny. Kola budou držet i v posledním kole. Ve dvojím smyslu.",
             "All three wedges. The wheels will hold out to the last round. In both senses."),
            object="log", prompt=("Sebrat klín", "Pick up the wedge"), count=3, goal=("Dvůr dílny", "The workshop yard")),
    ])

    c.chain(15, person("Brusička Vilemína", "Wilma the Grinder", "npc_villager"),
        ("Brousím jen při zpěvu, ticho otupuje ostří.", "I grind only while singing, silence dulls the edge."), [
        cache(("Brusný kámen", "The Whetstone"),
            ("Můj nejlepší brusný kámen zmizel do skříňky a brouci si v ní udělali hnízdo. Bez něj brousím o schody. Zažeň je.",
             "My best whetstone has vanished into a box and beetles have nested in it. Without it I am sharpening on the steps. Chase them off."),
            ("Kámen! Dnes nabrousím dvanáct mečů a jednu rukavici. Ano, rukavici, trenérka chtěla.",
             "The stone! Today I shall sharpen twelve swords and one glove. Yes, a glove, the coach asked."),
            enemy="bug", guards=3, goal=("Skříňka s kamenem", "The whetstone box")),
        hunt(("Zrezivělí strážci", "The Rusted Guards"),
            ("Staré cvičné figuríny z dílny se rozchodily a mávají tupými meči. Ten hlavní je tak rezavý, že skřípe z dálky. Sejmi je.",
             "The old practice dummies have started walking and wave blunt swords. The chief one is so rusty it squeaks from afar. Take them down."),
            ("Konečně ticho. Rezavého dám do šrotu a udělám z něj podkovy štěstí.", "Quiet at last. The rusty one goes to scrap and I shall make lucky horseshoes of him."),
            enemy="golem", count=2, champion=("Rezoun", "Old Rust"), strength=3.2, goal=("Sklad figurín", "The dummy store")),
    ])

    c.chain(15, person("Kreslič Jeroen", "Jerome the Draughtsman", "npc_monk"),
        ("Nejdřív nakreslím, jak to nemá vypadat, pak jak má.", "First I draw how it should not look, then how it should."), [
        scout(("Nákres finálového kruhu", "The Plan of the Final Ring"),
            ("Kreslil jsem kruh pro finále a někdo mi na nákresu posunul čáru o krok. Projdi místo a zjisti, kudy vede doopravdy.",
             "I drew up the ring for the final and someone has moved a line on my plan by a pace. Walk the place and find where it truly runs."),
            ("Správně o krok vlevo, tam, kde jsou stopy hole. Tak jsem to nakreslil dobře, jen někdo jiný tam stál.",
             "Correct, a pace to the left, where the stick marks are. So I drew it well, only someone else stood there."),
            object="rune_stone_1", prompt=("Změřit čáru", "Measure the line"),
            found=("Čára vede o krok vlevo a u ní jsou kulaté důlky od hole.", "The line runs a pace to the left, with round dents from a stick beside it."),
            goal=("Kruh pro finále", "The final ring")),
        delivery(("Nákres pro Idu", "A Plan for Ida"),
            ("Vezmi opravený nákres Mistryni Idě. A dej pozor, aby se nezmačkal, jinak bude kruh šišatý.",
             "Take the corrected plan to Master Ida. Mind it does not crumple, or the ring will come out lopsided."),
            to=person("Pomocnice Kateřina", "Kate the Assistant", "npc_ada"), prompt=("Předat nákres", "Hand over the plan"),
            found=("Kateřina: Ida říká, že je to první nákres tohoto týdne, který nepotřebuje zkoušku. Pak ho stejně zkusila.",
                   "Kate: Ida says it is the first plan this week that needs no test. Then she tested it anyway.")),
        repair(("Kmen přes kruh", "The Trunk across the Ring"),
            ("Do kruhu spadl kmen a moje žačka na něj kouzlí s tvrzením, které nemá nikdy selhat, a selže pokaždé. Pomoz jí.",
             "A trunk has fallen into the ring and my pupil is casting with a check that should never fail and fails every time. Help her."),
            by=person("Žačka Rozárka", "Rosie the Pupil", "npc_villager"), obstacle="log", prompt=("Opravit Rozárčino kouzlo", "Fix Rosie's spell")),
    ])

    c.chain(15, person("Lakýrník Severin", "Severin the Varnisher", "npc_merchant"),
        ("Lak zkouším na vlastním nose, pak teprve na štítu.", "I try varnish on my own nose before I try it on a shield."), [
        delivery(("Test pravosti", "A Test for Fakes"),
            ("Namíchal jsem tekutinu, která na lepence zezelená a na oceli nic. Zanes ji kontrolorovi, ať ji přelije přes zbytek zbraní.",
             "I mixed a liquid that turns green on cardboard and does nothing on steel. Take it to the checker to pour over the rest of the weapons."),
            to=person("Kontrolor Cyprián", "Cyprian the Checker", "npc_elder"), prompt=("Předat lahvičku", "Hand over the flask"),
            found=("Cyprián: Zezelenaly tři štíty a jedna Severinova čepice. Štíty vyřadím, o čepici se budeme bavit.",
                   "Cyprian: Three shields turned green and one of Severin's caps. The shields are out, the cap we shall discuss.")),
        hunt(("Slizy v lakovně", "Slimes in the Varnish Shop"),
            ("Slizy mi vlezly do kádí s lakem a teď se lesknou líp než rytíři. Vyžeň je, dřív než ztuhnou na podlaze.",
             "Slimes have crawled into my varnish vats and now shine better than knights. Drive them out before they set on the floor."),
            ("Vyleštění byli, to se musí uznat. Jeden mi chybí, ten se asi přihlásil do turnaje.", "They did have a fine polish, I will grant that. One is missing, he has probably entered the tourney."),
            enemy="slime_blue", count=4, champion=("Lesklý Vavřínek", "Shiny Larry"), strength=3.0, goal=("Lakovna", "The varnish shop")),
    ])
