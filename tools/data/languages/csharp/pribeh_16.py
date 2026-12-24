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
            ("V šatně Akademie je skříňka, o které říkám, že není moje. Je moje. Kostlivá stráž si myslí totéž. Otevři ji, jména uvnitř už nechci schovávat.",
             "There is a locker in the Academy changing room that I say is not mine. It is mine. The bony guard thinks so too. Open it, I no longer wish to hide the names inside."),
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
                        return body switch
                        {
                            >= 5 => "dobrý",
                            >= 10 => "mistr",
                            _ => "učeň"
                        };
                    }
                """),
                solution=code("""
                    string Usudek(int body)
                    {
                        return body switch
                        {
                            >= 10 => "mistr",
                            >= 5 => "dobrý",
                            _ => "učeň"
                        };
                    }
                """),
                tests=[show([12], "mistr"), show([7], "dobrý"), hide([10], "mistr"), hide([4], "učeň")])),
        defend(("Poslední společný trénink", "The Last Training Together"),
            ("Teď, když to víš, budeme cvičit spolu a já na tebe pošlu všechno, co mám. Kdo přijde, ať přijde. Vydrž a přemýšlej, kterou ranou bys mě porazil.",
             "Now that you know, we train together and I send at you everything I have. Whoever comes, let them come. Hold out and think which blow would beat me."),
            ("Tak takhle. Ve finále nebudu couvat a ty taky ne. A jestli mě porazíš, nebudu si ani vymýšlet slunce v očích.",
             "So that is how. In the final I will not give ground and neither will you. And if you beat me, I will not even invent sun in my eyes."),
            object="banner_0", prompt=("Zvednout cvičný prapor a začít", "Raise the training banner and begin"), waves=[("skeleton", 4), ("golem", 2), ("bandit", 4)],
            goal=("Tréninkový sál", "The training hall")),
        scout(("Sál s deskou šampionů", "The Hall of Champions"),
            ("Na desce v hlavním sále jsou jména šampionů a jedno je zalepené voskem. Dojdi si ho přečíst. Ať vím, jestli tam to slunce ještě svítí.",
             "The board in the great hall bears champions' names, and one is covered in wax. Go and read it. I want to know if that sun still shines on it."),
            ("Takže moje jméno je ještě čitelné. Vosk seškrábu. Pak se rozhodne, jestli si tam zaslouží zůstat.",
             "So my name is still legible. I shall scrape off the wax. Then it will be decided whether it deserves to stay."),
            object="rune_stone_0", prompt=("Seškrábnout vosk", "Scrape the wax"),
            found=("Pod voskem stojí: Silvie Jestřábová, šampionka. A za tím malými písmeny: omylem.", "Under the wax it reads: Sylvie Hawke, champion. And after it in small letters: by mistake."),
            goal=("Deska šampionů", "The champions' board")),
    ], guild=True)

    c.chain(16, person("Docentka Markéta", "Margaret the Lecturer", "npc_teacher"),
        ("Přednáším i prázdné místnosti, ať si zvyknou.", "I lecture to empty rooms so they get used to it."), [
        riddle(("Statistika kol", "Round Statistics"),
            ("Spočítala jsem, kolik zápasů kdo vyhrál, ale nevím, co mi vyjde jako první skupina. Vypiš to za mě.",
             "I counted how many bouts each won, but I cannot tell what the first group comes out as. Print it for me."),
            by=person("Docentka Markéta", "Margaret the Lecturer", "npc_teacher"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
string[] viteze = { "Jan", "Eva", "Jan", "Eva", "Jan" };
var prvni = viteze.GroupBy(v => v).First();
Console.WriteLine($"{prvni.Key} {prvni.Count()}");
""",
            answers=["Jan 3", "Eva 2", "Jan 5", "Eva 3"],
            hint=("Skupiny vznikají v pořadí, v jakém se jména poprvé objeví.", "Groups appear in the order in which the names first turn up."),
            why=("Jan je první jméno v řadě a vyhrál třikrát.", "Jan is the first name in the row and won three times."),
            thanks=("Jan tři. Zapíšu a přednesu to prázdné místnosti.", "Jan three. I shall write it down and announce it to an empty room.")),
        repair(("Balvan před posluchárnou", "The Boulder before the Lecture Hall"),
            ("Balvan zahradil posluchárnu a studenti stojí venku. Kolega kouzlí a páruje dvě řady, ale druhá je o krok posunutá. Poraď mu.",
             "A boulder blocks the lecture hall and the students wait outside. A colleague is casting, pairing two rows, but the second is shifted by one. Advise him."),
            by=person("Kolega Bernard", "Bernard the Colleague", "npc_merchant"), obstacle="rock_big", prompt=("Opravit Bernardovo kouzlo", "Fix Bernard's spell")),
        delivery(("Poznámky o taktice", "Notes on Tactics"),
            ("Sepsala jsem poznámky o tom, jak bojují zápasníci s holí. Dones je studentce, která vede sázkový deník, aby na něj napsala, že sázky nepřijímá.",
             "I have written notes on how fighters with a stick fight. Take them to the student who keeps the betting diary, so she can write across it that bets are not accepted."),
            to=person("Studentka Žofie", "Sophie the Student", "npc_villager"), prompt=("Předat poznámky", "Hand over the notes"),
            found=("Žofie: Sázky nepřijímám, i kdyby mě prosili. Ale fandit smím, a fandím zdravému kolenu.",
                   "Sophie: I accept no bets, not even if begged. I may cheer though, and I cheer for a sound knee.")),
    ])

    c.chain(16, person("Zkoušející Otakar", "Ottokar the Examiner", "npc_elder"),
        ("Zkoušku vždycky zakončím otázkou, na kterou neznám odpověď.", "I always end an exam with a question I do not know the answer to."), [
        cache(("Zkouškový archiv", "The Exam Archive"),
            ("Staré zkoušky pro rozhodčí leží v archivu a hmyz v nich prožral díry. Zámek se otevře, jen kdo projde tou nejstarší. Zažeň hmyz a otevři.",
             "Old referees' exams lie in the archive with holes chewed through by insects. The lock opens only for one who passes the oldest. Chase the bugs off and open it."),
            ("Na poslední stránce je podpis rozhodčího z roku, kdy Jestřábová vyhrála. Napsal: nebylo to čisté, ale ona to nevěděla.",
             "The last page bears the signature of the referee from the year Hawke won. He wrote: it was not clean, but she did not know."),
            enemy="bug", guards=4, goal=("Archiv zkoušek", "The exam archive")),
        gather(("Rozlétlé diplomy", "Flying Diplomas"),
            ("Vítr mi vzal diplomy pro rozhodčí finále. Posbírej je, jinak budou rozhodovat bez titulu, a to se jim nelíbí.",
             "The wind has taken the diplomas for the final's referees. Gather them or they will judge without a title, and they dislike that."),
            ("Všechny čtyři. Jeden je na jméno Nikdo. Toho jsem nevydal, to si někdo připsal sám.",
             "All four. One is made out to Nobody. I did not issue it, somebody wrote that in themselves."),
            object="banner_1", prompt=("Sebrat diplom", "Pick up the diploma"), count=4, goal=("Nádvoří Akademie", "The Academy court")),
    ])

    c.chain(16, person("Sklepník Hugo", "Hugo the Cellarer", "npc_baker"),
        ("Mošt nalévám jen do sklenic, o kterých vím, že jsou mé.", "I pour juice only into glasses I know are mine."), [
        repair(("Sud v uličce", "The Barrel Cart"),
            ("Vůz s moštem na finálovou oslavu uvízl v uličce. Synovec kouzlí s výčtem a vybral z něj špatnou volbu. Pomoz mu.",
             "The juice cart for the final's feast is stuck in the alley. My nephew is casting with an enum and picked the wrong value from it. Help him."),
            by=person("Synovec Filip", "Philip", "npc_villager"), obstacle="cart", prompt=("Opravit Filipovo kouzlo", "Fix Philip's spell")),
        hunt(("Vlci u sklepů", "Wolves at the Cellars"),
            ("Vlci si čuchli k moštu a utábořili se u vchodu do sklepa. Zažeň je, ať má finále čím připít.",
             "Wolves have smelled the juice and camped by the cellar door. Drive them off so the final has something to drink a toast with."),
            ("Sklep je volný. Sklenice pro tebe je označená, vím, že je moje.", "The cellar is free. Your glass is marked, I know it is mine."),
            enemy="wolf", count=4, champion=("Vlk Moštolap", "Juice Paw"), strength=3.3, goal=("Sklepní vchod", "The cellar door")),
    ])

    c.chain(16, person("Knihovník Dalibor", "Dalibor the Librarian", "npc_monk"),
        ("Knihy půjčuju na slovo a vracím je na kus provazu.", "I lend books on a promise and take them back on a length of string."), [
        repair(("Kmen u knihovny", "The Trunk by the Library"),
            ("Kmen se opřel o dveře knihovny a učebnice pro rozhodčí jsou uvnitř. Pomocnice kouzlí, ale ve výběru má nejdřív obecný vzor, takže na ten přesný nikdy nedojde. Poraď jí.",
             "A trunk leans against the library door with the referees' textbooks inside. My helper is casting, but her choice lists the general pattern first, so the exact one is never reached. Advise her."),
            by=person("Pomocnice Běla", "Bella the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Bělino kouzlo", "Fix Bella's spell")),
        scout(("Prázdné místo v regálu", "The Gap on the Shelf"),
            ("Z regálu zmizela kniha o poctivém souboji. Podívej se, co po ní zůstalo, ať vím, komu mám poslat upomínku.",
             "A book on fair duelling has vanished from the shelf. See what is left behind so I know whom to remind."),
            ("Kulaté důlky a vůně masti. Upomínku nepošlu, to bych dostal holí. Kniha se vrátí sama.",
             "Round dents and the smell of liniment. I shall send no reminder, I would get the stick. The book will come back by itself."),
            object="event_lectern", prompt=("Prohlédnout regál", "Inspect the shelf"),
            found=("V prachu je obrys knihy, kulaté důlky a kapka masti.", "In the dust lie the outline of a book, round dents and a drop of liniment."),
            goal=("Regál o soubojích", "The shelf on duelling")),
        delivery(("Kniha pro děkanku", "A Book for the Dean"),
            ("Vrácená kniha patří děkance Moderně, ta si ji půjčila pro mě. Zanes ji a nedívej se na záložku.",
             "The returned book belongs to Dean Moderna, who borrowed it for me. Take it over and do not look at the bookmark."),
            to=person("Děkančin asistent Šimek", "Simms the Dean's Assistant", "npc_merchant"), prompt=("Předat knihu", "Hand over the book"),
            found=("Šimek: Záložka je lístek z prvního turnaje. Děkanka to nevidí ráda. Schovám ji do zásuvky.",
                   "Simms: The bookmark is a slip from the first tourney. The dean does not care for that. Into the drawer it goes.")),
    ])
