"""Kancelář ztracených záznamů, oblast 14: soud. Bílý písař je vinen, ale bez jména ho nelze odsoudit."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")


def fill(s):
    s.main("r14_main", ("Soud, kde se nic nesmí potichu smazat", "The Court Where Nothing Vanishes Quietly"),
        ("Soudkyně Lex má před sebou případ, kde poškození jsou zpátky a obžalovaný nemá jméno. A nechce, aby se ze spisu ještě někdy něco ztratilo potichu. "
         "Nauč se hlídat tabulky tak, aby si každou změnu samy zapsaly do deníku a nenechaly odkazovat na to, co není.",
         "Judge Lex has a case where the victims are back and the accused has no name. And she will not have anything slip out of a file quietly ever again. "
         "Learn to guard tables so that they log every change by themselves and never point at something that is not there."))

    s.chain(14, OTYLIE, ("Soudy nemám ráda. Lidi tam mluví pravdu moc pomalu.", "I do not care for courts. People tell the truth so slowly there."), [
        delivery(("Předvolání pro notářku", "A Summons for the Notary"),
            ("Judita nikdy nelhala, jen uměla mlčet. Odnes jí předvolání. Bude se tvářit, že ho nevidí.",
             "Judith never lied, she only knew how to keep silent. Take her the summons. She will act as if she does not see it."),
            to=person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager"), prompt=("Předat předvolání", "Serve the summons"),
            found=("Judita: Předvolání na moje jméno. Dobře, že zase nějaké mám. Přijdu a tentokrát budu mluvit.",
                   "Judith: A summons in my name. Good to have one again. I will come, and this time I will speak.")),
        gather(("Čtyři výpovědi", "Four Testimonies"),
            ("Svědci už čekají a každý si své napsal na papír, protože mluvit před soudem se jim nechce. Seber ty listy dřív, než je odfoukne průvan.",
             "The witnesses are waiting and each wrote their part on paper because nobody wants to speak before the court. Collect the sheets before the draught takes them."),
            ("Svědčí všichni o tomtéž, jen každý z jiné strany. A Judita svědčí i sama proti sobě. To do spisu nepatří, ale já to tam nechám.",
             "They all say the same thing, each from a different side. And Judith testifies against herself too. That does not belong in the file, but I am leaving it there."),
            object="find_papers", prompt=("Sebrat výpověď", "Take the testimony"), notes=[
                ("Prokop: Nikdo na mě celý týden nepromluvil. Jen on. Ptal se, jak mi říkali doma.", "Prokop: Nobody spoke to me all week. Only he did. He asked "
                "what they called me at home."),
                ("Šimon: Broček na něj neštěkal. Vrtěl ocasem. Psi mají divný vkus.", "Simon: Brock did not bark at him. He wagged his tail. Dogs have strange taste."),
                ("Matěj: Vzal mi jméno a pak se zeptal, jestli nemám hlad. Měl jsem.", "Matthew: He took my name and then asked if I was hungry. I was."),
                ("Judita: Před deseti lety přišel a chtěl se zapsat. Bez jména zapsat nemohu, řekla jsem. Neřekla jsem, že je mi to líto.",
                 "Judith: Ten years ago he came and asked to be written down. I cannot without a name, I told him. I did not tell him I was sorry.")],
            goal=("Místo, kde čekají svědci", "Where the witnesses wait")),
        scout(("Prázdná kolonka", "The Empty Column"),
            ("Soud začíná. Zapisovatel napíše obžalovaného a řádek mu pod perem zůstane bílý. Posaď se na lavici vedle něj, ať tam není sám.",
             "The court is in session. The clerk writes down the accused and the line stays white under the pen. Sit on the bench beside him, so he is not alone there."),
            ("Vinen. Trest ale soud nevydá, dokud nebude mít koho do rozsudku napsat. Dostali jsme nejtěžší případ: najít člověka.",
             "Guilty. But the court will pass no sentence until it has somebody to write into it. We have the hardest case now: find a person."),
            object="bench", prompt=("Přisednout na lavici", "Sit down on the bench"),
            found=("Soudkyně Lex: Vinen. Trest odkládám, dokud se nenajde jeho jméno. Bílý písař: Díky. Tohle jsou první slova o mně, co někdo zapsal.",
                   "Judge Lex: Guilty. Sentence is put off until his name is found. The White Scribe: Thank you. These are the first words anybody has written about me."),
            goal=("Lavice obžalovaných", "The dock")),
    ], guild=True)

    s.chain(14, person("Soudní sluha Bohdan", "Bodo the Court Usher", "npc_guard"),
        ("Stát, sednout, stát, sednout. Kolena mám jako dvě razítka.", "Up, down, up, down. My knees are like two rubber stamps."), [
        riddle(("Kdo smazal spis", "Who Deleted the File"),
            ("Někdo nám mazal spisy, tak jsem na to pověsil hlídače, co všechno zapisuje. Jen nevím, co v tom deníku teď stojí.",
             "Somebody kept deleting files, so I hung a watcher on them that writes it all down. I just do not know what the log says now."),
            by=person("Písařská pomocnice Lída", "Lydia the Junior Clerk", "npc_villager"),
            question=("Co se vypíše?", "What does it print?"),
            code="CREATE TABLE spisy(cislo INTEGER);\nCREATE TABLE denik(co TEXT);\nINSERT INTO spisy VALUES (7), (8);\nCREATE TRIGGER hlidac AFTER DELETE ON "
            "spisy\nBEGIN INSERT INTO denik VALUES ('pryc ' || OLD.cislo); END;\nDELETE FROM spisy WHERE cislo > 7;\nSELECT co FROM denik;",
            answers=["pryc 8", "pryc 7", "8", "pryc 7\npryc 8"],
            hint=("Hlídač zapíše jen řádky, které DELETE opravdu odstranil, a zapíše to, co do nich dal trigger.",
                  "The watcher records only the rows DELETE really removed, in the words the trigger gives it."),
            why=("Podmínce cislo > 7 vyhoví jen osmička. OLD je smazaný řádek a trigger před něj přidá slovo pryc.",
                 "Only eight meets cislo > 7. OLD is the removed row and the trigger puts the word pryc before it."),
            thanks=("Osmička! To byl spis o krádeži jitrnice. Teď už vím, koho se zeptat.", "Number eight! That was the case of the stolen sausage. Now I know whom to ask.")),
        repair(("Vůz se spisy", "The Stranded Archive Cart"),
            ("Vůz se spisy uvízl cestou k soudu. Soudní písař zkouší kouzlo, ale vůz jen couvá, kdykoli řekne dopředu.",
             "A cart of files is stuck on the way to court. The court clerk tries a spell, but the cart backs up whenever he says forward."),
            by=person("Soudní písař Vavřinec", "Lawrence the Court Scribe", "npc_elder"), obstacle="cart", prompt=("Opravit Vavřincovo kouzlo", "Fix Lawrence's spell")),
    ])

    s.chain(14, person("Zapisovatel Ambrož", "Ambrose the Recorder", "npc_villager"),
        ("Zapisuju všechno. Jen jeden řádek mi pořád zůstává prázdný.", "I write everything down. Only one line of mine stays empty."), [
        cache(("Skříň s rozsudky", "The Verdict Cabinet"),
            ("Skříň s rozsudky se sama zamkla a chce, aby každý nový rozsudek sám padl do deníku. Skřeti ji mezitím vytrvale okopávají.",
             "The verdict cabinet has locked itself and wants every new verdict to drop into the log by itself. Meanwhile goblins keep kicking it."),
            ("Skříň se otevřela. V deníku stojí každý rozsudek a kdy padl. Žádný se už neztratí bez svědka.",
             "The cabinet is open. The log holds every verdict and when it was passed. None will go missing without a witness again."),
            enemy="goblin", guards=3, found=("Ve skříni leží deník s čistými stránkami.", "In the cabinet lies a log with clean pages."),
            own=task(("Vytvoř trigger, který po každém vložení do rozsudky zapíše jmeno nového řádku do denik. Pak vlož do rozsudky všechna jména z tabulky navrhy.",
                      "Create a trigger that, after every insert into rozsudky, writes the new row's jmeno into denik. Then insert every name from the table navrhy into rozsudky."),
                starter="INSERT INTO rozsudky SELECT jmeno FROM navrhy;\n",
                solution="CREATE TRIGGER zapis AFTER INSERT ON rozsudky\nBEGIN\n  INSERT INTO denik VALUES (NEW.jmeno);\nEND;\nINSERT INTO rozsudky SELECT jmeno FROM navrhy;\n",
                tests=[show_rows({"navrhy": table("jmeno", ["Hvízdal"]), "rozsudky": table("jmeno"), "denik": table("jmeno")},
                                 [["Hvízdal"]], check="SELECT jmeno FROM denik"),
                       show_rows({"navrhy": table("jmeno", ["Kornel"], ["Blažej"]), "rozsudky": table("jmeno"), "denik": table("jmeno")},
                                 [["Kornel"], ["Blažej"]], check="SELECT jmeno FROM denik"),
                       hide_rows({"navrhy": table("jmeno", ["Judita"]), "rozsudky": table("jmeno", ["starý"]), "denik": table("jmeno")},
                                 [["Judita"]], "starý rozsudek už v knize", check="SELECT jmeno FROM denik")]),
            goal=("Skříň s rozsudky", "The verdict cabinet")),
        delivery(("Vrácený zápisník", "The Notebook Returned"),
            ("Soud si Augustinův zápisník vypůjčil a zapomněl ho vrátit. Vrať mu ho, než ho někdo založí mezi účty za svíčky.",
             "The court borrowed Augustine's notebook and forgot to send it back. Return it before somebody files it among the candle bills."),
            to=person("Hvězdář Augustin Kruh", "Augustine Circle the Astronomer", "npc_teacher"), prompt=("Podat zápisník", "Hand over the notebook"),
            found=("Augustin: Moje poznámky! Půl jedné, bílá lucerna. Tehdy jsem si myslel, že je to hvězda. Byl to člověk, co šel sám.",
                   "Augustine: My notes! Half past twelve, a white lantern. I took it for a star back then. It was a man walking alone.")),
    ])

    s.chain(14, person("Kastelán Jeroným", "Jerome the Warden", "npc_knight"),
        ("Mám čtyřicet klíčů a žádný od věci, kterou právě potřebuju.", "I carry forty keys and none for the thing I need right now."), [
        hunt(("Brouk Paragraf", "Paragraph the Beetle"),
            ("Ve spisech, které sušíme venku, se zabydlel brouk velký jako tele a s ním jeho čeleď. Žerou hlavně odstavce o trestech.",
             "A beetle the size of a calf has settled with its household in the court files we put out to dry. They mainly eat the paragraphs on punishment."),
            ("Brouci pryč. Z paragrafu o trestech zbyla polovina, a to zrovna ta mírnější.",
             "The beetles are gone. Half of the paragraph on punishments survived, and it is the gentler half."),
            enemy="bug", count=4, champion=("Paragraf", "Paragraph"), strength=3.6, goal=("Spisy na sušení", "The drying files")),
        cache(("Důkazní truhla", "The Evidence Chest"),
            ("V truhle s důkazy něco šramotí a kostlivci, co ji hlídali, zapomněli, komu slouží. Zbav se jich a otevři ji.",
             "Something rattles in the evidence chest and the skeletons guarding it have forgotten whom they serve. Get rid of them and open it."),
            ("Uvnitř je sklenice s prázdným štítkem. Soud ji nechce otevřít, dokud na ni nebude co napsat.",
             "Inside is a jar with a blank label. The court will not open it until there is something to write on it."),
            enemy="skeleton", guards=3, goal=("Truhla s důkazy", "The evidence chest")),
        gather(("Klíče z děravé kapsy", "Keys from a Holed Pocket"),
            ("Mám v kapse díru a za ranní obchůzky mi klíče vypadaly do trávy. Bez nich neotevřu ani celu, ani spíž.",
             "I have a hole in my pocket and on my morning round the keys dropped into the grass. Without them I can open neither a cell nor the pantry."),
            ("Čtyři klíče zpátky. Jeden k žádnému zámku nepasuje. Nechám si ho, je nejhezčí.",
             "Four keys back. One fits no lock at all. I shall keep it, it is the prettiest."),
            object="find_key", prompt=("Sebrat klíč", "Pick up the key"), count=4, goal=("Ztracené klíče", "The lost keys")),
    ])

    s.chain(14, person("Porotkyně Blanka", "Bianca the Juror", "npc_baker"),
        ("Za porotu mám oběd a tři dny hlavu jako bubínek.", "For jury duty I get lunch and three days of a ringing head."), [
        defend(("Kupci proti spisům", "Raiders after the Files"),
            ("Zbytek kupců se jmény jde k soudu s pochodněmi. Bez spisu by nebylo koho soudit, ani koho obžalovat. Stoupni si k truhle, kde spisy leží.",
             "What is left of the name traders is marching on the court with torches. Without the file there is nobody to try and nobody to accuse. Stand by the chest that holds it."),
            ("Spisy celé. Jeden z lapků zahlédl prázdný řádek místo jména, zastavil se a sundal klobouk.",
             "The files are safe. One of the bandits caught sight of the empty line where a name should be, stopped and took off his hat."),
            object="chest_wood", prompt=("Rozsvítit pochodeň a bránit spisy", "Light a torch and guard the files"),
            waves=[("bandit", 4), ("bandit", 5), ("goblin", 3)], goal=("Truhla se spisy", "The chest of files")),
        repair(("Kláda na cestě k soudu", "The Log on the Way to Court"),
            ("Přes cestu k soudu leží kláda, takže porota chodí oklikou přes kurník. Muž zkouší odkouzlit, ale kláda se jen kutálí zpátky.",
             "A log lies across the way to court, so the jury goes round through the hen house. My husband tries to spell it away, but it only rolls back."),
            by=person("Blančin muž Kryštof", "Bianca's husband Kit", "npc_villager"), obstacle="log", prompt=("Opravit Kryštofovo kouzlo", "Fix Kit's spell")),
    ])
