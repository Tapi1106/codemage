"""Velký turnaj Sedmi praporů, oblast 17: Síň Rady."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r17_main", ("Finále před Radou", "The Final before the Council"),
        ("Turnaj Sedmi praporů má před Radou vyvrcholit posledním zápasem. Kordula dohlíží na přípravy a kniha výsledků má na finálové stránce volné místo. Pomoz lidem u dvora a až budeš mít všechno hotové, předlož Velmistrovi své dílo.",
         "The Tourney of the Seven Banners will end with one last bout before the Council. Cordula is overseeing the preparations, and the final page in the results book still has a space to fill. Help the court with the preparations and present your work to the Grandmaster when it's ready."))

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
        defend(("Poslední hlídka u praporu", "The Last Watch at the Banner"),
            ("Kurzovi poslední přívrženci chtějí přerušit finále. Když výsledek nemohou prodat, radši by se bez něj obešli. Drž je dál od praporu u nádvoří, než Rada usedne.",
             "Kurz's last followers want to stop the final. With no result to sell, they'd rather there wasn't one. Keep them away from the banner by the courtyard until the Council takes its seats."),
            ("Prapor stojí a Rada usedá. Teď už čeká jen na vás dva.",
             "The banner's still standing and the Council is taking its seats. Now they're waiting for the two of you."),
            object="banner_2", prompt=("Ubránit prapor u nádvoří", "Defend the courtyard banner"), waves=[("bandit", 4), ("skeleton", 4), ("golem", 2), ("bandit", 5)],
            goal=("Prapor u nádvoří", "The courtyard banner")),
        hunt(("Finále: proti Silvii", "The Final: Against Sylvie"),
            ("Na kraji lesa jsme praporem označili místo finále. Silvie je připravená. Odložila hůl a naposledy si nasadila masku. Poraz ji poctivě, ať ji po zápase může sundat sama.",
             "We've marked the final's ground with a banner at the edge of the woods. Sylvie is ready. She's put down her walking stick and put on the mask one last time. Beat her fairly and let her take it off herself after the bout."),
            ("Silvie si sundala masku a podala ti rukavice. „Tak přece ještě umím prohrát.“ Kordula zapsala výsledek a u posledního řádku si musela otřít oči.",
             "Sylvie took off her mask and handed you the gloves. ‘So I still know how to lose.’ Cordula wrote down the result and had to wipe her eyes at the last line."),
            enemy="bandit", count=1, champion=("Silvie Jestřábová", "Sylvie Hawke"), strength=4.0, object="banner_0", goal=("Prapor finálového zápasu", "The final bout banner")),
    ], guild=True)

    c.chain(17, person("Rytíř Vavřinec Blýskavý", "Sir Lawrence Gleam", "npc_knight"),
        ("Dneska jsem si vyleštil jen srdce. Ostatní počká.", "Today I polished only my heart. The rest can wait."), [
        repair(("Kmen v cestě divákům", "A Fallen Tree in the Spectators' Way"),
            ("Na nádvoří spadl kmen a diváci se přes něj nedostanou. Panoš na něj zkouší kouzlo, ale kmen zatím jen zaskřípal. Pomoz mu, já ho pak odtáhnu. Klidně si ušpiním i brnění.",
             "A tree came down in the courtyard and the spectators can't get past. My page tried his spell, but the tree just groaned. Help him and I'll drag it clear. I don't mind getting my armour dirty."),
            by=person("Panoš Edvard", "Edward the Page", "npc_villager"), obstacle="log", prompt=("Opravit Edvardovo kouzlo", "Fix Edward's spell")),
        delivery(("Štít pro Silvii", "A Shield for Sylvie"),
            ("Kdysi jsem si myslel, že porážka je hanba. Zanes Silvii můj štít, ať ví, že i já umím stát proti ní a neschovávat se.",
             "I once thought defeat a disgrace. Take my shield to Sylvie, so she knows I too can stand against her and not hide."),
            to=person("Trenérka Silvie Jestřábová", "Coach Sylvie Hawke", "npc_ada"), prompt=("Předat štít", "Hand over the shield"),
            found=("Silvie: Vyleštěný tak, že se v něm vidím. To jsem dlouho nedělala. Vrať mu ho po finále, a ať nebrečí.",
                   "Sylvie: Polished so well I can see myself. I have not done that in a long while. Give it back to him after the final, and tell him not to cry.")),
    ])

    c.chain(17, person("Velmistrův tajemník Alfons", "Alphonse the Grandmaster's Secretary", "npc_merchant"),
        ("Zápisy pro Radu začínám datem a končím taky datem, pro jistotu.", "I open every Council minute with the date and close it with the date, to be safe."), [
        riddle(("Celá listina šampionů", "The Full Roll of Champions"),
            ("Rada chce vědět, jestli máme záznam o šampionovi po roce 1430. Než tenhle výpis dám velmistrovi, zjisti, co v něm bude.",
             "The Council wants to know whether we have a record of a champion after 1430. Before I hand this printout to the Grandmaster, tell me what it says."),
            by=person("Velmistrův tajemník Alfons", "Alphonse the Grandmaster's Secretary", "npc_merchant"),
            question=("Co bude ve výpisu pro Radu?", "What will the printout for the Council say?"),
            code="""
int[] roky = { 1391, 1421 };
try { Console.WriteLine(roky.First(r => r > 1430)); }
catch (InvalidOperationException) {
    Console.WriteLine("chybí"); }
