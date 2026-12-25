"""Putovní divadlo Jiskra, oblast 12: Sklady. Mezi lahvemi s ukradenými hlasy se najde Kašparův."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BARA = person("Principálka Bára Jiskrová", "Barbara Spark, the Manager", "npc_merchant")


def fill(js):
    js.main("r12_main", ("Police s hlasy", "Shelves of Voices"),
        ("Vendelín říká, že režisérovy sklady jsou plné lahví se jmény. Správkyně skladů Mira ti ukáže, že správný kontejner je rozdíl mezi zlomkem sekundy a hodinou, "
         "a když pomůžeš skladům, pustí nás do nejzadnějších regálů. Někde tam leží i hlas, který jsme ztratili v horách.",
         "Wendel says the director's storerooms are full of bottles with names on them. Quartermaster Mira shows you that the right container is the difference between a fraction of a second and an hour, "
         "and once you help the warehouses she lets us into the farthest shelves. Somewhere there lies the voice we lost in the mountains."))

    js.chain(12, BARA, ("Kašpar by řekl, ať nespěchám. Jenže on neřekne nic, tak spěchám za dva.",
                       "Kaspar would tell me not to rush. But he says nothing, so I rush for two."), [
        cache(("Police číslo pět", "Shelf Number Five"),
            ("Správkyně Mira dovolila otevřít jen jednu truhlu ze skladu a my známe jen jméno: Kašpar. Zámek se ptá na číslo police, kde je lahvička vedená. Golemové truhlu hlídají. Otevři ji, ať nehledáme do, no, do stáří.",
             "Mira the storekeeper will let us open one chest from the warehouse, and all we know is a name: Kaspar. The lock wants the shelf number listed for his bottle. Golems are guarding the chest. Open it or we'll be looking till, well, till we're old."),
            ("Tady je lahvička s voskovou oponou a v ní tichounké chrápání. Kašpar vždycky chrápe, když přemýšlí, tak je to on!",
             "Here is a bottle with a wax curtain and a tiny snoring inside. Kaspar always snores when he thinks, so it is him!"),
            enemy="golem", guards=2, found=("Na štítku lahvičky stojí Kašpar Nit, police 5, neotvírat bez diváků.", "The bottle label reads Kaspar Thread, shelf 5, do not open without an audience."),
            prompt=("Najít polici na zámku", "Find the shelf on the lock"), goal=("Truhla s lahvičkou", "Chest with the bottle"),
            own=task(("Dostaneš dvojice [jméno, police] a jedno jméno. Vrať číslo police. Když jméno v seznamu není, vrať 0.",
                      "You get pairs [name, shelf] and one name. Return the shelf number. If the name is not listed return 0."),
                entry="police",
                starter="function police(dvojice, jmeno) {\n    const mapa = new Map(dvojice);\n    return mapa[jmeno] ?? 0;\n}\n",
                solution="function police(dvojice, jmeno) {\n    const mapa = new Map(dvojice);\n    return mapa.get(jmeno) ?? 0;\n}\n",
                tests=[show([[["Echo", 2], ["Kašpar", 5]], "Kašpar"], 5), show([[["Echo", 2]], "Kašpar"], 0),
                       hide([[["Kašpar", 9]], "Kašpar"], 9), hide([[], "Ema"], 0)])),
        defend(("Cesta s lahvičkou ven", "The Way Out with the Bottle"),
            ("Jakmile jsem vzala lahvičku, pustili se za mnou golemové a po nich kostlivci. Schovala jsem ji do prázdné bedny, ať ji při útěku nerozbiju. Ubraň ji, než je setřesu.",
             "The moment I took the bottle, golems came after me, with skeletons behind them. I hid it in an empty crate so I wouldn't break it while running. Guard the crate until I shake them off."),
            ("Utekli jsme. V soupisu ke schránce je ještě jedna lahev s nálepkou I. O. a pod ní poznámka: nikdy neotevřeno.",
             "We got away. The chest's inventory lists one more bottle labelled I. O., with a note underneath: never opened."),
            object="crate", prompt=("Bránit bednu s lahvičkou", "Guard the crate with the bottle"),
            waves=[("golem", 2), ("skeleton", 3), ("golem", 3)], goal=("Bedna u únikové cesty", "Crate by the escape route")),
        delivery(("Hlas zpátky", "The Voice Returned"),
            ("Kašpar sedí u vozu a kreslí loutku, která má ústa zašitá. Dones mu lahvičku. A počkej, až ji otevře, já se na to nemůžu dívat, budu, no, plakat.",
             "Kaspar sits by the cart drawing a puppet with its mouth sewn up. Take him the bottle. And wait until he opens it, I cannot watch, I shall, well, cry."),
            to=person("Kašpar u vozu", "Kaspar at the Cart", "npc_villager"), prompt=("Podat lahvičku", "Hand him the bottle"),
            found=("Kašpar: Díky… Báro, tohle jsem chtěl říct už v horách: ta opona na zátce patří někomu, koho jsme znali.", "Kaspar: Thank you… Barbara, this is what I wanted to say in the mountains: the curtain on that stopper belongs to somebody we knew.")),
    ], guild=True)

    js.chain(12, person("Účetní Pavlína Sumová", "Pauline Sum the Accountant", "npc_teacher"),
        ("Píšu dvěma pery naráz. Jedním součet, druhým stížnost.", "I write with two pens at once. One for the total, one for the complaint."), [
        riddle(("Sklad v mapě", "The Stock in a Map"),
            ("Pomocník si vede sklad v mapě a tvrdí, že mu přibyly dva druhy zboží. Lampy přece jen doplnil. Zkontroluj, co mu to vypíše, než to opíšu do knih.",
             "My assistant keeps the stock in a map and claims two new kinds of goods have turned up. But he only topped up the lamps. Check what it prints before I copy it into the books."),
            by=person("Pomocník Vítek", "Vit the Assistant", "npc_villager"),
            question=("Kolik lamp a kolik druhů zboží vyjde?", "How many lamps and how many kinds of goods come out?"),
            code="""
