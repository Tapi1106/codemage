"""Putovní divadlo Jiskra, oblast 5: Bažina Polí. Utopená loutka ožije a začne opakovat cizí slova."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

KASPAR = person("Loutkář Kašpar Nit", "Kaspar Thread the Puppeteer", "npc_villager")
ECHO = person("Loutka Echo", "Echo the Puppet", "npc_ada")


def fill(js):
    js.main("r5_main", ("Hlavy v tůni", "Heads in the Pool"),
        ("Jiskra přejíždí Bažinu Polí a Kašpar pořád nemluví. Čarodějnice Runa tě naučí pracovat s celými řadami hodnot, a když pomůžeš lidem z bažiny, ukáže nám, kam v tůni padají ztracené věci. "
         "Jenže tam bydlí Hydra z Bažiny, a té narůstají hlavy rychleji, než je stihneš spočítat.",
         "The Spark is crossing the Swamp of Fields and Kaspar is still silent. Witch Runa teaches you to work with whole rows of values, and once you help the swamp folk she will show us where lost things sink in the pool. "
         "Only the Swamp Hydra lives there, and it grows heads faster than you can count them."))
    js.main("r5_boss", ("Hydra s napsanými hlavami", "The Hydra with Written Heads"),
        ("Hydra útočí celými řadami: hlavou za hlavou ze seznamu, jedem z textu a dalšími ranami z druhého seznamu. Rozbij její kouzla (F): posuň meze cyklu, "
         "vyprázdni text jedu nebo se podívej, jak druhý seznam ovlivní číslo přidané přes push.",
         "The Hydra attacks with whole rows: head after head out of a list, poison out of a string and more blows out of a second list. Break her spells (F): shift the bounds of the loop, "
         "empty the poison string, or see what happens when you change the number added to the second array by push."))

    js.chain(5, KASPAR, ("(Kašpar zvedá lísteček: Teď šiju. Nedívej se, stydí se.)", "(Kaspar holds up a slip: I am sewing. Do not look, she is shy.)"), [
        gather(("Kostým utopené loutky", "The Drowned Puppet's Costume"),
            ("(Kašpar píše na lístek: Loutka spadla do bažiny. Už jsem ji našel, jen šaty uplavaly.) Posbírej jí kousky kostýmu u vody, ať má Kašpar z čeho šít.",
             "(Kaspar writes on a slip: A puppet fell in the swamp. I've found her, but her clothes floated away.) Gather the scraps of costume by the water so Kaspar has something to sew."),
            ("(Kašpar píše: Tohle znaménko na zádech jsem nevyřezal.) Na dřevě se leskne malá vyrytá opona.",
             "(Kaspar writes: I never carved that mark on her back.) A tiny engraved curtain gleams on the wood."),
            object="find_cloth", prompt=("Sebrat kus kostýmu", "Pick up a scrap of costume"), notes=[
                ("Mokrý rukáv. Kašpar ho poznává podle modrého stehu.", "A wet sleeve. Kaspar recognises the blue stitch."),
                ("Červená stuha, celá od bahna. Pořád drží uzel.", "A red ribbon, caked in mud. The knot still holds."),
                ("Na lemu kabátku je vyšité slovo sedí.", "The word holds is stitched into the hem of the little coat."),
            ],
            goal=("Kousky kostýmu u vody", "Costume scraps by the water")),
        defend(("Noční šití", "Night Stitching"),
            ("(Kašpar píše: Šiju u lampy. Bažina chce, abych přestal.) Hlídej světlo, než udělá poslední steh. Kdyby ho vyrušili, loutka by ještě skončila s rukávem přišitým k zádům.",
             "(Kaspar writes: I'm sewing by lamplight. The swamp wants me to stop.) Guard the light until the last stitch. If they interrupt him, the puppet might end up with a sleeve sewn to her back."),
            ("Poslední steh sedí. Loutka se posadila a řekla: sedí.",
             "The last stitch holds. The puppet sat up and said: holds."),
            object="event_lantern", prompt=("Hlídat Kašpara u šití", "Guard Kaspar as he sews"),
            waves=[("slime_blue", 2), ("wolf", 2), ("slime_blue", 3)], goal=("Lampa u vody", "Lamp by the water")),
        riddle(("Poslední slovo", "The Last Word"),
            ("Loutka se jmenuje Echo, protože opakuje po tobě to, co řekneš nakonec. Napsala na zem program a chce, ať uhodneš, co vypíše. Kašpar tvrdí, že tohle neumí.",
             "We call the puppet Echo because she repeats whatever you say last. She has written a program on the ground and wants you to guess what it prints. Kaspar says she cannot do that."),
            by=ECHO,
            question=("Echo se dívá na tebe a opakuje: vypíše. Co vypíše?", "Echo looks at you and repeats: prints. What does it print?"),
            code="""
