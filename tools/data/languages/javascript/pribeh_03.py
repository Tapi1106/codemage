"""Putovní divadlo Jiskra, oblast 3: Smyčkové hory. Loutkáři Kašparovi zmizí hlas."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide, show

VENDELIN = person("Silák Vendelín Buben", "Wendel Drum the Strongman", "npc_smith")


def fill(js):
    js.main("r3_main", ("Lavina na generálce", "An Avalanche at Dress Rehearsal"),
        ("Jiskra hraje ve Smyčkových horách a někdo tu loutkáři Kašparovi sebral hlas. Mudrc Orm tě naučí kouzla, která se opakují, a horníkovi, pastevkyni, staviteli mostů a strážci průsmyku pomůžeš s jejich prací. "
         "Pak nahoře na vrcholu čeká Lavinový Golem.",
         "The Spark is playing in the Loop Mountains and somebody has taken the puppeteer Kaspar's voice. Sage Orm teaches you spells that repeat, and you help the miner, the shepherdess, the bridge builder and the pass guard with their work. "
         "After that the Avalanche Golem waits at the summit."))
    js.main("r3_boss", ("Ozvěna, která valí kameny", "The Echo That Rolls Stones"),
        ("Lavinový Golem valí kameny v cyklech a do rytmu jim něco našeptává. Rozbij jeho kouzla (F): udělej to tak, aby se cyklus vůbec nerozběhl, "
         "nebo ho zacykli donekonečna. Hra nekonečnou smyčku zastaví a kouzlo se rozpadne.",
         "The Avalanche Golem rolls stones in loops and something is whispering the rhythm to him. Break his spells (F): make the loop never start at all, "
         "or make it go on for ever. The game stops an endless loop and the spell falls apart."))

    js.chain(3, VENDELIN, ("Ve tmě nejsem. Jen mám zavřené oči na druhé straně.", "I am not in the dark. I merely have my eyes shut the other way."), [
        gather(("Kašparovy lístečky", "Kaspar's Notes"),
            ("Kašpar po představení ztratil hlas. Nechce, aby se tomu říkalo ztratil, a píše na lístečky, jenže vítr mu je rozfoukal pod kameny. "
             "Posbírej je a čti mi je, ať vím, co chtěl říct.",
             "Kaspar lost his voice after the show. He dislikes it being called lost and writes on slips of paper, only the wind has blown them under the stones. "
             "Collect them and read them to me so I know what he meant."),
            ("Takže někdo mu šeptal nová slova, a pak mu vzal ta jeho. A já jsem u toho byl a spal! Jdeme hledat.",
             "So somebody whispered him new words and then took his own. And I was there, asleep! Come, we search."),
            object="rock", prompt=("Sebrat lísteček", "Pick up the slip"), notes=[
                ("Kašpar píše: Slyšel jsem svůj hlas z druhé strany údolí. Neřekl jsem to.", "Kaspar writes: I heard my voice across the valley. I did not say it."),
                ("Kašpar píše: Vlk se ptá, proč mlčím. Nevím, jak mu to vysvětlit.", "Kaspar writes: The wolf asks why I am silent. I cannot think how to explain."),
                ("Kašpar píše: Někdo mi podal lahvičku a řekl, abych se nadechl.", "Kaspar writes: Somebody held out a little bottle and told me to breathe in.")],
            goal=("Lístečky pod kameny", "Slips under the stones")),
        defend(("Světlo v tmavé rokli", "A Light in the Dark Gorge"),
            ("Ozvěna vede do rokle a tam nikdy nesvítí slunce. Já tam půjdu, když budeš držet pochodeň. Nedej ji zhasnout, jinak se rozběhnu a narazím do skály. Hlasitě.",
             "The echo leads into a gorge where the sun never shines. I shall go if you hold the torch. Do not let it go out or I shall run and hit a rock. Loudly."),
            ("Pochodeň vydržela a já taky. Našel jsem ozvěnu, je to jen dutina ve skále. Někdo v ní mluví, když se nikdo nedívá.",
             "The torch held, and so did I. I found the echo, it is just a hollow in the rock. Someone talks in it when nobody is looking."),
            object="torch", prompt=("Držet pochodeň v rokli", "Hold the torch in the gorge"),
            waves=[("goblin", 2), ("skeleton", 2), ("goblin", 3)], goal=("Temná rokle", "The dark gorge")),
        scout(("Dutina, která mluví", "The Speaking Hollow"),
            ("Teď už ji sám neprohlédnu, mám plné zuby. Podívej se do té dutiny, co tam kdo nechal. Když to bude lahvička, nepouštěj ji ze skály dolů.",
             "I cannot look into it again, my teeth are chattering. Look into the hollow and see what somebody left there. If it is a bottle, do not drop it off the cliff."),
            ("Zátka s voskem a v ní malá opona. Ta lahvička je pryč a s ní Kašparův hlas. Za stopou jedeme do Města.",
             "A stopper with wax and a tiny curtain on it. The bottle is gone, and Kaspar's voice with it. We follow the trail to the City."),
            object="rock_big", prompt=("Nahlédnout do dutiny", "Peer into the hollow"),
            found=("Uvnitř leží voskem zalepená zátka od lahvičky a ve vosku je otisknutá malá opona.", "Inside lies a wax-sealed stopper, with a little curtain pressed into the wax."),
            goal=("Dutina ve skále", "The hollow in the rock")),
    ], guild=True)

    js.chain(3, person("Pastevec Jakub Rolnička", "Jacob Bellwether", "npc_villager"),
        ("Kozy poznávám po zvonku. Lidi po botách.", "I know my goats by their bells and people by their boots."), [
        gather(("Zvonky po stráni", "Bells across the Slope"),
            ("Kozy zahlédly divadelní vůz, splašily se a ztratily zvonky. Bez zvonků je nespočítám. Posbírej je, ať vím, kdo komu co dluží.",
             "The goats saw the theatre cart, took fright and lost their bells. Without bells I cannot count them. Gather them so I know who owes what to whom."),
            ("Čtyři zvonky, čtyři kozy. Ta pátá se nepočítá, ta se hlásí sama.",
             "Four bells, four goats. The fifth does not count, she announces herself."),
            object="event_bell", prompt=("Sebrat zvonek", "Pick up the bell"), count=4, goal=("Zvonky na stráni", "Bells on the slope")),
        hunt(("Vlci na horské pěšině", "Wolves on the Mountain Path"),
            ("Vlci si koz všimli dřív než já zvonků. Vodí je bílý samec a tvrdí se o něm, že vyje stejnou písničku pořád dokola. Zaženeš je?",
             "The wolves noticed the goats before I noticed the bells. A white male leads them and word is he howls the same song round and round. Will you drive them off?"),
            ("Kozy se vrátily a jedna řekla bé jako poprvé. Víc po ní nechci.",
             "The goats are back and one said baa as though for the first time. I ask no more of her."),
            enemy="wolf", count=3, champion=("Bílý Vyják", "White Howler"), strength=2.0, goal=("Vlčí pěšina", "The wolf path")),
    ])

    js.chain(3, person("Horník Radim Kahan", "Radim Lamp the Miner", "npc_guard"),
        ("Zaklepu na stěnu a hora odpoví. Když neodpoví, běžím.", "I knock on the wall and the mountain answers. If it does not, I run."), [
        cache(("Truhla s lampami ve štole", "The Lamp Chest in the Shaft"),
            ("Truhlu s náhradními lampami mi obsadili skřeti a zámek je nastavený podle pater štoly. Na každém třetím patře visí lampa a zámek chce vědět kolik jich je.",
             "Goblins have taken my chest of spare lamps and the lock is set by the floors of the shaft. There is a lamp on every third floor and the lock wants to know how many."),
            ("Lampy jsou v pořádku. Jednu si půjčí divadlo, ten silák se v noci třese jako osika.",
             "The lamps are fine. The theatre shall borrow one, that strongman shakes like an aspen at night."),
            enemy="goblin", guards=2, prompt=("Spočítat lampy na zámku", "Count the lamps on the lock"), goal=("Truhla s lampami", "The lamp chest"),
            own=task(("Na patrech 1 až pocet visí lampa na každém třetím patře (3, 6, 9…). Vrať, kolik lamp to je. Pro 0 pater vrať 0.",
                      "Floors 1 to pocet have a lamp on every third one (3, 6, 9...). Return how many lamps there are. Return 0 for 0 floors."),
                entry="lampy",
                starter="function lampy(pocet) {\n    let n = 0;\n    for (let i = 1; i < pocet; i++) {\n        if (i % 3 === 0) { n++; }\n    }\n    return n;\n}\n",
                solution="function lampy(pocet) {\n    let n = 0;\n    for (let i = 1; i <= pocet; i++) {\n        if (i % 3 === 0) { n++; }\n    }\n    return n;\n}\n",
                tests=[show([10], 3), show([9], 3), hide([0], 0), hide([3], 1)])),
        repair(("Balvan u ústí štoly", "The Boulder at the Adit"),
            ("Lavina zavalila ústí štoly a za ní zůstala svačina. Můj parťák na balvan hází jedno kouzlo za druhým, ale vždycky to skončí jen prskáním. Spravíš mu to?",
             "A slide has blocked the adit and my lunch is behind it. My mate keeps throwing spell after spell at the boulder but they only ever fizz. Can you set it right?"),
            by=person("Parťák Ondra", "Andy the Mate", "npc_villager"), obstacle="rock_big", prompt=("Opravit Ondrovo kouzlo", "Fix Andy's spell")),
    ])

    js.chain(3, person("Signalistka Tereza Ohnivá", "Tereza Blaze the Signaller", "npc_knight"),
        ("Signály dávám třikrát. Vždycky někdo dřímá.", "I signal three times. Somebody always dozes."), [
        trial(("Tři horské runy", "The Three Mountain Runes"),
            ("Od té doby, co vaše divadlo projelo, mi runy blikají repliky místo výstrah. Seřiď je, ať každá v řadě bliká o jedno víc, a nechám je zase mluvit o lavinách.",
             "Since your theatre passed through, my runes flash lines instead of warnings. Set them so each in the row flashes once more than the last, and they can go back to talking about avalanches."),
            prompt=("Seřídit tři horské runy", "Tune the three mountain runes"),
            own=task(("První runa blikne jednou, druhá dvakrát a tak dál. Vrať, kolik bliknutí udělá pocet run dohromady. Pro 0 run vrať 0.",
                      "The first rune flashes once, the second twice and so on. Return how many flashes pocet runes make altogether. Return 0 for zero runes."),
                entry="pulzy",
                starter="function pulzy(pocet) {\n    let soucet = 0;\n    for (let i = 1; i < pocet; i++) {\n        soucet += i;\n    }\n    return soucet;\n}\n",
                solution="function pulzy(pocet) {\n    let soucet = 0;\n    for (let i = 1; i <= pocet; i++) {\n        soucet += i;\n    }\n    return soucet;\n}\n",
                tests=[show([3], 6), show([1], 1), hide([0], 0), hide([5], 15)])),
        delivery(("Výstraha pro průsmyk", "A Warning for the Pass"),
            ("Runy už blikají správně, ale strážce v průsmyku to z mé strany nevidí. Dones mu vzkaz, že lavina hrozí, ať nepustí vůz divadla po horní cestě.",
             "The runes flash properly again, but the guard up the pass cannot see it from his side. Take him word that a slide is coming, so he keeps the theatre cart off the upper road."),
            to=person("Strážce horní cesty", "Guard of the High Road", "npc_guard"), prompt=("Předat výstrahu", "Deliver the warning"),
            found=("Strážce: Lavina? To vysvětluje, proč mi sníh sám předříkává, co mám dělat. Posílám vůz dolem.", "Guard: A slide? That explains why the snow is telling me what to do. I send the cart the low way.")),
    ])

    js.chain(3, person("Lanovkář Bohumil Kladka", "Bohumil Winch the Ropeman", "npc_elder"),
        ("Lano kontroluju zuby. Zatím drží oboje.", "I test the rope with my teeth. So far both hold."), [
        repair(("Vůz s rekvizitami na lanovce", "The Props Cart on the Cableway"),
            ("Vůz s rekvizitami se převrátil u spodní stanice a zatarasil nástup na lanovku. Můj synovec na něj zkouší kouzlo, ale pokaždé mu nic nezvedne. Ukážeš mu, kde je chyba?",
             "A cart of props has overturned at the lower station and blocks the way onto the cableway. My nephew keeps trying a spell on it, but it never lifts a thing. Will you show him where it goes wrong?"),
            by=person("Synovec Kuba", "Jake the Nephew", "npc_villager"), obstacle="cart", prompt=("Opravit Kubovo kouzlo", "Fix Jake's spell")),
        hunt(("Hnízdo ve strojovně", "A Nest in the Winch Room"),
            ("Ve strojovně lanovky se uhnízdili brouci a každou noc mi ohryzou kus lana. Když prasknou dvě poslední vlákna, divadlo poletí dolů dřív, než stihne říct poklona.",
             "Beetles have nested in the winch tower and gnaw a bit of rope every night. When the last two strands go, the theatre flies down before anyone can say bravo."),
            ("Lano drží. Kousnu si do něj pro jistotu a hned uvidím.",
             "The rope holds. I shall bite it just to be sure and see straight away."),
            enemy="bug", count=4, goal=("Strojovna lanovky", "The winch room")),
    ])

    js.chain(3, person("Sýrařka Marta Tvarohová", "Martha Curd the Cheesemaker", "npc_baker"),
        ("Sýr ochutnám a hned vím, kde se pásla koza.", "I taste the cheese and know at once where the goat was grazing."), [
        riddle(("Kolik kol sýra", "How Many Wheels of Cheese"),
            ("Od vašeho představení lidi zapomněli slovo sýr a chodí se ptát na to žluté. Moje pomocnice počítá zásobu programem, ať to nemusí říkat nahlas, a mně ta čísla nesedí.",
             "Since your show people have forgotten the word cheese and keep asking for the yellow thing. My helper counts the stock with a program so she need not say it aloud, and the numbers will not sit right with me."),
            by=person("Pomocnice Verunka", "Ronnie the Helper", "npc_villager"),
            question=("Kolik Verunka napočítá?", "What total will Ronnie get?"),
            code="""
