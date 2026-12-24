"""Bratrstvo Hlubiny, oblast 12: sklad Dlužníků, první vrácené kameny a Čtrnáctce se vrací paměť (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
CTRNACTKA = person("Čtrnáctka", "Fourteen", "npc_knight")
RADKA = person("Počtářka Radka", "Rachel the Tallywoman", "npc_teacher")


def fill(c):
    c.main("r12_main", ("Sklad s dvojitými vraty", "The Store with the Double Gate"),
        ("Stopa z prázdných žádostí končí ve Skladech, kde je zboží tolik, že se v něm ztratí i sedm paměťových kamenů. Správkyně skladů Mira "
         "ukáže, jak najít věc rychle a neprohledávat všechno od začátku. Pomoz skladníkům a kameny najdeme dřív, než je někdo odveze.",
         "The trail of empty requests ends at the Warehouses, where there are so many goods that even seven memory stones can vanish among them. "
         "Quartermaster Mira will show how to find a thing fast without searching from the start every time. Help the warehouse folk and we will find the stones before someone carts them off."))

    c.chain(12, LUDMILA, ("Kámen poznám podle zvuku. Ťuk dutě, ťuk plně, a je jasno.", "I know a stone by its sound. A hollow tap, a full tap, and it is settled."), [
        cache(("Komín před vraty", "The Stack by the Gate"),
            ("Za dvojitými vraty stojí komín beden a jeho zámek chce vědět, kolik beden v něm zbylo. Někdo nosil nahoru a někdo bral z vrchu. "
             "Stráže vyžeň, spočítej to a otevři.",
             "Behind the double gate stands a stack of crates, and its lock wants to know how many are left in it. Some went on top and some were taken off. "
             "Run off the guards, count and open it."),
            ("Kameny! Tři kousky v seně, ťuk plně, ťuk plně, ťuk plně. Zbytek odvezli, ale tyhle se vracejí domů.",
             "Stones! Three of them in the straw: full tap, full tap, full tap. The rest have been carted off, but these are going home."),
            enemy="bandit", guards=2, prompt=("Spočítat bedny v komínu", "Count the crates in the stack"),
            own=task(("Kladné číslo v poli znamená položit bednu navrch, nula znamená sundat vrchní. Z prázdného komína se nic nesundá. Vrať, kolik beden nakonec zbude.",
                      "A positive number in the array means put a crate on top, zero means take the top one off. Nothing comes off an empty stack. Return how many crates remain at the end."),
                entry="zbylo",
                starter="int zbylo(const int udalosti[], int n) {\n    int vyska = 0;\n    for (int i = 0; i < n; i++) {\n        if (udalosti[i] > 0) vyska++;\n        else vyska--;\n    }\n    return vyska;\n}\n",
                solution="int zbylo(const int udalosti[], int n) {\n    int vyska = 0;\n    for (int i = 0; i < n; i++) {\n        if (udalosti[i] > 0) vyska++;\n        else if (vyska > 0) vyska--;\n    }\n    return vyska;\n}\n",
                tests=[{"args": [[5, 3, 0], 3], "expect": 1, "visible": True}, {"args": [[0, 7], 2], "expect": 1, "visible": True},
                       {"args": [[0, 0], 2], "expect": 0, "visible": False}, {"args": [[2], 0], "expect": 0, "visible": False}]),
            goal=("Komín beden", "The stack of crates")),
        delivery(("Kámen pro Čtrnáctku", "A Stone for Fourteen"),
            ("Jeden ze tří kamenů patří do hrudi Čtrnáctky, cítím to v kladívku. Dones jí ho. A nepouštěj ho, je těžší, než vypadá.",
             "One of the three stones belongs in Fourteen's chest, my hammer says so. Take it to Fourteen. And do not drop it, it is heavier than it looks."),
            to=CTRNACTKA, prompt=("Vrátit kámen", "Give back the stone"),
            found=("Čtrnáctka přiloží kámen k hrudi a chvíli mlčí. „OSM,“ řekne potom. „Štítek osm. Teď už ho vím. DOTAZ: proč mě to tak hřeje?“",
                   "Fourteen presses the stone to its chest and is quiet a while. \"EIGHT,\" it says. \"Plate eight. I know it now. QUERY: why does it warm me so?\"")),
        defend(("Vozík s kameny", "The Cart of Stones"),
            ("Zbylé dva kameny musím dopravit k šachtám. Dlužníci to vědí a čekají za rohem. Zapal pochodeň u vozíku a ubraň ho, než zapřáhnu.",
             "I have to get the other two stones to their shafts. The Debtors know and wait round the corner. Light the torch by the cart and guard it while I hitch up."),
            ("Kameny odjely a jeden lapka zakřičel: „Vilma vám to nedaruje!“ To jméno znám. Dneska už o tom nemluvme.",
             "The stones are on their way and one bandit yelled: \"Wilma will not give you this!\" I know that name. Let us not talk about it any more today."),
            object="torch", prompt=("Zapálit pochodeň a bránit vozík", "Light the torch and guard the cart"),
            waves=[("bandit", 3), ("goblin", 3), ("bandit", 4)],
            found=("Vozík je naložený a lapkové utíkají k dýmu, který se táhne od Kovárny.", "The cart is loaded and the bandits flee toward the smoke drifting from the Forge."),
            goal=("Vozík s kameny", "The stone cart")),
    ], guild=True)

    c.chain(12, person("Nosič Standa", "Stan the Porter", "npc_villager"),
        ("Bednu poznám podle toho, kolik mě bude bolet.", "I know a crate by how much it is going to hurt."), [
        repair(("Vůz v uličce", "A Cart in the Aisle"),
            ("Mezi regály uvízl vozík a přes něj se nikam nedá. Kolega na něj poslal kouzlo, které ani nezablikalo. Pomoz mi, záda to už nedávají.",
             "A cart is stuck between the racks and nothing gets past. My mate sent a spell at it that did not even flicker. Help me, my back has had enough."),
            by=person("Kolega Kamil", "Ken the Mate", "npc_merchant"), obstacle="cart", prompt=("Opravit Kamilovo kouzlo", "Fix Ken's spell")),
        hunt(("Goblini v regálech", "Goblins in the Racks"),
            ("Goblini se nastěhovali mezi police a hrají si s bednami na schovávanou. Vyžeň je, než mi schovají i oběd.",
             "Goblins have moved in among the shelves and are playing hide and seek with the crates. Drive them out before they hide my lunch too."),
            ("Oběd jsem našel. V jednom regálu, pod štítkem „cihly“. Takový je život skladníka.",
             "I found my lunch. In one rack, under the label \"bricks\". Such is a porter's life."),
            enemy="goblin", count=4, champion=("Bednožrout", "Crate Gobbler"), strength=3.2, goal=("Regály s goblinami", "The goblin racks")),
    ])

    c.chain(12, RADKA, ("Spočítám cokoli, co stojí v řadě. Co stojí v kruhu, to mě mate.", "I can count anything that stands in a row. Things in a circle confuse me."), [
        riddle(("Poslední navrch", "Last On, First Off"),
            ("Mám na papíře komín beden a hádám se s nosičem, co je nahoře. Rozhodni.",
             "I have a stack of crates on paper and argue with the porter about what is on top. Settle it."),
            by=RADKA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int bedny[5] = {4, 8}, n = 2;
    bedny[n++] = 6;
    bedny[n++] = 9;
    n--;
    printf("%d %d", bedny[n - 1], n);
}
""",
            answers=["6 3", "9 3", "6 4", "8 2"],
            hint=("Nahoře je bedna na místě n minus jedna. Spočítej, jaké n zůstane po posledním řádku se dvěma minusy.",
                  "The top crate is at position n minus one. Work out what n is left after the line with the two minus signs."),
            why=("Po dvou vloženích je n čtyři, snížením na tři se vrchní bedna posune o jednu dolů a je to šestka.",
                 "After two pushes n is four, lowering it to three moves the top down by one and that is the six."),
            thanks=("Šestka a tři bedny. Nosič mi dluží pivo, takže teď zase někdo něco dluží.", "Six on top, three crates. The porter owes me a beer, so now someone owes something again.")),
        delivery(("Účet pro Miru", "A Bill for Mira"),
            ("Spočítala jsem, kolik beden se ze skladu ztratilo, a je to víc, než by Mira chtěla vědět. Dones jí ten účet, já u toho být nechci.",
             "I have counted how many crates vanished from the store, and it is more than Mira would like to know. Take her the bill, I would rather not be there."),
            to=person("Správkyně skladů Mira", "Quartermaster Mira", "npc_elder"), prompt=("Předat účet", "Hand over the bill"),
            found=("Mira: Osmačtyřicet beden. Ta čísla mě budí. Řekni Radce, že je skvělá a že se o tom nebudeme bavit do zítřka.",
                   "Mira: Forty-eight crates. Numbers like that wake me. Tell Rachel she is splendid and we shall not discuss it until tomorrow.")),
    ])

    c.chain(12, person("Hlídač skladu Bohumil", "Bart the Store Watchman", "npc_guard"),
        ("Na noční si nosím dva chleby, jeden na noc a jeden pro zloděje, ať neodchází s prázdnou.", "On nights I carry two loaves, one for me and one for the thief, so he need not leave empty-handed."), [
        defend(("Vrata v noci", "The Gate by Night"),
            ("Dnes v noci se pokusí skřeti vylomit zadní vrata. Rozsviť lucernu a drž je venku, dokud neuvidíme ráno.",
             "Tonight goblins will try to break the back gate. Light the lantern and keep them out till we see morning."),
            ("Vrata drží a chleba mi zbyl. Skřeti ho odmítli, asi ho považovali za past.",
             "The gate held and I still have the loaf. The goblins turned it down, they took it for a trap."),
            object="lantern_post", prompt=("Rozsvítit lucernu a bránit vrata", "Light the lantern and guard the gate"),
            waves=[("goblin", 3), ("goblin", 4)], goal=("Zadní vrata", "The back gate")),
        cache(("Skříňka s klíči", "The Key Box"),
            ("Klíče od skladu jsou ve skříňce a kolem ní obchází golem. Kdo ho tam dal, neví nikdo. Zažeň ho a otevři.",
             "The store keys are in a box and a golem paces round it. Nobody knows who put it there. Drive it off and open the box."),
            ("Všechny klíče! Jen ten od sklepa je celý od vosku, někdo si ho obtiskl. Zítra vyměním zámek.",
             "All the keys! Only the cellar key is all waxy, somebody has taken an impression. I shall change the lock tomorrow."),
            enemy="golem", guards=1, goal=("Skříňka s klíči", "The key box")),
    ])

    c.chain(12, person("Zásobovač Zdeněk", "Sidney the Supplier", "npc_merchant"),
        ("Objednávám všechno po tuctu, i když chci jeden kus.", "I order everything by the dozen, even when I want one."), [
        gather(("Sudy po dvoře", "Barrels across the Yard"),
            ("Vrata se otřásla a sudy se rozkutálely po celém dvoře. Posbírej je, než se z nich stane tucet malých sudů.",
             "The gate shuddered and the barrels rolled all over the yard. Gather them before they turn into a dozen small barrels."),
            ("Šest sudů! Objednal jsem šest, a přitom mám dvanáct faktur. Tady se krade i na papíře.",
             "Six barrels! I ordered six and have twelve invoices. Theft goes on even on paper here."),
            object="barrel", prompt=("Zastavit sud", "Catch the barrel"), count=6, goal=("Dvůr se sudy", "The barrel yard")),
        repair(("Trám před rampou", "A Beam before the Ramp"),
            ("Trám se uvolnil z regálu a padl před rampu. Zkusil jsem na něj kouzlo z příručky a trám si ji zjevně nepřečetl. Oprav mi ho.",
             "A beam broke loose from a rack and fell before the loading ramp. I tried a spell from the handbook and the beam plainly has not read it. Fix it for me."),
            by=person("Zásobovač Zdeněk", "Sidney the Supplier", "npc_merchant"), obstacle="log", prompt=("Opravit Zdeňkovo kouzlo", "Fix Sidney's spell")),
    ])

    c.chain(12, person("Balička Květa", "Flora the Packer", "npc_ada"),
        ("Každý balík převážu třikrát. Čtvrtý uzel je pro štěstí.", "I tie every parcel three times. The fourth knot is for luck."), [
        scout(("Balíky bez adresáta", "Parcels with No Addressee"),
            ("V koutě skladu leží hromada balíků, které nikdo nepřijal a nikdo neposlal. Podívej se, co je na nich. Já je balit nezačnu, dokud nevím, čí jsou.",
             "A heap of parcels sits in the corner that nobody accepted and nobody sent. Take a look at them. I shall not start packing until I know whose they are."),
            ("Uvnitř seno a na štítku „vrátit do jara“? Tak je necháme zabalené a jaro jim ukážeme.",
             "Straw inside and a label reading \"return by spring\"? We shall leave them wrapped and show them a spring."),
            object="event_cargo", prompt=("Prohlédnout balíky", "Inspect the parcels"),
            found=("Balíky jsou prázdné, vystlané senem, a každý má stejný štítek: „Vrátit do jara.“",
                   "The parcels are empty, lined with straw, and every one carries the same label: \"Return by spring.\""),
            goal=("Kout s balíky", "The parcel corner")),
        cache(("Truhla s provazy", "The Chest of Twine"),
            ("Provazy mám v truhle a tu teď hlídá lapka, který si je plete s poklady. Zažeň ho a otevři ji, ať můžu balit.",
             "My twine lives in a chest, now guarded by a bandit who takes it for treasure. Chase him off and open it so I can get packing."),
            ("Provazy! Za to ti zabalím svačinu. S třemi uzly a jedním pro štěstí.",
             "Twine! For that I shall wrap you a snack. With three knots and one for luck."),
            enemy="bandit", guards=1, goal=("Truhla s provazy", "The twine chest")),
    ])