const sklad = new Map([["lampa", 2]]);
sklad.set("lampa", sklad.get("lampa") + 3);
sklad.set("sud", 1);
console.log(`${sklad.get("lampa")} ${sklad.size}`);
""",
            answers=["5 2", "5 3", "3 2", "23 2"],
            hint=("Zápis pod stejným klíčem přepíše starou hodnotu a nepřidá nový druh.", "Writing under the same key replaces the old value and adds no new kind."),
            why=("Ano. Lampy se sečtou na pět pod jedním klíčem a sud přidá druhý druh.", "Yes. The lamps total five under one key and the barrel adds a second kind."),
            thanks=("Pět lamp a dva druhy. Paní účetní bude spokojená a já se přestanu schovávat za sudem.", "Five lamps and two kinds. The accountant will be pleased and I can stop hiding behind the barrel.")),
        delivery(("Výkaz pro Miru", "A Statement for the Quartermaster"),
            ("Musím poslat výkaz skladové pomocnici, jenže při chůzi se mi motá hlava. Dones jí ho dřív, než si z čísel někdo udělá repliky.",
             "I need to send this report to the warehouse assistant, but I feel dizzy when I walk. Take it to her before somebody turns the figures into lines for a play."),
            to=person("Pomocnice správkyně", "The Quartermaster's Aide", "npc_villager"), prompt=("Předat výkaz", "Hand over the statement"),
            found=("Pomocnice: Výkaz! Jeden seznam ve skladu se sám přepisuje. Tahle čísla aspoň drží na místě.", "Assistant: The report! One of the stock lists keeps rewriting itself. At least these figures stay put.")),
    ])

    js.chain(12, person("Strážmistr Vladan Závora", "Vladan Bolt the Sergeant", "npc_guard"),
        ("Zámek zkontroluju třikrát. Po třetím se mi už bojí.", "I check a lock three times. After the third it fears me."), [
        repair(("Vůz s bednami na cestě", "A Cartload of Crates in the Road"),
            ("Vůz plný kulis se zasekl na cestě ke skladu a nejde dopředu ani dozadu. Můj pomocník zkouší kouzlo, ale vůz se ani nehne. Pomoz mu.",
             "A cart full of scenery is stuck on the warehouse road and won't go forwards or backwards. My assistant is trying a spell, but the cart won't budge. Give him a hand."),
            by=person("Mladý strážný Mikuláš", "Young Guard Nick", "npc_guard"), obstacle="cart", prompt=("Opravit Mikulášovo kouzlo", "Fix Nick's spell")),
        hunt(("Golemové u nákladu lahví", "Golems at the Bottle Shipment"),
            ("Mezi odloženými sudy chodí golemové a ťukají na lahve, jako by zkoušeli, která je prázdná. Ten největší je celý polepený štítky. Zaženeš je, než něco rozbijí?",
             "Golems are wandering between the barrels and tapping the bottles as if they're looking for an empty one. The biggest is covered in labels. Will you drive them off before they break anything?"),
            ("Od nákladu je klid. A jedna etiketa mi spadla rovnou do ruky: I. O., rok prázdných řad.",
             "The shipment is safe. And one of the labels fell right into my hand: I. O., the year of empty rows."),
            enemy="golem", count=3, champion=("Etiketovač", "The Labeller"), strength=3.2, object="barrel", goal=("Sudy s nákladem", "Barrels and cargo")),
    ])

    js.chain(12, person("Balička Nikola Motouz", "Nicola Twine the Packer", "npc_villager"),
        ("Všechno zavážu provázkem. Nezavázaná věc mi chodí do snů.", "I tie everything with string. An untied thing walks into my dreams."), [
        repair(("Balvan na cestě k baličce", "A Boulder on the Road to the Packer"),
            ("Ze svahu sjel balvan a zatarasil cestu, kudy nosím balíky. Bratr na něj zkouší kouzlo, jenže mu v půli zhasne. Poradíš mu?",
             "A boulder rolled down the slope and blocked the road where I carry parcels. My brother keeps trying a spell, but it fizzles halfway there. Can you help him?"),
            by=person("Bratr Standa", "Stan the Brother", "npc_villager"), obstacle="rock_big", prompt=("Opravit kouzlo balírny", "Fix the packing spell")),
        gather(("Zatoulané provázky", "Runaway Twine"),
            ("Klubka provázku se mi rozkutálela po louce a bez nich nepřivážu ani jeden štítek. Posbírej je, ať je můžu vrátit na polici, kde bydlí.",
             "My balls of twine rolled across the meadow and now I can't tie on a single label. Gather them so I can put them back on the shelf where they live."),
            ("Mám je. Jedno bylo zamotané do sítě, co nevede nikam, to pošlu Echu.",
             "I have them. One was tangled into a net that leads nowhere, I shall send it to Echo."),
            object="find_rope", prompt=("Sebrat klubko", "Pick up the ball of twine"), count=4, goal=("Klubka na louce", "Twine in the meadow")),
    ])

    js.chain(12, person("Vážná Jiřina Závaží", "Georgina Weight the Weigher", "npc_elder"),
        ("I slova vážím. Některá jsou o hodně těžší, než vypadají.", "I even weigh words. Some are far heavier than they look."), [
        riddle(("Kolik hlasů v sadě", "How Many Voices in the Set"),
            ("Učenec ze skladu mi napsal program na počítání různých hlasů a tvrdí, že jich tam je čtyři. Já sama slyším jen dva. Poraď, kdo má pravdu.",
             "A scholar from the warehouse wrote me a program to count the different voices and swears there are four. I hear only two. Tell me who is right."),
            by=person("Učenec Florián", "Florian the Scholar", "npc_monk"),
            question=("Kolik různých hlasů program napočítá?", "How many different voices does the program count?"),
            code="""
