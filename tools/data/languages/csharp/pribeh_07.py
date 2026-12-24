"""Velký turnaj Sedmi praporů, oblast 7: Citadela tříd."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

VAVRINEC = person("Rytíř Vavřinec Blýskavý", "Sir Lawrence Gleam", "npc_knight")


def fill(c):
    c.main("r7_main", ("Prapor Lva", "The Lion Banner"),
        ("V Citadele se klání na dvoře, kde každý rytíř staví svůj vlastní rod a tvrdí, že je nejstarší. Kastelánka Ilsa dohlíží na čest zápasu "
         "a sir Vavřinec se od propasti moc neusmívá. Pomoz hradním lidem a potom vstup do trůnního sálu za Rytířem Dědičnosti.",
         "At the Citadel they joust in the courtyard, where each knight builds his own line and claims it is the oldest. Castellan Ilsa keeps the honour of the bout "
         "and Sir Lawrence has not smiled much since the abyss. Help the castle folk, then enter the throne hall to meet the Knight of Inheritance."))
    c.main("r7_boss", ("Zděděný úder", "The Inherited Blow"),
        ("Rytíř Dědičnosti je hradní kolo turnaje a útočí kouzly po předcích: úderem přes odkaz na předka, pancířem ze stavby a ranou, kterou po předkovi přepsal. "
         "Když ho chytíš při seslání, rozbij kouzlo klávesou F: uřízni rytíře na jeho předka, postav pancíř jinak, anebo změň přepsanou metodu.",
         "The Knight of Inheritance is the castle round of the tourney and attacks with ancestral spells: a blow through a link to the ancestor, armour from building and a strike he rewrote. "
         "Catch him casting and break it with F: cut the knight down to his ancestor, build the armour differently or change the rewritten method."))

    c.chain(7, VAVRINEC, ("Dneska leštím jen levou polovinu brnění. Na pravou nemám náladu.", "Today I polish only the left half of my armour. I have no heart for the right."), [
        delivery(("Dopis s pečetí", "A Sealed Letter"),
            ("Mám dopis pro mámu a nechci, aby ho viděl kdokoli jiný. Dones jí ho, najdeš ji jihovýchodně odtud, a až se budeš vracet, neptej se, co v něm je.",
             "I have a letter for my mother and want no one else to see it. Take it to her, south-east of here, and when you come back do not ask what is in it."),
            to=person("Paní Blýskavá", "Mother Gleam", "npc_elder"), prompt=("Předat dopis", "Hand over the letter"),
            found=("Paní Blýskavá: Píše, že dům zůstane náš. A to se ho nikdo neptal. Ať mi řekne, komu za to platí.",
                   "Mother Gleam: He writes that the house stays ours. Nobody asked him. Let him tell me whom he pays for it.")),
        hunt(("Cvičný turnaj", "A Practice Joust"),
            ("Musím se rozhýbat. V blátě řádí banda, co si říká Cvičení rytíři, a žádný z nich neumí sedět na koni. Sejmi je, ať vím, jestli mám co dělat.",
             "I need to loosen up. A gang calling themselves the Practice Knights is rampaging in the mud and none of them can sit a horse. Take them down so I know if I still can."),
            ("Dobrá rána. Já bych dal lepší, kdyby mi nevadilo, že se dneska nemůžu soustředit. Nechci o tom mluvit.",
             "A good strike. I would have struck better if I could concentrate today. I do not want to talk about it."),
            enemy="bandit", count=3, champion=("Pan Falešný Erb", "Sir Fake Arms"), strength=2.4, goal=("Cvičiště v blátě", "The muddy practice ground")),
        cache(("Pohár cti", "The Cup of Honour"),
            ("V truhle nedaleko brány je pohár vítěze a k němu přiložené listiny. Skřeti ji chtějí odnést. Zažeň je a otevři zámek, na listinách mi záleží víc než na poháru.",
             "The winner's cup lies in a chest near the gate with papers beside it. Goblins mean to carry it off. See them off and open the lock, the papers matter more to me than the cup."),
            ("Listiny o mém domě. Kdosi koupil dluh mé matky a já to věděl už měsíc. Schovej to, prosím, ještě to není můj den.",
             "Papers about my house. Somebody bought my mother's debt and I have known it for a month. Keep it, please, today is not yet my day."),
            enemy="goblin", guards=3, found=("Listina: dluh paní Blýskavé koupil P. K. a splatnost je den po finále.", "A deed: Mother Gleam's debt was bought by P. C. and falls due the day after the final."),
            goal=("Truhla s pohárem", "The winner's cup chest")),
    ], guild=True)

    c.chain(7, person("Zbrojířka Dobromila", "Dobromila the Armourer", "npc_smith"),
        ("Brnění zkouším na strašákovi, on si nestěžuje.", "I test armour on a scarecrow, he never complains."), [
        repair(("Vůz se štíty", "The Shield Cart"),
            ("Vůz s novými štíty uvízl u vody. Panoš na něj kouzlí, ale jeho rytíř má jinou hmotnost, než si myslí, a nepočítá s brněním. Oprav mu to.",
             "The cart of new shields is stuck near the water. A page is casting at it, but his knight weighs other than he thinks, he forgets the armour. Fix it."),
            by=person("Panoš Štěpán", "Stephen the Page", "npc_villager"), obstacle="cart", prompt=("Opravit Štěpánovo kouzlo", "Fix Stephen's spell"),
            own=task(("Vrať celkovou váhu: váhu rytíře plus váhu jeho brnění.", "Return the total weight: the knight's weight plus the weight of his armour."),
                entry="Vaha",
                starter=code("""
                    int Vaha(int telo, int brneni)
                    {
                        return new Rytir(telo, brneni).Telo;
                    }
                    record Rytir(int Telo, int Brneni);
                """),
                solution=code("""
                    int Vaha(int telo, int brneni)
                    {
                        var rytir = new Rytir(telo, brneni);
                        return rytir.Telo + rytir.Brneni;
                    }
                    record Rytir(int Telo, int Brneni);
                """),
                tests=[show([70, 25], 95), show([80, 0], 80), hide([1, 1], 2)])),
        gather(("Erby z prachu", "Coats of Arms from the Dust"),
            ("Vítr roznesl látkové erby soutěžících po louce. Posbírej je, ať je stihnu znovu přišít. Toho lva vezmi taky, i když vypadá trochu jako kocour.",
             "The wind scattered the competitors' cloth badges across the meadow. Gather them so I can sew them back on in time. Take the lion too, even if it looks a bit like a tomcat."),
            ("Všech pět. Lev má pořád jen jedno oko, ale namaluju mu druhé. Nikdo se nepozná.",
             "All five. The lion still has only one eye, but I shall paint the other. Nobody will tell."),
            object="find_cloth", prompt=("Zvednout látkový erb", "Pick up the cloth badge"), count=5, goal=("Popadané erby", "Fallen arms")),
    ])

    c.chain(7, person("Kronikář Bohumír", "Godfrey the Chronicler", "npc_monk"),
        ("Do kroniky píšu jen to, co jsem viděl na vlastní oči, a pak ještě jednu větu navíc.", "I write in the chronicle only what I saw with my own eyes, and then one more sentence."), [
        riddle(("Rodokmen rytíře", "The Knight's Family Tree"),
            ("Pro kroniku jsem sepsal jeden rod jako program, ale metody si v něm pletou jména. Řekni mi, co vypíše, ať to zapíšu správně.",
             "I set out a family for the chronicle as a program, but the methods muddle the names. Tell me what it prints so I can record it properly."),
            by=person("Kronikář Bohumír", "Godfrey the Chronicler", "npc_monk"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
Rytir r = new Dedic();
Console.WriteLine(r.Pozdrav());

class Rytir { public virtual string Pozdrav() => "Zdar"; }
class Dedic : Rytir
{
    public override string Pozdrav() => "Zdravím, předku";
}
""",
            answers=["Zdravím, předku", "Zdar", "Zdar Zdravím, předku", "Dedic"],
            hint=("Podívej se, jaký objekt se vytvoří za slovem new a jakou metodu přepisuje.",
                  "Look at which object is created after new and which method it overrides."),
            why=("Metoda je virtuální a přepsaná, takže se volá ta potomkova.", "The method is virtual and overridden, so the heir's version is called."),
            thanks=("Předek by se divil. Zapisuju: potomek zdraví, předek jen mlčí.", "The ancestor would be surprised. I write: the heir greets, the ancestor says nothing.")),
        scout(("Pečeť na útržku", "The Seal on the Scrap"),
            ("V noci mi někdo ukázal zapečetěný dopis a ráno jsem z něj našel jen utržený roh. Prohlédni pečeť. Na tak drobný otisk už mám oči moc unavené od kroniky.",
             "Someone showed me a sealed letter last night. By morning all I could find was a torn corner. Have a look at the seal. My eyes are too tired from all that reading to make out such a small mark."),
            ("Usměvavá tvář ve vosku. Zapisuju ji do kroniky i s datem, ať ji soud najde.", "A smiling face in wax. I set it down with the date for the court to find."),
            object="find_letter", prompt=("Zkontrolovat otisk", "Check the mark"),
            found=("Ve vosku je otisk usměvavé tváře a pod ním datum finále.", "The wax holds a smiling face and below it the date of the final."),
            goal=("Voskový otisk", "The wax mark")),
    ])

    c.chain(7, person("Kuchařka Jarmila", "Jarmila the Cook", "npc_baker"),
        ("Polévku míchám jen po směru hodin, jinak by se urazila.", "I stir the soup only clockwise or it takes offence."), [
        repair(("Překážka se zásobami", "The Blocked Supply Run"),
            ("Přes přístupovou cestu spadl kmen. Kudy teď vozit jídlo pro hosty? Bertík na něj zkouší kouzlo, ale kmen se jen líně převalí a znovu lehne. Sprav mu kouzlo.",
             "A tree came down across the approach. How are we supposed to get food to the guests now? Bertie keeps trying his spell, but the tree just rolls over and settles back down. Help him fix it."),
            by=person("Kuchtík Bertík", "Bertie the Scullion", "npc_villager"), obstacle="log", prompt=("Opravit Bertíkovo kouzlo", "Fix Bertie's spell")),
        defend(("Sud s hostinou pod útokem", "The Feast Barrel under Attack"),
            ("Zásoby na hostinu jsem zavřela do sudu a brouci už se dobývají dovnitř. Jestli je necháš žrát, hostům zbyde leda chleba a moje pověst. Ubraň ten sud.",
             "I packed the feast provisions into a barrel and beetles are already trying to get in. If you let them feed, the guests will have bread and my reputation for dinner. Guard that barrel."),
            ("Spíž je celá. Mám i polévku pro tebe, ale nemíchej ji.", "The pantry is intact. I have soup for you too, but do not stir it."),
            object="barrel", prompt=("Pohlídat sud s jídlem", "Guard the provisions barrel"), waves=[("bug", 4), ("bug", 3), ("golem", 1)],
            goal=("Sud se zásobami", "The provisions barrel")),
    ])

    c.chain(7, person("Hlasatel Ondřej", "Andrew the Herald", "npc_messenger"),
        ("Jména hlásím od konce, ať diváci do poslední chvíle nevědí.", "I call the names from the end so the crowd does not know until the last moment."), [
        repair(("Balvan u hradeb", "A Boulder by the Walls"),
            ("Balvan se dokutálel na dlažbu u hradeb a zahradil cestu divákům. Trubač na něj zkusil kouzlo a ozvalo se jen hlasité lupnutí. Pomoz mu uvolnit průchod.",
             "A boulder rolled onto the paving by the wall and blocked the way for the crowd. My trumpeter tried a spell and all he got was a loud pop. Help him clear the way."),
            by=person("Trubač Radovan", "Radovan the Trumpeter", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radovanovo kouzlo", "Fix Radovan's spell")),
        gather(("Ukradené pozvánky", "Stolen Invitations"),
            ("Někdo vybral z mé brašny pozvánky pro čestné hosty. Jestli přijdou jiní, budou klání sledovat ti, kdo za ně zaplatili. Najdi je.",
             "Someone emptied my bag of invitations for the honoured guests. If others come instead, the bout will be watched by whoever paid for them. Find them."),
            ("Pět pozvánek a u jedné přišpendlený seznam: komu prodat lístek a za kolik. Jestřábová tam není. Divné.",
             "Five invitations, and on one a pinned list of whom to sell a ticket to and for how much. Hawke is not on it. Odd."),
            object="find_letter", prompt=("Sebrat pozvánku", "Pick up the invitation"), count=5, goal=("Rozházené pozvánky", "Scattered invitations")),
        delivery(("Seznam pro kastelánku", "A List for the Castellan"),
            ("Ten seznam patří paní kastelánce. Mně by hlas selhal, kdybych jí ho četl. Dones jí ho a hlavně neříkej, že jsem ho viděl první.",
             "That list belongs with the castellan. My voice would fail if I read it to her. Take it over, and above all do not say I saw it first."),
            to=person("Písařka Ludiše", "Lucy the Clerk", "npc_teacher"), prompt=("Předat seznam", "Hand over the list"),
            found=("Ludiše: Jedenáct jmen. Tři lidé za pozvání zřejmě zaplatili. Přidám stráž. A děkuju, i když to nerada říkám nahlas.",
                   "Lucy: Eleven names. Three people seem to have paid for an invitation. I'll post another guard. And thank you, though I don't often say it aloud.")),
    ])
