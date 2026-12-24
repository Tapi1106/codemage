"""Kávová kompanie, oblast 12: počítání beden ve Skladech a pečetě vyražené v Kovárně."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
PEPIK = person("Plavčík Pepík", "Joey the Deckhand", "npc_villager")


def fill(j):
    j.main("r12_main", ("Inventura v Skladech", "Stocktaking at the Warehouses"),
        ("Ve Skladech STL je zboží tolik, že na pomalé hledání nikdo nečeká, a mezi tisíci pytli leží Rozáliiny sudy. Správkyně skladů Mira ti ukáže, že správná nádoba je rozdíl mezi zlomkem sekundy a hodinou. "
         "Johana chce spočítat každý pytel dřív, než je Levná ruka stihne přestěhovat.",
         "The STL Warehouses hold so much that nobody waits for slow searches, and Rosalie's casks lie among a thousand sacks. Quartermaster Mira shows that the right container is the difference between a split second and an hour. "
         "Joanna wants every sack counted before the Cheap Hand can move them."))

    j.chain(12, PEPIK, ("Ve skladu nejsou vlny. Tady bych zůstal.", "No waves in a warehouse. I would stay here."), [
        scout(("Sešit zapomenutých dnů", "The Notebook of Forgotten Days"),
            ("Madam Levná spí a svůj sešit nechala ležet na pultíku. Běž se na něj podívat, ale nic neber. Kdyby si všimla, hodí mě do vody.",
             "Madame Bargain is asleep and has left her notebook on a little stand. Go and look, but take nothing. If she notices she will throw me in the water."),
            ("První zápis je ze dne, kdy se potopila Kometa. A potom píše: Nevím, proč nemůžu spát. To musí Johana vědět.",
             "The first entry is from the day Kometa sank. Then she writes: I do not know why I cannot sleep. Joanna has to know this."),
            object="event_lectern", prompt=("Nahlédnout do sešitu", "Peek at the notebook"),
            found=("Všechny řádky začínají slovy: Dnes jsem si zase nevzpomněla. Poslední je z minulého týdne.", "Every line starts: Today I could not remember again. The last is from last week."),
            goal=("Sešit na pultíku", "The notebook stand")),
        riddle(("Kolik je druhů kávy", "How Many Kinds of Coffee"),
            ("Skladnice Žofie vede seznam pytlů podle druhů. Poslechni, co z něj vypadne, ať víme, kolik zboží je doopravdy různého.",
             "Sophie the storekeeper keeps a list of sacks by kind. Hear what falls out of it so we know how many goods are truly different."),
            by=person("Skladnice Žofie Regálová", "Sophie Shelf the Storekeeper", "npc_villager"),
            question=("Množina uchová každý druh jen jednou. Co se vypíše?", "A set keeps each kind only once. What is printed?"),
            code="""
