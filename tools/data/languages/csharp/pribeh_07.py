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
            ("Mám dopis pro mámu a nechci, aby ho viděl kdokoli jiný. Dones ho dolů do podhradí, a až se budeš vracet, neptej se, co v něm je.",
             "I have a letter for my mother and want no one else to see it. Take it down to the village below the walls, and when you come back do not ask what is in it."),
            to=person("Paní Blýskavá", "Mother Gleam", "npc_elder"), prompt=("Předat dopis", "Hand over the letter"),
            found=("Paní Blýskavá: Píše, že dům zůstane náš. A to se ho nikdo neptal. Ať mi řekne, komu za to platí.",
                   "Mother Gleam: He writes that the house stays ours. Nobody asked him. Let him tell me whom he pays for it.")),
        hunt(("Cvičný turnaj", "A Practice Joust"),
            ("Musím se rozhýbat. Na cvičišti řádí banda, co si říká Cvičení rytíři, a žádný z nich neumí sedět na koni. Sejmi je, ať vím, jestli mám co dělat.",
             "I need to loosen up. A gang calling themselves the Practice Knights is rampaging in the yard and none of them can sit a horse. Take them down so I know if I still can."),
            ("Dobrá rána. Já bych dal lepší, kdyby mi nevadilo, že se dneska nemůžu soustředit. Nechci o tom mluvit.",
             "A good strike. I would have struck better if I could concentrate today. I do not want to talk about it."),
            enemy="bandit", count=3, champion=("Pan Falešný Erb", "Sir Fake Arms"), strength=2.4, goal=("Cvičiště pod hradbou", "The practice yard")),
        cache(("Pohár cti", "The Cup of Honour"),
            ("V truhle u zbrojnice je pohár vítěze a k němu přiložené listiny. Skřeti ji chtějí odnést. Zažeň je a otevři zámek, na listinách mi záleží víc než na poháru.",
             "The winner's cup lies in a chest by the armoury with papers beside it. Goblins mean to carry it off. See them off and open the lock, the papers matter more to me than the cup."),
            ("Listiny o mém domě. Kdosi koupil dluh mé matky a já to věděl už měsíc. Schovej to, prosím, ještě to není můj den.",
             "Papers about my house. Somebody bought my mother's debt and I have known it for a month. Keep it, please, today is not yet my day."),
            enemy="goblin", guards=3, found=("Listina: dluh paní Blýskavé koupil P. K. a splatnost je den po finále.", "A deed: Mother Gleam's debt was bought by P. C. and falls due the day after the final."),
            goal=("Truhla u zbrojnice", "The armoury chest")),
    ], guild=True)

    c.chain(7, person("Zbrojířka Dobromila", "Dobromila the Armourer", "npc_smith"),
        ("Brnění zkouším na strašákovi, on si nestěžuje.", "I test armour on a scarecrow, he never complains."), [
        repair(("Vůz se štíty", "The Shield Cart"),
            ("Vůz s novými štíty uvízl v bráně. Panoš na něj kouzlí, ale jeho rytíř má jinou hmotnost, než si myslí, a nepočítá s brněním. Oprav mu to.",
             "The cart of new shields is stuck in the gateway. A page is casting at it, but his knight weighs other than he thinks, he forgets the armour. Fix it."),
            by=person("Panoš Štěpán", "Stephen the Page", "npc_villager"), obstacle="cart", prompt=("Opravit Štěpánovo kouzlo", "Fix Stephen's spell"),
            own=task(("Vrať celkovou váhu: váhu rytíře plus váhu jeho brnění.", "Return the total weight: the knight's weight plus the weight of his armour."),
                entry="Vaha",
                starter=code("""
                    var r = new Rytir(70, 25);
                    int Vaha(int telo, int brneni)
                    {
                        return new Rytir(telo, brneni).Telo;
                    }
                    record Rytir(int Telo, int Brneni);
                """),
                solution=code("""
                    var r = new Rytir(70, 25);
                    int Vaha(int telo, int brneni)
                    {
                        var rytir = new Rytir(telo, brneni);
                        return rytir.Telo + rytir.Brneni;
                    }
                    record Rytir(int Telo, int Brneni);
                """),
                tests=[show([70, 25], 95), show([80, 0], 80), hide([1, 1], 2)])),
        gather(("Erby z prachu", "Coats of Arms from the Dust"),
            ("Z věže spadly malované erby soutěžících a leží po nádvoří. Posbírej je, jinak rozhodčí uvidí lva a bude si myslet, že je to kocour.",
             "Painted shields of the competitors fell from the tower and lie about the courtyard. Gather them, or the referee will see a lion and take it for a tomcat."),
            ("Všech pět. Lev má pořád jen jedno oko, ale namaluju mu druhé. Nikdo se nepozná.",
             "All five. The lion still has only one eye, but I shall paint the other. Nobody will tell."),
            object="banner_1", prompt=("Sebrat erb", "Pick up the shield"), count=5, goal=("Popadané erby", "Fallen arms")),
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
            hint=("Důležité je, jaký objekt tam opravdu je, ne jaké jméno má proměnná.", "What matters is which object is really there, not the variable's type."),
            why=("Metoda je virtuální a přepsaná, takže se volá ta potomkova.", "The method is virtual and overridden, so the heir's version is called."),
            thanks=("Předek by se divil. Zapisuju: potomek zdraví, předek jen mlčí.", "The ancestor would be surprised. I write: the heir greets, the ancestor says nothing.")),
        scout(("Pečeť na bráně", "The Seal on the Gate"),
            ("U brány někdo v noci něco přilepil a ráno to zmizelo. Zbyl jen otisk. Prohlédni ho, já na to nemám oči, mám jen kroniku.",
             "Someone stuck something to the gate in the night and by morning it was gone. Only a mark remains. Look at it, I have no eyes for it, only my chronicle."),
            ("Usměvavá tvář ve vosku. Zapisuju ji do kroniky i s datem, ať ji soud najde.", "A smiling face in wax. I set it down with the date for the court to find."),
            object="torch", prompt=("Zkontrolovat otisk", "Check the mark"),
            found=("Ve vosku je otisk usměvavé tváře a pod ním datum finále.", "The wax holds a smiling face and below it the date of the final."),
            goal=("Voskový otisk", "The wax mark")),
    ])

    c.chain(7, person("Kuchařka Jarmila", "Jarmila the Cook", "npc_baker"),
        ("Polévku míchám jen po směru hodin, jinak by se urazila.", "I stir the soup only clockwise or it takes offence."), [
        repair(("Trám v kuchyňských dveřích", "The Beam in the Kitchen Door"),
            ("Přes dveře do spíže spadl trám a hosté turnaje nebudou mít co jíst. Kuchtík kouzlí, ale zapomněl předat, kolik hladových je. Spravit to.",
             "A beam has fallen across the pantry door and the tourney guests will go hungry. The kitchen boy is casting but forgot to pass how many are hungry. Put it right."),
            by=person("Kuchtík Bertík", "Bertie the Scullion", "npc_villager"), obstacle="log", prompt=("Opravit Bertíkovo kouzlo", "Fix Bertie's spell")),
        defend(("Spíž pod útokem", "The Pantry Besieged"),
            ("Hmyz se vrhl do spíže s hostinou na finále. Když ji spasou, budou hosté jíst jen chléb a moje pověst. Ubraň spíž.",
             "Insects have swarmed the pantry holding the final feast. If they eat it, the guests dine on bread and my reputation. Defend the pantry."),
            ("Spíž je celá. Mám i polévku pro tebe, ale nemíchej ji.", "The pantry is intact. I have soup for you too, but do not stir it."),
            object="barrel", prompt=("Zavřít okenice a bránit spíž", "Close the shutters and defend"), waves=[("bug", 4), ("bug", 3), ("golem", 1)],
            goal=("Spíž", "The pantry")),
    ])

    c.chain(7, person("Hlasatel Ondřej", "Andrew the Herald", "npc_messenger"),
        ("Jména hlásím od konce, ať diváci do poslední chvíle nevědí.", "I call the names from the end so the crowd does not know until the last moment."), [
        repair(("Balvan před pódiem", "The Boulder before the Stage"),
            ("Balvan se skutálel před pódium a lidé neuvidí klání. Trubač na něj kouzlí, ale jeho potomek zapomněl zavolat předka. Ukaž mu to.",
             "A boulder has rolled before the stage and the crowd cannot see the bout. My trumpeter is casting, but his heir forgot to call the ancestor. Show him."),
            by=person("Trubač Radovan", "Radovan the Trumpeter", "npc_villager"), obstacle="rock_big", prompt=("Opravit Radovanovo kouzlo", "Fix Radovan's spell")),
        gather(("Ukradené pozvánky", "Stolen Invitations"),
            ("Někdo vybral z mé brašny pozvánky pro čestné hosty. Jestli přijdou jiní, budou klání sledovat ti, kdo za ně zaplatili. Najdi je.",
             "Someone emptied my bag of invitations for the honoured guests. If others come instead, the bout will be watched by whoever paid for them. Find them."),
            ("Pět pozvánek a u jedné přišpendlený seznam: komu prodat lístek a za kolik. Jestřábová tam není. Divné.",
             "Five invitations, and on one a pinned list of whom to sell a ticket to and for how much. Hawke is not on it. Odd."),
            object="event_lectern", prompt=("Sebrat pozvánku", "Pick up the invitation"), count=5, goal=("Rozházené pozvánky", "Scattered invitations")),
        delivery(("Seznam pro kastelánku", "A List for the Castellan"),
            ("Ten seznam patří paní kastelánce. Mně by hlas selhal, kdybych jí ho četl. Dones jí ho a hlavně neříkej, že jsem ho viděl první.",
             "That list belongs with the castellan. My voice would fail if I read it to her. Take it over, and above all do not say I saw it first."),
            to=person("Písařka Ludiše", "Lucy the Clerk", "npc_teacher"), prompt=("Předat seznam", "Hand over the list"),
            found=("Ludiše: Jedenáct jmen, tři z lístků se slevou. Kastelánka přidá stráž. A vám gratuluje, i když to neřekne.",
                   "Lucy: Eleven names, three from discounted slips. The castellan will add guards. She also congratulates you, though she will not say so.")),
    ])
