"""Kávová kompanie, oblast 10: přístav pod Branou, počítání beden a Pepík jako zvěd."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
PEPIK = person("Plavčík Pepík", "Joey the Deckhand", "npc_villager")


def fill(j):
    j.main("r10_main", ("Přístav za Branou", "The Port beyond the Gate"),
        ("Rozálie utekla z Jádra do přístavu za Branou Překladače a tam už otevírá svou stanici. Za Branou kouzla nepočítá herní svět, ale skutečný překladač, a programy čtou vstup a píšou výstup. "
         "Strážkyně Brány tě pustí, až to zvládneš.",
         "Rosalie fled the Core to the port beyond the Compiler Gate and is opening her station there. Past the Gate spells are reckoned not by the game world but by a real compiler, and programs read input and write output. "
         "The Gatekeeper lets you through once you can do it."))

    j.chain(10, PEPIK, ("Vodu nemám rád. Proto mám na ni největší respekt.", "I dislike water. So I respect it most."), [
        gather(("Bedny na molu", "Crates on the Pier"),
            ("Kapitánka potřebuje vědět, kolik beden Levná ruka dovezla. Jsou po celém molu. Posbírej jejich štítky, ať můžu počítat.",
             "The captain needs to know how many crates the Cheap Hand brought. They are all over the pier. Collect their tags so I can count."),
            ("Čtyřicet dva. Kompanie má čtyři. A na štítcích je všude napsáno jenom KÁVA, i na bednách s pilinami.",
             "Forty-two. The company has four. And every tag says only COFFEE, even on the sawdust crates."),
            object="crate", prompt=("Sebrat štítek", "Pick up a tag"), count=4, goal=("Přístavní molo", "The pier")),
        scout(("Loď na kotvě", "The Ship at Anchor"),
            ("Jdu k nim jako plavčík. Nejdřív ale potřebuju vědět, kdy odplouvá jejich loď. Běž se podívat k přivazovacímu kůlu, je tam rozpis. Bojím se té vody, tak tam jdi ty.",
             "I am going to join them as a deckhand. First I need to know when their ship sails. Go check the schedule by the mooring post. I fear that water, so you go."),
            ("Zítra za úsvitu. A potřebují plavčíka. Tak to je jasné. Obleču si nejhorší košili, ať mi věří.",
             "Tomorrow at dawn. And they need a deckhand. That settles it. I shall wear my worst shirt so they believe me."),
            object="mooring_post", prompt=("Přečíst rozpis", "Read the schedule"),
            found=("Na kůlu visí papír: LEVNÁ RUKA ODPLOUVÁ ZA ÚSVITU. PLAVČÍK VÍTÁN.", "A paper on the post: THE CHEAP HAND SAILS AT DAWN. DECKHAND WANTED."),
            goal=("Přivazovací kůl", "The mooring post")),
        defend(("Zbojníci na nábřeží", "Bandits on the Quay"),
            ("Pepík musí na palubu nepozorovaně, a na nábřeží se potulují chlapi, kteří hledají zvědy. Zaměstnej je, ať projde.",
             "Joey must board unseen and men hunting spies loiter on the quay. Keep them busy so he gets by."),
            ("Pepík je na palubě. Zamával mi kbelíkem a zbledl. Zpátky už nemůže, držme mu palce.",
             "Joey is aboard. He waved a bucket and turned pale. No going back now, let us keep our fingers crossed."),
            object="banner_1", prompt=("Rozptýlit zbojníky", "Draw the bandits' eye"),
            waves=[("bandit", 3), ("bandit", 4), ("goblin", 2)], goal=("Nábřeží", "The quay")),
    ], guild=True)

    j.chain(10, person("Spojovač Rudolf Uzlík", "Rudolf Knot the Linker", "npc_smith"),
        ("Lana vážu do dvojitých uzlů. Jeden pro jistotu a druhý pro jistotu té jistoty.", "I tie ropes in double knots. One to be sure and one to be sure of the sureness."), [
        repair(("Vůz na lanovce", "The Cart on the Ropeway"),
            ("Kladka mi shodila vůz přímo na cestu k molu. Můj pomocník na něj čaruje a kola se točí naprázdno. Oprav to.",
             "The pulley dumped a cart onto the path to the pier. My helper casts at it and the wheels spin idle. Fix it."),
            by=person("Pomocník Čestmír", "Chester the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Čestmírovo kouzlo", "Fix Chester's spell")),
        cache(("Kniha uzlů", "The Ledger of Knots"),
            ("Seznam uzlů mám v bedně, ale brouci si ji oblíbili jako pelíšek. Otevři ji, ať poznám, který uzel patří k které lodi.",
             "My list of knots is in a box that beetles adopted as a bed. Open it so I know which knot belongs to which ship."),
            ("Uzel na té cizí lodi je školní a špatný. Uvolní se za vlny. To jim neporadím.",
             "The knot on that stranger's ship is schoolboy and wrong. It will slip in a swell. I shall not tell them."),
            enemy="bug", guards=2,
            own=task(("Na řádku jsou váhy beden oddělené čárkou. Vrať, kolik jich tam je.",
                      "The line holds crate weights separated by commas. Return how many there are."),
                     entry="beden", starter="int beden(String radek) {\n    return radek.length();\n}\n",
                     solution="int beden(String radek) {\n    return radek.split(\",\").length;\n}\n",
                     tests=[show(["12,7,9"], 3), show(["5"], 1), hide(["100,200"], 2)]),
            goal=("Bedna uzlů", "The knot box")),
    ])

    j.chain(10, person("Kurýrka Jindřiška Poštolka", "Henrietta Kestrel the Courier", "npc_messenger"),
        ("Balíky nosím v náručí a novinky v kapse. Novinky jsou lehčí.", "Parcels I carry in my arms, news in my pocket. News weighs less."), [
        delivery(("Zapečetěná objednávka", "A Sealed Order"),
            ("Vydávám objednávku na pytle pro výdejčího v přístavu a nesmím ji pustit z ruky jinému, než komu patří. Jenže jeho strážný mě nepustí a tebe ano. Zanes mu ji.",
             "I carry an order for the dispatcher at the port and may hand it only to the right man. His guard will not let me pass. He will let you. Deliver it."),
            to=person("Výdejčí Hubert", "Hubert the Dispatcher", "npc_merchant"), prompt=("Předat objednávku", "Hand over the order"),
            found=("Hubert: Sto pytlů kávy na jméno Levná ruka. A platí se zlatem, co smrdí po pilinách.", "Hubert: A hundred sacks of coffee to the Cheap Hand. Paid in gold that smells of sawdust.")),
        riddle(("Dva řádky ze vstupu", "Two Lines of Input"),
            ("Tlumočník Jeremiáš mi ukázal program, který sečte čísla z textu. Říká, že vyjde deset. Poslechni ho.",
             "Jeremiah the interpreter showed me a program that adds numbers from text. He says it gives ten. Hear him."),
            by=person("Tlumočník Jeremiáš", "Jeremiah the Interpreter", "npc_teacher"),
            question=("Text se rozdělí mezerami a čísla se sečtou. Co vyjde?", "The text is split on spaces and the numbers added. What comes out?"),
            code="""
