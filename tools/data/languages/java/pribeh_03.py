"""Kávová kompanie, oblast 3: stanice pro horníky v průsmyku a první prázdný pytel s cizím nápisem."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
KILIAN = person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker")


def fill(j):
    j.main("r3_main", ("Káva přes hřeben", "Coffee over the Ridge"),
        ("Lesní stanice už prodává a horníci pod vrcholy čekají na teplý hrnek před směnou. Cesta nahoru se vine po serpentinách a opakuje se jako cyklus. "
         "Pomoz horníkovi, pastevkyni, staviteli mostů a strážci průsmyku. Na vrcholu střeží cestu Lavinový Golem.",
         "The forest station is selling and the miners under the peaks want a warm mug before their shift. The road up winds in switchbacks and repeats like a loop. "
         "Help the miner, the shepherdess, the bridge builder and the pass guard. At the summit the Avalanche Golem holds the way."))
    j.main("r3_boss", ("Golem, který valí pytle", "The Golem That Rolls Sacks"),
        ("Golem shazuje kameny na každý povoz s kávou, a to pořád dokola, v cyklech. Stiskni F a kouzla mu rozbij: zařiď, ať cyklus vůbec neproběhne, "
         "nebo ho nech běžet donekonečna. Nekonečnou smyčku hra zastaví a kouzlo se rozpadne.",
         "The golem throws stones at every coffee cart, round and round in loops. Press F and break his spells: make a loop never run at all, "
         "or let it run forever. The game stops an endless loop and the spell falls apart."))

    j.chain(3, KILIAN, ("Zrnka šustí různě podle nadmořské výšky. Nahoře šustí tišeji.", "Beans rustle differently by height. Up high they rustle more quietly."), [
        delivery(("Horký hrnek pro horníky", "A Hot Mug for the Miners"),
            ("Johana zůstala u lesního rozcestí a horní stanici svěřila mně. První várku musí ochutnat horník Zdeněk, jinak tu žádná stanice nebude. "
             "Dones mu džbánek, dokud je káva horká.",
             "Joanna stayed at the forest crossroads and left the mountain station to me. Zdeněk the miner must taste the first batch or there will be no station here. "
             "Take him the jug while the coffee is still hot."),
            to=person("Horník Zdeněk Kahanec", "Zdenek Lamp the Miner", "npc_villager"), prompt=("Podat džbánek", "Hand over the jug"),
            found=("Zdeněk: Tohle probudí i důl. Beru, když to bude každé ráno a s cukrem.", "Zdenek: This would wake the mine. I will take it, if it comes every morning with sugar.")),
        riddle(("Kolik pytlů na pět dní", "Sacks for Five Days"),
            ("Skladník Bohouš počítá, kolik pytlů vyveze nahoru za pět dní, a já tvrdím, že mu jeden den chybí. Zjisti, co jeho program doopravdy sečte.",
             "Ben the storekeeper counts how many sacks he hauls up in five days, and I say he is a day short. Find out what his program really adds up."),
            by=person("Skladník Bohouš", "Ben the Storekeeper", "npc_merchant"),
            question=("Každý den o pytel víc. Co to vypíše?", "One more sack each day. What does it print?"),
            code="""