let kola = 0;
for (let i = 1; i <= 6; i++) {
    if (i === 3) continue;
    if (i === 5) break;
    kola += i;
}
console.log(kola);
""",
            answers=["7", "10", "12", "21"],
            hint=("Jedno číslo se jen přeskočí a jiné cyklus úplně ukončí. Projdi i od jedničky do šesti po řadě.",
                  "One number is merely skipped and another ends the loop altogether. Walk through them from one to six."),
            why=("Ano. Trojku přeskočí continue a u pětky break cyklus ukončí, takže se sečte jedna, dvě a čtyři.",
                 "Yes. Continue skips the three and break ends the loop at five, so only one, two and four are added."),
            thanks=("Sedm! A paní tvrdila, že jich je dvacet jedna. Teď se inventury nebojím.", "Seven! And the mistress swore there were twenty one. I no longer fear the stocktake.")),
        cache(("Sklípek pod skálou", "The Cellar under the Rock"),
            ("Nejlepší kola jsem schovala do sklípku s kovovým zámkem a slizi mu teď sedí na klice. Zažeň je a otevři ho, než se sýr sám vydá do světa.",
             "I hid my finest wheels in a cellar with an iron lock and now slimes are sitting on the handle. Chase them off and open it before the cheese sets off on its own."),
            ("Vůně jako z jara. Jeden kus posílám divadlu, ať mu nechutná jen ten líný med.",
             "Smells like spring. I send a piece to the theatre so they are not living on that lazy honey alone."),
            enemy="slime_blue", guards=2, goal=("Skalní sklípek", "The rock cellar")),
    ])