void main() {
    String radek = "3 4 5";
    int soucet = 0;
    for (String s : radek.split(" ")) {
        soucet += Integer.parseInt(s);
    }
    IO.println(soucet);
}
""",
            answers=["12", "345", "3", "9"],
            hint=("Z každého kusu se udělá číslo, ne písmeno. Potom se sčítá.", "Each piece becomes a number, not a letter. Then they are added."),
            why=("Přesně. Parsování udělá z textu čísla a součet je dvanáct.", "Exactly. Parsing turns text into numbers and the sum is twelve."),
            thanks=("Tak to není deset. Beru zpátky, co jsem tvrdil, a začnu počítat poctivě.", "So not ten. I take it back and shall count honestly from now on.")),
    ])

    j.chain(10, person("Kovář ozdob Zbyněk Krúžek", "Zbynek Hoop the Forgemaster", "npc_smith"),
        ("Kujeme ozdoby a klíny. Ozdoby nikdo nechce, ale vypadají dobře.", "We forge ornaments and wedges. Nobody wants the ornaments but they look fine."), [
        hunt(("Zloději z přístavu", "Harbour Thieves"),
            ("Skřeti kradou kovové spony z mola a kompanie by si tam ráda postavila pult. Vyžeň je.",
             "Goblins pilfer the iron clasps from the pier where the company wants a counter. Drive them off."),
            ("Molo drží pohromadě a i ty spony. Pult můžeme postavit.",
             "The pier holds together, clasps and all. The counter can go up."),
            enemy="goblin", count=4, champion=("Sponkař", "Clasper"), strength=2.6, goal=("Skřetí kouty", "Goblin corners")),
        cache(("Kovadlinka v bedně", "The Little Anvil"),
            ("Malou kovadlinku jsem uložil do bedny a ta se zasekla a sedí na ní slizové. Bez ní spony neopravím.",
             "I packed a little anvil in a box that jammed, with slimes perched on it. Without it I cannot mend the clasps."),
            ("Kovadlinka je celá. Na ní poprvé vykovám hrnek ze železa. To pro Johanu.",
             "The anvil is whole. I shall forge my first iron mug on it. For Joanna."),
            enemy="slime", guards=3, goal=("Bedna s kovadlinkou", "The anvil box")),
    ])

    j.chain(10, person("Strážkyně majáku v přístavu Vlasta Pochodeňová", "Vlasta Torch the Harbour Keeper", "npc_guard"),
        ("Když zapálím lampu, loď mi na ni zamává. Kolikrát, to nevím.", "When I light the lamp a ship waves at it. How often I do not know."), [
        repair(("Kláda na přístavní cestě", "The Log on the Harbour Road"),
            ("Obří kláda spadla z povozu a ucpala cestu od Brány k majáku. Námořník na ni čaruje a zpívá při tom, jenže kouzlo se nechytá. Oprav ho.",
             "A huge log fell off a wagon and blocks the road from the Gate to the lighthouse. A sailor casts and sings at it, but the spell won't bite. Fix it."),
            by=person("Námořník Antonín", "Tony the Sailor", "npc_villager"), obstacle="log", prompt=("Opravit Antonínovo kouzlo", "Fix Tony's spell")),
        scout(("Světlo, které mizí", "The Fading Light"),
            ("V noci mi světlo na majáku mrkne, ale nikdo u něj není. Jdi se podívat, co se tam děje.",
             "At night my lighthouse light blinks with nobody there. Go see what goes on."),
            ("Někdo mu přivázal hrnek na lano jako signál. S rukou na dně. Takže Rozálie dává znamení i přes moře.",
             "Someone tied a mug to the rope as a signal. A hand on its base. So Rosalie signals across the sea too."),
            object="lantern_post", prompt=("Prohlédnout lampu", "Inspect the lamp"),
            found=("Na lanu visí hrnek s rukou, který při větru zakrývá světlo.", "A mug with a hand hangs from the rope and covers the light when the wind blows."),
            goal=("Lampa na molu", "The pier lamp")),
    ])

    j.chain(10, person("Stará rybářka Markyta Šupinová", "Margery Scale the Old Fisher", "npc_villager"),
        ("Sítě spravuju poslepu. Oči šetřím na novinky.", "I mend nets blind. I save my eyes for news."), [
        gather(("Zapomenuté sítě", "Forgotten Nets"),
            ("Po jejich stánku rybáři zapomněli, kam dali sítě. Po molu leží zamotané. Posbírej je, než je vítr shodí do vody.",
             "After their stall the fishers forgot where they left their nets. They lie tangled along the pier. Gather them before the wind drops them in."),
            ("Tři sítě a v jedné ryba, která má očividně dobrou paměť, pamatuje si, že nechtěla.",
             "Three nets, and in one a fish with clearly good memory, who remembers not wanting to be there."),
            object="mooring_post", prompt=("Vytáhnout síť", "Pull out a net"), count=3, goal=("Zamotané sítě", "Tangled nets")),
        delivery(("Sušené ryby na cestu", "Dried Fish for the Voyage"),
            ("Slyšela jsem, že ten váš kluk pluje s tou druhou. Ať neumře hlady. Dej mu ryby přes strážného u lodi.",
             "I heard your lad sails with the other lot. May he not starve. Pass him fish through the man by the ship."),
            to=person("Strážný u lodi Lubomír", "Lubor by the Ship", "npc_guard"), prompt=("Podat ryby", "Pass the fish"),
            found=("Lubomír: Pro plavčíka? Ten se třese jako list, ale ryby si vzal.", "Lubor: For the deckhand? He trembles like a leaf, but he took the fish.")),
    ])
