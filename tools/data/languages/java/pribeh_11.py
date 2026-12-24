"""Kávová kompanie, oblast 11: Pepík posílá zprávy z druhé strany a smlouva mezi čtvrtěmi."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

BENEDIKT = person("Notář Benedikt Paragraf", "Notary Benedict Clause", "npc_elder")


def fill(j):
    j.main("r11_main", ("Zprávy mezi čtvrtěmi", "Messages between the Districts"),
        ("Rozáliiny lodi vozí zboží do Města Hlaviček, kde každá čtvrť je jeden soubor a ulice mezi nimi spojují jen jasné dohody. Pepík posílá zprávy z druhé strany a stanice kompanie tu mají mluvit podle téže smlouvy. "
         "Starostka Ota potřebuje, aby čtvrti mluvily přes hlavičky.",
         "Rosalie's ships carry goods into the City of Headers, where every district is one file and only clear agreements join the streets. Joey sends messages from the other side and the company's stations here must speak by one contract. "
         "Mayor Ota needs the districts to talk through headers."))

    j.chain(11, BENEDIKT, ("Dohoda je jako rozhraní. Nejdřív se domluví co, pak až kdo to udělá.", "An agreement is like an interface. First say what, then who does it."), [
        gather(("Vzkazy od Pepíka", "Joey's Notes"),
            ("Pepík schovává papírky v různých čtvrtích, protože v jedné kapse by je našli. Posbírej je. Číst budeme spolu a potichu.",
             "Joey hides slips in different districts, for one pocket would be searched. Gather them. We read together and quietly."),
            ("Levná ruka má hlavní sklad ve Skladech a sestra si tam vede sešit o dnech, které zapomněla. Johana musí jet hned.",
             "The Cheap Hand's main store is at the Warehouses and the sister keeps a notebook there of the days she forgot. Joanna must go at once."),
            object="find_papers", prompt=("Vytáhnout vzkaz", "Pull out a note"), notes=[
                ("Káva je z pilin. Zapomněnka je navíc. Mzdu mi slíbili až na jaře.", "The coffee is sawdust. The forgetwort is extra. They promised to pay me in spring."),
                ("Madam Levná večer počítá účty a má červené oči.", "Madame Bargain counts bills at night and her eyes are red."),
                ("Sklad. Šedesát sudů. A sešit, do kterého píše, co zapomněla.", "Warehouse. Sixty casks. And a notebook where she writes what she forgot.")],
            goal=("Schované vzkazy", "Hidden notes")),
        riddle(("Smlouva Severní čtvrti", "The North District's Contract"),
            ("Písař Ludvík má smlouvu, kterou Severní čtvrť plní po svém. Zeptej se ho na ni, než ji za Johanu podepíšu.",
             "Clerk Louis has a contract that the North District fulfils in its own way. Ask him about it before I sign for Joanna."),
            by=person("Písař Ludvík Smlouvička", "Louis Deed the Clerk", "npc_teacher"),
            question=("Severní čtvrť plní smlouvu. Co se vypíše?", "The North District fulfils the contract. What is printed?"),
            code="""