const hlasy = new Set(["Ema", "Ota", "Ema"]);
hlasy.add("Ota");
console.log(hlasy.size);
""",
            answers=["2", "4", "3", "1"],
            hint=("Sada si každou hodnotu pamatuje jen jednou, i když ji přidáš znovu.", "A set remembers each value only once, even when you add it again."),
            why=("Ano. Ema i Ota jsou v sadě po jednom, takže jsou dva.", "Yes. Ema and Ota are each in the set once, so there are two."),
            thanks=("Dva. Takže jsem počítal i ozvěnu. Vážná má lepší uši než já hlavu.", "Two. So I counted the echo as well. The weigher has better ears than I have wits.")),
        cache(("Truhla s prázdnými štítky", "The Chest of Blank Labels"),
            ("V truhle mám stovky štítků, na kterých se jména opakují. Zámek chce vědět, kolik je jich různých, a brouci u ní vyrábí zmatek. Otevři ji.",
             "My chest holds hundreds of labels on which names repeat. The lock wants to know how many are different, and beetles are making a muddle around it. Open it."),
            ("Různých jmen je akorát tolik, kolik potřebuju. Jedno z nich patří někomu, kdo nikdy nebyl na plakátu.",
             "There are just as many different names as I need. One of them belongs to somebody who never appeared on a poster."),
            enemy="bug", guards=3, prompt=("Spočítat různá jména", "Count the different names"), goal=("Truhla se štítky", "The label chest"),
            own=task(("Dostaneš seznam jmen na štítcích. Vrať, kolik z nich je různých. Pro prázdný seznam vrať 0.",
                      "You get a list of names on labels. Return how many are different. Return 0 for an empty list."),
                entry="ruznych",
                starter="function ruznych(jmena) {\n    return jmena.length;\n}\n",
                solution="function ruznych(jmena) {\n    return new Set(jmena).size;\n}\n",
                tests=[show([["Ema", "Ota", "Ema"]], 2), show([["Ota"]], 1), hide([[]], 0), hide([["a", "a", "a"]], 1)])),
    ])

    js.chain(12, person("Skladník Bivoj Regál", "Bivoj Rack the Storeman", "npc_merchant"),
        ("Bedny počítám křídou. Co není nakreslené, to tu není.", "I count crates in chalk. What is not drawn is not here."), [
        scout(("Bedny bez čísla", "The Unnumbered Crates"),
            ("U cesty se objevily bedny bez mé křídové značky. Já na ně nesahám. Kdo náklad neoznačí, něco skrývá. Jdi se podívat do té otevřené.",
             "Some crates appeared by the road without my chalk mark. I'm not touching them. Anyone who leaves cargo unmarked is hiding something. Look in the open one."),
            ("Malované nebe a loutčí hlavy? To je výprava Jiskry z první sezony. Myslel jsem, že už ji nikdy neuvidím.",
             "A painted sky and puppet heads? That's the Spark's set from their first season. I thought I'd never see it again."),
            object="event_cargo", prompt=("Nahlédnout do bedny", "Peek into the crate"),
            found=("V bedně leží namalované nebe s hvězdou a hlavy loutek, na jedné je štítek Jiskra, první sezona.", "The crate holds a painted starry sky and puppet heads, one tagged Spark, first season."),
            goal=("Neoznačené bedny", "The unmarked crates")),
        delivery(("Křída pro výdejnu", "Chalk for the Dispatch Desk"),
            ("Výdejčí došla křída a bez ní neví, co je co. Zanes jí novou, ať aspoň pozná, které bedny patří Jiskře.",
             "The dispatch clerk has run out of chalk and can't tell what's what. Take her a fresh stick so she can at least label the crates that belong to the Spark."),
            to=person("Výdejčí Květa", "Kveta at the Desk", "npc_villager"), prompt=("Předat křídu", "Hand over the chalk"),
            found=("Květa: Křída! Hned napíšu Jiskra na všechny bedny, co jsou vaše.", "Kveta: Chalk! I shall write Spark at once on every crate that is yours.")),
    ])
