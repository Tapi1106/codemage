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
        gather(("Záměny v označených bednách", "Mismatched Labels"),
            ("V bedně se štítkem „meč“ je kopí a v bedně na kopí pohrabáč. Zkontroluj bedny, co zůstaly venku. Paragraf čtyřicet, chci písemný soupis.",
             "The crate marked ‘sword’ contains a lance, and the lance crate holds a poker. Check the crates that were left outside. Rule forty requires a written inventory."),
            ("Pět záměn a vždycky stejná ruka. Kdo vyměňoval štítky, psal rovně, ale se stejným chybným y.",
             "Five swaps and always the same hand. Whoever switched the labels wrote neatly, but with the same odd misshapen y."),
            object="crate", prompt=("Zkontrolovat bednu", "Check the crate"), notes=[
                ("Štítek meč, v bedně kopí z lepenky.", "Label sword, the crate holds a cardboard lance."),
                ("Štítek kopí, v bedně pohrabáč s pečetí řádu.", "Label lance, the crate holds a poker with the Order's seal."),
                ("Štítek štít, v bedně jen dřevěné víko.", "Label shield, the crate holds only a wooden lid."),
                ("Štítek helma, v bedně helma bez dna.", "Label helmet, the crate holds a helmet with no bottom."),
                ("Štítek opasek, v bedně žlutý lístek.", "Label belt, the crate holds a yellow slip.")],
            goal=("Bedny z výdeje", "The stores crates")),
        cache(("Skladová kniha", "The Ledger of Stores"),
            ("Kniha, ve které je napsáno, co přišlo a co odešlo, leží v truhle blízko cesty a golemí strážce ji nevydá. Zámek chce počet kusů podle názvu.",
             "The book recording what came in and what went out is in a chest near the road and a golem guard will not part with it. The lock wants the count of one item by name."),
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
            ("Dones správkyni Miře seznam záměn. A řekni jí, že záznamy předělával někdo s cizím razítkem. Sama ty bedny nepopletla.",
             "Take Quartermaster Mira the list of swaps. Tell her someone used a borrowed stamp to alter the records. She didn't mix the crates up herself."),
            to=person("Skladnice Dominika", "Dominica the Storekeeper", "npc_villager"), prompt=("Předat seznam", "Hand over the list"),
            found=("Dominika: Vyměněných beden je dvacet, ne pět. Mira zuří a už počítá, kolik lidí měla u výdeje.",
                   "Dominica: Twenty crates were swapped, not five. Mira's furious and she's already counting how many people had access to the stores.")),
    ], guild=True)

    c.chain(12, person("Fronťák Blažej", "Blaise the Queue Master", "npc_guard"),
        ("Řadím lidi do fronty i tehdy, když jsem tu sám.", "I line people up even when I am alone."), [
        riddle(("Kdo je na řadě", "Whose Turn Is It"),
            ("Výdej jde přesně podle pořadí, jenže dnes se hádají. Řekni, co program vypíše, ať mě nikdo nepokárá.",
             "Issue goes strictly in order, but today they are arguing. Tell me what the program prints so nobody scolds me."),
            by=person("Fronťák Blažej", "Blaise the Queue Master", "npc_guard"),
            question=("Která jména program vypíše a v jakém pořadí?", "Which names does the program print, and in what order?"),
            code="""
var fronta = new Queue<string>();
fronta.Enqueue("Eva");
fronta.Enqueue("Jan");
fronta.Enqueue("Ota");
Console.Write(fronta.Dequeue() + " ");
Console.WriteLine(fronta.Peek());
""",
            answers=["Eva Jan", "Ota Jan", "Eva Eva", "Jan Eva"],
            hint=("Fronta vydává jako první toho, kdo přišel nejdřív. Peek se jen podívá.", "A queue gives out whoever came first. Peek only looks."),
            why=("Dequeue vzal Evu a Peek ukázal dalšího, Jana.", "Dequeue took Eva and Peek showed the next one, Jan."),
            thanks=("Eva, potom Jan. Ota počká. Vždycky počká, je to jeho povolání.", "Eva, then Jan. Ota can wait. He always waits, it is his trade.")),
        repair(("Vozík přes cestu", "A Cart Blocking the Road"),
            ("Vozík zahradil cestu a nikdo neprojde. Pomocník kouzlí, ale vozík jen o kousek couvne. Pomoz mu ho dostat stranou, než se nám tu utvoří druhá fronta.",
             "A cart is blocking the road. My assistant tried a spell and it just rolled back a little. Help him get it out of the way before we end up with a second queue."),
            by=person("Pomocník Čeněk", "Vincent the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Čeňkovo kouzlo", "Fix Vincent's spell")),
        defend(("Výdej pod stráží", "Guarding the Weapon Issue"),
            ("K bednám s výzbrojí se žene parta, která chce zbraně bez čekání a hlavně bez stvrzenky. Ubraň zásoby, než se o výdej zase můžeme postarat sami.",
             "A crowd is heading for the weapon crates. They want their kit without queuing and without signing for it. Guard the supplies until we can take over again."),
            ("Pořadí obnoveno. To je nejkrásnější slovo, které znám.", "Order restored. The loveliest phrase I know."),
            object="crate", prompt=("Postavit se k bedně se zbraněmi", "Stand by the weapons crate"), waves=[("bandit", 3), ("goblin", 3)],
            goal=("Bedna na výdej zbraní", "The weapons issue crate")),
    ])

    c.chain(12, person("Účetní Zdeněk", "Zdenek the Accountant", "npc_merchant"),
        ("Do sčítání vkládám i desetiny feníku, které nikdo nemá.", "I add in even the tenths of pennies nobody has."), [
        cache(("Pokladnička skladu", "The Store's Strongbox"),
            ("Peníze na náhradní zbraně jsou pryč a venku po nich zůstala jen truhlička s hmyzem. Otevři ji, ať zjistíme, kolik tam zbylo.",
             "The money for spare weapons is gone and all that is left outside is a little chest full of insects. Open it so we see how much remains."),
            ("Zbylo sedm feníků a kvitance na sázky. Pankrác si z našich peněz vsadil. Na sebe.", "Seven pennies and a receipt for wagers remain. Pancras bet with our money. On himself."),
            enemy="bug", guards=3, goal=("Pokladnička", "The strongbox")),
        gather(("Ztracené stvrzenky", "Lost Receipts"),
            ("Stvrzenky od výdeje se rozlétly. Bez nich nezjistím, komu dáme pokutu a komu buchtu. Posbírej je.",
             "The issue receipts have blown about. Without them I cannot tell whom to fine and whom to feed a bun. Collect them."),
            ("Čtyři, a jedna je z minulého turnaje. Rytíř Blýskavý tam má podpis, dřív, než se narodil.",
             "Four, and one is from the last tourney. Sir Lawrence signed it before he was born."),
            object="find_papers", prompt=("Sebrat stvrzenku", "Pick up the receipt"), count=4, goal=("Rozházené stvrzenky", "Scattered receipts")),
    ])

    c.chain(12, person("Výdejčí Hynek", "Heinrich the Issuer", "npc_elder"),
        ("Podpis dávám levou rukou, abych ho sám neuměl napodobit.", "I sign left-handed so that even I cannot forge it."), [
        repair(("Balvan na cestě ze skladu", "A Boulder on the Road from the Stores"),
            ("Balvan zahradil cestu a zbraně nemůžou ven. Syn kouzlí, ale balvan dělá, že ho neslyší. Pomoz mu.",
             "A boulder blocks the road and no weapons can leave. My son is casting, but the boulder pretends not to hear him. Help him."),
            by=person("Syn Vojtíšek", "Little Albert", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vojtíškovo kouzlo", "Fix Albert's spell")),
        hunt(("Brouci po výdeji", "Beetles at the Stores"),
            ("Hmyz našel místo, kde jsme složili náklad, a žere provázky ze štítků. Vyžeň ho, než budeme muset otvírat každou bednu, abychom poznali, co v ní je.",
             "Beetles found the place where we unloaded the crates, and they're eating the label strings. Drive them off before we have to open every crate to see what's inside."),
            ("Provázky drží. Štítky visí a můj podpis mi zase patří.", "The strings hold. The labels hang and my signature is mine again."),
            enemy="bug", count=4, champion=("Štítkožrout", "The Label Eater"), strength=2.8, goal=("Zamořené místo vykládky", "The infested unloading spot")),
    ])

    c.chain(12, person("Nosič Bohdan", "Bogdan the Porter", "npc_smith"),
        ("Bednu nosím na hlavě, ruce mám na mávání.", "I carry crates on my head, my hands are for waving."), [
        scout(("Cizí pečeť na nákladu", "A Stranger's Seal"),
            ("Na nákladu u cesty je cizí pečeť a nějak povolila. Podívej se skulinou pod víkem, co je v bedně. Mně se s tímhle krkem tak nízko kouká špatně.",
             "Someone else's seal on the roadside cargo has come loose. Look through the gap under the lid and see what's in the crate. My neck won't bend far enough."),
            ("Takže druhá sada zbraní. Ta pravá. Pankrác má zásobu pro vítěze, kterého si vybere. Zapisuju si na bednu.",
             "So a second set of weapons. The real ones. Pancras keeps stock for whichever winner he picks. I shall write it on a crate."),
            object="event_cargo", prompt=("Nahlédnout skulinou", "Peer through the gap"),
            found=("V bedně leží řada nových mečů. Každý má cedulku se jménem.", "Inside the crate is a row of new swords, each with a name tag."),
            goal=("Náklad s cizí pečetí", "The cargo with a stranger's seal")),
        delivery(("Vzkaz strážným", "Word to the Guard"),
            ("Vyřiď strážnému, že v zapečetěném nákladu jsou meče se jmenovkami. Ukážu mu ho, jakmile odložím tuhle bednu. Na zem ji postavit nesmím.",
             "Tell the guard there are swords with name tags in the sealed cargo. I'll show him once I can put this crate down. I'm under orders to keep it off the ground."),
            to=person("Strážný Jarmil", "Jarmil the Guard", "npc_guard"), prompt=("Předat zprávu", "Deliver the word"),
            found=("Jarmil: Prohlédnu ten náklad a dám na něj naši pečeť. Až to bude hotové, může si Bohdan na svou bednu klidně sednout.",
                   "Jarmil: I'll inspect that cargo and put our seal on it. When I'm done, Bohdan can have a sit on his crate if he likes.")),
        cache(("Bedna s náhradními štítky", "The Box of Spare Labels"),
            ("Náhradní štítky jsem schoval do bedny a skřeti si ji vzali za stůl. Vyžeň je a otevři zámek, ať můžeme všechno popsat znovu a správně.",
             "I put the spare labels in a box and goblins have made it their table. Drive them out and open the lock so we can label everything again, properly."),
            ("Štítků je dost i na Kordulin paragraf. Tentokrát píšu velkými písmeny.", "Enough labels even for Cordula's paragraph. This time in capitals."),
            enemy="goblin", guards=2, goal=("Bedna se štítky", "The label box")),
    ])
