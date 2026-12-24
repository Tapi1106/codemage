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
            object="find_papers", prompt=("Sebrat lísteček", "Pick up the slip"), notes=[
                ("Kašpar píše: Slyšel jsem svůj hlas z druhé strany údolí. Neřekl jsem to.", "Kaspar writes: I heard my voice across the valley. I did not say it."),
                ("Kašpar píše: Vlk se ptá, proč mlčím. Nevím, jak mu to vysvětlit.", "Kaspar writes: The wolf asks why I am silent. I cannot think how to explain."),
                ("Kašpar píše: Někdo mi podal lahvičku a řekl, abych se nadechl.", "Kaspar writes: Somebody held out a little bottle and told me to breathe in.")],
            goal=("Lístečky pod kameny", "Slips under the stones")),
        defend(("Pochodeň u studny", "A Torch by the Well"),
            ("Od studny se mi vrací ozvěna, jenže říká věci, které jsem neřekl. Do tmy půjdu, když budeš hlídat pochodeň. Nenech ji zhasnout, jinak předvedu, jak rychle umím utíkat.",
             "An echo comes back from the well, only it says things I never said. I'll go into the dark if you guard the torch. Don't let it go out or you'll see how fast I can run."),
            ("Pochodeň vydržela a já taky. Hlas se ozývá dál od vody, mezi kameny. Někdo tam mluví, když se nikdo nedívá.",
             "The torch held out, and so did I. The voice comes from farther along the water, among the rocks. Someone speaks there when nobody's looking."),
            object="torch", prompt=("Držet pochodeň v rokli", "Hold the torch in the gorge"),
            waves=[("goblin", 2), ("skeleton", 2), ("goblin", 3)], goal=("Pochodeň u studny", "Torch by the well")),
        scout(("Lahvička s voskovou oponou", "Bottle with the Wax Curtain"),
            ("Mezi skalami jsem zahlédl lahvičku. Sám ji už neprohlídnu, drkotám zuby. Podívej se, jestli v ní něco zbylo. A nepouštěj ji dolů k vodě.",
             "I spotted a little bottle among the rocks. I can't face looking at it myself, my teeth are chattering. See if there's anything left inside. And don't drop it into the water."),
            ("Zátka s voskovou oponou a na lístku městská adresa. Kašparův hlas tu není, ale už víme, kde se po něm ptát.",
             "A stopper with a wax curtain and a city address on the slip. Kaspar's voice isn't here, but now we know where to ask about it."),
            object="find_bottle", prompt=("Prohlédnout lahvičku mezi kameny", "Inspect the bottle among the rocks"),
            found=("V lahvičce není nic slyšet. Na zátce je ve vosku otisk malé opony a k hrdlu někdo přivázal lístek s městskou adresou.", "Nothing can be heard inside the bottle. A little curtain is stamped into the wax on the stopper and a slip with a city address is tied round its neck."),
            goal=("Lahvička mezi kameny", "Bottle among the rocks")),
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
        cache(("Horníkova truhla s lampami", "The Miner's Lamp Chest"),
            ("Truhlu s náhradními lampami mi obsadili skřeti. Zámek jsem nastavil podle pater štoly. Na každém třetím patře visí lampa a zámek chce vědět, kolik jich je.",
             "Goblins have taken my chest of spare lamps. I set the lock using the levels of the mine. There's a lamp on every third level and the lock wants to know how many there are."),
            ("Lampy jsou v pořádku. Jednu si půjčí divadlo, ten silák se v noci třese jako osika.",
             "The lamps are fine. The theatre shall borrow one, that strongman shakes like an aspen at night."),
            enemy="goblin", guards=2, prompt=("Spočítat lampy na zámku", "Count the lamps on the lock"), goal=("Truhla s lampami", "The lamp chest"),
            own=task(("Na patrech 1 až pocet visí lampa na každém třetím patře (3, 6, 9…). Vrať, kolik lamp to je. Pro 0 pater vrať 0.",
                      "Floors 1 to pocet have a lamp on every third one (3, 6, 9...). Return how many lamps there are. Return 0 for 0 floors."),
                entry="lampy",
                starter="function lampy(pocet) {\n    let n = 0;\n    for (let i = 1; i < pocet; i++) {\n        if (i % 3 === 0) { n++; }\n    }\n    return n;\n}\n",
                solution="function lampy(pocet) {\n    let n = 0;\n    for (let i = 1; i <= pocet; i++) {\n        if (i % 3 === 0) { n++; }\n    }\n    return n;\n}\n",
                tests=[show([10], 3), show([9], 3), hide([0], 0), hide([3], 1)])),
        repair(("Radimova zavalená stezka", "Radim's Blocked Trail"),
            ("Sesuv zatarasil cestu mezi skalami a na druhé straně zůstala svačina. Můj parťák hází na balvan jedno kouzlo za druhým, ale pokaždé to jen zaprská. Spravíš mu ho?",
             "A landslide blocked the trail between the rocks and my lunch is on the other side. My mate keeps casting at the boulder, but all he gets is sparks. Can you fix his spell?"),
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
        repair(("Převrácený vůz s rekvizitami", "An Overturned Props Cart"),
            ("Vůz s rekvizitami se převrátil a zatarasil cestu. Můj synovec ho zkouší nadzvednout kouzlem, jenže se ani nepohne. Ukážeš mu, kde je chyba?",
             "The props cart overturned and blocked the road. My nephew's trying to lift it with a spell, but it won't budge. Can you show him where he's going wrong?"),
            by=person("Synovec Kuba", "Jake the Nephew", "npc_villager"), obstacle="cart", prompt=("Opravit Kubovo kouzlo", "Fix Jake's spell")),
        hunt(("Brouci u smotaného lana", "Beetles at the Coiled Rope"),
            ("Brouci se mi uhnízdili ve smotaném laně a každou noc kousek ohryžou. Jestli překousnou poslední vlákna, můžou si loutkáři všechny bedny vytahat do kopce sami.",
             "Beetles have nested in my coil of rope and gnaw a bit off every night. If they chew through the last strands, the puppeteers can carry every last crate uphill themselves."),
            ("Brouci jsou pryč a lano pořád drží. Uzly zkontroluju radši dvakrát, než na něj pověsím první bednu.",
             "The beetles are gone and the rope still holds. I'll check the knots twice before I hang the first crate from it."),
            enemy="bug", count=4, goal=("Smotané lano", "Coiled rope")),
    ])

    js.chain(3, person("Sýrařka Marta Tvarohová", "Martha Curd the Cheesemaker", "npc_baker"),
        ("Sýr ochutnám a hned vím, kde se pásla koza.", "I taste the cheese and know at once where the goat was grazing."), [
        riddle(("Kolik kol sýra", "How Many Wheels of Cheese"),
            ("Lidi mi chodí do krámku a ptají se na to žluté. Jako by zapomněli slovo sýr. Pomocnice počítá zásobu programem, ale mně ta čísla nesedí.",
             "People come into my shop asking for the yellow thing, as if they've forgotten the word cheese. My helper runs a program to count the stock, but the numbers don't look right to me."),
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
        cache(("Truhla se zrajícím sýrem", "The Chest of Ripening Cheese"),
            ("Nejlepší kola jsem schovala do truhly s kovovým zámkem a slizové se kolem ní kroutí. Zažeň je a otevři zámek, než se sýr sám vydá do světa.",
             "I hid my finest wheels in a chest with a metal lock and now slimes are wriggling round it. Drive them off and open the lock before the cheese walks off by itself."),
            ("Vůně jako z jara. Jeden kus posílám divadlu, ať mu nechutná jen ten líný med.",
             "Smells like spring. I send a piece to the theatre so they are not living on that lazy honey alone."),
            enemy="slime_blue", guards=2, goal=("Truhla se sýrem", "Cheese chest")),
    ])
