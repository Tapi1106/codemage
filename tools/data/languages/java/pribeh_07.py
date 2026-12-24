"""Kávová kompanie, oblast 7: Levná ruka otevírá stánek naproti a Johana pozná sestru."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")


def fill(j):
    j.main("r7_main", ("Stánek naproti", "The Stall Across the Way"),
        ("Po návratu karavany vyrostl v Citadele Tříd hned naproti stanici stánek s otevřenou rukou a hrnkem za polovinu. "
         "Kastelánka Ilsa říká, že tady si každý rytíř staví vlastní typ, jenže ten cizí stánek se tváří jako náš. V trůnním sále čeká Rytíř Dědičnosti. "
         "Nauč se stavět třídy a pomoz obyvatelům hradu.",
         "After the caravan returned, a stall with an open hand sprang up right opposite the station in the Citadel of Classes, selling a mug at half price. "
         "Castellan Ilsa says every knight here builds a type of their own, but that stranger's stall poses as ours. The Knight of Inheritance waits in the throne hall. "
         "Learn to build classes and help the castle folk."))
    j.main("r7_boss", ("Rytíř s cizí pečetí", "The Knight with the Borrowed Seal"),
        ("Rytíř zdědil kouzla svých předků a každé po svém přepsal, dokonce i pancíř. "
         "Stiskni F a kouzla rozbij: změň přepsanou metodu, postav pancíř z jiného počtu plátů, nebo mu dej jinou zbraň, která plní stejnou smlouvu.",
         "The knight inherited his ancestors' spells and overrode each, even the armour. "
         "Press F and break the spells: change the overriding method, build the armour with a different number of plates, or give him another weapon that keeps the "
         "same contract."))

    j.chain(7, JOHANA, ("Klobouk držím v ruce. Dneska to nejde jinak.", "I keep my hat in my hands. Today there is no other way."), [
        scout(("Stánek s otevřenou rukou", "The Stall with the Open Palm"),
            ("Stejná ruka byla u karavany i v bažině a teď stojí naproti nám. Jdi se podívat, jak vypadá jejich stánek, ať vím, s kým se peru.",
             "That same hand hung over the caravan and in the swamp, and now it stands facing us. Go see their stall so I know whom I am fighting."),
            ("První hrnek zdarma? Ten trik znám. Sama jsem ho… někoho naučila. Dej mi chvíli.",
             "First mug free? I know that trick. I taught it to... someone, myself. Give me a moment."),
            object="banner_2", prompt=("Prohlédnout cizí stánek", "Inspect the rival stall"),
            found=("Stánek má stejný pult jako my, stejný zvonek i stejnou chybu v nápisu. Nad pultem visí otevřená ruka.",
                   "The stall has our counter, our bell and our spelling mistake. An open hand hangs above."),
            goal=("Stánek Levné ruky", "The Cheap Hand's stall")),
        defend(("Útok na náš pult", "An Attack on Our Counter"),
            ("Kdo vypije jejich kávu, zapomene celý den a pak se hádá, kdo komu dluží. Teď se rvou o náš pult. Postav se k němu a ubraň ho.",
             "Whoever drinks their coffee forgets a whole day, then quarrels over who owes whom. Now they are brawling over our counter. Stand by it and hold it."),
            ("Pult stojí, i sud s kávou. Jeden omámený pocestný se probral a ptal se, jaký je rok. Dala jsem mu vodu.",
             "The counter stands and so does the coffee barrel. One dazed traveller came round and asked what year it was. I gave him water."),
            object="banner_0", prompt=("Vztyčit prapor kompanie", "Raise the company banner"),
            waves=[("bandit", 3), ("bandit", 4)], goal=("Náš pult", "Our counter")),
        delivery(("Dopis na druhou stranu", "A Letter to the Other Side"),
            ("Ta ruka patří mé sestře Rozálii. Teď si říká Madam Levná. Vezmi jí prosím tenhle dopis. Odpovídat nemusí.",
             "That hand belongs to my sister Rosalie. She calls herself Madame Bargain now. Please take her this letter. She need not answer."),
            to=person("Madam Levná", "Madame Bargain", "npc_merchant"), prompt=("Předat dopis", "Hand over the letter"),
            found=("Madam Levná roztrhla obálku a přečetla první řádek: Pořád ji piju bez cukru. Schovala dopis do kapsy a neřekla nic.",
                   "Madame Bargain tore open the envelope and read the first line: I still drink it without sugar. She pocketed it and said nothing."),
            goal=("Madam Levná", "Madame Bargain")),
    ], guild=True)

    j.chain(7, person("Zbrojíř Ludvík Nýt", "Louis Rivet the Armourer", "npc_smith"),
        ("Zbroj zkouším kladivem a potom omluvou.", "I test armour with a hammer and then an apology."), [
        repair(("Balvan z cimbuří", "A Stone off the Battlements"),
            ("Kámen z cimbuří zavalil cestu do zbrojnice. Panošův synovec na něj kouzlí, ale kouzlo po kameni jen sklouzne. Učil se ho od strýce, tak se na to podívej.",
             "A stone off the battlements blocks the armoury road. The squire's nephew casts at it, but the spell just slides off. Look at it, he learned it from an uncle."),
            by=person("Panošův synovec Kašpar", "Casper the Squire's Nephew", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kašparovo kouzlo", "Fix Casper's spell")),
        cache(("Nýty do pancíře", "Rivets for the Plate"),
            ("Železné nýty mám v truhle a tu hlídají skřeti. Zámek povolí, jen když správně spočítáš hrnky pro stálé hosty. Prolom ho, než si z nýtů udělají náhrdelníky.",
             "My iron rivets are in a chest and goblins are guarding it. The lock only gives if you price the mugs for regulars correctly. "
             "Break it before they turn the rivets into necklaces."),
            ("Nýty jsou tady. Z jednoho jsem udělal Johaně přívěsek na klobouk. Snad ho klobouk unese.",
             "The rivets are here. I made one into a charm for Joanna's hat. I hope the hat can bear it."),
            enemy="goblin", guards=2,
            own=task(("Hrnek stojí 3 mince, stálému hostu 2. Vrať cenu za daný počet hrnků.",
                      "A mug costs 3 coins, 2 for a regular. Return the price for the given number of mugs."),
                     entry="cena", starter="int cena(int hrnky, boolean stamgast) {\n    int kus = stamgast ? 3 : 2;\n    return hrnky * kus;\n}\n",
                     solution="int cena(int hrnky, boolean stamgast) {\n    int kus = stamgast ? 2 : 3;\n    return hrnky * kus;\n}\n",
                     tests=[show([4, False], 12), show([4, True], 8), hide([0, True], 0)]),
            goal=("Truhla s nýty", "The rivet chest")),
    ])

    j.chain(7, person("Hlasatelka Markéta Polnice", "Margaret Bugle the Herald", "npc_messenger"),
        ("Vyhlášku čtu dvakrát. Podruhé pomaleji a naštvaněji.", "I read each decree twice. The second time slower and crosser."), [
        gather(("Vyhlášky na zemi", "Decrees on the Ground"),
            ("Kompanie mi zaplatila za hlášení o kávě a vítr mi vzal vyhlášky. Seber je, než je někdo přečte pozpátku.",
             "The company paid me to announce its coffee and the wind took the decrees. Gather them before someone reads them backwards."),
            ("Na jedné stojí: První hrnek zdarma. A na druhé: Pak si nevzpomeneš ani na ten první. Tu druhou jsem nepsala.",
             "One says: First mug free. The other: After that you will not even remember the first. I did not write that second one."),
            object="find_scroll", prompt=("Zvednout vyhlášku", "Pick up a decree"), count=3, goal=("Vyhlášky na nádvoří", "Decrees in the yard")),
        riddle(("Potomek a předek", "Child and Parent"),
            ("Učenec Hroznýš dědí titul po tátovi a tvrdí, že mluví stejně jako on. Zeptej se ho na jeho program.",
             "Scholar Hroznýš inherits a title from his father and says he speaks just as he does. Ask about his program."),
            by=person("Učenec Hroznýš", "Scholar Boa", "npc_teacher"),
            question=("Proměnná má typ předka, objekt je potomek. Co se vypíše?", "The variable has the parent type, the object is a child. What is printed?"),
            code="""