""",
            answers=["chybí", "0", "1391"],
            hint=("Zkontroluj, zda některý rok splní podmínku u First. Pak se podívej do catch.",
                  "Check whether either year satisfies the condition in First. Then look at the catch block."),
            why=("Žádný rok není větší než 1430. First vyhodí výjimku a blok catch vypíše „chybí“.",
                 "Neither year is greater than 1430. First throws an exception and the catch block prints ‘chybí’."),
            thanks=("Chybí. Napíšu Radě, že chybí. To zní poctivě.", "Missing. I shall tell the Council it is missing. That sounds honest.")),
        cache(("Skříň pro prapory", "The Banner Cabinet"),
            ("Do skříně, kam prapory patří, se nastěhovali brouci a zámek se zadřel. Prapory patří na slavnostní zápas před Radou. Otevři ji.",
             "Beetles have moved into the cabinet where the banners belong and the lock has jammed. The banners are for the ceremonial bout before the Council. Open it."),
            ("Prapory jsou v pořádku, jen klas má díru od brouka. Řád říká, že díry se nepočítají.",
             "The banners are fine, only the wheat ear has a beetle hole. The rules say holes do not count."),
            enemy="bug", guards=4, goal=("Skříň s prapory", "The banner cabinet")),
        gather(("Šňůry k sedmi praporům", "Cords for the Seven Banners"),
            ("Šňůry od praporů mi popadaly u polí. Posbírej je, ať prapory nevisí jen na naději.",
             "I dropped the banner cords by the fields. Gather them so the banners don't hang on hope alone."),
            ("Všechny. Visí rovně jako Silvie, když si myslí, že se nikdo nedívá.", "All of them. They hang as straight as Sylvie does when she thinks nobody is looking."),
            object="find_rope", prompt=("Sebrat šňůru", "Pick up the cord"), count=4, goal=("Popadané praporové šňůry", "The dropped banner cords")),
    ])

    c.chain(17, person("Trumpetistka Ilona", "Ilona the Trumpeter", "npc_messenger"),
        ("Fanfáru si cvičím potichu, do polštáře.", "I practise the fanfare quietly, into a pillow."), [
        scout(("Kde bude fanfára", "Where the Fanfare Goes"),
            ("Chci si vyzkoušet, odkud bude fanfára nejlíp slyšet. Pověsila jsem zvon u vody. Zazvoň a zkus, jestli se od lesa vrací ozvěna.",
             "I want to know where the fanfare will carry best. I hung a bell near the water. Ring it and listen for an echo from the trees."),
            ("Zahraju od vody, jednou a zhluboka. Jestli bude první tón falešný, druhý už to napraví.",
             "I'll play from the water's edge, one long call. If the first note goes awry, the second will put it right."),
            object="event_bell", prompt=("Zazvonit a poslechnout ozvěnu", "Ring and listen for the echo"),
            found=("Od lesa se ozve slabá ozvěna. Směrem od vody se zvuk nese čistě.",
                   "There's a faint echo from the woods. Facing away from the water, the sound carries clearly."),
            goal=("Zkušební zvon u vody", "The test bell by the water")),
        repair(("Vůz s trubkami", "The Trumpet Cart"),
            ("Vůz s nástroji pro fanfáru uvízl na dlažbě u nádvoří. Bratr kouzlí, ale vůz jen smutně zatroubí a stojí. Ukaž mu to.",
             "The cart with the fanfare instruments is stuck on the paving by the courtyard. My brother is casting, but the cart only gives a mournful toot and stays. Show him."),
            by=person("Bratr Jindra", "Harry", "npc_villager"), obstacle="cart", prompt=("Opravit Jindrovo kouzlo", "Fix Harry's spell")),
    ])

    c.chain(17, person("Cukrářka Magdaléna", "Magdalene the Confectioner", "npc_baker"),
        ("Na dort pro vítěze píšu jméno až potom, poučila jsem se.", "I write the name on the winner's cake afterwards now, I have learnt."), [
        cache(("Krabice na svíčky", "The Candle Box"),
            ("Svíčky na oslavný dort jsem zavřela do truhličky a slizové ji našli sladkou. Vyžeň je a otevři zámek, dort bez svíček je jen koláč.",
             "I put the candles for the feast cake in a little chest and the slimes found it sweet. Chase them off and open the lock, a cake without candles is just a pie."),
            ("Svíčky jsou, trochu lepivé. Napočítala jsem jich třicet, za každý rok bez turnaje jednu.", "The candles are there, a bit sticky. I counted thirty, one for every year without a tourney."),
            enemy="slime", guards=3, goal=("Truhlička se svíčkami", "The candle chest")),
        repair(("Balvan na cestě s dortem", "A Boulder in the Cake's Way"),
            ("Balvan zahradil cestu přes nádvoří a dort mi zatím schne. Učednice kouzlí, ale balvan se jen pocukroval. Ukaž jí to.",
             "A boulder blocks the way across the courtyard and my cake is drying out. My apprentice is casting, but all she has done is dust the boulder with sugar. Show her."),
            by=person("Učednice Klárka", "Little Clara", "npc_villager"), obstacle="rock_big", prompt=("Opravit Klárčino kouzlo", "Fix Clara's spell")),
        delivery(("Dort pro Lojzíka", "Cake for Louie"),
            ("Lojzík píše výsledky na účet z hospody od prvního zápasu. Je to jediný panoš, který ještě nepřišel poprosit o kousek dortu. Zanes mu jeden.",
             "Louie's been writing results on his pub bill since the first bout. He's the only squire who hasn't come asking for a slice of cake. Take him one."),
            to=person("Panoš Lojzík", "Louie the Squire", "npc_villager"), prompt=("Předat dort", "Hand over the cake"),
            found=("Lojzík: Dort! Zapíšu ho na účet jako příjem. Konečně tam mám něco na té správné straně.",
                   "Louie: Cake! I shall enter it on the bill as income. At last something on the right side.")),
    ])
