"""Velký turnaj Sedmi praporů, oblast 9: Jádro."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

NIKDO = person("Maskovaný zápasník Nikdo", "The Masked Fighter Nobody", "npc_guard")


def fill(c):
    c.main("r9_main", ("Přísaha v Jádru", "The Oath in the Core"),
        ("Sedm praporů se před finále nese do starého chrámu v Jádru a tam se přísahá, že zápas bude poctivý. Strážce Jádra pouští dovnitř jen ty, kdo ví, co dělat, "
         "když se něco pokazí. Projdi chrámem, pomoz jeho lidem a postav se tomu, co sídlí hluboko za oltářem.",
         "Before the final the seven banners are carried to the old temple at the Core, where one swears the bouts will be fair. The Keeper of the Core lets in only those who know what to do "
         "when something goes wrong. Walk the temple, help its people and face what dwells deep behind the altar."))
    c.main("r9_boss", ("Soupeř bez pravidel", "The Opponent without Rules"),
        ("V Jádru čeká tvor, který se nedrží žádných pravidel turnaje. Jeho kouzla stojí na tom, co jazyk nezaručuje, a na výjimkách. Když ho chytíš při seslání, "
         "stiskni F a rozbij je: nech proměnnou bez hodnoty, vyhoď výjimku, aby ji zachytil, anebo sáhni za konec pole.",
         "A creature that keeps no rules of the tourney waits in the Core. Its spells rest on what the language does not guarantee and on exceptions. Catch it casting, "
         "press F and break them: leave a variable without a value, throw an exception for it to catch or reach past the end of an array."))

    c.chain(9, NIKDO, ("Jmenuju se Nikdo. Zeptej se za deset dní a možná se ani to nedozvíš.", "My name is Nobody. Ask again in ten days and you may not even learn that."), [
        defend(("Přepadení u praporů", "Ambush at the Banners"),
            ("Než dorazíš k oltáři, přepadnou tě, chtějí ti vzít sedm praporů a přísahat za tebe. Vydrž, já přijdu. Nebudu vysvětlovat proč.",
             "Before you reach the altar they will ambush you, to take the seven banners and swear in your place. Hold on, I will come. I will not explain why."),
            ("Zvládnuto. Ne, neptej se, odkud vím, kdy přijdou. Některé věci se dozvíš, až když budeš stát ve finále.",
             "Done. No, do not ask how I knew when they would come. Some things you learn only when you stand in the final."),
            object="banner_2", prompt=("Zvednout prapor a bránit se", "Raise a banner and defend"), waves=[("bandit", 3), ("skeleton", 3), ("bandit", 4)],
            found=("Zloději utekli. Na zemi po Nikdovi zůstal jen kulatý důlek a vůně koňské masti.", "The thieves have fled. All Nobody left behind is a round dent and the smell of horse liniment."),
            goal=("Cesta k oltáři", "The way to the altar")),
        cache(("Skrýš za oltářem", "The Cache behind the Altar"),
            ("Za oltářem leží truhla s listinami o tom, kdo tě chtěl nechat padnout. Kostlivci ji stráží. Otevři ji a zjisti si to sám, já to nezveřejním.",
             "Behind the altar lies a chest with papers saying who wanted you to fail. Skeletons guard it. Open it and find out for yourself, I will not make it public."),
            ("Takže to máš. Ten, kdo platil za přepadení, se podepsal jen dvěma písmeny. Tvoje finále se už koupit nedá, protože já ho koupím dřív.",
             "So you have it. Whoever paid for the ambush signed with only two letters. Your final can no longer be bought, because I will buy it first."),
            enemy="skeleton", guards=3, found=("Listina: úhrada za přepadení, podpis P. K., a přiložený žlutý lístek.", "A receipt: payment for the ambush, signed P. C., with a yellow slip pinned to it."),
            goal=("Truhla za oltářem", "The altar chest")),
    ], guild=True)

    c.chain(9, person("Poutnice Františka", "Francesca the Pilgrim", "npc_villager"),
        ("Počítám kroky k chrámu a pořád se pletu o jeden.", "I count my steps to the temple and am always out by one."), [
        riddle(("Výjimka u brány", "The Exception at the Gate"),
            ("Než mě pustili, dali mi hádanku. Říkají, že kdo ji neuhodne, spí venku. Venku je zima. Pomoz mi.",
             "Before letting me in they set a puzzle. Whoever misses it sleeps outside. It is cold outside. Help me."),
            by=person("Poutnice Františka", "Francesca the Pilgrim", "npc_villager"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
try
{
    int[] k = { 1, 2 };
    Console.Write(k[2]);
}
catch { Console.Write("chyba "); }
finally { Console.Write("konec"); }
""",
            answers=["chyba konec", "2 konec", "chyba", "konec"],
            hint=("Pole má dvě položky s čísly 0 a 1. Blok finally běží vždy.", "The array has two items numbered 0 and 1. The finally block always runs."),
            why=("Čtení za koncem vyhodí výjimku, zachytí ji catch a finally proběhne i tak.", "Reading past the end throws, catch takes it and finally runs as well."),
            thanks=("Takže spím uvnitř. Ještě jeden krok a už tam jsem. Nebo dva, pletu se o jeden.", "So I sleep indoors. One more step and I am there. Or two, I am always out by one.")),
        gather(("Zhaslé svíce přísahy", "The Extinguished Oath Candles"),
            ("Kdosi rozházel svíce, které se mají zapálit u přísahy, a zmizel po tmě. Posbírej je, bez světla se nedá přísahat.",
             "Someone scattered the candles that are lit at the oath and slipped off into the dark. Collect them, one cannot swear without light."),
            ("Všechny čtyři. Jedna má na vosku otisk prstu od inkoustu. Kdo si hraje se sázkami, má ruce pořád špinavé.",
             "All four. One has an inky fingerprint in the wax. Those who play with slips always have dirty hands."),
            object="torch", prompt=("Sebrat svíčku", "Pick up the candle"), count=4, goal=("Rozházené svíce", "Scattered candles")),
        repair(("Kmen přes pouť", "The Trunk across the Pilgrim Way"),
            ("Na poutní cestu spadl kmen a zástup stojí. Kněz kouzlí a jeho kouzlo mu hází chybu, kterou si nikdo nevšímá. Ukaž mu, jak ji ošetřit.",
             "A trunk has fallen across the pilgrim way and the line stands still. A priest is casting and his spell throws an error that nobody catches. Show him how to handle it."),
            by=person("Kněz Řehoř", "Gregory the Priest", "npc_monk"), obstacle="log", prompt=("Opravit Řehořovo kouzlo", "Fix Gregory's spell"),
            own=task(("Vrať číslo z textu, a když text není číslo, vrať -1.", "Return the number in the text, and -1 if the text is not a number."),
                entry="Cislo",
                starter=code("""
                    int Cislo(string text)
                    {
                        return int.Parse(text);
                    }
                """),
                solution=code("""
                    int Cislo(string text)
                    {
                        try
                        {
                            return int.Parse(text);
                        }
                        catch
                        {
                            return -1;
                        }
                    }
                """),
                tests=[show(["12"], 12), show(["abc"], -1), hide([""], -1), hide(["0"], 0)])),
    ])

    c.chain(9, person("Zvoník Matouš", "Matthew the Bell Ringer", "npc_elder"),
        ("Zvoním jen lichý počet úderů, sudý mi nosí smůlu.", "I ring only an odd number of strokes, an even one brings me bad luck."), [
        cache(("Schovaný zvon", "The Hidden Bell"),
            ("Turnajový zvon někdo schoval do truhly a kostlivci na ní sedí. Bez zvonu se přísaha nedá zahájit. Vysvoboď ho.",
             "Someone has hidden the tourney bell in a chest and skeletons are sitting on it. The oath cannot be opened without it. Set it free."),
            ("Zvon! Uder lichý počet, sedm, a můžu začít. A ten, kdo ho schoval, chtěl zdržet přísahu. Proč asi?",
             "The bell! An odd number of strokes, seven, and we may begin. Whoever hid it wished to delay the oath. I wonder why."),
            enemy="skeleton", guards=2, goal=("Truhla se zvonem", "The bell chest")),
        hunt(("Stíny v zákristii", "Shades in the Vestry"),
            ("V zákristii se usadily kosti bývalých soutěžících, kteří podváděli, a teď hlídají, aby nikdo nepřísahal poctivě. Vyžeň je.",
             "The bones of past competitors who cheated have settled in the vestry and now see that no one swears honestly. Drive them out."),
            ("Zákristie je čistá. Ti mrtví podvodníci aspoň neuplácejí. To o živých neřeknu.",
             "The vestry is clear. At least dead cheats do not take bribes. I cannot say the same of the living."),
            enemy="skeleton", count=3, champion=("Kostěný Podvodník", "The Bone Cheat"), strength=2.6, goal=("Zákristie", "The vestry")),
    ])

    c.chain(9, person("Ladička Amálie", "Amelia the Tuner", "npc_teacher"),
        ("Všechno si přeladím, i to, co je naladěné.", "I retune everything, even what is in tune."), [
        scout(("Trhlina v oltáři", "The Crack in the Altar"),
            ("V kameni oltáře je prasklina a zní z ní falešný tón. Než se do ní někdo schová, prohlédni ji. Já mám uši, ty nohy.",
             "There is a crack in the altar stone and a false note sounds from it. Look into it before anyone hides inside. I have the ears, you the legs."),
            ("Tón je od kusu plechu s usměvavou tváří. Vyladím ho do koše.", "The note comes from a scrap of tin with a smiling face. I shall tune it straight into the bin."),
            object="sarcophagus", prompt=("Poslechnout prasklinu", "Listen at the crack"),
            found=("Ve škvíře vězí plíšek s usměvavou tváří a číslem sázky.", "Wedged in the crack is a little tin plate with a smiling face and a betting number."),
            goal=("Oltář s prasklinou", "The cracked altar")),
        delivery(("Vzkaz Strážci", "A Message to the Keeper"),
            ("Vezmi Strážci Jádra zprávu, že jsem slyšela v noci dva hlasy domlouvat finále. Jeden byl chraplavý, druhý veselý.",
             "Take the Keeper of the Core word that I heard two voices arranging the final in the night. One was hoarse, the other cheery."),
            to=person("Strážce chrámu Antonín", "Anthony the Temple Warden", "npc_guard"), prompt=("Předat zprávu", "Deliver the message"),
            found=("Antonín: Ten veselý, to je sázkař. Ten chraplavý vypadá, že je to kovář z tábora. Zapíšu to.",
                   "Anthony: The cheery one is the bookmaker. The hoarse one sounds like a smith from the camp. I shall note it.")),
    ])

    c.chain(9, person("Poutní vrátný Kuneš", "Kunesh the Gatekeeper", "npc_knight"),
        ("Klíče nosím v botě, ať mi je nikdo nevezme.", "I carry the keys in my boot so no one can take them."), [
        repair(("Balvan u vrátek", "The Boulder at the Wicket"),
            ("Balvan se skutálel před chrámová vrátka. Můj syn kouzlí, ale kouzlo se mu v půlce sesype na hromádku jisker. Pomoz mu.",
             "A boulder has rolled before the temple wicket. My son is casting, but halfway through the spell collapses into a heap of sparks. Help him."),
            by=person("Vrátného syn Ondra", "Andy the Gatekeeper's Son", "npc_villager"), obstacle="rock_big", prompt=("Opravit Ondrovo kouzlo", "Fix Andy's spell")),
        gather(("Zápisky minulých přísah", "Old Oath Notes"),
            ("Ztratily se zápisky o tom, co se přísahalo dřív. Kdo je má, může změnit slova. Najdi je.",
             "The notes of what was sworn in former years are missing. Whoever holds them can change the words. Find them."),
            ("Přísaha zní: Nebudu brát, co jsem si nevybojoval. Jeden list je přelepený jiným textem. Ten jsem tam nedal.",
             "The oath reads: I will not take what I have not won. One page has another text glued over it. I did not put it there."),
            object="event_lectern", prompt=("Sebrat zápisek", "Pick up the note"), count=3, goal=("Zápisky přísah", "Oath notes")),
        hunt(("Hlídač falešných klíčů", "The Keeper of False Keys"),
            ("Po chrámu chodí golem a otevírá vrátka všem, kdo mu dají lístek. To vypadá jako moje práce a není to moje práce. Zastav ho.",
             "A golem walks the temple and opens the wicket to anyone who shows him a slip. It looks like my job and it is not my job. Stop it."),
            ("Klíč byl v jeho hrudi. Teď ho mám v botě vedle ostatních.", "The key was in its chest. Now it is in my boot with the others."),
            enemy="golem", count=1, champion=("Lístkový strážce", "The Slip Warden"), strength=3.0, goal=("Chrámová vrátka", "The temple wicket")),
    ])
