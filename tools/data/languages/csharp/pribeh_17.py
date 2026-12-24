"""Velký turnaj Sedmi praporů, oblast 17: Síň Rady."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r17_main", ("Finále před Radou", "The Final before the Council"),
        ("Sedm praporů visí v Síni Mistrů a finále se koná před samou Radou. Proti tobě stojí Silvie Jestřábová bez masky, a poprvé po třiceti letech si nikdo nemohl koupit výsledek. "
         "Než vejdeš do kruhu, pomoz lidem v síni s posledními přípravami a ukaž Velmistrovi celé dílo.",
         "The seven banners hang in the Hall of Masters and the final is held before the Council itself. Against you stands Sylvie Hawke without her mask, and for the first time in thirty years nobody could buy the result. "
         "Before you step into the ring, help the people of the hall with the last preparations and show the Grandmaster the whole work."))

    c.chain(17, KORDULA, ("Paragraf sto: vítěz je ten, kdo vyhrál. Napsala jsem ho dnes a hrozně se mi líbí.", "Paragraph one hundred: the winner is the one who won. I wrote it today and I like it enormously."), [
        cache(("Zapečetěná kniha výsledků", "The Sealed Book of Results"),
            ("Poprvé mám knihu, ve které je výsledek prázdný, dokud se nebojuje. Leží v truhle a golem ji stráží. Zámek chce, aby z výsledků zbyly jen ty, co opravdu proběhly.",
             "For the first time I have a book where the result is blank until the fight is fought. It lies in a chest, guarded by a golem. The lock wants only the bouts that really took place."),
            ("Kniha je prázdná na finálové stránce. Krásnější stránku jsem neviděla. Sedm praporů, nula sázek.",
             "The final page is blank. I have never seen a lovelier page. Seven banners, no wagers."),
            enemy="golem", guards=1, prompt=("Vyfiltrovat skutečné zápasy", "Filter the real bouts"), goal=("Truhla s knihou výsledků", "The results chest"),
            own=task(("Vrať, kolik zápasů má skutečný čas, tedy číslo větší než nula.", "Return how many bouts have a real time, meaning a number greater than zero."),
                entry="Skutecne",
                starter=code("""
                    int Skutecne(int[] casy)
                    {
                        return casy.Count(c => c >= 0);
                    }
                """),
                solution=code("""
                    int Skutecne(int[] casy)
                    {
                        return casy.Count(c => c > 0);
                    }
                """),
                tests=[show([[3, 0, 5]], 2), show([[0, 0]], 0), hide([[]], 0), hide([[-1, 7]], 1)])),
        defend(("Poslední brána do kruhu", "The Last Gate to the Ring"),
            ("Kurzovi poslední přívrženci nechtějí, aby se finále vůbec konalo, když ho nemůžou prodat. Vyžeň je od brány do kruhu, než Rada usedne.",
             "Kurz's last followers do not want the final held at all, since they cannot sell it. Drive them from the gate to the ring before the Council sits down."),
            ("Brána je volná a Rada usedá. Teď už jen ty a Silvie a nikdo nemá na čem vydělat.",
             "The gate is clear and the Council is taking its seats. Now it is only you and Sylvie, and nobody has anything to earn."),
            object="banner_2", prompt=("Zavřít bránu a bránit ji", "Shut the gate and defend"), waves=[("bandit", 4), ("skeleton", 4), ("golem", 2), ("bandit", 5)],
            goal=("Brána do kruhu", "The gate to the ring")),
        hunt(("Finále: proti Silvii", "The Final: Against Sylvie"),
            ("Silvie stojí v kruhu, hůl odložila a naposledy si nasadila masku, aby ji pak mohla sama strhnout. Poraz ji poctivě. Tohle nikdo předem nevyplatil.",
             "Sylvie stands in the ring, has laid aside her stick and put the mask on one last time so she can tear it off herself. Beat her fairly. Nobody has paid for this one in advance."),
            ("Silvie sundala masku sama a podala ti rukavice. Řekla jen: dobře, už umím prohrát. Kordula to zapsala do paragrafu sto a brečela do něj.",
             "Sylvie took off the mask herself and handed you the gloves. All she said was: good, now I can lose. Cordula entered it under paragraph one hundred and wept into it."),
            enemy="bandit", count=1, champion=("Silvie Jestřábová", "Sylvie Hawke"), strength=4.0, object="banner_0", goal=("Finálový kruh", "The final ring")),
    ], guild=True)

    c.chain(17, person("Rytíř Vavřinec", "Sir Lawrence", "npc_knight"),
        ("Dneska jsem si vyleštil jen srdce. Ostatní počká.", "Today I polished only my heart. The rest can wait."), [
        repair(("Trám před kruhem", "The Beam before the Ring"),
            ("Před vchod do kruhu spadl trám z lešení a diváci stojí venku. Panoš na něj kouzlí, ale zapomněl ošetřit prázdný seznam. Pomoz mu, já bych se ušpinil a to už mi nevadí.",
             "A beam from the scaffold has fallen before the ring entrance and the crowd waits outside. My page is casting but forgot to handle an empty list. Help him, I would get dirty and I no longer mind."),
            by=person("Panoš Edvard", "Edward the Page", "npc_villager"), obstacle="log", prompt=("Opravit Edvardovo kouzlo", "Fix Edward's spell")),
        delivery(("Štít pro Silvii", "A Shield for Sylvie"),
            ("Kdysi jsem si myslel, že porážka je hanba. Zanes Silvii můj štít, ať ví, že i já umím stát proti ní a neschovávat se.",
             "I once thought defeat a disgrace. Take my shield to Sylvie, so she knows I too can stand against her and not hide."),
            to=person("Trenérka Silvie", "Coach Sylvie", "npc_ada"), prompt=("Předat štít", "Hand over the shield"),
            found=("Silvie: Vyleštěný tak, že se v něm vidím. To jsem dlouho nedělala. Vrať mu ho po finále, a ať nebrečí.",
                   "Sylvie: Polished so well I can see myself. I have not done that in a long while. Give it back to him after the final, and tell him not to cry.")),
    ])

    c.chain(17, person("Velmistrův tajemník Alfons", "Alphonse the Grandmaster's Secretary", "npc_merchant"),
        ("Zápisy pro Radu začínám datem a končím taky datem, pro jistotu.", "I open every Council minute with the date and close it with the date, to be safe."), [
        riddle(("Celá listina šampionů", "The Full Roll of Champions"),
            ("Rada chce seznam, ve kterém je i jeden nesprávný rok. Napsal jsem program a potřebuju vědět, co vypíše, než ho dám Velmistrovi.",
             "The Council wants a list that includes one wrong year. I wrote a program and need to know what it prints before I give it to the Grandmaster."),
            by=person("Velmistrův tajemník Alfons", "Alphonse the Grandmaster's Secretary", "npc_merchant"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int[] roky = { 1391, 1421 };
try { Console.WriteLine(roky.First(r => r > 1430)); }
catch (InvalidOperationException) {
    Console.WriteLine("chybí"); }
""",
            answers=["chybí", "1421", "1391", "0"],
            hint=("First bez vyhovující položky nevrací nulu.", "First does not return zero when nothing matches."),
            why=("Žádný rok není větší než 1430, takže First vyhodí výjimku.", "No year is above 1430, so First throws."),
            thanks=("Chybí. Napíšu Radě, že chybí. To zní poctivě.", "Missing. I shall tell the Council it is missing. That sounds honest.")),
        cache(("Skříň pro prapory", "The Banner Cabinet"),
            ("Do skříně, kam prapory patří, se nastěhovali brouci a zámek se zadřel. Prapory se musí vyvěsit před tvým finále. Otevři ji.",
             "Beetles have moved into the cabinet where the banners belong and the lock has jammed. The banners must be hung before your final. Open it."),
            ("Prapory jsou v pořádku, jen klas má díru od brouka. Řád říká, že díry se nepočítají.",
             "The banners are fine, only the wheat ear has a beetle hole. The rules say holes do not count."),
            enemy="bug", guards=4, goal=("Skříň s prapory", "The banner cabinet")),
        gather(("Sedm praporových šňůr", "Banner Cords"),
            ("Šňůry k praporům se rozkutálely po síni. Posbírej je, ať prapory nevisí jen na naději.",
             "The banner cords have rolled all over the hall. Gather them so the banners do not hang on hope alone."),
            ("Všechny. Visí rovně jako Silvie, když si myslí, že se nikdo nedívá.", "All of them. They hang as straight as Sylvie does when she thinks nobody is looking."),
            object="torch", prompt=("Sebrat šňůru", "Pick up the cord"), count=4, goal=("Síň Mistrů", "The Hall of Masters")),
    ])

    c.chain(17, person("Trumpetistka Ilona", "Ilona the Trumpeter", "npc_messenger"),
        ("Fanfáru si cvičím potichu, do polštáře.", "I practise the fanfare quietly, into a pillow."), [
        scout(("Kde bude fanfára", "Where the Fanfare Goes"),
            ("Chci vědět, kde v síni bude mít fanfára největší ohlas. Prohlédni balkon nad kruhem, mně se z něj točí hlava.",
             "I want to know where in the hall the fanfare will carry best. Check the balcony over the ring, it makes my head spin."),
            ("Takže z levé strany. Zahraju jednou, dlouze a falešně. Falešně jen první tón.",
             "So from the left. I shall play once, long and out of tune. Out of tune only on the first note."),
            object="event_bell", prompt=("Zazvonit a poslechnout ozvěnu", "Ring and listen for the echo"),
            found=("Z levého balkonu zní ozvěna dvakrát a z pravého jen jednou.", "The left balcony echoes twice, the right only once."),
            goal=("Balkon nad kruhem", "The balcony over the ring")),
        repair(("Vůz s trubkami", "The Trumpet Cart"),
            ("Vůz s nástroji pro fanfáru uvízl před schody. Bratr kouzlí a volá metodu rozhraní, kterou jeho třída neumí. Ukaž mu to.",
             "The cart with the fanfare instruments is stuck before the stairs. My brother is casting and calls a method of an interface his class does not fulfil. Show him."),
            by=person("Bratr Jindra", "Harry", "npc_villager"), obstacle="cart", prompt=("Opravit Jindrovo kouzlo", "Fix Harry's spell")),
    ])

    c.chain(17, person("Cukrářka Magdaléna", "Magdalene the Confectioner", "npc_baker"),
        ("Na dort pro vítěze píšu jméno až potom, poučila jsem se.", "I write the name on the winner's cake afterwards now, I have learnt."), [
        cache(("Krabice na svíčky", "The Candle Box"),
            ("Svíčky na oslavný dort jsem zavřela do truhličky a slizové ji našli sladkou. Vyžeň je a otevři zámek, dort bez svíček je jen koláč.",
             "I put the candles for the feast cake in a little chest and the slimes found it sweet. Chase them off and open the lock, a cake without candles is just a pie."),
            ("Svíčky jsou, trochu lepivé. Napočítala jsem jich třicet, za každý rok bez turnaje jednu.", "The candles are there, a bit sticky. I counted thirty, one for every year without a tourney."),
            enemy="slime", guards=3, goal=("Truhlička se svíčkami", "The candle chest")),
        repair(("Balvan před kuchyní", "The Boulder before the Kitchen"),
            ("Balvan zahradil kuchyni a dort schne. Učednice kouzlí a dělí svíčky na patra, ale zapomněla na zbytek. Ukaž jí to.",
             "A boulder blocks the kitchen and the cake is drying. My apprentice is casting to share candles across the tiers and forgot the leftovers. Show her."),
            by=person("Učednice Klárka", "Little Clara", "npc_villager"), obstacle="rock_big", prompt=("Opravit Klárčino kouzlo", "Fix Clara's spell")),
        delivery(("Dort pro Lojzíka", "Cake for Louie"),
            ("Panoš Lojzík sečetl třicet let výsledků na účtu z hospody a nikdo mu nepoděkoval. Zanes mu kus dortu, poctivě vybojovaný.",
             "Louie the Squire has summed thirty years of results on a pub bill and nobody has thanked him. Take him a slice of cake, honestly won."),
            to=person("Panoš Lojzík", "Louie the Squire", "npc_villager"), prompt=("Předat dort", "Hand over the cake"),
            found=("Lojzík: Dort! Zapíšu ho na účet jako příjem. Konečně tam mám něco na té správné straně.",
                   "Louie: Cake! I shall enter it on the bill as income. At last something on the right side.")),
    ])
