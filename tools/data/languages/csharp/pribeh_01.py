"""Velký turnaj Sedmi praporů, oblast 1: Vesnice (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

LOJZIK = person("Panoš Lojzík", "Louie the Squire", "npc_villager")


def fill(c):
    c.guild(("Velký turnaj Sedmi praporů", "The Grand Tourney of the Seven Banners"),
        ("Řád Arény pořádá po třiceti letech turnaj přes celé království. Hráč se v něm ocitne omylem a někdo mezitím prodává výsledky zápasů předem.",
         "After thirty years the Order of the Arena is holding a tourney across the whole kingdom. You end up in it by mistake, while someone is selling the results of the bouts before they are fought."),
        relic=("Rukavice šampiona", "Champion's Gloves"), slot="gloves")

    c.main("r1_main", ("Prapor, který spadl", "The Banner That Fell"),
        ("Řád Arény vyhlásil turnaj a jeho první prapor spadl přímo k tvým nohám. Podle řádu to z tebe dělá soutěžícího. Pomoz vesnici "
         "s prací, ať si tě pamatuje, a pak vyzvi Strážce Typů v severní pevnosti, který dohlíží na kvalifikaci.",
         "The Order of the Arena has announced a tourney and its first banner fell right at your feet. By the rules that makes you a competitor. Help the village "
         "with its work so that it remembers you, then challenge the Type Guardian in the northern fortress, who oversees the qualification."))
    c.main("r1_boss", ("Kvalifikace u Strážce", "Qualifying against the Guardian"),
        ("První rozhodčí turnaje je Strážce Typů. Jeho štít propustí jen pětinu síly tvých kouzel. Když na tebe sešle vlastní kouzlo, stiskni F a uprav jeho kód. "
         "Pokažené kouzlo jen zhasne, ale když mu přepíšeš cíl na strážce, vrátí se k němu, zraní ho a na pár vteřin ho omráčí. Teprve pak útoč naplno. "
         "Dvojitý náboj se vrátí, jen když mu zároveň ubereš sílu na 40 nebo méně.",
         "The first referee of the tourney is the Type Guardian. His shield lets through only a fifth of your spells' power. When he casts at you, press F and edit the code. "
         "A broken spell simply fizzles out, but point its target at the guardian and it flies back, wounds him and stuns him for a few seconds. Only then strike with everything. "
         "The Double Charge turns back only if you also cut its power to 40 or less."))
    c.main("r1_meadow_patrol", ("Brouci na závodišti", "Beetles on the Lists"),
        ("Na jižní louce mají vyrůst turnajové stánky, jenže se tam zabydleli dva brouci. Řád v nich nevidí diváky. Vyžeň je, najdeš je východně od hlídky.",
         "The tourney stalls are due to go up on the south meadow, but two beetles have moved in. The Order does not count them as spectators. Drive them off, they are east of the patrol."))

    c.chain(1, LOJZIK, ("Výsledky zapisuju na zadní stranu účtu od Tří žejdlíků, jiný papír jsem neměl.", "I write the results on the back of my bill from the Three Tankards, I had no other paper."), [
        scout(("Kdo zvedne prapor", "Who Picks Up the Banner"),
            ("Vítr shodil první prapor turnaje rovnou do trávy a paní Kordula to viděla. Paragraf tři říká, že kdo prapor zvedne, soutěží za vesnici. "
             "Jdi se na něj podívat dřív, než ho zvedne koza.",
             "The wind blew the first banner of the tourney straight into the grass and Lady Cordula saw it. Paragraph three says whoever picks it up competes for the village. "
             "Go and look at it before the goat does."),
            ("A je to. Zapisuju tě pod číslo sedm, hned vedle mého dluhu za tři piva. Gratuluju, prý je to čest.",
             "That settles it. I am putting you down as number seven, right next to my debt for three beers. Congratulations, they say it is an honour."),
            object="banner_0", prompt=("Zvednout prapor", "Pick up the banner"),
            found=("Na praporu je zlatý klas a pod ním vyšito: Sedm praporů, sedm zkoušek, jeden poctivý vítěz.",
                   "The banner shows a golden ear of wheat and beneath it is stitched: Seven banners, seven trials, one honest winner."),
            goal=("Spadlý prapor", "The fallen banner")),
        cache(("Bodovací bedna", "The Score Chest"),
            ("Bodovací listiny jsem zamkl v bedně u studny a teď se o ni opírají dva slizové. Zámek otevře jen správný součet bodů: tři za výhru a jeden za remízu. "
             "Můj výpočet dává za výhru jen dva.",
             "I locked the score sheets in a chest by the well and now two slimes are leaning on it. Only the right points total opens the lock: three for a win and one for a draw. "
             "My sum gives only two for a win."),
            ("Listiny jsou tu a mezi nimi žlutý lístek s výsledkem zítřejšího zápasu. Zítřejšího. Já takovou tužku nemám.",
             "The sheets are here, and among them a yellow slip with the result of tomorrow's bout. Tomorrow's. I do not own a pencil that good."),
            enemy="slime", guards=2, prompt=("Spočítat body a otevřít bednu", "Work out the points and open the chest"),
            found=("Na lístku stojí: Zítra vyhraje Bertík od mlýna. Vsaď dvě mince.", "The slip reads: Bert from the mill wins tomorrow. Stake two coins."),
            own=task(("Vrať počet bodů: za každou výhru tři a za každou remízu jeden.", "Return the number of points: three for every win and one for every draw."),
                entry="Body",
                starter=code("""
                    int Body(int vyhry, int remizy)
                    {
                        return vyhry * 2 + remizy;
                    }
                """),
                solution=code("""
                    int Body(int vyhry, int remizy)
                    {
                        return vyhry * 3 + remizy;
                    }
                """),
                tests=[show([2, 1], 7), show([4, 0], 12), hide([0, 0], 0), hide([1, 5], 8)])),
        defend(("Noc před prvním kláním", "The Night before the First Bout"),
            ("Stany pro soutěžící už stojí za humny a v noci kolem nich šmejdí všelijaká havěť. Postav se u praporu a nikoho dovnitř nepouštěj. "
             "Trenérka Silvie říká, že spánek je půl vítězství.",
             "The competitors' tents are up behind the barns and all sorts of vermin prowl round them at night. Stand by the banner and let nobody through. "
             "Trainer Sylvie says sleep is half of victory."),
            ("Stany stojí a všichni spali, i ten, co chrápe. Paní Silvie si prohlédla tvůj postoj a prý to jde zlepšit. To u ní znamená pochvalu.",
             "The tents are standing and everyone slept, even the one who snores. Lady Sylvie watched your stance and says it can be improved. From her that counts as praise."),
            object="banner_0", prompt=("Zapálit strážní oheň a bránit stany", "Light the watch fire and guard the tents"),
            waves=[("slime", 2), ("bug", 3)], goal=("Stany soutěžících", "The competitors' tents")),
    ], guild=True)

    c.chain(1, person("Kovář Vojta", "Smith Adrian", "npc_smith"),
        ("Kladivo neodkládám ani k jídlu, polévku jím levou rukou.", "I never put my hammer down, not even to eat, I take my soup left-handed."), [
        repair(("Kmen před výhní", "The Trunk before the Forge"),
            ("Řád objednal dvacet podkov, ale před výhní leží kmen a povoz s uhlím neprojede. Učeň na něj čaruje a počítá podkovy špatně, čtyři na koně mu vyjdou jako tři. Oprav mu to.",
             "The Order ordered twenty horseshoes, but a trunk lies before the forge and the coal cart cannot pass. My apprentice is casting at it and counting horseshoes wrong: four per horse comes out as three. Fix it for him."),
            by=person("Učeň Kryšpín", "Crispin the Apprentice", "npc_villager"), obstacle="log", prompt=("Spravit Kryšpínův výpočet", "Mend Crispin's sum"),
            own=task(("Vrať počet podkov pro koně: čtyři na každého a dvě navíc jako náhradní.", "Return the number of horseshoes: four for every horse plus two spares."),
                entry="Podkovy",
                starter=code("""
                    int Podkovy(int kone)
                    {
                        return kone * 3 + 2;
                    }
                """),
                solution=code("""
                    int Podkovy(int kone)
                    {
                        return kone * 4 + 2;
                    }
                """),
                tests=[show([5], 22), show([1], 6), hide([0], 2)])),
        cache(("Kleště ve skříni", "Tongs in the Box"),
            ("Mé nejlepší kleště si kdosi zamkl do okované skříňky u plotu a brouci se na ni slétli. Zažeň je a otevři zámek, bez kleští nevytáhnu z výhně ani pohrabáč.",
             "Somebody locked my best tongs in an iron box by the fence and beetles have flocked to it. Drive them off and pick the lock, without tongs I cannot pull so much as a poker out of the forge."),
            ("Moje kleště! A u nich žlutý lístek s nějakými čísly. Já na lístky nejsem, dej ho Lojzíkovi.",
             "My tongs! And a yellow slip with some numbers beside them. I am no man for slips, give it to Louie."),
            enemy="bug", guards=2, goal=("Okovaná skříňka", "The iron box")),
    ])

    c.chain(1, person("Bednář Šimon", "Simon the Cooper", "npc_merchant"),
        ("Sudy počítám pískáním, na každý jeden tón.", "I count barrels by whistling, one note for each."), [
        riddle(("Poctivé dělení vína", "A Fair Share of Wine"),
            ("Vítěz prvního klání dostane víno, ale vítězů je najednou pět. Napsal jsem si program na rozdělení a soused tvrdí, že šidím. Rozsuď nás.",
             "The winner of the first bout gets the wine, but suddenly there are five winners. I wrote a program to share it out and my neighbour says I am cheating. Judge between us."),
            by=person("Bednář Šimon", "Simon the Cooper", "npc_merchant"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int dzbany = 17;
int lide = 5;
Console.WriteLine($"{dzbany / lide} a {dzbany % lide}");
""",
            answers=["3 a 2", "3.4 a 0", "4 a 2", "2 a 3"],
            hint=("Obě čísla jsou celá. Rozlévej po jednom džbánu každému a sleduj, kolik zůstane v kádi.",
                  "Both numbers are whole. Hand out one jug to each in turn and see what is left in the vat."),
            why=("Dvě celá čísla se dělí bez desetin a procento vrátí zbytek.", "Two whole numbers divide without decimals and the percent sign gives back the remainder."),
            thanks=("Takže každý tři a dva džbány zbývají mně. Soused se může jít projít.", "So three each and two jugs left over for me. My neighbour can take a walk.")),
        hunt(("Obruče na útěku", "Hoops on the Run"),
            ("Skřeti mi vzali obruče ze sudů a dělají s nimi cvičný turnaj za stodolou. Jejich vůdce si jednu navlékl jako korunu. Sundej mu ji i s partou.",
             "Goblins took the hoops off my barrels and are holding a practice tourney behind the barn. Their leader wears one as a crown. Get it off him, and clear out his gang too."),
            ("Obruče zpátky, sudy drží a víno neteče. Na jedné obruči je přivázaný žlutý lístek, ale ten se mi k ničemu nehodí.",
             "Hoops back, barrels holding, no wine leaking. There is a yellow slip tied to one of them, but that is no use to me."),
            enemy="goblin", count=3, champion=("Obručový král", "The Hoop King"), strength=1.6, goal=("Cvičiště za stodolou", "The yard behind the barn")),
    ])

    c.chain(1, person("Mlynářka Dorotka", "Dorothy the Miller", "npc_baker"),
        ("Mouku měřím po hrstích a ještě nikdy mi nevyšla stejně.", "I measure flour by the handful and it has never once come out the same."), [
        gather(("Praporky do větru", "Pennants in the Wind"),
            ("Šila jsem praporky na turnaj a vítr mi je roznesl po celé louce. Posbírej je, ať vesnice nevypadá před hosty jako prádelní šňůra po bouřce.",
             "I sewed pennants for the tourney and the wind carried them all over the meadow. Gather them up so the village does not look like a washing line after a storm."),
            ("Všechny, i ten s krtkem. Ten jsem sice vyšila omylem, ale Kordula ho nechá, prý to je v řádu povolené.",
             "All of them, even the one with the mole. I stitched that one by mistake, but Cordula will keep it, apparently the rules allow it."),
            object="banner_2", prompt=("Sebrat praporek", "Pick up the pennant"), count=5, goal=("Louka s praporky", "The meadow of pennants")),
        delivery(("Koláč pro pořadatelku", "A Pie for the Marshal"),
            ("Upekla jsem paní Kordule koláč, aby zapsala naši vesnici na první místo. Ne že by to byl úplatek. Zanes jí ho a neukrajuj si.",
             "I baked Lady Cordula a pie so she would put our village first on the list. Not that it is a bribe. Take it over and do not slice any off."),
            to=person("Pořadatelka Kordula", "Marshal Cordula", "npc_teacher"), prompt=("Předat koláč", "Hand over the pie"),
            found=("Kordula: Paragraf šest, úplatky jedlé povahy se přijímají až po klání. Schovám ho, ale nenakousnu.",
                   "Cordula: Paragraph six, edible bribes are accepted only after the bout. I shall keep it, but not take a bite.")),
    ])

    c.chain(1, person("Včelařka Hedvika", "Harriet the Beekeeper", "npc_monk"),
        ("Včely říkají, že o turnaji bude horko. Nebo to říkají o medu, těžko poznat.", "The bees say it will be hot at the tourney. Or they are talking about honey, hard to tell."), [
        gather(("Stopy u úlů", "Tracks by the Hives"),
            ("Někdo v noci obcházel úly a nesl si přes rameno pytel. Včely se probudily a bzučí ještě teď. Projdi stopy, ať vím, na koho se mám zlobit.",
             "Somebody crept past the hives last night with a sack over one shoulder. The bees woke up and are still buzzing. Check the tracks so I know whom to be cross with."),
            ("Podpatek s kovovou špičkou a žlutý papírek. To nebyl medvěd. Medvědi nesázejí.",
             "A heel with a metal tip and a scrap of yellow paper. That was no bear. Bears do not place bets."),
            object="event_stump", prompt=("Prohlédnout stopu", "Study the track"), notes=[
                ("V hlíně je otisk boty s kovovou špičkou.", "A boot print with a metal tip is pressed into the soil."),
                ("Na pařezu přilepený žlutý útržek s číslem dvě.", "A torn yellow scrap with a number two is stuck to the stump."),
                ("Tady někdo dlouho stál a okusoval stéblo.", "Someone stood here a long while, chewing a blade of grass.")],
            goal=("Stopy kolem úlů", "Tracks around the hives")),
        hunt(("Sršní nájezd", "A Raid of Stingers"),
            ("Na med se vrhli velicí brouci a nejtlustší z nich si drží úl jako trofej. Žádný turnaj, žádný respekt. Vyžeň je, než včely podají protest.",
             "Big beetles have set upon the honey and the fattest one is hugging a hive like a trophy. No tourney, no respect. Chase them off before the bees lodge a complaint."),
            ("Včely se uklidnily a slibují sladší sklizeň. Jednu sklenici nechávám pro tebe na zítřek.",
             "The bees have calmed and promise a sweeter harvest. I am saving a jar for you for tomorrow."),
            enemy="bug", count=4, champion=("Úlový baron", "The Hive Baron"), strength=1.5, goal=("Rozrušené úly", "The disturbed hives")),
        repair(("Balvan u zahrady", "The Boulder by the Garden"),
            ("Balvan se skutálel na cestu k mé zahradě a sousedův kluk na něj kouzlí už hodinu. Kouzlo se nespustí správně a kámen se ani nehne. Pomoz mu.",
             "A boulder has rolled onto the path to my garden and the neighbour's boy has been casting at it for an hour. The spell will not work properly and the stone will not budge. Help him."),
            by=person("Kluk Jonáš", "Jonah", "npc_villager"), obstacle="rock_big", prompt=("Opravit Jonášovo kouzlo", "Fix Jonah's spell")),
    ])
