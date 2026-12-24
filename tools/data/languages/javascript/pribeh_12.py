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
            ("Mira dovolila jen jednu truhlu ze zadního regálu, a my víme jen jméno: Kašpar. Zámek se ptá na polici, pod kterou je jeho lahvička zapsaná. Golemové od toho regálu nikoho nepustí. Otevři ji, ať nehledáme do, no, do stáří.",
             "Mira allows us one chest from the back rack and all we know is a name: Kaspar. The lock asks under which shelf his bottle is listed. Golems let no one near that rack. Open it before we search until, well, old age."),
            ("Tady je lahvička s voskovou oponou a v ní tichounké chrápání. Kašpar vždycky chrápe, když přemýšlí, tak je to on!",
             "Here is a bottle with a wax curtain and a tiny snoring inside. Kaspar always snores when he thinks, so it is him!"),
            enemy="golem", guards=2, found=("Na štítku lahvičky stojí Kašpar Nit, police 5, neotvírat bez diváků.", "The bottle label reads Kaspar Thread, shelf 5, do not open without an audience."),
            prompt=("Najít polici na zámku", "Find the shelf on the lock"), goal=("Zadní regál", "The back rack"),
            own=task(("Dostaneš dvojice [jméno, police] a jedno jméno. Vrať číslo police. Když jméno v seznamu není, vrať 0.",
                      "You get pairs [name, shelf] and one name. Return the shelf number. If the name is not listed return 0."),
                entry="police",
                starter="function police(dvojice, jmeno) {\n    const mapa = new Map(dvojice);\n    return mapa[jmeno] ?? 0;\n}\n",
                solution="function police(dvojice, jmeno) {\n    const mapa = new Map(dvojice);\n    return mapa.get(jmeno) ?? 0;\n}\n",
                tests=[show([[["Echo", 2], ["Kašpar", 5]], "Kašpar"], 5), show([[["Echo", 2]], "Kašpar"], 0),
                       hide([[["Kašpar", 9]], "Kašpar"], 9), hide([[], "Ema"], 0)])),
        defend(("Cesta s lahvičkou ven", "The Way Out with the Bottle"),
            ("Golemové po nás jdou, jakmile lahvička opustí regál, a za nimi jdou kostlivci. Mám ji v kapse a běžím, ale běžím špatně. Ubraň mi únik, ať ji neupustím.",
             "The golems come after us the moment the bottle leaves the rack, and skeletons follow them. I have it in my pocket and I run, but I run badly. Cover my escape so I do not drop it."),
            ("Venku. A podívej, na regálu zůstala ještě lahev s nálepkou I. O. a pod tím: nikdy neotevřeno.",
             "Out. And look, one bottle stayed on the shelf labelled I. O. and below it: never opened."),
            object="crate", prompt=("Zavřít vrata a bránit cestu", "Shut the gate and hold the way"),
            waves=[("golem", 2), ("skeleton", 3), ("golem", 3)], goal=("Vrata skladu", "The warehouse gate")),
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
            ("Musím poslat výkaz do horního skladu, ale po schodech se mi motá hlava. Dones ho tam, dřív než si z čísel někdo udělá repliky.",
             "I must send a statement to the upper store but the stairs make my head spin. Take it up before somebody turns the figures into lines of a play."),
            to=person("Pomocnice správkyně", "The Quartermaster's Aide", "npc_villager"), prompt=("Předat výkaz", "Hand over the statement"),
            found=("Pomocnice: Výkaz! Tady máme regál, co se sám přepisuje. Ty čísla aspoň stojí.", "Aide: A statement! We have a rack here that rewrites itself. These numbers at least stand still.")),
    ])

    js.chain(12, person("Strážmistr Vladan Závora", "Vladan Bolt the Sergeant", "npc_guard"),
        ("Zámek zkontroluju třikrát. Po třetím se mi už bojí.", "I check a lock three times. After the third it fears me."), [
        repair(("Vůz s bednami v bráně", "The Crate Cart in the Gate"),
            ("Vůz plný cizích kulis zůstal stát v bráně skladu a nejde ven ani dovnitř. Můj mladý zkouší kouzlo, ale to mu při každém druhém pokusu zmizí. Pomoz mu.",
             "A cart full of stolen scenery stands in the warehouse gate, neither in nor out. My junior tries a spell but it vanishes on every other go. Help him."),
            by=person("Mladý strážný Mikuláš", "Young Guard Nick", "npc_guard"), obstacle="cart", prompt=("Opravit Mikulášovo kouzlo", "Fix Nick's spell")),
        hunt(("Golemové v uličce", "Golems in the Aisle"),
            ("V uličce mezi regály se prochází golemové a ťukají na lahve, jako by zkoušeli, která je prázdná. Ten hlavní je obložený etiketami. Zaženeš je, než něco rozbijí?",
             "Golems pace the aisle tapping the bottles, as if testing which is empty. Their leader is plastered with labels. Will you drive them off before something breaks?"),
            ("Ulička je naše. A jedna etiketa mi spadla do ruky: Ignác, rok prázdných řad.",
             "The aisle is ours. And one label fell into my hand: Ignac, the year of empty rows."),
            enemy="golem", count=3, champion=("Etiketovač", "The Labeller"), strength=3.2, object="barrel", goal=("Ulička s regály", "The aisle of racks")),
    ])

    js.chain(12, person("Balička Nikola Motouz", "Nicola Twine the Packer", "npc_villager"),
        ("Všechno zavážu provázkem. Nezavázaná věc mi chodí do snů.", "I tie everything with string. An untied thing walks into my dreams."), [
        repair(("Balvan před balírnou", "The Boulder before the Packing Room"),
            ("Ze svahu za skladem sjel balvan rovnou před balírnu. Můj bratr na něj zkouší kouzlo, ale kouzlo mu pokaždé v půli zhasne. Poradíš mu?",
             "A boulder slid down the slope behind the warehouse straight before the packing room. My brother tries a spell on it, but it goes out halfway every time. Will you advise him?"),
            by=person("Bratr Standa", "Stan the Brother", "npc_villager"), obstacle="rock_big", prompt=("Opravit kouzlo balírny", "Fix the packing spell")),
        gather(("Zatoulané provázky", "Runaway Twine"),
            ("Klubka provázku se rozběhla po skladu a bez nich nesvážu ani jeden štítek. Posbírej je, ať je mohu vrátit do police, kde bydlí.",
             "Balls of twine have run off across the store and without them I cannot tie a single label. Gather them so I can return them to the shelf where they live."),
            ("Mám je. Jedno bylo zamotané do sítě, co nevede nikam, to pošlu Echu.",
             "I have them. One was tangled into a net that leads nowhere, I shall send it to Echo."),
            object="crate", prompt=("Sebrat klubko", "Pick up the ball of twine"), count=4, goal=("Klubka po skladu", "Twine across the store")),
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
            ("V zadní části se mi objevily bedny, na kterých není moje křída. Já na ně nesahám, kdo neznačí, ten něco skrývá. Jdi se podívat, co je v té otevřené.",
             "Crates have turned up at the back without my chalk on them. I will not touch them, whoever does not mark is hiding something. Go and see what is in the open one."),
            ("Malované nebe a naše loutky bez hlav? To je naše kulisa z první sezony, co nám zmizela. Aspoň vím, komu patřila.",
             "A painted sky and puppets of ours without heads? That is our scenery from the first season that went missing. At least I know whose it was."),
            object="event_cargo", prompt=("Nahlédnout do bedny", "Peek into the crate"),
            found=("V bedně leží namalované nebe s hvězdou a hlavy loutek, na jedné je štítek Jiskra, první sezona.", "The crate holds a painted starry sky and puppet heads, one tagged Spark, first season."),
            goal=("Neoznačené bedny", "The unmarked crates")),
        delivery(("Křída pro výdejnu", "Chalk for the Dispatch Desk"),
            ("Výdejčí mi došla křída a bez křídy neví, co je co. Zanes jí ji, ať aspoň něco v tomhle skladu má jméno.",
             "The dispatch desk has run out of chalk and without chalk nobody knows what is what. Take it over so at least something in this warehouse has a name."),
            to=person("Výdejčí Květa", "Kveta at the Desk", "npc_villager"), prompt=("Předat křídu", "Hand over the chalk"),
            found=("Květa: Křída! Hned napíšu Jiskra na všechny bedny, co jsou vaše.", "Kveta: Chalk! I shall write Spark at once on every crate that is yours.")),
    ])
