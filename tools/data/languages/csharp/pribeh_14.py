"""Velký turnaj Sedmi praporů, oblast 14: Soud."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

VAVRINEC = person("Rytíř Vavřinec Blýskavý", "Sir Lawrence Gleam", "npc_knight")


def fill(c):
    c.main("r14_main", ("Soud o čest turnaje", "The Trial for the Tourney's Honour"),
        ("Turnaj se zastavil před Soudem Výjimek. Na stole leží žluté lístky, dvě formy na tentýž meč a kniha se dvojím zápisem, a soudkyně Lex chce každý důkaz zvlášť. "
         "Sir Vavřinec chce něco říct a zatím to neumí. Pomoz lidem u soudu, aby se nic neztratilo cestou do síně.",
         "The tourney has come to a halt before the Court of Exceptions. Yellow slips, two moulds for one sword and a ledger with double entries lie on the table, and Judge Lex wants each proof on its own. "
         "Sir Lawrence has something to say and cannot yet say it. Help the people of the court so that nothing is lost on the way to the hall."))

    c.chain(14, VAVRINEC, ("Brnění jsem si dnes nevyleštil. Nikdo si nevšiml a to je možná nejhorší.", "I did not polish my armour today. Nobody noticed, which may be the worst of it."), [
        gather(("Spálené dopisy", "The Burnt Letters"),
            ("Ty dopisy od Kurze jsem v noci hodil do ohně a vítr ohořelé útržky roznesl po nádvoří. Bez nich soudu nedokážu, že mi hrozil. Pomoz mi je sesbírat, sám se za ně stydím.",
             "Last night I threw Kurz's letters on the fire and the wind carried the charred scraps across the yard. Without them I cannot prove he threatened me. Help me gather them, I am ashamed to do it alone."),
            ("Stačí to na tři celé věty. Prohraj u propasti, nebo matka přijde o dům. Teď to řeknu nahlas, i kdyby se mi třásl hlas.",
             "Enough for three whole sentences. Lose at the abyss, or your mother loses her house. Now I shall say it aloud, even if my voice shakes."),
            object="torch", prompt=("Sebrat ohořelý útržek", "Pick up the charred scrap"), notes=[
                ("Útržek se slovy: prohraješ nad propastí.", "A scrap reading: you will lose above the abyss."),
                ("Útržek se slovy: dluh tvé matky mám já.", "A scrap reading: I hold your mother's debt."),
                ("Útržek s usměvavou pečetí a podpisem P. K.", "A scrap with a smiling seal, signed P. C.")],
            goal=("Nádvoří soudu", "The court yard")),
        cache(("Truhla s dlužním úpisem", "The Chest with the Note of Debt"),
            ("Kurzův člověk zamkl úpis na náš dům do truhly za soudem a postavil k ní stráž. Zámek počítá, kolik z dluhu ještě zbývá, a počítá to v Kurzův prospěch. Prolom ho.",
             "Kurz's man locked the note on our house in a chest behind the court and set a guard on it. The lock works out how much of the debt remains, and works it out in Kurz's favour. Break it."),
            ("Na úpisu je jeho podpis a pod ním připsaná nula navíc. Soudkyně Lex takové nuly sbírá. Máma spí poprvé za měsíc.",
             "His signature is on the note and below it an extra nought, added later. Judge Lex collects noughts like that. Mother has slept for the first time in a month."),
            enemy="bandit", guards=3, prompt=("Spočítat zbytek dluhu", "Work out what is left of the debt"),
            found=("Úpis byl dodatečně zvýšen desetkrát, jiným inkoustem.", "The note was later raised tenfold, in a different ink."),
            goal=("Truhla za soudem", "The chest behind the court"),
            own=task(("Vrať, kolik z dluhu zbývá po splátce. Pod nulu zbytek neklesne.", "Return how much of the debt is left after a payment. The remainder never drops below zero."),
                entry="Zbyva",
                starter=code("""
                    int Zbyva(int dluh, int splatka)
                    {
                        return dluh - splatka;
                    }
                """),
                solution=code("""
                    int Zbyva(int dluh, int splatka)
                    {
                        return splatka >= dluh ? 0 : dluh - splatka;
                    }
                """),
                tests=[show([100, 30], 70), show([50, 80], 0), hide([20, 20], 0), hide([0, 0], 0)])),
        delivery(("Výpověď pro soudkyni", "A Statement for the Judge"),
            ("Napsal jsem, co se stalo: prohrál jsem schválně. Jestli to ponesu sám, cestou to roztrhám. Vezmi to do síně a dej to zapisovateli.",
             "I have written down what happened: I lost on purpose. If I carry it myself I shall tear it up on the way. Take it to the hall and give it to the recorder."),
            to=person("Písař soudu Václav", "Wenceslas the Court Clerk", "npc_monk"), prompt=("Předat výpověď", "Hand over the statement"),
            found=("Václav: Zapsáno. Kdo se přizná dřív, než ho usvědčí, má u paní soudkyně o polovinu lehčí den. A vyřiď mu, že brnění mu sluší i matné.",
                   "Wenceslas: Entered. Whoever confesses before being proved guilty has a day half as hard with Her Honour. And tell him his armour suits him dull too.")),
    ], guild=True)

    c.chain(14, person("Spisovatelka Hermína", "Hermina the Copyist", "npc_teacher"),
        ("Spisy zavírám hned po přečtení, otevřený spis mi nedá spát.", "I close a file the moment I have read it, an open one keeps me awake."), [
        riddle(("Spis, který se zavře", "The File That Closes"),
            ("Mám program, který otevírá spisy, a soudkyně chce vědět, v jakém pořadí se co stane. Řekni mi, co vypíše.",
             "I have a program that opens files, and the judge wants to know in what order things happen. Tell me what it prints."),
            by=person("Spisovatelka Hermína", "Hermina the Copyist", "npc_teacher"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
using (var spis = new Spis())
{
    Console.Write("čtu ");
}
Console.Write("hotovo");
class Spis : IDisposable
{
    public void Dispose() => Console.Write("zavírám ");
}
""",
            answers=["čtu zavírám hotovo", "zavírám čtu hotovo", "čtu hotovo zavírám", "čtu hotovo"],
            hint=("Sleduj, kdy řízení opustí složený blok u using.", "Watch for the moment control leaves the block that belongs to using."),
            why=("Na konci bloku se zavolá Dispose a teprve potom program pokračuje.", "Dispose is called at the end of the block, and only then does the program go on."),
            thanks=("Takže se zavře dřív, než napíšu hotovo. Klidná noc.", "So it closes before I write done. A peaceful night for me.")),
        repair(("Trám před archivem", "The Beam before the Archive"),
            ("Před archiv spadl trám a svědecké spisy jsou uvnitř. Písařík kouzlí, ale po prvním slově se zakoktá a kouzlo zhasne. Pomoz mu.",
             "A beam has fallen before the archive with the witness files inside. My junior is casting, but stumbles after the first word and the spell goes out. Help him."),
            by=person("Písařík Ota", "Otto the Junior", "npc_villager"), obstacle="log", prompt=("Opravit Otovo kouzlo", "Fix Otto's spell")),
        gather(("Rozfoukané protokoly", "Scattered Minutes"),
            ("Průvan z otevřených dveří rozfoukal protokoly o všech zápasech. Bez nich nepoznáme, které výsledky byly koupené. Posbírej je.",
             "A draught from the open door has scattered the minutes of every bout. Without them we cannot tell which results were bought. Gather them."),
            ("Všechny čtyři. Koupený je každý zápas, u kterého stojí výsledek dřív než čas začátku. Vyhrané zápasy, které zbyly, jsou tvoje.",
             "All four. Every bout with the result noted before the starting time was bought. The honest wins that remain are yours."),
            object="event_lectern", prompt=("Sebrat protokol", "Pick up the minutes"), count=4, goal=("Chodba soudu", "The court corridor")),
    ])

    c.chain(14, person("Biřic Matěj", "Matt the Bailiff", "npc_guard"),
        ("Ticho v síni křičím tak nahlas, že ho tím vždycky pokazím.", "I shout silence in court so loud that I always spoil it."), [
        defend(("Svědek na schodech", "The Witness on the Steps"),
            ("Kurzovi najatci čekají, až půjde svědek po schodech, a chtějí mu rozmluvit svědectví holemi. Postav se před dveře a nikoho nepusť.",
             "Kurz's hirelings are waiting for the witness to climb the steps and mean to talk him out of testifying with sticks. Stand before the door and let nobody by."),
            ("Svědek je v síni celý a mluví. Tak dlouho, že bych na něj sám zakřičel ticho.",
             "The witness is in the hall in one piece and talking. At such length that I would shout silence at him myself."),
            object="bench", prompt=("Postavit se ke dveřím", "Take your stand at the door"), waves=[("bandit", 3), ("bandit", 4), ("golem", 2)],
            goal=("Schody k soudu", "The court steps")),
        hunt(("Útěk se sázkovou pokladnou", "Flight with the Betting Box"),
            ("Kurzův pokladník utíká s pokladnou dřív, než ji soud zapečetí. Vzal si s sebou zabijáky. Zastav ho, peníze patří okradeným.",
             "Kurz's cashier is running off with the box before the court can seal it, and he has taken toughs along. Stop him, the money belongs to those who were cheated."),
            ("Pokladna je zapečetěná. Pankrác se v síni pořád usmívá, ale už jen jedním koutkem.",
             "The box is sealed. Pancras is still smiling in court, but only with one corner of his mouth."),
            enemy="bandit", count=3, champion=("Pokladník Grošík", "Cashier Penny"), strength=3.2, goal=("Zadní brána soudu", "The court's back gate")),
    ])

    c.chain(14, person("Advokátka Cyrila", "Cyrilla the Advocate", "npc_ada"),
        ("Před každou řečí sním jablko, po špatné ještě jedno.", "I eat an apple before every speech and another after a bad one."), [
        scout(("Prázdná lavice v galerii", "The Empty Seat in the Gallery"),
            ("Někdo z galerie posílal Kurzovi znamení. Sedával pod oknem a dnes tam není. Podívej se, co po sobě nechal, já mezitím dojím jablko.",
             "Someone in the gallery was signalling to Kurz. They sat under the window and today they are gone. See what they left behind while I finish my apple."),
            ("Praporek na tyčce, kterým se mávalo při výhodné chvíli. Tak proto Kurz věděl, kdy zdražit. Důkaz číslo dvanáct.",
             "A little flag on a stick, waved at profitable moments. So that is how Kurz knew when to raise the price. Exhibit twelve."),
            object="bench", prompt=("Prohlédnout lavici", "Inspect the seat"),
            found=("Pod lavicí leží žlutý praporek a seznam domluvených znamení.", "Under the seat lie a yellow flag and a list of agreed signals."),
            goal=("Lavice pod oknem", "The seat under the window")),
        cache(("Pečetní prsten", "The Signet Ring"),
            ("Kurz tvrdí, že žádný pečetní prsten nikdy neměl. Leží v okované skřínce ve sklepě a hlídá ho golem. Otevři ji a přestane se usmívat.",
             "Kurz claims he never owned a signet ring. It lies in an iron box in the cellar, guarded by a golem. Open it and he will stop smiling."),
            ("Usměvavá tvář, zrcadlově vyrytá. Sedí na každý lístek. Jablko si nechám na potom, tohle chci zažít s plnou pozorností.",
             "A smiling face, engraved in mirror image. It fits every slip. I shall save my apple, I want my full attention for this."),
            enemy="golem", guards=1, goal=("Skřínka ve sklepě", "The cellar box")),
    ])

    c.chain(14, person("Kantýnská Zuzana", "Susan of the Court Kitchen", "npc_baker"),
        ("Před přelíčením vařím kmínovou, po rozsudku sladké.", "Before a hearing I cook caraway soup, after the verdict something sweet."), [
        repair(("Vůz s obědem pro porotu", "The Jury's Dinner Cart"),
            ("Vůz s polévkou pro porotu uvízl před branou a hladová porota soudí přísně. Dcera kouzlí, ale místo vozu nadzvedla jen pokličku. Poraď jí.",
             "The cart with the jury's soup is stuck before the gate and a hungry jury judges harshly. My daughter is casting, but instead of the cart she has only lifted the lid. Advise her."),
            by=person("Zuzanina dcera Stázka", "Stacy, Susan's Daughter", "npc_villager"), obstacle="cart", prompt=("Opravit Stázčino kouzlo", "Fix Stacy's spell")),
        delivery(("Polévka pro paní Blýskavou", "Soup for Mother Gleam"),
            ("Na lavici před síní sedí stará paní a od rána nejedla. Bojí se o dům. Zanes jí misku, peníze nechci.",
             "An old lady sits on the bench outside the hall and has not eaten since morning. She fears for her house. Take her a bowl, I want no money."),
            to=person("Paní Blýskavá", "Mother Gleam", "npc_elder"), prompt=("Podat misku", "Hand her the bowl"),
            found=("Paní Blýskavá: Syn mi to konečně řekl sám. Dům je jedna věc, ale tohle jsem chtěla slyšet víc.",
                   "Mother Gleam: My son has told me himself at last. The house is one thing, but this is what I wanted to hear.")),
        hunt(("Hmyz ve spíži soudu", "Bugs in the Court Pantry"),
            ("Ve spíži se usadili brouci a žerou kmín i přílohy ke spisům, co tam někdo zapomněl. Vyžeň je.",
             "Beetles have moved into the pantry and eat the caraway along with some enclosures somebody left there. Get them out."),
            ("Kmín je zachráněný a jedna příloha taky, jen trochu okousaná. Soudkyně řekla, že i tak platí.",
             "The caraway is saved and so is one enclosure, only a little nibbled. The judge says it still counts."),
            enemy="bug", count=4, champion=("Kmínožrout", "The Caraway Muncher"), strength=3.0, goal=("Soudní spíž", "The court pantry")),
    ])