interface Stanice { String pozdrav(); }
record Sever() implements Stanice {
    public String pozdrav() { return "ahoj"; }
}
void main() {
    Stanice s = new Sever();
    IO.println(s.pozdrav() + "!");
}
""",
            answers=["ahoj!", "Sever!", "Stanice!", "pozdrav!"],
            hint=("Proměnná má typ rozhraní, ale objekt určí, co metoda vrátí.", "The variable has the interface type, but the object decides what the method returns."),
            why=("Přesně. Smlouvu plní Sever a jeho metoda vrací pozdrav, ne svoje jméno.", "Exactly. North fulfils the contract and its method returns a greeting, not its name."),
            thanks=("Pozdrav sedí se smlouvou. Podepsat se to dá bez obav.", "The greeting matches the contract. It is safe to sign.")),
        delivery(("Kopie do skladů", "A Copy to the Stores"),
            ("Johana potřebuje mít opis smlouvy u sebe, než pojede za Pepíkem. Čeká na cestě, dones jí ho.",
             "Joanna needs a copy of the contract with her before she goes after Joey. She is waiting on the road, take it to her."),
            to=person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight"), prompt=("Předat smlouvu", "Hand over the contract"),
            found=("Johana: Sestra vede sešit. Takže něco si pamatovat chce, jen neví, co. Jedeme do Skladů.", "Joanna: She keeps a notebook. So she does want to remember something, only not what. We ride to the Warehouses."),
            goal=("Kapitánka", "The captain")),
    ], guild=True)

    j.chain(11, person("Starostka Ota Řetízková", "Mayor Ota Chain", "npc_elder"),
        ("Každou čtvrť zdravím jiným hlasem. Aby mě poznali.", "I greet each district in a different voice. So they know me."), [
        repair(("Kámen na ulici", "A Stone in the Street"),
            ("Balvan z lomu zapadl doprostřed ulice mezi dvěma čtvrtěmi a ty se hádají, čí je. Poslíček na něj čaruje. Ať už ho konečně někdo odvalí.",
             "A boulder from the quarry wedged in the street between two districts who argue whose it is. A messenger casts at it. Let anyone roll it away."),
            by=person("Poslíček Hugo", "Hugo the Errand Boy", "npc_messenger"), obstacle="rock_big", prompt=("Opravit Hugovo kouzlo", "Fix Hugo's spell")),
        cache(("Hlavičkový sešit", "The Header Book"),
            ("Městský sešit dohod leží v bedně a usadili se u ní zbojníci. Otevři ji a sečti hrnky, které čtvrtě nahlásily.",
             "The town's book of agreements is in a box and rascals are squatting by it. Open it and add up the mugs the districts have reported."),
            ("Sešit je celý a čtvrtě mají zase co citovat. Aspoň se budou hádat podle předpisů.",
             "The book is whole and the districts have something to quote again. They will quarrel properly."),
            enemy="bandit", guards=2,
            own=task(("Čtvrtě hlásí, kolik hrnků vypily. Vrať celkový součet.",
                      "The districts report how many mugs they drank. Return the total."),
                     entry="soucet", starter="int soucet(int[] hrnky) {\n    int s = 1;\n    for (int h : hrnky) {\n        s += h;\n    }\n    return s;\n}\n",
                     solution="int soucet(int[] hrnky) {\n    int s = 0;\n    for (int h : hrnky) {\n        s += h;\n    }\n    return s;\n}\n",
                     tests=[show([[2, 3]], 5), show([[10]], 10), hide([[]], 0)]),
            goal=("Bedna se sešitem", "The book box")),
    ])

    j.chain(11, person("Mostař Florián Oblouk", "Florian Span the Bridgekeeper", "npc_guard"),
        ("Mýtné vybírám i od psů. Platí kostí.", "I charge toll even to dogs. They pay in bones."), [
        hunt(("Lupiči na mýtě", "Toll-Road Robbers"),
            ("Na cestě mezi dvěma čtvrtěmi okrádají zbojníci každého, kdo nese pytel od kompanie. Vyžeň je.",
             "On the road between two districts bandits rob anyone carrying the company's sacks. Drive them off."),
            ("Cesta je volná. Kdo nese pytel, zaplatí mýtné, ne vlastní kůží.",
             "The road is free. Whoever carries a sack pays the toll, not with his skin."),
            enemy="bandit", count=4, champion=("Mýtný Hubáč", "Toll Snout"), strength=2.7, goal=("Přepadená cesta", "The ambushed road")),
        repair(("Kláda po povodni", "The Flood's Log"),
            ("Povodeň nechala uprostřed cesty kládu a voda se o ni vzdouvá až do ulice. Můj pomocník na ni čaruje marně.",
             "The flood left a log across the road and water is backing up into the street. My helper casts at it in vain."),
            by=person("Pomocník Blahoslav", "Blaise the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Blahoslavovo kouzlo", "Fix Blaise's spell")),
    ])

    j.chain(11, person("Zeměměřička Jolana Krokvová", "Joan Rafter the Surveyor", "npc_ada"),
        ("Vzdálenosti měřím krokem a každé ráno si ho seřizuju.", "I pace distances and tune my stride each morning."), [
        scout(("Sloup mezi čtvrtěmi", "The Post between Districts"),
            ("Dvě čtvrtě se hádají, komu patří sloupek. Přitom na něm visí vyhláška. Přečti ji, než se z hádky stane bitka.",
             "Two districts quarrel over a post, though a notice hangs right on it. Read it before the quarrel turns into a brawl."),
            ("Patří oběma. Sousedé zmlkli, to je vzácné. Uzavřeli o sloupku smlouvu a zapili ji kávou.",
             "It belongs to both. The neighbours fell silent, rare indeed. They made a treaty over it and toasted it with coffee."),
            object="notice_board", prompt=("Přečíst vyhlášku", "Read the notice"),
            found=("OBĚMA ČTVRTÍM, DOKUD SE NEDOMLUVÍ JINAK.", "BOTH DISTRICTS, UNTIL THEY AGREE OTHERWISE."),
            goal=("Sporný sloupek", "The disputed post")),
        cache(("Měřidla v bedně", "Instruments in the Box"),
            ("Kolíky a šňůry mám v truhle, kterou obsadili slizové. Bez nich nezměřím, kde stojí Rozáliin sklad.",
             "My pegs and cords are in a chest that slimes have taken over. Without them I cannot measure where Rosalie's store is."),
            ("Šňůry jsou suché. Rozáliin sklad je o padesát kroků dál, než hlásí v papírech.",
             "The cords are dry. Rosalie's store is fifty paces further off than her papers claim."),
            enemy="slime_blue", guards=3, goal=("Truhla s kolíky", "The peg chest")),
    ])

    j.chain(11, person("Noční hlídač Kliment Sýkora", "Clement Finch the Night Watchman", "npc_guard"),
        ("Hodiny hlásím nahlas. I ty, co nespí, mě proklínají.", "I call the hours aloud. Even the sleepless curse me."), [
        defend(("Noc u skladiště", "Night at the Store"),
            ("Někdo se chystá vypálit kompanii sklad, aby neměla čím konkurovat. Hlídej se mnou, ať se nic nestane.",
             "Someone plans to burn the company's store so it cannot compete. Watch with me so nothing happens."),
            ("Sklad stojí. Tři hodiny a nic nehoří. Krásná noc.",
             "The store stands. It is three o'clock and nothing is on fire. A lovely night."),
            object="torch", prompt=("Rozsvítit hlídku", "Light the watch"),
            waves=[("bandit", 3), ("goblin", 3), ("bandit", 2)], goal=("Kompanijní sklad", "The company store")),
        delivery(("Papír pro dohled", "A Slip for the Watch"),
            ("Napsal jsem, koho jsem viděl u skladu. Dones to Benediktovi, ať to dá k soudu, až přijde čas.",
             "I wrote down whom I saw by the store. Take it to Benedict for the court when time comes."),
            to=BENEDIKT, prompt=("Předat zápis", "Hand over the report"),
            found=("Benedikt: Dva muži a sudy s rukou. Zapíšu to pod paragraf a uložím pro soud.", "Benedict: Two men and casks with a hand. I will file it under a clause and keep it for the court.")),
    ])

    j.chain(11, person("Sběratelka vah Hermína Závažíčková", "Hermina Weight the Collector", "npc_merchant"),
        ("Závaží mám seřazená od smutných po veselá.", "My weights are sorted from sad to merry."), [
        gather(("Rozházená závaží", "Scattered Weights"),
            ("Po rvačce na trhu se mi závaží rozkutálela po celé čtvrti. Posbírej je, jinak se zase bude káva vážit od oka.",
             "After a market brawl my weights are strewn across the district. Gather them or coffee gets weighed by eye again."),
            ("Jedno váží jinak, než má, a je na něm ruka. Schovám ho, to je důkaz.",
             "One weighs wrong, and it bears a hand. I shall keep it as evidence."),
            object="rock", prompt=("Zvednout závaží", "Pick up a weight"), count=4, goal=("Rozházená závaží", "Strewn weights")),
    ])