void main() {
    var druhy = new HashSet<String>();
    druhy.add("hora");
    druhy.add("bazina");
    druhy.add("hora");
    IO.println(druhy.size());
}
""",
            answers=["2", "3", "1", "0"],
            hint=("Co udělá množina se stejným slovem podruhé?", "What does a set do with the same word a second time?"),
            why=("Přesně. Hora se uloží jednou a bažina jednou.", "Exactly. Mountain is stored once and swamp once."),
            thanks=("Dva druhy. Její zboží se jen tváří jako plný sklad.", "Two kinds. So her stock only looks like a warehouse.")),
        delivery(("Sešit kapitánce", "The Notebook to the Captain"),
            ("Jeden list už z toho sešitu dávno vypadl, tak jsem ho sebral. Zanes ho Johaně. Já jí na oči radši nelezu, ještě mě pošle zpátky na loď.",
             "One page had long since fallen out of that notebook, so I picked it up. Take it to Joanna. I will not face the captain, she might send me back to the ship."),
            to=JOHANA, prompt=("Předat list", "Hand over the page"),
            found=("Johana: Kometa? Ona si nepamatuje, že jsem ji táhla za límec. Pečetě se ale dělají v Kovárně Paměti. Tam jedeme.",
                   "Joanna: Kometa? She does not recall I dragged her out by the collar. But the seals are struck in the Memory Forge. There we go."),
            goal=("Kapitánka", "The captain")),
    ], guild=True)

    j.chain(12, person("Správkyně skladů Mira Police", "Mira Shelf the Quartermaster", "npc_merchant"),
        ("Regály počítám za chůze a mluvím u toho s nimi.", "I count shelves as I walk and chat with them."), [
        cache(("Zámek na účtech", "A Lock on the Accounts"),
            ("V bedně jsou účty z celého čtvrtletí a skřeti si z ní udělali stůl. Prolom zámek a přepočítej mi pytle podle druhů.",
             "A quarter's accounts sit in a box goblins use for a table. Break the lock and count the sacks of each kind for me."),
            ("Účty jsou celé, jen mají kolečka od skřetího poháru. To přežijí.",
             "The accounts are whole, only ringed by a goblin cup. They will bear it."),
            enemy="goblin", guards=2,
            own=task(("Vrať, kolik pytlů v seznamu je daného druhu.",
                      "Return how many sacks in the list are of the given kind."),
                     entry="kolik", starter="int kolik(String[] pytle, String druh) {\n    int n = 0;\n    for (String p : pytle) {\n        n++;\n    }\n    return n;\n}\n",
                     solution="int kolik(String[] pytle, String druh) {\n    int n = 0;\n    for (String p : pytle) {\n        if (p.equals(druh)) n++;\n    }\n    return n;\n}\n",
                     tests=[show([["hora", "les", "hora"], "hora"], 2), show([["les"], "hora"], 0), hide([[], "les"], 0)]),
            goal=("Bedna s účty", "The accounts box")),
        repair(("Zaklíněný vůz", "The Jammed Shelf Cart"),
            ("Vůz s policemi zaklínil cestu a výdej stojí. Učeň na něj kouzlí a kouzlo dělá všechno možné, jen vozem nehne.",
             "A cart of shelving has jammed the way and dispatch has stopped. An apprentice casts at it and the spell does everything but move it."),
            by=person("Učeň Prokop", "Procopius the Apprentice", "npc_villager"), obstacle="cart", prompt=("Opravit Prokopovo kouzlo", "Fix Procopius's spell")),
    ])

    j.chain(12, person("Výdejčí Evžen Zásobník", "Eugene Stack the Dispatcher", "npc_guard"),
        ("Co přišlo poslední, jde ven první. I v obědech.", "Last in, first out. Lunches too."), [
        defend(("Noční nájezd na sklad", "A Night Raid on the Stores"),
            ("Zbojníci jdou pro zásoby kompanie, protože jim někdo slíbil dvojnásobek. Ubraň náklad.",
             "Bandits are coming for the company's stock, promised double pay. Defend the cargo."),
            ("Náklad je celý. Nikdo nedostal nic, natož dvojnásobek.",
             "The cargo is safe. Nobody got anything, let alone double."),
            object="event_cargo", prompt=("Bránit náklad", "Defend the cargo"),
            waves=[("bandit", 4), ("wolf", 3), ("bandit", 4)], goal=("Zásoby kompanie", "The company's stock")),
        cache(("Poslední bedna v řadě", "The Last Box in Line"),
            ("Bednu úplně vzadu obsadili kostlivci. Přišla poslední, takže jde ven první a otevřeme ji hned.",
             "Skeletons are holding the box at the very back. It came in last, so it goes out first and we open it now."),
            ("Uvnitř pečetidla s rukou a lístek: vyrazeno v Kovárně Paměti. To půjde k soudu.",
             "Inside are hand seals and a slip: struck in the Memory Forge. This goes to court."),
            enemy="skeleton", guards=3, found=("Pod slámou leží dvě pečetidla a účtenka z kovárny.", "Under straw lie two seal dies and a forge receipt."),
            goal=("Zadní regál", "The back shelf")),
    ])

    j.chain(12, person("Účetní Kryštofka Zlatníková", "Kitty Florin the Accountant", "npc_teacher"),
        ("Sčítám třikrát. Dvakrát pro jistotu a potřetí, protože mě to baví.", "I add three times. Twice to be sure, once for pleasure."), [
        hunt(("Myši v účetnictví", "Mice in the Books"),
            ("Kolem skladu lezou brouci a ujídají stránky, kde jsou zapsány dluhy. Vyžeň je, než nebude nikdo dlužit nic.",
             "Beetles crawl the store nibbling the pages with debts. Drive them off before nobody owes anything."),
            ("Dluhy zůstaly. Lidé budou zklamaní, já jsem spokojená.",
             "The debts remain. People will be disappointed, I am content."),
            enemy="bug", count=5, champion=("Požírač Účtů", "The Ledger Eater"), strength=2.8, goal=("Broučí doupě", "The beetle den")),
        gather(("Rozsypané účtenky", "Spilled Receipts"),
            ("Vítr mi ze stolku sebral účtenky od Levné ruky. Posbírej je, někde v součtu se přede mnou schovává pravda.",
             "The wind took Cheap Hand receipts off my desk. Gather them, the truth hides in the total."),
            ("Zaplaceno pilinami a slíbeno kávou. Zapíšu to dvakrát, tak je to kruté.",
             "Paid in sawdust, promised in coffee. I write it down twice, it is that cruel."),
            object="find_papers", prompt=("Sebrat účtenku", "Pick up a receipt"), count=4, goal=("Rozsypané účtenky", "Scattered receipts")),
    ])

    j.chain(12, person("Ponocný skladu Rostislav Chrupík", "Roy Snooze the Night Porter", "npc_elder"),
        ("Usínám vsedě, ale zásadně na směně.", "I doze sitting, strictly on duty."), [
        repair(("Kmen z vykládky", "The Unloaded Trunk"),
            ("Při vykládce se z vozu skutálel kmen a nejde odvalit. Nakladač na něj čaruje, ale pohne jím sotva o palec.",
             "A trunk rolled off the wagon during unloading and will not shift. The loader casts and moves it barely a thumb's width."),
            by=person("Nakladač Drahoslav", "Dragan the Loader", "npc_merchant"), obstacle="log", prompt=("Opravit Drahoslavovo kouzlo", "Fix Dragan's spell")),
        delivery(("Budíček pro správkyni", "A Wake-up for the Quartermaster"),
            ("Mira chce být buzena, jen když bude hořet. Nehoří nic, ale přišla tahle zpráva o sudech. Zanes jí ji.",
             "Mira wants to be woken only if something is on fire. Nothing is, but this note about casks has arrived. Take it to her."),
            to=person("Správkyně skladů Mira Police", "Mira Shelf the Quartermaster", "npc_merchant"), prompt=("Předat zprávu", "Hand over the note"),
            found=("Mira: Šedesát sudů? A účet jen na dvacet. Budu muset vstát dvakrát.", "Mira: Sixty casks and an invoice for twenty. I will have to get up twice.")),
    ])

    j.chain(12, person("Balírka Vendula Motouzová", "Wendy Twine the Packer", "npc_baker"),
        ("Motouz navíjím na prst. Na každý den jeden.", "I wind twine on a finger. One finger a day."), [
        scout(("Rozbitá váha", "The Broken Scales"),
            ("Od včerejška balím pytle na váze, která ukazuje, co chce. Jdi se podívat, co na ní kdo nechal.",
             "Since yesterday I have packed sacks on scales that show what they please. Go see what someone left on them."),
            ("Pod miskou byl kamínek s rukou. Takže i váha sloužila jim. Zahodila jsem ho, co nejdál to šlo.",
             "Under the pan sat a pebble with a hand. So even the scales worked for them. I threw it as far as I could."),
            object="event_cargo", prompt=("Prohlédnout váhu", "Inspect the scales"),
            found=("Pod miskou váhy je nalepený kamínek s vyrytou rukou.", "A pebble with a carved hand is stuck under the pan."),
            goal=("Skladová váha", "The store scales")),
        gather(("Rozmotané klubko", "The Unwound Ball"),
            ("Klubko motouzu se mi odkutálelo a rozmotalo po okolí. Sesbírej konce, ať mám čím svázat důkazy pro soud.",
             "My ball of twine rolled away and unwound all over the place. Gather the ends so I can tie up the evidence for court."),
            ("Mám je. Svážu jimi pečetidla, ať se soudci nic neztratí.",
             "Got them. I will tie the seal dies with them so the judge loses nothing."),
            object="find_rope", prompt=("Zvednout konec motouzu", "Pick up a twine end"), count=3, goal=("Motouz po zemi", "Twine on the floor")),
    ])
