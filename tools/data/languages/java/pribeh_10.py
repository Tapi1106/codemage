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
        gather(("Štítky z beden", "Tags off the Crates"),
            ("Kapitánka potřebuje vědět, kolik beden Levná ruka dovezla. Při vykládce z nich popadaly štítky a vítr je roznesl. Posbírej je, ať můžu počítat.",
             "The captain needs to know how many crates the Cheap Hand brought. The tags fell off while they unloaded and the wind scattered them. Collect them so I can count."),
            ("Podle čísel na štítcích dvaačtyřicet beden. Kompanie má čtyři. A všude je napsáno jenom KÁVA, i u těch s pilinami.",
             "Going by the numbers on the tags, forty-two crates. The company has four. And every tag says only COFFEE, even for the sawdust ones."),
            object="find_papers", prompt=("Sebrat štítek", "Pick up a tag"), count=4, goal=("Místo vykládky", "The unloading ground")),
        scout(("Kdy odplouvají", "When Do They Sail"),
            ("Nechám se k nim najmout jako plavčík. Nejdřív ale potřebuju vědět, kdy jim odplouvá loď. Rozpis visí na přivazovacím kůlu. K vodě nepůjdu dřív, než musím, tak tam běž ty.",
             "I am going to sign on with them as a deckhand. First I need to know when their ship sails. The schedule hangs on the mooring post. "
             "I will not go near the water before I must, so you go."),
            ("Zítra za úsvitu. A potřebují plavčíka. Tak to je jasné. Obleču si nejhorší košili, ať mi věří.",
             "Tomorrow at dawn. And they need a deckhand. That settles it. I shall wear my worst shirt so they believe me."),
            object="mooring_post", prompt=("Přečíst rozpis", "Read the schedule"),
            found=("Na kůlu visí papír: LEVNÁ RUKA ODPLOUVÁ ZA ÚSVITU. PLAVČÍK VÍTÁN.", "A paper on the post: THE CHEAP HAND SAILS AT DAWN. DECKHAND WANTED."),
            goal=("Přivazovací kůl", "The mooring post")),
        defend(("Hlídači zvědů", "The Spy Catchers"),
            ("Na palubu se musím dostat nenápadně, jenže cestu k lodi hlídají chlapi, co loví zvědy. Zaměstnej je, ať projdu.",
             "I have to get aboard unnoticed, but men hunting for spies watch the way to the ship. Keep them busy so I can slip past."),
            ("Jsem na palubě. Kdybys mě viděl mávat kbelíkem, jsem to já a je mi zle. Zpátky už nemůžu, tak mi drž palce.",
             "I am aboard. If you see someone waving a bucket, it is me and I feel sick. No going back now, so keep your fingers crossed."),
            object="banner_1", prompt=("Rozptýlit zbojníky", "Draw the bandits' eye"),
            waves=[("bandit", 3), ("bandit", 4), ("goblin", 2)], goal=("Cesta k lodi", "The way to the ship")),
    ], guild=True)

    j.chain(10, person("Spojovač Rudolf Uzlík", "Rudolf Knot the Linker", "npc_smith"),
        ("Lana vážu do dvojitých uzlů. Jeden pro jistotu a druhý pro jistotu té jistoty.", "I tie ropes in double knots. One to be sure and one to be sure of the sureness."), [
        repair(("Vůz pod kladkou", "The Cart under the Pulley"),
            ("Kladka mi shodila vůz přímo na cestu k přístavu. Můj pomocník na něj čaruje a kola se točí naprázdno. Oprav to.",
             "The pulley dumped a cart right onto the road to the port. My helper casts at it and the wheels spin idle. Fix it."),
            by=person("Pomocník Čestmír", "Chester the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Čestmírovo kouzlo", "Fix Chester's spell")),
        cache(("Kniha uzlů", "The Ledger of Knots"),
            ("Seznam uzlů mám v bedně, ale brouci si ji oblíbili jako pelíšek. Otevři ji, ať poznám, který uzel patří k které lodi.",
             "My list of knots is in a box that beetles adopted as a bed. Open it so I know which knot belongs to which ship."),
            ("Na té cizí lodi mají uzel uvázaný jako od školáka. Ve vlnách povolí. Radit jim nebudu.",
             "That strangers' ship has a schoolboy knot on it. It will slip in a swell. I shall not advise them."),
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
            ("Nesu objednávku na pytle pro přístavního výdejčího a smím ji dát jen jemu do ruky. Jeho strážný mě nepustí, ale tebe ano. Zanes mu ji.",
             "I carry an order for sacks to the dispatcher at the port and may put it only into his own hand. His guard will not let me pass, but he will let you. Deliver it."),
            to=person("Výdejčí Hubert", "Hubert the Dispatcher", "npc_merchant"), prompt=("Předat objednávku", "Hand over the order"),
            found=("Hubert: Sto pytlů kávy na jméno Levná ruka. A platí se zlatem, co smrdí po pilinách.", "Hubert: A hundred sacks of coffee to the Cheap Hand. Paid in gold that smells of sawdust.")),
        riddle(("Čísla z jednoho řádku", "Numbers on One Line"),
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
        ("Kuju ozdoby a klíny. Ozdoby nikdo nechce, ale vypadají dobře.", "I forge ornaments and wedges. Nobody wants the ornaments but they look fine."), [
        hunt(("Zloději z přístavu", "Harbour Thieves"),
            ("Skřeti mi kradou železné spony, které jsem vykoval na nové molo, a bez nich tam kompanie pult nepostaví. Vyžeň je.",
             "Goblins are stealing the iron clasps I forged for the new pier, and without them the company cannot put a counter there. Drive them off."),
            ("Spony jsou zpátky. Molo bude držet a pult na něm taky.",
             "The clasps are back. The pier will hold, and so will the counter on it."),
            enemy="goblin", count=4, champion=("Sponkař", "Clasper"), strength=2.6, goal=("Skřetí skrýš", "The goblin hideout")),
        cache(("Kovadlinka v bedně", "The Little Anvil"),
            ("Malou kovadlinku jsem uložil do bedny a ta se zasekla a sedí na ní slizové. Bez ní spony neopravím.",
             "I packed a little anvil in a box that jammed, with slimes perched on it. Without it I cannot mend the clasps."),
            ("Kovadlinka je celá. Na ní poprvé vykovám hrnek ze železa. To pro Johanu.",
             "The anvil is whole. I shall forge my first iron mug on it. For Joanna."),
            enemy="slime", guards=3, goal=("Bedna s kovadlinkou", "The anvil box")),
    ])

    j.chain(10, person("Strážkyně majáku v přístavu Vlasta Pochodeňová", "Vlasta Torch the Harbour Keeper", "npc_guard"),
        ("Když rozsvítím, lodě mi mávají. Kolikrát, to nepočítám.", "When I light up, ships wave to me. How often, I do not count."), [
        repair(("Kláda na přístavní cestě", "The Log on the Harbour Road"),
            ("Obří kláda spadla z povozu a ucpala cestu od Brány k majáku. Námořník na ni čaruje a zpívá při tom, jenže kouzlo se nechytá. Oprav ho.",
             "A huge log fell off a wagon and blocks the road from the Gate to the lighthouse. A sailor casts and sings at it, but the spell won't bite. Fix it."),
            by=person("Námořník Antonín", "Tony the Sailor", "npc_villager"), obstacle="log", prompt=("Opravit Antonínovo kouzlo", "Fix Tony's spell")),
        scout(("Světlo, které mizí", "The Fading Light"),
            ("V noci mi světlo na majáku mrkne, ale nikdo u něj není. Jdi se podívat, co se tam děje.",
             "At night my lighthouse light blinks with nobody there. Go see what goes on."),
            ("Někdo k lampě přivázal hrnek s rukou na dně. Takže Rozálie dává znamení i přes moře.",
             "Someone tied a mug to the lamp as a signal, a hand on its base. So Rosalie signals across the sea too."),
            object="lantern_post", prompt=("Prohlédnout lampu", "Inspect the lamp"),
            found=("Na laně visí hrnek s rukou a ve větru zakrývá světlo.", "A mug with a hand hangs from the rope and covers the light when the wind blows."),
            goal=("Lampa u majáku", "The lighthouse lamp")),
    ])

    j.chain(10, person("Stará rybářka Markyta Šupinová", "Margery Scale the Old Fisher", "npc_villager"),
        ("Sítě spravuju poslepu. Oči šetřím na novinky.", "I mend nets blind. I save my eyes for news."), [
        gather(("Zapomenuté sítě", "Forgotten Nets"),
            ("Po kávě z jejich stánku rybáři zapomněli, kam dali sítě. Leží zamotané podél cesty. Posbírej je, než je někdo přejede.",
             "After coffee from their stall the fishers forgot where they left their nets. They lie tangled along the road. Gather them before somebody drives over them."),
            ("Tři sítě a v jedné ryba. Ta si určitě pamatuje, že tam nechtěla.",
             "Three nets, and a fish in one of them. She certainly remembers not wanting to be there."),
            object="find_rope", prompt=("Vytáhnout síť", "Pull out a net"), count=3, goal=("Zamotané sítě", "Tangled nets")),
        delivery(("Sušené ryby na cestu", "Dried Fish for the Voyage"),
            ("Za úsvitu vyplouvá loď Levné ruky a posádka prý nemá co jíst. Lidi jako lidi, ať neumřou hlady. Dej ryby strážnému u lodi.",
             "The Cheap Hand's ship leaves at dawn and they say the crew has nothing to eat. Folk are folk, let them not starve. Give the fish to the man by the ship."),
            to=person("Strážný u lodi Lubomír", "Lubor by the Ship", "npc_guard"), prompt=("Podat ryby", "Pass the fish"),
            found=("Lubomír: Pro posádku? Ten nový plavčík se třese jako list, ale vzal si první.", "Lubor: For the crew? The new deckhand trembles like a leaf, but he took the first one.")),
    ])
