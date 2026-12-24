"""Velký turnaj Sedmi praporů, oblast 12: Sklady."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r12_main", ("Sklady s výzbrojí", "The Gear Warehouses"),
        ("V obrovských skladech leží výzbroj pro finále a správkyně Mira tvrdí, že tady se všechno najde za okamžik. Jenže někdo vyměnil štítky a část zbraní jsou kulisy. "
         "Kordula chce do rána přesný počet, pak se teprve uvidí, kdo měl kliku a kdo ne.",
         "The huge warehouses hold the gear for the final and Quartermaster Mira says anything can be found in a moment here. But someone has swapped the labels and some of the weapons are props. "
         "Cordula wants an exact count by morning, and only then will it show who got lucky and who did not."))

    c.chain(12, KORDULA, ("Paragraf čtyřicet: co není spočítáno, neexistuje. To platí i o meči.", "Paragraph forty: what has not been counted does not exist. That goes for swords too."), [
        gather(("Záměny na policích", "Swaps on the Shelves"),
            ("Pod štítkem meč leží kopí, pod štítkem kopí pohrabáč. Obejdi regály a zapiš mi, co kde doopravdy leží. Paragraf čtyřicet, písemně.",
             "Under the label sword lies a lance, under lance a poker. Walk the shelves and note down what really lies where. Paragraph forty, in writing."),
            ("Pět záměn a vždycky stejná ruka. Kdo vyměňoval štítky, psal rovně, ale se stejným chybným y.",
             "Five swaps and always the same hand. Whoever switched the labels wrote neatly, but with the same odd misshapen y."),
            object="crate", prompt=("Zkontrolovat bednu", "Check the crate"), notes=[
                ("Štítek meč, v bedně kopí z lepenky.", "Label sword, the crate holds a cardboard lance."),
                ("Štítek kopí, v bedně pohrabáč s pečetí řádu.", "Label lance, the crate holds a poker with the Order's seal."),
                ("Štítek štít, v bedně jen dřevěné víko.", "Label shield, the crate holds only a wooden lid."),
                ("Štítek helma, v bedně helma bez dna.", "Label helmet, the crate holds a helmet with no bottom."),
                ("Štítek opasek, v bedně žlutý lístek.", "Label belt, the crate holds a yellow slip.")],
            goal=("Regály skladu", "The warehouse shelves")),
        cache(("Skladová kniha", "The Ledger of Stores"),
            ("Kniha, ve které je napsáno, co přišlo a co odešlo, leží v truhle za skladem a golemí strážce ji nevydá. Zámek chce počet kusů podle názvu.",
             "The book recording what came in and what went out is in a chest behind the warehouse and a golem guard will not part with it. The lock wants the count of one item by name."),
            ("Kniha říká, že zbraně odešly s Pankrácovým jménem, a přitom jsou v knize dvakrát. To je celé ono.",
             "The book says the weapons left under Pancras's name, and yet they are entered twice. That is the whole trick."),
            enemy="golem", guards=1, found=("V knize je tentýž meč zapsaný dvakrát, jednou jako vydaný a jednou jako vrácený, obojí stejnou rukou.",
                "The same sword is entered twice, once issued and once returned, both in the same hand."),
            goal=("Truhla se skladovou knihou", "The ledger chest"), own=task(("Vrať, kolik kusů zboží jménem nazev je v seznamu.", "Return how many items called nazev are in the list."),
                entry="Pocet",
                starter=code("""
                    int Pocet(List<string> zbozi, string nazev)
                    {
                        return zbozi.Count;
                    }
                """),
                solution=code("""
                    int Pocet(List<string> zbozi, string nazev)
                    {
                        return zbozi.Count(z => z == nazev);
                    }
                """),
                tests=[show([["meč", "kopí", "meč"], "meč"], 2), show([["štít"], "meč"], 0), hide([[], "meč"], 0), hide([["meč", "meč"], "meč"], 2)])),
        delivery(("Hlášení pro Miru", "A Report for Mira"),
            ("Dones správkyni Miře ověřený seznam záměn a řekni jí, že v jejích skladech nedělala ona, ale někdo s cizím razítkem. Ať ji nezamkne hanba.",
             "Take Quartermaster Mira the checked list of swaps and tell her it was not her doing in her warehouses, but someone with a borrowed stamp. Let shame not lock her in."),
            to=person("Skladnice Dominika", "Dominica the Storekeeper", "npc_villager"), prompt=("Předat seznam", "Hand over the list"),
            found=("Dominika: Vyměněných beden je dvacet, ne pět. A Mira se hněvá, to je dobře, tak se jí nechce brečet.",
                   "Dominica: Twenty crates were swapped, not five. And Mira is angry, which is good, it means she does not want to cry.")),
    ], guild=True)

    c.chain(12, person("Fronťák Blažej", "Blaise the Queue Master", "npc_guard"),
        ("Řadím lidi do fronty i tehdy, když jsem tu sám.", "I line people up even when I am alone."), [
        riddle(("Kdo je na řadě", "Whose Turn Is It"),
            ("Výdej jde přesně podle pořadí, jenže dnes se hádají. Řekni, co program vypíše, ať mě nikdo nepokárá.",
             "Issue goes strictly in order, but today they are arguing. Tell me what the program prints so nobody scolds me."),
            by=person("Fronťák Blažej", "Blaise the Queue Master", "npc_guard"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
var fronta = new Queue<string>();
fronta.Enqueue("Eva");
fronta.Enqueue("Jan");
fronta.Enqueue("Ota");
Console.Write(fronta.Dequeue() + " ");
Console.WriteLine(fronta.Peek());
""",
            answers=["Eva Jan", "Ota Jan", "Eva Eva", "Jan Ota"],
            hint=("Fronta vydává jako první toho, kdo přišel nejdřív. Peek se jen podívá.", "A queue gives out whoever came first. Peek only looks."),
            why=("Dequeue vzal Evu a Peek ukázal dalšího, Jana.", "Dequeue took Eva and Peek showed the next one, Jan."),
            thanks=("Eva, potom Jan. Ota počká. Vždycky počká, je to jeho povolání.", "Eva, then Jan. Ota can wait. He always waits, it is his trade.")),
        repair(("Vozík v uličce", "The Cart in the Aisle"),
            ("Vozík zahradil uličku a nikdo neprojde. Můj pomocník kouzlí, ale vozík jen couvne a narazí do regálu. Spravit mu to.",
             "A cart blocks the aisle and nobody can pass. My helper is casting, but the cart only rolls back into the shelves. Mend it for him."),
            by=person("Pomocník Čeněk", "Vincent the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Čeňkovo kouzlo", "Fix Vincent's spell")),
        defend(("Obrana výdejního okna", "Defending the Issue Hatch"),
            ("Před výdejem se natlačila parta, co chce zbraně bez pořadí a hlavně bez papíru. Vydrž u okénka, dokud se neohlásí stráž.",
             "A crowd has pushed to the hatch wanting weapons with no queue and above all no paperwork. Hold the hatch until the guard arrives."),
            ("Pořadí obnoveno. To je nejkrásnější slovo, které znám.", "Order restored. The loveliest phrase I know."),
            object="barrel", prompt=("Zavřít okénko a bránit", "Shut the hatch and defend"), waves=[("bandit", 3), ("goblin", 3)],
            goal=("Výdejní okénko", "The issue hatch")),
    ])

    c.chain(12, person("Účetní Zdeněk", "Zdenek the Accountant", "npc_merchant"),
        ("Do sčítání vkládám i desetiny feníku, které nikdo nemá.", "I add in even the tenths of pennies nobody has."), [
        cache(("Pokladnička skladu", "The Store's Strongbox"),
            ("Peníze na náhradní zbraně jsou pryč a ve skladu po nich zůstala jen truhlička s hmyzem. Otevři ji, ať zjistíme, kolik tam zbylo.",
             "The money for spare weapons is gone and all that is left in the warehouse is a little chest full of insects. Open it so we see how much remains."),
            ("Zbylo sedm feníků a kvitance na sázky. Pankrác si z našich peněz vsadil. Na sebe.", "Seven pennies and a receipt for wagers remain. Pancras bet with our money. On himself."),
            enemy="bug", guards=3, goal=("Pokladnička", "The strongbox")),
        gather(("Ztracené stvrzenky", "Lost Receipts"),
            ("Stvrzenky od výdeje se rozlétly. Bez nich nezjistím, komu dáme pokutu a komu buchtu. Posbírej je.",
             "The issue receipts have blown about. Without them I cannot tell whom to fine and whom to feed a bun. Collect them."),
            ("Čtyři, a jedna je z minulého turnaje. Rytíř Blýskavý tam má podpis, dřív, než se narodil.",
             "Four, and one is from the last tourney. Sir Lawrence signed it before he was born."),
            object="woodpile", prompt=("Sebrat stvrzenku", "Pick up the receipt"), count=4, goal=("Rozházené stvrzenky", "Scattered receipts")),
    ])

    c.chain(12, person("Výdejčí Hynek", "Heinrich the Issuer", "npc_elder"),
        ("Podpis dávám levou rukou, abych ho sám neuměl napodobit.", "I sign left-handed so that even I cannot forge it."), [
        repair(("Balvan u brány skladu", "The Boulder at the Warehouse Door"),
            ("Balvan zahradil vrata a zbraně nemůžou ven. Syn kouzlí, ale balvan dělá, že ho neslyší. Pomoz mu.",
             "A boulder blocks the door and no weapons can leave. My son is casting, but the boulder pretends not to hear him. Help him."),
            by=person("Syn Vojtíšek", "Little Albert", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vojtíškovo kouzlo", "Fix Albert's spell")),
        hunt(("Netvoři z regálů", "Beasts of the Aisles"),
            ("Mezi regály se usadila havěť a žere provázky ze štítků. Vyžeň ji, než se v celém skladu neshodne vůbec nic.",
             "Vermin have settled among the shelves and eat the strings off the labels. Drive them out before nothing in the store matches anything."),
            ("Provázky drží. Štítky visí a můj podpis mi zase patří.", "The strings hold. The labels hang and my signature is mine again."),
            enemy="bug", count=4, champion=("Štítkožrout", "The Label Eater"), strength=2.8, goal=("Temná ulička", "The dark aisle")),
    ])

    c.chain(12, person("Nosič Bohdan", "Bogdan the Porter", "npc_smith"),
        ("Bednu nosím na hlavě, ruce mám na mávání.", "I carry crates on my head, my hands are for waving."), [
        scout(("Zapečetěná kóje", "The Sealed Bay"),
            ("Jedna kóje je zapečetěná cizím voskem a já do ní nemám klíč. Podívej se skulinou, co tam je. Mně se hlava tak daleko neohne.",
             "One bay is sealed with a stranger's wax and I have no key. Peer through the gap and see what is inside. My head will not bend that far."),
            ("Takže druhá sada zbraní. Ta pravá. Pankrác má zásobu pro vítěze, kterého si vybere. Zapisuju si na bednu.",
             "So a second set of weapons. The real ones. Pancras keeps stock for whichever winner he picks. I shall write it on a crate."),
            object="event_cargo", prompt=("Nahlédnout skulinou", "Peer through the gap"),
            found=("Za pečetí leží řada dokonalých mečů, a u každého cedulka se jménem.", "Behind the seal lies a row of flawless swords, each with a name tag."),
            goal=("Zapečetěná kóje", "The sealed bay")),
        delivery(("Vzkaz strážným", "Word to the Guard"),
            ("Dones strážím u brány zprávu, že v kóji je náklad. Sám bych šel, jenže by mi spadla bedna.",
             "Tell the guards at the gate there is cargo in the bay. I would go myself, but I would drop my crate."),
            to=person("Strážný Jarmil", "Jarmil the Guard", "npc_guard"), prompt=("Předat zprávu", "Deliver the word"),
            found=("Jarmil: Kóje zapečetíme pořádně, tentokrát našimi pečetěmi. A vřelý dík, na bednách už se nesedí.",
                   "Jarmil: We shall seal the bay properly, this time with our own seals. Warm thanks, and no more sitting on the crates.")),
        cache(("Bedna s náhradními štítky", "The Box of Spare Labels"),
            ("Náhradní štítky jsem schoval do bedny a skřeti si ji vzali za stůl. Vyžeň je a otevři zámek, ať můžeme všechno popsat znovu a správně.",
             "I put the spare labels in a box and goblins have made it their table. Drive them out and open the lock so we can label everything again, properly."),
            ("Štítků je dost i na Kordulin paragraf. Tentokrát píšu velkými písmeny.", "Enough labels even for Cordula's paragraph. This time in capitals."),
            enemy="goblin", guards=2, goal=("Bedna se štítky", "The label box")),
    ])
