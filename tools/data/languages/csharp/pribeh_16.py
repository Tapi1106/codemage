"""Velký turnaj Sedmi praporů, oblast 16: Akademie."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

SILVIE = person("Trenérka Silvie Jestřábová", "Coach Sylvie Hawke", "npc_ada")


def fill(c):
    c.main("r16_main", ("Trénink v Akademii", "Training at the Academy"),
        ("Před finále má soutěžící týden na to, naučit se starou techniku znovu a lépe, a děkanka Moderna mu pro to otevřela sály. Silvie tvrdí, že trénovat se má i to, co už umíš. "
         "Pomoz lidem z Akademie a zjisti, kdo je Nikdo, než se to dozvíš v kruhu.",
         "Before the final a competitor has a week to learn old technique anew and better, and Dean Moderna has opened her halls for it. Sylvie insists you should train even what you already know. "
         "Help the folk of the Academy and find out who Nobody is before you find out in the ring."))

    c.chain(16, SILVIE, ("Koleno bolí, hůl skřípe a dnes se mi o tom nechce lhát.", "My knee aches, my stick creaks and today I do not feel like lying about it."), [
        cache(("Skříňka se jménem", "The Box with a Name"),
            ("Nechala jsem u polí skříňku a dlouho tvrdila, že není moje. Je moje. Kostlivec u ní si asi myslí totéž. Otevři ji, tuhle věc už nechci schovávat.",
             "I left a box by the fields and spent a long time saying it wasn't mine. It is. The skeleton beside it seems to think it's his. Open it. I'm done hiding what's inside."),
            ("Maska. Černá, zašitá na pravé straně, kde mi ji kdysi rozsekli. Ano. Nikdo jsem já. Chtěla jsem vědět, jestli ještě umím prohrát.",
             "A mask. Black, stitched on the right side where it was once cut. Yes. Nobody is me. I wanted to know whether I can still lose."),
            enemy="skeleton", guards=3, found=("Ve skříňce leží černá maska, stará rukavice se zlatým lemem a lístek: Před třiceti lety jsem vyhrála, co jsem neměla.",
                "In the locker lie a black mask, an old glove with a gold hem and a note: Thirty years ago I won what I should not have."),
            prompt=("Otevřít skříňku se jménem", "Open the named locker"), goal=("Silviina skříňka", "Sylvie's locker"),
            own=task(("Vrať úsudek o skóre: 10 a víc „mistr“, 5 a víc „dobrý“, jinak „učeň“.", "Return the verdict on a score: 10 or more \"mistr\", 5 or more \"dobrý\", otherwise \"učeň\"."),
                entry="Usudek",
                starter=code("""
                    string Usudek(int body)
                    {
                        if (body >= 5) return "dobrý";
                        if (body >= 10) return "mistr";
                        return "učeň";
                    }
                """),
                solution=code("""
                    string Usudek(int body)
                    {
                        if (body >= 10) return "mistr";
                        if (body >= 5) return "dobrý";
                        return "učeň";
                    }
                """),
                tests=[show([12], "mistr"), show([7], "dobrý"), hide([10], "mistr"), hide([4], "učeň")])),
        defend(("Poslední společný trénink", "The Last Training Together"),
            ("Teď, když to víš, budeme cvičit spolu a já na tebe pošlu všechno, co mám. Kdo přijde, ať přijde. Vydrž a přemýšlej, kterou ranou mě dostaneš.",
             "Now that you know, we train together and I send at you everything I have. Whoever comes, let them come. Hold out and think which blow would beat me."),
            ("Tak takhle. Ve finále nebudu couvat a ty taky ne. A jestli mě porazíš, nebudu si ani vymýšlet slunce v očích.",
             "So that is how. In the final I will not give ground and neither will you. And if you beat me, I will not even invent sun in my eyes."),
            object="banner_0", prompt=("Zvednout cvičný prapor a začít", "Raise the training banner and begin"), waves=[("skeleton", 4), ("golem", 2), ("bandit", 4)],
            goal=("Cvičný prapor Akademie", "The Academy training banner")),
        scout(("Kámen se jmény šampionů", "The Champions' Stone"),
            ("Na kameni u polí jsou vyrytá jména šampionů. Jedno jsem kdysi zalepila voskem. Podívej se, jestli je ještě čitelné. Podruhé už ho schovávat nebudu.",
             "The champions' names are carved on a stone by the fields. I covered one with wax years ago. See if you can still read it. I won't cover it again."),
            ("Takže moje jméno je ještě čitelné. Vosk seškrábu. Pak se rozhodne, jestli si tam zaslouží zůstat.",
             "So my name is still legible. I shall scrape off the wax. Then it will be decided whether it deserves to stay."),
            object="rune_stone_0", prompt=("Seškrábnout vosk", "Scrape the wax"),
            found=("Pod voskem stojí: Silvie Jestřábová, šampionka. A za tím malými písmeny: omylem.", "Under the wax it reads: Sylvie Hawke, champion. And after it in small letters: by mistake."),
            goal=("Kámen šampionů", "The champions' stone")),
    ], guild=True)

    c.chain(16, person("Docentka Markéta", "Margaret the Lecturer", "npc_teacher"),
        ("Přednáším i prázdné místnosti, ať si zvyknou.", "I lecture to empty rooms so they get used to it."), [
        riddle(("Statistika kol", "Round Statistics"),
            ("Zapsala jsem si vítěze zápasů a chci vědět, kdo je první podle abecedy a kolikrát vyhrál. Řekni mi, co to vypíše.",
             "I noted who won each bout and want to know who comes first in the alphabet and how often they won. Tell me what it prints."),
            by=person("Docentka Markéta", "Margaret the Lecturer", "npc_teacher"),
            question=("Které jméno a počet výher se vypíšou?", "Which name and win count does the program print?"),
            code="""
