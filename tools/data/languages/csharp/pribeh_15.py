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
            object="find_shards", prompt=("Sebrat vzorek", "Pick up the sample"), count=4, goal=("Rozsypané vzorky", "Spilled samples")),
        defend(("Poslední sabotéři", "The Last Saboteurs"),
            ("Pankrác je pryč, ale jeho lidé o tom neslyšeli nebo si chtějí vyřídit poslední účet. Jdou rozbít ověřené zbraně. Nepusť je k bednám.",
             "Pancras is gone, but his men have not heard, or mean to settle one last account. They are coming to smash the tested weapons. Keep them away from the crates."),
            ("Bedny zůstaly celé a zbraně pod pečetí. Teď už ve finále nastoupí všichni s pravou výzbrojí.",
             "The crates are intact and the weapons still sealed. Everyone will fight with proper equipment in the final."),
            object="event_cargo", prompt=("Postavit se k výzbroji", "Stand by the checked weapons"), waves=[("bandit", 4), ("skeleton", 3), ("golem", 2)],
            goal=("Náklad s ověřenou výzbrojí", "The checked weapons shipment")),
    ], guild=True)

    c.chain(15, person("Kolář Oldřich", "Ulrich the Wheelwright", "npc_smith"),
        ("Kolo si nejdřív roztočím a poslouchám, jestli lže.", "I spin a wheel first and listen for whether it is lying."), [
        repair(("Vůz s kopími", "The Lance Cart"),
            ("Vůz s kopími na finále uvízl cestou od dílny. Můj syn kouzlí, ale vůz popojede o píď a zase stojí. Ukaž mu to.",
             "The cart of lances for the final is stuck on its way from the workshop. My son is casting, but the cart creeps a few inches and stops again. Show him."),
            by=person("Syn Matýsek", "Little Matthew", "npc_villager"), obstacle="cart", prompt=("Opravit Matýskovo kouzlo", "Fix Matthew's spell")),
        riddle(("Loukotě na zkoušku", "Spokes on Trial"),
            ("Napsal jsem si zkoušku, co má hlídat loukotě. Než jí uvěřím, řekni mi, co vypíše.",
             "I wrote a test to keep an eye on the spokes. Before I believe it, tell me what it prints."),
            by=person("Kolář Oldřich", "Ulrich the Wheelwright", "npc_smith"),
            question=("Jak dopadne výpis ze zkoušky loukotí?", "What does the spoke test print?"),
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
        gather(("Poztrácené loukoťové klíny", "Lost Wheel Wedges"),
            ("Nářadí s loukoťovými klíny se mi vysypalo u cesty. Posbírej ty svazečky, bez klínů je kolo jen kruh s nadějí.",
             "My tools and wheel wedges spilt by the road. Gather up the bundles. Without wedges, a wheel is just a circle with high hopes."),
            ("Všechny tři klíny. Kola budou držet i v posledním kole. Ve dvojím smyslu.",
             "All three wedges. The wheels will hold out to the last round. In both senses."),
            object="find_tools", prompt=("Zvednout klíny s nářadím", "Pick up the wedges and tools"), count=3, goal=("Nářadí u cesty", "The tools by the road")),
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
            enemy="golem", count=2, champion=("Rezoun", "Old Rust"), strength=3.2, goal=("Potulné cvičné figuríny", "The wandering practice dummies")),
    ])

    c.chain(15, person("Kreslič Jeroen", "Jerome the Draughtsman", "npc_monk"),
        ("Nejdřív nakreslím, jak to nemá vypadat, pak jak má.", "First I draw how it should not look, then how it should."), [
        scout(("Nákres finálového kruhu", "The Plan of the Final Ring"),
            ("Kreslil jsem kruh pro finále podle značky na runovém kameni u vody. Někdo mi na nákresu posunul čáru o krok. Zkontroluj značku, ať vím, kde se mám držet kamene.",
             "I used the mark on the rune stone by the water to plan the ring for the final. Someone moved a line on my plan by a pace. Check the mark so I know where to set the line."),
            ("Správně o krok vlevo, tam, kde jsou stopy hole. Tak jsem to nakreslil dobře, jen někdo jiný tam stál.",
             "Correct, a pace to the left, where the stick marks are. So I drew it well, only someone else stood there."),
            object="rune_stone_1", prompt=("Změřit čáru", "Measure the line"),
            found=("Čára vede o krok vlevo a u ní jsou kulaté důlky od hole.", "The line runs a pace to the left, with round dents from a stick beside it."),
            goal=("Značka pro vyměření kruhu", "The ring survey mark")),
        delivery(("Nákres pro Idu", "A Plan for Ida"),
            ("Vezmi opravený nákres Mistryni Idě. A dej pozor, aby se nezmačkal, jinak bude kruh šišatý.",
             "Take the corrected plan to Master Ida. Mind it does not crumple, or the ring will come out lopsided."),
            to=person("Pomocnice Kateřina", "Kate the Assistant", "npc_ada"), prompt=("Předat nákres", "Hand over the plan"),
            found=("Kateřina: Ida říká, že je to první nákres tohoto týdne, který nepotřebuje zkoušku. Pak ho stejně zkusila.",
                   "Kate: Ida says it is the first plan this week that needs no test. Then she tested it anyway.")),
        repair(("Kmen přes kruh", "The Trunk across the Ring"),
            ("Na dlažbu, kde jsme si značili kruh, spadl kmen. Moje žačka ho zkouší odvalit a kouzlo pokaždé skončí stejným zklamaným pufnutím. Pomoz jí.",
             "A tree fell across the paving where we marked out the ring. My pupil keeps trying to roll it clear, and each spell ends with the same sad little pop. Give her a hand."),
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
        hunt(("Slizy od laku", "Varnished Slimes"),
            ("Slizy mi vlezly do kádí s lakem a odplazily se k vodě. Teď se lesknou víc než rytíři. Vyžeň je, než lak ztuhne a obalí i břeh.",
             "Slimes got into my varnish vats and slithered off towards the water. They're shinier than the knights now. Drive them off before the varnish sets all over the bank."),
            ("Vyleštění byli, to se musí uznat. Jeden mi chybí, ten se asi přihlásil do turnaje.", "They did have a fine polish, I will grant that. One is missing, he has probably entered the tourney."),
            enemy="slime_blue", count=4, champion=("Lesklý Vavřínek", "Shiny Larry"), strength=3.0, goal=("Lesklí slizové u vody", "The shiny slimes by the water")),
    ])
