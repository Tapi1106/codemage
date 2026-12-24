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
            ("Madam Levná schovává sešit v posledním regálu a zrovna spí. Běž se na něj podívat, ale nic neber. Kdyby si všimla, hodí mě do vody.",
             "Madame Bargain hides her notebook in the last shelf and is asleep. Go look, but take nothing. If she notices she throws me in the water."),
            ("Takže první zápis je ze dne, kdy potopili Kometu. Potom píše: nevím, proč se mi nechce spát. Johaně to nesmí uniknout.",
             "So the first entry is from the day Kometa sank. Then she writes: I do not know why I cannot sleep. Joanna must not miss this."),
            object="event_lectern", prompt=("Nahlédnout do sešitu", "Peek at the notebook"),
            found=("Všechny řádky začínají slovy: Dnes jsem si zase nevzpomněla. Poslední je z minulého týdne.", "Every line starts: Today I could not remember again. The last is from last week."),
            goal=("Poslední regál", "The last shelf")),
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
            thanks=("Dva druhy. Takže jí zboží jen tak vypadá jako sklad.", "Two kinds. So her stock only looks like a warehouse.")),
        delivery(("Sešit kapitánce", "The Notebook to the Captain"),
            ("Vzal jsem jeden list, jen jeden. Byl vytržený. Zanes ho Johaně, já do ruky kapitánce nevlezu, ta mě chce zpátky na loď.",
             "I took one page, just one, it was torn out. Take it to Joanna. I will not face the captain, she wants me back on the ship."),
            to=JOHANA, prompt=("Předat list", "Hand over the page"),
            found=("Johana: Kometa? Ona si nepamatuje, že jsem ji táhla za límec. Pečetě se ale dělají v Kovárně Paměti. Tam jedeme.",
                   "Joanna: Kometa? She does not recall I dragged her out by the collar. But the seals are struck in the Memory Forge. There we go."),
            goal=("Kapitánka", "The captain")),
    ], guild=True)

    j.chain(12, person("Správkyně skladů Mira Police", "Mira Shelf the Quartermaster", "npc_merchant"),
        ("Regály počítám za chůze a mluvím u toho s nimi.", "I count shelves as I walk and chat with them."), [
        cache(("Zámek na účtech", "A Lock on the Accounts"),
            ("V bedně jsou účty z celého čtvrtletí a skřeti si z ní udělali stůl. Prolom zámek.",
             "A quarter's accounts sit in a box goblins use for a table. Break the lock."),
            ("Účty jsou celé, jen s otiskem po skřetím poháru. To unesou.",
             "The accounts are whole, only ringed by a goblin cup. They will bear it."),
            enemy="goblin", guards=2,
            own=task(("Vrať, kolik pytlů v seznamu je daného druhu.",
                      "Return how many sacks in the list are of the given kind."),
                     entry="kolik", starter="int kolik(String[] pytle, String druh) {\n    int n = 0;\n    for (String p : pytle) {\n        n++;\n    }\n    return n;\n}\n",
                     solution="int kolik(String[] pytle, String druh) {\n    int n = 0;\n    for (String p : pytle) {\n        if (p.equals(druh)) n++;\n    }\n    return n;\n}\n",
                     tests=[show([["hora", "les", "hora"], "hora"], 2), show([["les"], "hora"], 0), hide([[], "les"], 0)]),
            goal=("Bedna s účty", "The accounts box")),
        repair(("Vůz v uličce", "The Cart in the Aisle"),
            ("Vůz s policemi zaklínil uličku a výdej stojí. Učeň na něj kouzlí a kouzlo dělá všechno, jen ne pohyb.",
             "A shelf cart jammed the aisle and dispatch has stopped. An apprentice casts at it and the spell does everything but move it."),
            by=person("Učeň Prokop", "Procopius the Apprentice", "npc_villager"), obstacle="cart", prompt=("Opravit Prokopovo kouzlo", "Fix Procopius's spell")),
    ])

    j.chain(12, person("Výdejčí Evžen Zásobník", "Eugene Stack the Dispatcher", "npc_guard"),
        ("Co přišlo poslední, jde ven první. I v obědech.", "Last in, first out. Lunches too."), [
        defend(("Noční nájezd na sklad", "A Night Raid on the Stores"),
            ("Zbojníci jdou pro kompanijní zásoby, protože jim někdo slíbil dvojnásobek. Ubraň rampu.",
             "Bandits are coming for the company's stock, promised double pay. Hold the ramp."),
            ("Rampa drží. Nikdo nedostal nic, ani dvojnásobek.",
             "The ramp holds. Nobody got anything, not even double."),
            object="event_cargo", prompt=("Bránit náklad", "Defend the cargo"),
            waves=[("bandit", 4), ("wolf", 3), ("bandit", 4)], goal=("Nakládací rampa", "The loading ramp")),
        cache(("Poslední bedna v řadě", "The Last Box in Line"),
            ("Bednu úplně vzadu obsadili kostlivci a moje pravidlo říká, že první ven jde poslední dovnitř. Takže ji musíme otevřít hned.",
             "Skeletons hold the very back box, and my rule says last in goes out first. So we open it now."),
            ("Uvnitř pečetidla s rukou a lístek: vyrazeno v Kovárně Paměti. To půjde k soudu.",
             "Inside are hand seals and a slip: struck in the Memory Forge. This goes to court."),
            enemy="skeleton", guards=3, found=("Pod slámou leží dvě pečetidla a účtenka z kovárny.", "Under straw lie two seal dies and a forge receipt."),
            goal=("Zadní regál", "The back shelf")),
    ])

    j.chain(12, person("Účetní Kryštofka Zlatníková", "Kitty Florin the Accountant", "npc_teacher"),
        ("Sčítám třikrát. Dvakrát pro jistotu a potřetí, protože mě to baví.", "I add three times. Twice to be sure, once for pleasure."), [
        hunt(("Myši v účetnictví", "Mice in the Books"),
            ("Po skladu lezou brouci a ujídají stránky, kde jsou zapsány dluhy. Vyžeň je, dřív než budou všichni dlužit nic.",
             "Beetles crawl the store nibbling the pages with debts. Drive them off before nobody owes anything."),
            ("Dluhy zůstaly. Lidé budou zklamaní, já jsem spokojená.",
             "The debts remain. People will be disappointed, I am content."),
            enemy="bug", count=5, champion=("Požírač Účtů", "The Ledger Eater"), strength=2.8, goal=("Účetní kout", "The accounts corner")),
        gather(("Rozsypané účtenky", "Spilled Receipts"),
            ("Vítr mi ze stolku vzal účtenky od Levné ruky. Posbírej je, v součtu se mi schovává pravda.",
             "The wind took Cheap Hand receipts off my desk. Gather them, the truth hides in the total."),
            ("Zaplaceno pilinami a slíbeno kávou. Zapisuju to dvakrát, je to tak kruté.",
             "Paid in sawdust, promised in coffee. I write it down twice, it is that cruel."),
            object="log", prompt=("Sebrat účtenku", "Pick up a receipt"), count=4, goal=("Rozsypané účtenky", "Scattered receipts")),
    ])

    j.chain(12, person("Ponocný skladu Rostislav Chrupík", "Roy Snooze the Night Porter", "npc_elder"),
        ("Usínám vsedě, ale zásadně na směně.", "I doze sitting, strictly on duty."), [
        repair(("Kmen na rampě", "The Trunk on the Ramp"),
            ("Při vykládce spadl kmen na rampu a nejde odnést. Nakladač na něj čaruje, ale sotva mu popojede palec.",
             "A trunk fell on the ramp during unloading and will not shift. The loader casts and moves it a thumb's width."),
            by=person("Nakladač Drahoslav", "Dragan the Loader", "npc_merchant"), obstacle="log", prompt=("Opravit Drahoslavovo kouzlo", "Fix Dragan's spell")),
        delivery(("Budíček pro správkyni", "A Wake-up for the Quartermaster"),
            ("Mira chtěla vzbudit, až něco bude hořet. Nehoří nic, ale je tu tahle zpráva o sudech. Zanes jí ji.",
             "Mira asked to be woken when something burns. Nothing burns, but this note about casks has arrived. Take it to her."),
            to=person("Správkyně skladů Mira Police", "Mira Shelf the Quartermaster", "npc_merchant"), prompt=("Předat zprávu", "Hand over the note"),
            found=("Mira: Šedesát sudů? A účet jen na dvacet. Budu muset vstát dvakrát.", "Mira: Sixty casks and an invoice for twenty. I will have to get up twice.")),
    ])

    j.chain(12, person("Balírka Vendula Motouzová", "Wendy Twine the Packer", "npc_baker"),
        ("Motouz navíjím na prst. Na každý den jeden.", "I wind twine on a finger. One finger a day."), [
        scout(("Rozbitá váha", "The Broken Scales"),
            ("Od včerejška balím pytle na váze, která ukazuje, co chce. Jdi se podívat, co na ní kdo nechal.",
             "Since yesterday I have packed sacks on scales that show what they please. Go see what someone left on them."),
            ("Pod miskou byl kamínek s rukou. Takže i váha byla v jejich službách. Kámen jsem vyhodila oknem.",
             "Under the pan sat a pebble with a hand. So even the scales worked for them. I threw it out of the window."),
            object="rock_big", prompt=("Prohlédnout váhu", "Inspect the scales"),
            found=("Pod miskou váhy je nalepený kamínek s vyrytou rukou.", "A pebble with a carved hand is stuck under the pan."),
            goal=("Skladová váha", "The store scales")),
        gather(("Rozmotané klubko", "The Unwound Ball"),
            ("Klubko motouzu se odkutálelo po celém skladu. Sesbírej konce, ať mám čím svázat důkazy pro soud.",
             "My ball of twine rolled all over the store. Gather the ends so I can tie up the evidence for court."),
            ("Mám je. Svážu s nimi pečetidla, ať se soudci nic neztratí.",
             "Got them. I will tie the seal dies with them so the judge loses nothing."),
            object="torch", prompt=("Zvednout konec motouzu", "Pick up a twine end"), count=3, goal=("Motouz po zemi", "Twine on the floor")),
    ])