class Predek { String rada() { return "pij"; } }
class Potomek extends Predek {
    @Override String rada() { return "spi"; }
}
void main() {
    Predek p = new Potomek();
    IO.println(p.rada());
}
""",
            answers=["spi", "pij", "pij\nspi", "spi\npij"],
            hint=("Metodu vybírá skutečný objekt, ne typ na levé straně.", "The method is picked by the real object, not the type on the left."),
            why=("Přesně. Objekt je Potomek, takže platí jeho verze.", "Exactly. The object is a child, so its version applies."),
            thanks=("Takže dědic mluví po svém. Tátu to potěší, nebo vyděsí.", "So the heir speaks his own way. Father will be pleased, or alarmed.")),
    ])

    j.chain(7, person("Panoš Matěj Sedlo", "Matthew Saddle the Squire", "npc_guard"),
        ("Koně kartáčuju, dokud se jim nelíbím.", "I brush horses until they like me."), [
        hunt(("Sedlo v kleštích", "A Saddle in Peril"),
            ("Skřeti sebrali rytířovo sedlo a jezdí v něm na dřevěném koni. Rytíř se vrací za hodinu. Pomoz mi.",
             "Goblins took my knight's saddle and ride it on a wooden horse. The knight is back within the hour. Help."),
            ("Sedlo je celé, jen je cítit skřetem a laciným kafem. Vypral jsem ho dvakrát.",
             "The saddle is whole, only it reeks of goblin and cheap coffee. I have washed it twice."),
            enemy="goblin", count=3, champion=("Sedlový Pán", "Lord Saddle"), strength=2.3, goal=("Skřetí doupě", "The goblin den")),
        repair(("Vůz s brněním", "The Armour Wagon"),
            ("Vůz s brněním stojí uprostřed cesty a nikdo neprojede. Můj pomocník na něj čaruje už hodinu. Oprav mu to.",
             "The armour wagon sits in the middle of the road and nobody can get by. My helper has been casting at it for an hour. Fix it for him."),
            by=person("Pomocník Jeroným", "Jerome the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Jeronýmovo kouzlo", "Fix Jerome's spell")),
    ])

    j.chain(7, person("Kuchařka Blažena Pokličková", "Bertha Lidd the Cook", "npc_baker"),
        ("Polévku míchám třikrát doprava a jednou na truc.", "I stir soup three times right and once out of spite."), [
        cache(("Hrnky v bedně", "Mugs in a Box"),
            ("Hrnky, co mi Johana půjčila, jsou v bedně, která se zabouchla, a brouci si z ní udělali hospodu. Otevři ji.",
             "The box with all the mugs Joanna lent me has slammed shut and beetles have made it their inn. Open it."),
            ("Hrnky jsou celé. Jen v jednom sedí brouk s výrazem majitele.",
             "The mugs are whole. Only one holds a beetle with the look of an owner."),
            enemy="bug", guards=2, goal=("Bedna s hrnky od Johany", "Joanna's mug box")),
        delivery(("Guláš pro strážné", "Goulash for the Guards"),
            ("Strážní na hradbě celý den hlídali obě stanice a nic nejedli. Dones jim guláš, dokud vře.",
             "The guards on the wall watched both stations all day and ate nothing. Take them goulash while it boils."),
            to=person("Strážný Vít", "Vit the Guard", "npc_guard"), prompt=("Předat guláš", "Hand over the goulash"),
            found=("Vít: Díky. Pili jsme u té druhé a teď netuším, jestli jsem měl službu.", "Vit: Thanks. We drank at the other one and now I have no idea whether I was on duty.")),
    ])

    j.chain(7, person("Učedník hradního archiváře Řehoř Kalamář", "Gregory Inkwell the Archive Boy", "npc_monk"),
        ("Inkoust mám na nose už od úterka.", "I have had ink on my nose since Tuesday."), [
        scout(("Seznam dlužníků", "The List of Debtors"),
            ("Na nástěnce visí seznam, kdo co dluží u obou stánků. Opiš, co na něm stojí, ať kompanie ví, proč se lidi perou.",
             "A list of who owes what at both stalls hangs on the notice board. Copy it so the company knows why people are fighting."),
            ("Tatáž jména dluží u obou stánků totéž. Zapomněli, že už zaplatili.",
             "The same names owe the same at both stalls. They forgot they had already paid."),
            object="notice_board", prompt=("Opsat seznam", "Copy the list"),
            found=("Seznam má přes sto jmen a u každého druhého je poznámka: nevím, kdy jsem to pil.", "Over a hundred names, every second noted: no idea when I drank that."),
            goal=("Seznam na nástěnce", "The list on the board")),
        gather(("Ztracené kalamáře", "Lost Inkwells"),
            ("Skřeti mi vzali kalamáře a teď si nemám čím zapsat ani vlastní dluhy. Posbírej je, než budu psát borůvkami.",
             "Goblins took my inkwells and now even my debts go unwritten. Gather them before I must write in bilberry juice."),
            ("Mám je. Jeden je prázdný, ten asi někdo vypil.",
             "I have them. One is empty, probably drunk."),
            object="find_quill", prompt=("Sebrat kalamář", "Pick up an inkwell"), count=3, goal=("Rozházené kalamáře", "Scattered inkwells")),
    ])