void main() {
    int pytle = 0;
    for (int den = 1; den < 5; den++) {
        pytle += den;
    }
    IO.println(pytle);
}
""",
            answers=["10", "15", "5", "4"],
            hint=("Podívej se, jestli pátý den do cyklu vůbec vleze.", "Check whether the fifth day ever makes it into the loop."),
            why=("Přesně. Pětka už podmínku nesplní, takže sečte jen čtyři dny.", "Exactly. Five fails the condition, so only four days are added."),
            thanks=("Aha, pátý den mi vypadl. Příště si tu podmínku přečtu dvakrát.", "So I dropped the fifth day. Next time I will read that condition twice.")),
        cache(("Bedna, co spadla z vozu", "The Crate off the Cart"),
            ("Jedna bedna se zrním nám spadla z vozu a usadili se u ní skřeti. Na zámek jsem dal pojistku a sám jsem zapomněl, jak se odjišťuje. Vyprosti ji, než si zrní upraží po svém.",
             "A crate of beans fell off our cart and goblins have settled beside it. I locked it with a catch and then forgot how to release it. "
             "Rescue it before they roast the beans their own way."),
            ("Zrnko je suché. Uvnitř jsem našel prázdný pytel, kde je napsáno LEVNÁ RUKA. To není naše značka. Řeknu to Johaně, až budu dole.",
             "The beans are dry. Inside I found an empty sack marked CHEAP HAND. That is not our mark. I will tell Joanna once I am down."),
            enemy="goblin", guards=3, found=("Vedle zrní leží prázdný pytel s nápisem LEVNÁ RUKA a obrázkem otevřené dlaně.", "Next to the beans lies an empty sack marked CHEAP HAND with a drawing of an open palm."),
            goal=("Spadlá bedna", "The fallen crate")),
    ], guild=True)

    j.chain(3, person("Pastevkyně Zuzana Zvonečková", "Suzanne Bellflower the Shepherdess", "npc_villager"),
        ("Ovce počítám, než usnu. Většinou usnu u deváté.", "I count sheep before sleeping. Mostly I drop off at the ninth."), [
        trial(("Tři runy na salaši", "Three Runes at the Fold"),
            ("Kolem salaše stojí tři runy, co mi v noci hlídají stádo. Měly by zasvítit za sebou, první jednou, druhá dvakrát a třetí třikrát. Místo toho blikají, jak je napadne.",
             "Three runes stand round my fold to watch the flock at night. They should light in turn, the first once, the second twice and the third thrice. Instead they blink as they please."),
            prompt=("Seřídit tři runy", "Tune the three runes"),
            own=task(("Runa číslo n má dát tolik pulzů, kolik je její číslo. Cyklus teď přidá o jeden méně.",
                      "Rune number n should give as many pulses as its number. The loop currently adds one too few."),
                     entry="pulzy", starter="int pulzy(int runa) {\n    int pocet = 0;\n    for (int i = 1; i < runa; i++) {\n        pocet++;\n    }\n    return pocet;\n}\n",
                     solution="int pulzy(int runa) {\n    int pocet = 0;\n    for (int i = 1; i <= runa; i++) {\n        pocet++;\n    }\n    return pocet;\n}\n",
                     tests=[show([1], 1), show([3], 3), hide([2], 2)])),
        gather(("Ovčí stopa do mlhy", "Sheep Tracks into the Fog"),
            ("Jedna ovečka se mi ztratila v mlze a našla jsem po ní jen chomáče vlny a okousaný mech. Posbírej stopy, ať vím, kudy šla.",
             "One lamb wandered off into the fog and all I found were tufts of wool and nibbled moss. Gather the traces so I know which way she went."),
            ("Stopy vedly ke Kiliánovu kotlíku. Vypila mu vědro kávy a od té doby nespí.",
             "The traces led to Kilian's kettle. She drank a bucket of his coffee and has not slept since."),
            object="bush", prompt=("Zvednout stopu", "Pick up a trace"), notes=[
                ("Chomáč bílé vlny na trnu.", "A tuft of white wool on a thorn."),
                ("Okousaný mech, ještě vlhký.", "Nibbled moss, still damp."),
                ("Otisk kopýtka míří nahoru.", "A little hoofprint points uphill.")], goal=("Mlžný les", "The foggy wood")),
    ])

    j.chain(3, person("Stavitel mostů Ctirad Klenba", "Conrad Arch the Bridge Builder", "npc_smith"),
        ("Most musí vydržet třicet povozů. Zkouším to skokem.", "A bridge must hold thirty carts. I test it by jumping."), [
        repair(("Balvan na cestě k mostu", "The Boulder on the Bridge Road"),
            ("Balvan spadl rovnou na cestu k mému mostu a kompanie neprojede nahoru. Můj učedník čaruje, ale kámen sebou jen cukne. Oprav mu kouzlo, ať se konečně hne.",
             "A boulder landed right on the road to my bridge and the company cannot get up. My apprentice is casting, but the stone only twitches. Fix his spell so it finally moves."),
            by=person("Učedník Standa", "Stan the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Standovo kouzlo", "Fix Stan's spell")),
        cache(("Kliny do mostu", "Wedges for the Bridge"),
            ("Železné kliny na most jsem zamkl do bedny a teď ji obsedli dva slizové. Bez klinů se prkna zvednou při prvním povozu.",
             "I locked the iron wedges for the bridge in a box and two slimes have sat down on it. Without the wedges the planks will rise at the first cart."),
            ("Kliny sedí. Na mostě jsem si zaskákal a ani se nepohnul, přesně jak má.",
             "The wedges are in. I jumped up and down on the bridge and it did not stir, just as it should."),
            enemy="slime", guards=2, goal=("Bedna s klíny", "The box of wedges")),
    ])

    j.chain(3, person("Strážce průsmyku Vilibald Zámek", "Willibald Latch the Pass Guard", "npc_guard"),
        ("Kdo projde, ten ukáže, co veze. Kdo nic neveze, ukáže kapsy.", "Whoever passes shows his load. With no load, show your pockets."), [
        scout(("Cizí vozy v noci", "Strange Carts at Night"),
            ("Dvě noci po sobě slyším povozy, ale ráno nemám ve výkazu ani čárku. Jdi se podívat k vysoké mohyle, jestli tam zůstaly koleje.",
             "Two nights running I have heard carts, but in the morning there is not a single mark in my ledger. Go and see by the high cairn whether there are ruts."),
            ("Koleje vedou kolem mě. Někdo objíždí průsmyk, aby neplatil clo. A je to cítit spálenými zrny.",
             "The ruts skirt round me. Somebody is dodging the pass to avoid duty. And it smells of burnt beans."),
            object="mountain_cairn", prompt=("Prohlédnout mohylu", "Inspect the cairn"),
            found=("Za mohylou jsou hluboké koleje a rozsypaná hrst laciných zrn.", "Behind the cairn are deep ruts and a spilled handful of cheap beans.")),
        defend(("Kamenný déšť", "A Rain of Stones"),
            ("Kilián tu chce postavit kotlík, jenže skřeti po něm házejí kamení. Vztyč prapor a zažeň je, než něco trefí kávu.",
             "Kilian wants to set up his kettle here, but goblins keep pelting it with stones. Raise the banner and chase them off before anything hits the coffee."),
            ("Kotlík nemá ani škrábanec. Horníci už stojí frontu a chtějí dvojitou porci.",
             "Not a scratch on the kettle. The miners are queuing already and asking for doubles."),
            object="banner_0", prompt=("Vztyčit prapor stanice", "Raise the station banner"),
            waves=[("goblin", 2), ("goblin", 3), ("golem", 1)], goal=("Horská stanice", "The mountain station")),
    ])

    j.chain(3, person("Horník Ignác Lopata", "Ignatius Shovel the Miner", "npc_villager"),
        ("Pod zemí se čas měří v hrncích kávy. Poslední dobou se hrozně vleče.", "Underground, time is measured in mugs of coffee. Lately it has been dragging."), [
        hunt(("Kostlivá parta ve skalách", "The Bony Crew among the Rocks"),
            ("Ve skalách, kde chci Kiliánovi vysekat sklad na zrní, se usadila kostlivá parta a hraje si na horníky. Musí se vystěhovat.",
             "A bony crew playing at miners has settled among the rocks where I mean to cut Kilian a store for his beans. They must move out."),
            ("Je volno a sucho. Lepší sklad aby člověk pohledal.",
             "All clear and dry. You would be hard put to find a better store."),
            enemy="skeleton", count=4, champion=("Předák Chrastítko", "Foreman Rattle"), strength=1.9, goal=("Kostlivčí skály", "The bony rocks")),
        repair(("Vozík mimo koleje", "The Ore Cart off the Rails"),
            ("Vozík s kamením vyskočil z kolejí a zablokoval nám cestu k Uhelné díře. Kolega na něj čaruje a jen se otáčí dokola. Oprav mu kouzlo.",
             "A cart of stone jumped the rails and blocked the way to the coal pit. My mate is casting at it and only turns in circles. Fix his spell."),
            by=person("Kopáč Bedřich", "Fred the Digger", "npc_guard"), obstacle="cart", prompt=("Opravit Bedřichovo kouzlo", "Fix Fred's spell")),
    ])

    j.chain(3, person("Sýrařka Apolena Hrudka", "Apolena Curd the Cheesemaker", "npc_baker"),
        ("Sýr zraje, jen když se na něj nedíváš. Proto se dívám na dveře.", "Cheese ripens only when you are not looking. So I watch the door."), [
        delivery(("Sýr k hrnku", "Cheese with the Mug"),
            ("Horníci mají hlad a sama káva je nezasytí. Zabalila jsem bochníček, dones ho Kiliánovi ke kotlíku, ať je ke kávě něco na zub.",
             "The miners are hungry and coffee alone will not fill them. I wrapped a small wheel of cheese, take it to Kilian at his kettle so there is something to "
             "chew with the coffee."),
            to=person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker"), prompt=("Odevzdat sýr", "Hand over the cheese"),
            found=("Kilián: Tenhle zraje v chladu, poznám to po zvuku. Jo, i sýr má zvuk.", "Kilian: This one ripened in the cool, I can tell by the sound. Yes, cheese has a sound too.")),
        gather(("Rozkutálené bochníky", "Rolling Cheeses"),
            ("Police v mém sklípku povolila a sýry se rozkutálely po svahu jako kola. Seber je, než je najde kamzík s dobrou chutí.",
             "A shelf in my cellar gave way and the cheeses rolled down the slope like wheels. Gather them before a chamois with a good appetite finds them."),
            ("Čtyři jsou zpátky a pátý už je v kamzíkovi. Ať mu chutná.",
             "Four are back and the fifth is already inside a chamois. May he enjoy it."),
            object="find_food", prompt=("Zvednout bochník", "Pick up a wheel"), count=4, goal=("Rozkutálený sýr", "Rolling cheese")),
    ])
