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
            ("Johana zůstala v lese u rozcestí a horní stanici svěřila mně. První várku musí ochutnat horník Zdeněk, jinak sem žádná stanice nepřijde. Dones mu termosku, než vystydne, hrnek má být horký.",
             "Joanna stayed at the forest crossroads and left the mountain station to me. Zdeněk the miner must taste the first batch or no station will come here. Take him the flask before it cools, the mug must be hot."),
            to=person("Horník Zdeněk Kahanec", "Zdenek Lamp the Miner", "npc_villager"), prompt=("Podat termosku", "Hand over the flask"),
            found=("Zdeněk: Tohle probudí i důl. Beru to, pokud bude každé ráno a nezapomenete cukr.", "Zdenek: This would wake the mine. I will take it, if it comes every morning with sugar.")),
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
            thanks=("Takže mi ten jeden den chyběl v hlavě. Zapíšu si pět.", "So the fifth day was missing from my head. I will write down five.")),
        cache(("Bedna v strži", "The Crate in the Gully"),
            ("Jedna bedna se zrním spadla do strže a u ní se usadili skřeti. Na zámek jsem dal pojistku a sám jsem zapomněl, jak se odjišťuje. Vyprosti ji, než si zrní upraží po svém.",
             "A crate of beans fell into a gully and goblins have settled beside it. I locked it with a catch I then forgot. Rescue it before they roast the beans their own way."),
            ("Zrnko je suché. Uvnitř jsem našel prázdný pytel, kde je napsáno LEVNÁ RUKA. To není naše značka. Řeknu to Johaně, až budu dole.",
             "The beans are dry. Inside I found an empty sack marked CHEAP HAND. That is not our mark. I will tell Joanna once I am down."),
            enemy="goblin", guards=3, found=("Vedle zrní leží prázdný pytel s nápisem LEVNÁ RUKA a obrázkem otevřené dlaně.", "Next to the beans lies an empty sack marked CHEAP HAND with a drawing of an open palm."),
            goal=("Bedna ve strži", "The crate in the gully")),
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
            ("Jedna ovečka se ztratila za mlhou a já po ní našla jen chomáče vlny a okousané mechy. Posbírej je, ať vím, kterým svahem šla.",
             "One lamb wandered into the fog and all I found were tufts of wool and nibbled moss. Gather them so I know which slope she took."),
            ("Po třech stopách šla nahoru ke stanici. Pila tam Kiliánovu kávu z vědra. Od té doby nespí.",
             "By the three traces she went up to the station. She drank Kilian's coffee from a bucket there. She has not slept since."),
            object="crystal_1", prompt=("Zvednout stopu", "Pick up a trace"), notes=[
                ("Chomáč bílé vlny na trnu.", "A tuft of white wool on a thorn."),
                ("Okousaný mech, ještě vlhký.", "Nibbled moss, still damp."),
                ("Otisk kopýtka míří nahoru.", "A little hoofprint points uphill.")], goal=("Mlžný svah", "The foggy slope")),
    ])

    j.chain(3, person("Stavitel mostů Ctirad Klenba", "Conrad Arch the Bridge Builder", "npc_smith"),
        ("Most musí vydržet třicet povozů. Zkouším to skokem.", "A bridge must hold thirty carts. I test it by jumping."), [
        repair(("Balvan před mostkem", "The Boulder at the Footbridge"),
            ("Balvan spadl rovnou na přístup k mostu a kompanie se nedostane nahoru. Můj učedník čaruje, ale kámen jen tak zacuká. Oprav mu kouzlo, ať přestane jen cukat.",
             "A boulder landed right before the bridge and the company cannot get up. My apprentice is casting, but the stone only twitches. Fix his spell so it stops merely twitching."),
            by=person("Učedník Standa", "Stan the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Standovo kouzlo", "Fix Stan's spell")),
        cache(("Kliny pod pilířem", "Wedges under the Pier"),
            ("Železné kliny na most jsem zamkl do bedny a teď ji obsedli dva slizové. Bez klinů se prkna zvednou při prvním povozu.",
             "I locked the iron wedges for the bridge in a box and two slimes have sat down on it. Without the wedges the planks will rise at the first cart."),
            ("Kliny sedí. Zkusil jsem skok a most se ani nepohnul, což je přesně to, co chci.",
             "The wedges are in. I jumped and the bridge did not stir, which is precisely what I want."),
            enemy="slime", guards=2, goal=("Bedna s klíny", "The box of wedges")),
    ])

    j.chain(3, person("Strážce průsmyku Vilibald Zámek", "Willibald Latch the Pass Guard", "npc_guard"),
        ("Kdo projde, ten ukáže, co veze. Kdo nic neveze, ukáže kapsy.", "Whoever passes shows his load. With no load, show your pockets."), [
        scout(("Cizí vozy v noci", "Strange Carts at Night"),
            ("Dvě noci po sobě slyším povozy, ale ráno není ve výkazu ani čárka. Jdi se podívat k vysokému mohylníku, jestli tam zůstaly koleje.",
             "Two nights running I have heard carts, but in the morning not a single mark in my ledger. Go and see by the high cairn whether there are ruts."),
            ("Koleje jdou mimo mě. Někdo objíždí průsmyk, aby neplatil clo. A voní to po spálených zrnech.",
             "The ruts skirt round me. Somebody is dodging the pass to avoid duty. And it smells of burnt beans."),
            object="mountain_cairn", prompt=("Prohlédnout mohylník", "Inspect the cairn"),
            found=("Za mohylníkem jsou hluboké koleje a rozsypaná hrst laciných zrn.", "Behind the cairn are deep ruts and a spilled handful of cheap beans.")),
        defend(("Stanice před lavinou", "The Station under the Scree"),
            ("Kilián staví kotlík u stěny a skřeti na něj z výšky házejí kamení. Zůstaň u pultu a zažeň je, než něco trefí kávu.",
             "Kilian is setting up the kettle by the cliff and goblins are pelting it with stones from above. Stay at the counter and chase them off before anything hits the coffee."),
            ("Kotlík nemá ani vryp. Horníci už stojí frontu a ptají se na dvojitou porci.",
             "Not a scratch on the kettle. The miners are queuing already and asking for doubles."),
            object="banner_0", prompt=("Vztyčit prapor stanice", "Raise the station banner"),
            waves=[("goblin", 2), ("goblin", 3), ("golem", 1)], goal=("Horská stanice", "The mountain station")),
    ])

    j.chain(3, person("Horník Ignác Lopata", "Ignatius Shovel the Miner", "npc_villager"),
        ("Pod zemí se čas měří v hrncích kávy. Teď to šlo pomalu.", "Underground, time is measured in mugs of coffee. It has passed slowly lately."), [
        hunt(("Kostlivá parta v dole", "The Bony Crew in the Shaft"),
            ("Ve staré štole se usadila kostlivá parta, co si hrála na horníky. Než tam Kilián uskladní zrní, musí se vystěhovat.",
             "A bony crew playing at miners has moved into the old shaft. Before Kilian stores his beans there, they must move out."),
            ("Štola je volná a suchá. Lepší sklad než tenhle aby člověk pohledal.",
             "The shaft is clear and dry. You would be hard put to find a better store."),
            enemy="skeleton", count=4, champion=("Předák Chrastítko", "Foreman Rattle"), strength=1.9, goal=("Kostlivá štola", "The bony shaft")),
        repair(("Vozík mimo koleje", "The Ore Cart off the Rails"),
            ("Vozík s kamením vyskočil z kolejí a zablokoval nám cestu k Uhelné díře. Kolega na něj čaruje a jen se otáčí dokola. Oprav mu kouzlo.",
             "A cart of stone jumped the rails and blocked the way to the coal pit. My mate is casting at it and only turns in circles. Fix his spell."),
            by=person("Kopáč Bedřich", "Fred the Digger", "npc_guard"), obstacle="cart", prompt=("Opravit Bedřichovo kouzlo", "Fix Fred's spell")),
    ])

    j.chain(3, person("Sýrařka Apolena Hrudka", "Apolena Curd the Cheesemaker", "npc_baker"),
        ("Sýr zraje, jen když se na něj nedíváš. Proto se dívám na dveře.", "Cheese ripens only when you are not looking. So I watch the door."), [
        delivery(("Sýr k hrnku", "Cheese with the Mug"),
            ("Horníci mají hlad a sama káva je nezasytí. Zabalila jsem bochníček, dones ho na stanici Kiliánovi, ať má k hrnku něco na zub.",
             "The miners are hungry and coffee alone will not fill them. I wrapped a small wheel of cheese, take it to Kilian at the station so there is something to chew with the mug."),
            to=person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker"), prompt=("Odevzdat sýr", "Hand over the cheese"),
            found=("Kilián: Tenhle zraje v chladu, poznám to po zvuku. Jo, i sýr má zvuk.", "Kilian: This one ripened in the cool, I can tell by the sound. Yes, cheese has a sound too.")),
        gather(("Rozkutálené bochníky", "Runaway Wheels"),
            ("Police v mém sklípku povolila a sýry se rozkutálely po svahu jako kola. Seber je, než je najde kamzík s dobrou chutí.",
             "A shelf in my cellar gave way and the cheeses rolled down the slope like wheels. Gather them before a chamois with a good appetite finds them."),
            ("Čtyři jsou zpátky a pátý už je v kamzíkovi. Ať mu chutná.",
             "Four are back and the fifth is already inside a chamois. May he enjoy it."),
            object="barrel", prompt=("Zvednout bochník", "Pick up a wheel"), count=4, goal=("Rozkutálený sýr", "Rolling cheese")),
    ])
