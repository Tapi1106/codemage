"""Kávová kompanie, oblast 7: Levná ruka otevírá stánek naproti a Johana pozná sestru."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")


def fill(j):
    j.main("r7_main", ("Stánek naproti", "The Stall Across the Way"),
        ("Po návratu karavany vyrostl hned naproti stanici v Citadele Tříd stánek s otevřenou rukou a hrnek za polovic. Kastelánka Ilsa říká, že si každý rytíř staví vlastní typ, a ten cizí se tváří jako náš. "
         "V trůnním sále čeká Rytíř Dědičnosti. Nauč se stavět třídy a pomoz obyvatelům hradu.",
         "After the caravan returned, a stall with an open hand sprang up right opposite the station in the Citadel of Classes, a mug for half. Castellan Ilsa says every knight builds his own type, and that stranger poses as ours. "
         "The Knight of Inheritance waits in the throne hall. Learn to build classes and help the castle folk."))
    j.main("r7_boss", ("Rytíř s cizí pečetí", "The Knight with the Borrowed Seal"),
        ("Rytíř zdědil kouzla svých předků a každé po svém přepsal, dokonce i jejich pancíř. Stiskni F a kouzla rozbij: ať udeří jako jeho předek, "
         "postav pancíř z jiného počtu plátů, nebo změň přepsanou metodu.",
         "The knight inherited his ancestors' spells and overrode each, even their armour. Press F and break the spells: make him strike like his ancestor, "
         "build the armour with a different number of plates, or change the overriding method."))

    j.chain(7, JOHANA, ("Klobouk držím v ruce. Dneska to nejde jinak.", "I keep my hat in my hands. Today there is no other way."), [
        scout(("Stánek s otevřenou rukou", "The Stall with the Open Palm"),
            ("U karavany i v bažině byla stejná ruka a teď stojí naproti nám. Jdi se podívat, jak vypadá jejich stánek, ať vím, s kým se peru.",
             "That same hand hung over the caravan and in the swamp, and now it stands facing us. Go see their stall so I know whom I am fighting."),
            ("Hrnek zdarma na první pokus? Znám ten trik. Naučila jsem ho… někoho. Dej mi chvíli.",
             "A free mug on the first try? I know that trick. I taught it to... someone. Give me a moment."),
            object="banner_2", prompt=("Prohlédnout cizí stánek", "Inspect the rival stall"),
            found=("Stánek má stejný pult jako my, stejný zvonek i stejnou chybu v nápisu. Nad pultem visí otevřená ruka.",
                   "The stall has our counter, our bell and our spelling mistake. An open hand hangs above."),
            goal=("Stánek Levné ruky", "The Cheap Hand's stall")),
        defend(("Útok na náš pult", "An Attack on Our Counter"),
            ("Lidé po jejím hrnku zapomínají celý den a pak se hádají, komu dluží. Teď se rvou o náš pult. Postav se ke stanici a ubraň ji.",
             "People who drink her mug forget a whole day, then quarrel over who owes what. Now they are brawling over our counter. Stand by the station and hold it."),
            ("Pult stojí, i sud s kávou. Jeden opilý pocestný spí a ptá se, jaký je rok. Dal jsem mu vodu.",
             "The counter stands and so does the coffee barrel. One dazed traveller sleeps and asks the year. I gave him water."),
            object="banner_0", prompt=("Vztyčit prapor kompanie", "Raise the company banner"),
            waves=[("bandit", 3), ("bandit", 4)], goal=("Stanice pod hradbami", "The station beneath the walls")),
        delivery(("Dopis na druhou stranu", "A Letter to the Other Side"),
            ("Ta ruka patří mojí sestře Rozálii. Rozálie Levná, tak si říká. Vem jí tenhle dopis, prosím. Nemusí odpovídat.",
             "That hand belongs to my sister Rosalie. Rosalie Bargain, she calls herself. Please take her this letter. She need not answer."),
            to=person("Madam Levná", "Madame Bargain", "npc_merchant"), prompt=("Předat dopis", "Hand over the letter"),
            found=("Madam Levná roztrhla obálku a přečetla první řádek: Pořád to piju bez cukru. Dala si ho do kapsy a neřekla nic.",
                   "Madame Bargain tore open the envelope and read the first line: I still drink it without sugar. She pocketed it and said nothing."),
            goal=("Madam Levná", "Madame Bargain")),
    ], guild=True)

    j.chain(7, person("Zbrojíř Ludvík Nýt", "Louis Rivet the Armourer", "npc_smith"),
        ("Zbroj zkouším kladivem a potom omluvou.", "I test armour with a hammer and then an apology."), [
        repair(("Balvan z cimbuří", "A Stone off the Battlements"),
            ("Kámen z cimbuří zavalil cestu do zbrojnice. Panošův synovec na něj kouzlí, ale kouzlo po kameni jen sklouzne. Podívej se na něj, učil se ho od strejdy.",
             "A stone off the battlements blocks the armoury road. The squire's nephew casts at it, but the spell just slides off. Look at it, he learned it from an uncle."),
            by=person("Panošův synovec Kašpar", "Casper the Squire's Nephew", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kašparovo kouzlo", "Fix Casper's spell")),
        cache(("Nýty do pancíře", "Rivets for the Plate"),
            ("Železné nýty jsem uložil do truhly a teď ji střeží skřeti. Prolom zámek, než si z nich udělají náhrdelníky.",
             "I stored the iron rivets in a chest and goblins now guard it. Break the lock before they turn them into necklaces."),
            ("Nýty jsou tu. Z jednoho jsem udělal Johaně přívěsek na klobouk. Ať to unese.",
             "The rivets are here. I made a charm for Joanna's hat from one. May it bear up."),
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
            ("Tady stojí: první hrnek zdarma. A na té druhé: a hned potom ti z toho nic nezbude. To druhé jsem nepsala.",
             "Here it says: first mug free. And on the other: and right after you lose it all. I did not write that second one."),
            object="bush", prompt=("Zvednout vyhlášku", "Pick up a decree"), count=3, goal=("Vyhlášky na nádvoří", "Decrees in the yard")),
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
            answers=["spi", "pij", "pij spi", "spipij"],
            hint=("Metodu vybírá skutečný objekt, ne typ na levé straně.", "The method is picked by the real object, not the type on the left."),
            why=("Přesně. Objekt je Potomek, takže platí jeho verze.", "Exactly. The object is a child, so its version applies."),
            thanks=("Takže dědic mluví po svém. Tátu to potěší, nebo vyděsí.", "So the heir speaks his own way. Father will be pleased, or alarmed.")),
    ])

    j.chain(7, person("Panoš Matěj Sedlo", "Matthew Saddle the Squire", "npc_guard"),
        ("Koně kartáčuju, dokud se jim nelíbím.", "I brush horses until they like me."), [
        hunt(("Sedlo v kleštích", "A Saddle in Peril"),
            ("Skřeti si vzali rytířovo sedlo a jezdí na něm na dřevěném koni. Rytíř se vrací za hodinu. Pomoz mi.",
             "Goblins took my knight's saddle and ride it on a wooden horse. The knight is back within the hour. Help."),
            ("Sedlo je celé, jen z něj voní skřetí káva od konkurence. Vypral jsem ho dvakrát.",
             "The saddle is whole, only it smells of the rival's goblin coffee. I washed it twice."),
            enemy="goblin", count=3, champion=("Sedlový Pán", "Lord Saddle"), strength=2.3, goal=("Skřetí stáj", "The goblin stable")),
        repair(("Vůz s brněním", "The Armour Wagon"),
            ("Vůz s brněním stojí v bráně a nikdo nemůže ven ani dovnitř. Panošův pomocník na něj čaruje už hodinu. Oprav mu to.",
             "The armour wagon sits in the gateway and nobody can get in or out. A squire's helper has been casting at it for an hour. Fix it for him."),
            by=person("Pomocník Jeroným", "Jerome the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Jeronýmovo kouzlo", "Fix Jerome's spell")),
    ])

    j.chain(7, person("Kuchařka Blažena Pokličková", "Bertha Lidd the Cook", "npc_baker"),
        ("Polévku míchám třikrát doprava a jednou na truc.", "I stir soup three times right and once out of spite."), [
        cache(("Komora s hrnci", "The Pot Pantry"),
            ("Komora se mi zabouchla a v ní zůstaly všechny hrnky, co Johana půjčila. Brouci si z ní udělali hotel. Otevři ji.",
             "My pantry slammed shut with all the mugs Joanna lent me. Beetles made it their inn. Open it."),
            ("Hrnky jsou celé. Jen v jednom sedí brouk s výrazem majitele.",
             "The mugs are whole. Only one holds a beetle with the look of an owner."),
            enemy="bug", guards=2, goal=("Zabouchnutá komora", "The slammed pantry")),
        delivery(("Guláš pro strážné", "Goulash for the Guards"),
            ("Strážní na hradbě celý den hlídali obě stanice a nic nejedli. Dones jim guláš, dokud vře.",
             "The guards on the wall watched both stations all day and ate nothing. Take them goulash while it boils."),
            to=person("Strážný Vít", "Vit the Guard", "npc_guard"), prompt=("Předat guláš", "Hand over the goulash"),
            found=("Vít: Díky. Pili jsme u té druhé a teď netuším, jestli jsem měl službu.", "Vit: Thanks. We drank at the other one and now I have no idea whether I was on duty.")),
    ])

    j.chain(7, person("Učedník hradního archiváře Řehoř Kalamář", "Gregory Inkwell the Archive Boy", "npc_monk"),
        ("Inkoust mám na nose už od úterka.", "I have had ink on my nose since Tuesday."), [
        scout(("Seznam dlužníků", "The List of Debtors"),
            ("Na dveřích hradní sýpky visí seznam, kdo co dluží u obou stánků. Opiš, co na něm stojí, ať kompanie ví, proč se lidi perou.",
             "A list of who owes what at both stalls hangs on the granary door. Copy it so the company knows why people fight."),
            ("Stejné jméno dluží na obou stáncích totéž. Zapomněli, že už zaplatili.",
             "The same name owes the same at both stalls. They forgot they had paid."),
            object="notice_board", prompt=("Opsat seznam", "Copy the list"),
            found=("Seznam má přes sto jmen a u každého druhého je poznámka: nevím, kdy jsem to pil.", "Over a hundred names, every second noted: no idea when I drank that."),
            goal=("Seznam na dveřích", "The list on the door")),
        gather(("Ztracené kalamáře", "Lost Inkwells"),
            ("Skřeti mi vzali kalamáře a teď si nemám čím zapsat ani vlastní dluhy. Posbírej je, než budu psát borůvkami.",
             "Goblins took my inkwells and now even my debts go unwritten. Gather them before I must write in bilberry juice."),
            ("Mám je. Jeden je prázdný, ten asi vypili.",
             "I have them. One is empty, probably drunk."),
            object="crate", prompt=("Sebrat kalamář", "Pick up an inkwell"), count=3, goal=("Rozházené kalamáře", "Scattered inkwells")),
    ])