const vety = ["dnes", "hrajeme", "naposled"];
const echo = vety.slice(-1)[0];
console.log(`${vety.length} ${echo}`);
""",
            answers=["3 naposled", "3 hrajeme", "2 naposled", "3 dnes"],
            hint=("Záporné číslo ve slice počítá od konce seznamu.", "A negative number in slice counts from the end of the list."),
            why=("Ano. Seznam má tři slova a slice se záporným číslem vezme jen to poslední.", "Yes. The list has three words and slice with a negative number takes only the last one."),
            thanks=("Naposled. Ten druhý mi říkal naposled a já to nechtěla.", "Last time. The other one kept saying last time to me and I did not want to.")),
    ], guild=True)

    js.chain(5, person("Převoznice Jarmila Bidlová", "Jarmila Pole the Ferrywoman", "npc_guard"),
        ("Než něco řeknu, změřím hloubku bidlem.", "Before I say anything I test the depth with my pole."), [
        repair(("Kmen na cestě močálem", "A Trunk on the Marsh Road"),
            ("Kmen spadl přes cestu k přívozu a vůz divadla stojí v bahně až po osy. Bratr na kmen čaruje, ale kouzlo se mu pořád rozsype. Spravíš mu ho?",
             "A trunk fell across the road to the ferry and the theatre cart is up to its axles in mud. My brother keeps casting at the trunk, but his spell falls apart. Can you fix it for him?"),
            by=person("Bratr Matyáš", "Matthias the Brother", "npc_villager"), obstacle="log", prompt=("Opravit Matyášovo kouzlo", "Fix Matthias's spell")),
        delivery(("Zpráva na druhý břeh", "Word to the Other Bank"),
            ("Divadlo se dnes nepřeveze, protože mi proud odnesl vesla. Pošli to rybáři na druhém břehu, ať na nás nečeká do rána s polévkou.",
             "The theatre cannot cross today because the current took my oars. Send that to the fisherman on the other bank so he does not wait up all night with the soup."),
            to=person("Rybář Vašík", "Vasek the Fisherman", "npc_villager"), prompt=("Předat zprávu", "Deliver the word"),
            found=("Vašík: Bez vesel? Polévku jsem snědl už v poledne, tak ať si Jarmila nedělá starosti.", "Vasek: No oars? I ate the soup at noon, so Jarmila need not fret.")),
    ])

    js.chain(5, person("Lovec pijavic Kryšpín Čvachta", "Crispin Squelch the Leech Hunter", "npc_merchant"),
        ("Pijavice počítám polohlasem. Pětkrát, pak začnu znovu.", "I count leeches under my breath. Five times, then I start again."), [
        hunt(("Slizové v sudech", "Slimes in the Barrels"),
            ("Slizi mi obsadili sudy, kde chovám pijavice. Ten největší se tváří, že je sud. Vyžeň je, ať moje zboží zase plave, jak má.",
             "Slimes have taken over the barrels where I keep my leeches. The biggest one pretends to be a barrel. Chase them out so my stock can swim as it should."),
            ("Sudy jsou zase moje. Pijavice si oddechly a ten tlustý se rozplynul jako ranní pára.",
             "The barrels are mine again. The leeches can breathe and the fat one has melted away like morning mist."),
            enemy="slime_blue", count=4, champion=("Sudový Král", "Barrel King"), strength=2.2, object="barrel", goal=("Sudy u tůně", "Barrels by the pool")),
        gather(("Rozházené lahvičky", "Scattered Vials"),
            ("Zakopl jsem a lahvičky s tím, co dávám do hojivé masti, se mi rozkutálely po mokřadu. Posbírej je, než na ně sedne žába a prohlásí je za svoje.",
             "I tripped and the little bottles for my healing salve rolled off into the marsh. Gather them before a frog sits on them and claims the lot."),
            ("Pět lahviček, každá zazátkovaná. Na jedné je nálepka, kterou jsem nelepil: Hlas, nepít.",
             "Five bottles, all stoppered. One has a label I never stuck on: Voice, do not drink."),
            object="find_bottle", prompt=("Sebrat lahvičku", "Pick up the vial"), count=5, goal=("Lahvičky v mokřadu", "Vials in the marsh")),
    ])

    js.chain(5, person("Rákosářka Milena Proutná", "Milena Reed the Basket Weaver", "npc_ada"),
        ("Pletu košík i za řeči. Bez prstů se mi nechce mluvit.", "I weave as I talk. Without my fingers I have no wish to speak."), [
        gather(("Provazy na rákosový hrad", "Ropes for a Castle of Reeds"),
            ("Rákos na hrad mám nařezaný, ale provazy na svázání svazků mi uplavaly. Posbírej je v mokřadu, jinak si diváci budou muset celé cimbuří představit.",
             "I've cut the reeds for the castle, but the ropes for tying them into bundles floated away. Gather them in the marsh, or the audience will have to imagine the battlements."),
            ("To stačí na věž i s cimbuřím. Jen si tam nenechte schovat tu potvoru z bažiny.",
             "That is enough for a tower with battlements. Only do not let that thing from the swamp hide inside."),
            object="find_rope", prompt=("Sebrat provaz", "Pick up the rope"), count=4, goal=("Provazy v mokřadu", "Ropes in the marsh")),
        repair(("Balvan v bahně", "A Boulder in the Mud"),
            ("Po dešti přibyl u stezky balvan a s nůší se kolem něj neprotáhnu. Vnučka na něj zkouší kouzlo, ale pokaždé se jí zadrhne. Pomoz jí s ním.",
             "A boulder came down by the path after the rain and I can't squeeze past it with my basket. My granddaughter is trying a spell, but it keeps getting stuck. Give her a hand."),
            by=person("Vnučka Anička", "Annie the Granddaughter", "npc_villager"), obstacle="rock_big", prompt=("Opravit Aniččino kouzlo", "Fix Annie's spell")),
    ])

    js.chain(5, person("Bylinář Svatopluk Šalvěj", "Stanley Sage the Herbalist", "npc_elder"),
        ("Žvýkám mátu, ať mi nedojdou slova.", "I chew mint so that I never run out of words."), [
        scout(("Cedulky bez jmen", "Labels without Names"),
            ("U bylin v mokřadu mám cedulky s názvy a za noc z nich někdo smyl písmena. Jdi se podívat, co zůstalo, a neutrhni nic, co žahá.",
             "I labelled the herbs in the marsh, but someone washed the letters away overnight. Go and see what's left, and don't pick anything that stings."),
            ("Takže zbyla jen máta, protože ji vždycky řeknu nahlas. Ostatní jsou rostliny bez jména. Takové se nedají ani uvařit.",
             "So only the mint is left because I always say it aloud. The rest are plants without names. You cannot even brew such things."),
            object="flowerbed", prompt=("Prohlédnout záhon", "Look over the bed"),
            found=("Cedulky jsou prázdné. Jen u máty je nápis, ostatní mají v místě jména malou kresbu opony.", "The labels are blank. Only the mint keeps its lettering, the rest carry a little drawing of a curtain."),
            goal=("Označené byliny v mokřadu", "Labelled herbs in the marsh")),
        cache(("Bylinková truhla", "The Herb Chest"),
            ("Sušené byliny mám v truhle a teď u ní leží slizi jako na perně. Zámek se ptá, kolik je v seznamu konkrétních svazků. Máta se počítá pořád.",
             "My dried herbs are in a chest and slimes now lie beside it as though sunning themselves. The lock asks how many particular bundles are on the list. Mint counts every time."),
            ("Máta souhlasí, jako vždycky. Zbytek si zapíšu, než se to taky smyje.",
             "The mint tallies, as ever. I shall write the rest down before that washes away too."),
            enemy="slime", guards=3, prompt=("Spočítat svazky na zámku", "Count the bundles on the lock"), goal=("Bylinková truhla", "The herb chest"),
            own=task(("Dostaneš seznam bylin a jméno jedné z nich. Vrať, kolikrát se v seznamu objeví. V prázdném seznamu je jich 0.",
                      "You get a list of herbs and the name of one of them. Return how often it appears. An empty list holds 0."),
                entry="pocet",
                starter="function pocet(byliny, jmeno) {\n    let n = 0;\n    for (let i = 0; i < byliny.length - 1; i++) {\n        if (byliny[i] === jmeno) { n++; }\n    }\n    return n;\n}\n",
                solution="function pocet(byliny, jmeno) {\n    let n = 0;\n    for (const bylina of byliny) {\n        if (bylina === jmeno) { n++; }\n    }\n    return n;\n}\n",
                tests=[show([["máta", "pelyněk", "máta"], "máta"], 2), show([["pelyněk", "máta"], "máta"], 1), hide([[], "máta"], 0), hide([["pelyněk"], "máta"], 0)])),
    ])

    js.chain(5, person("Zvoník Hubert Bahnivý", "Hubert Mire the Bellringer", "npc_monk"),
        ("Bim, řekl bych před každou větou, ale nedělám to vždycky.", "Ding, I would say before every sentence, but I do not always."), [
        defend(("Bažinný zvon", "The Swamp Bell"),
            ("Zvonem varuju lidi, když stoupá voda. Dneska zvoní i beze mě a místo lidí se sbíhají vlci a slizové. Ubraň ho, ať máme čím varovat před další povodní.",
             "I ring the bell to warn people when the water rises. Today it rings on its own and wolves and slimes come running instead of people. Guard it so we can warn everyone about the next flood."),
            ("Zvon mlčí a já můžu říct bim sám. To je mnohem příjemnější.",
             "The bell is silent and I may say ding myself. That is much more agreeable."),
            object="event_bell", prompt=("Bránit zvon", "Guard the bell"), waves=[("wolf", 2), ("slime_blue", 2), ("wolf", 3)], goal=("Zvon u vody", "Bell by the water")),
        cache(("Provaz v bedně", "The Rope in the Box"),
            ("Náhradní provaz ke zvonu mám v bedně a u ní spí vlci. Nerad je budím, ale bez provazu nezazvoním ani na poplach. Otevři mi ji.",
             "I keep a spare bell rope in a box and wolves are sleeping beside it. I dislike waking them, but without a rope I cannot even ring the alarm. Open it for me."),
            ("Provaz je celý. Říkám bim, a tentokrát to myslím upřímně.",
             "The rope is whole. I say ding, and this time I mean it."),
            enemy="wolf", guards=2, goal=("Bedna s provazem", "The rope box")),
    ])