string[] viteze = { "Jan", "Eva", "Jan", "Eva", "Jan" };
var prvni = viteze.OrderBy(v => v).First();
Console.WriteLine($"{prvni} {viteze.Count(v => v == prvni)}");
""",
            answers=["Eva 2", "Jan 3", "Eva 5", "Eva 1"],
            hint=("Řada se nejdřív seřadí podle abecedy, teprve potom se bere první.", "The row is sorted alphabetically first, only then is the first one taken."),
            why=("Po seřazení stojí na začátku Eva a v řadě je dvakrát.", "After sorting Eva comes first, and she is in the row twice."),
            thanks=("Eva dvě. Zapíšu a přednesu to prázdné místnosti.", "Eva two. I shall write it down and announce it to an empty room.")),
        repair(("Balvan na cestě studentů", "A Boulder on the Students' Path"),
            ("Studentům se na cestu skutálel balvan. Kolega ho zkouší odvalit a přitom přednáší. Balvan neposlouchá ani kouzlo, ani přednášku. Poraď mu.",
             "A boulder rolled onto the students' path. My colleague is trying to shift it while giving a lecture. The boulder is paying as little attention to the spell as to the lecture. Give him a hand."),
            by=person("Kolega Bernard", "Bernard the Colleague", "npc_merchant"), obstacle="rock_big", prompt=("Opravit Bernardovo kouzlo", "Fix Bernard's spell")),
        delivery(("Poznámky o taktice", "Notes on Tactics"),
            ("Sepsala jsem poznámky o tom, jak se bojuje s holí. Dones je Žofii. Chtěla vést sázkový deník, tak ať radši zapisuje, čeho si při souboji všimne.",
             "I've written some notes on staff fighting. Take them to Sophie. She wanted to keep a betting book, but I'd rather she wrote down what she notices during the bout."),
            to=person("Studentka Žofie", "Sophie the Student", "npc_villager"), prompt=("Předat poznámky", "Hand over the notes"),
            found=("Žofie: Sázky nepřijímám, i kdyby mě prosili. Ale fandit smím, a fandím zdravému kolenu.",
                   "Sophie: I accept no bets, not even if begged. I may cheer though, and I cheer for a sound knee.")),
    ])

    c.chain(16, person("Zkoušející Otakar", "Ottokar the Examiner", "npc_elder"),
        ("Zkoušku vždycky zakončím otázkou, na kterou neznám odpověď.", "I always end an exam with a question I do not know the answer to."), [
        cache(("Zkouškový archiv", "The Exam Archive"),
            ("Staré zkoušky pro rozhodčí mám v truhle poblíž polí a kolem se hemží hmyz. Zažeň ho a otevři zámek, než se brouci prokoušou až k poslednímu zadání.",
             "My old referees' exams are in a chest by the fields, and it's crawling with insects. Drive them off and open the lock before the beetles chew through to the last question."),
            ("Na poslední stránce je podpis rozhodčího z roku, kdy Jestřábová vyhrála. Napsal: nebylo to čisté, ale ona to nevěděla.",
             "The last page bears the signature of the referee from the year Hawke won. He wrote: it was not clean, but she did not know."),
            enemy="bug", guards=4, goal=("Truhla se zkouškami", "The exam chest")),
        gather(("Rozlétlé diplomy", "Flying Diplomas"),
            ("Vítr mi vzal diplomy pro rozhodčí finále. Posbírej je, jinak budou rozhodovat bez titulu, a to se jim nelíbí.",
             "The wind has taken the diplomas for the final's referees. Gather them or they will judge without a title, and they dislike that."),
            ("Všechny čtyři. Jeden je na jméno Nikdo. Toho jsem nevydal, to si někdo připsal sám.",
             "All four. One is made out to Nobody. I did not issue it, somebody wrote that in themselves."),
            object="find_scroll", prompt=("Sebrat diplom", "Pick up the diploma"), count=4, goal=("Rozfoukané diplomy u cesty", "The diplomas scattered by the road")),
    ])

    c.chain(16, person("Sklepník Hugo", "Hugo the Cellarer", "npc_baker"),
        ("Mošt nalévám jen do sklenic, o kterých vím, že jsou mé.", "I pour juice only into glasses I know are mine."), [
        repair(("Vůz s moštem přes cestu", "An Apple Juice Cart Blocking the Road"),
            ("Vůz s moštem na oslavu uvízl přímo na cestě. Synovec ho chtěl postrčit kouzlem, jenže se vůz rozjel špatným směrem. Pomoz mu, ať nám nevjede do vody.",
             "The cart carrying the apple juice for the feast is stuck on the road. My nephew tried to nudge it with a spell, but it rolled the wrong way. Help him before it ends up in the water."),
            by=person("Synovec Filip", "Philip", "npc_villager"), obstacle="cart", prompt=("Opravit Filipovo kouzlo", "Fix Philip's spell")),
        hunt(("Vlci po stopě moštu", "Wolves on the Scent of Apple Juice"),
            ("Vlci ucítili mošt, který mi vykapal cestou, a drží se poblíž. Vyžeň je, ať můžu zbytek odvézt. Ve finále budeme mít čím připít.",
             "The wolves smelt the apple juice that leaked from my cart and they're hanging about nearby. Drive them off so I can take what's left. We'll have something to toast the final with."),
            ("Cesta je volná. Tvůj pohár jsem označil, abych ti ho sám nevypil.", "The way's clear. I marked your cup so I don't drink it myself."),
            enemy="wolf", count=4, champion=("Vlk Moštolap", "Juice Paw"), strength=3.3, goal=("Vlci u polí", "The wolves near the fields")),
    ])

    c.chain(16, person("Knihovník Dalibor", "Dalibor the Librarian", "npc_monk"),
        ("Knihy půjčuju na slovo a vracím je na kus provazu.", "I lend books on a promise and take them back on a length of string."), [
        repair(("Kmen na cestě ke knihovně", "A Fallen Tree on the Library Road"),
            ("Kmen se sesunul na cestu ke knihovně a učebnice pro rozhodčí jsou uvnitř. Pomocnice kouzlí, ale kmen jen zašustí listím a nehne se. Poraď jí.",
             "A trunk has slid onto the road to the library with the referees' textbooks inside. My helper is casting, but the trunk only rustles its leaves and stays. Advise her."),
            by=person("Pomocnice Běla", "Bella the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Bělino kouzlo", "Fix Bella's spell")),
        scout(("Prázdný čtecí pult", "The Empty Reading Stand"),
            ("Z čtecího pultu venku zmizela kniha o poctivém souboji. Podívej se, co po ní zbylo. Upomínku nechci psát naslepo.",
             "A book on fair duelling has gone missing from the outdoor reading stand. See what was left behind. I'd rather know who I'm sending a reminder to."),
            ("Kulaté důlky a vůně masti. Upomínku nepošlu, to bych dostal holí. Kniha se vrátí sama.",
             "Round dents and the smell of liniment. I shall send no reminder, I would get the stick. The book will come back by itself."),
            object="event_lectern", prompt=("Prohlédnout čtecí pult", "Inspect the reading stand"),
            found=("V prachu je obrys knihy, kulaté důlky a kapka masti.", "In the dust lie the outline of a book, round dents and a drop of liniment."),
            goal=("Čtecí pult", "The reading stand")),
        delivery(("Kniha pro děkanku", "A Book for the Dean"),
            ("Vrácená kniha patří děkance Moderně, ta si ji půjčila pro mě. Zanes ji a nedívej se na záložku.",
             "The returned book belongs to Dean Moderna, who borrowed it for me. Take it over and do not look at the bookmark."),
            to=person("Děkančin asistent Šimek", "Simms the Dean's Assistant", "npc_merchant"), prompt=("Předat knihu", "Hand over the book"),
            found=("Šimek: Záložka je lístek z prvního turnaje. Děkanka to nevidí ráda. Schovám ji do zásuvky.",
                   "Simms: The bookmark is a slip from the first tourney. The dean does not care for that. Into the drawer it goes.")),
    ])
