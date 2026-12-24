"""Kancelář ztracených záznamů, oblast 13: záznamy se vracejí, ale jen celé. Matěje zase někdo osloví jménem."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
MATEJ = person("Posel Matěj Spis", "Matthew Docket the Messenger", "npc_messenger")
PISAR = person("Bílý písař", "The White Scribe", "npc_monk")

PRESUN = "SELECT jmeno, 'kniha' FROM kniha UNION ALL SELECT jmeno, 'sklenice' FROM vyskrabana"


def fill(s):
    s.main("r13_main", ("Kovárna, kde se kuje vcelku", "The Forge that Works in One Piece"),
        ("Sklenice se jmény stojí v Kovárně Paměti a mistr kovář Brok nad nimi kroutí hlavou. Záznam se dá vrátit jen celý, nebo vůbec, a půlka člověka je horší než žádný. "
         "Nauč se od něj spojit víc zápisů do jednoho kusu: buď projdou všechny, nebo se neprovede nic.",
         "The jars of names stand in the Memory Forge and master smith Brok shakes his head over them. A record comes back whole or not at all, and half a person is worse than none. "
         "Learn from him to weld several writes into one piece: either all of them go through or nothing happens."))

    s.chain(13, MATEJ, ("Jsem Matěj. To vím asi do večera, pak se uvidí.", "I am Matthew. I should know that until evening, after that we shall see."), [
        gather(("Matěj po kouskách", "Matthew in Pieces"),
            ("Brok říká, že záznam se kuje jen z celého materiálu. Kousky o mně leží po celé Kovárně, každý si o mně něco napsal. Pomoz mi je posbírat.",
             "Brok says a record is only forged from all of its material. Bits of me lie all over the Forge, everybody wrote something about me. Help me gather them."),
            ("Takže dlužím rohlíky, stráž mi nevěří a vím, jak pije čaj Otýlie. Slušný život. Beru ho.",
             "So I owe for rolls, the guard does not believe me and I know how Ottilie takes her tea. A decent life. I will take it."),
            object="find_papers", prompt=("Sebrat útržek", "Pick up the scrap"), notes=[
                ("Kuchařčin účet: Matěj, tři rohlíky na dluh.", "The cook's bill: Matthew, three rolls on credit."),
                ("Strážní kniha: tulák tvrdí, že se jmenuje Matěj. Nevěřím.", "The guard book: a vagrant says he is called Matthew. I doubt it."),
                ("Útržek rukávu: V archivu byl pátý.", "A scrap of sleeve: there was a fifth one in the archive."),
                ("Útržek rukávu: Otýlie pije čaj bez cukru.", "A scrap of sleeve: Ottilie takes no sugar in her tea.")],
            goal=("Útržky", "The scraps")),
        riddle(("Co jde vrátit", "What Can Be Undone"),
            ("Bílý písař se bojí, že zase něco pokazí. Chce vědět, co se vrátí a co už ne. Ukáže ti zkoušku na kousku papíru.",
             "The White Scribe fears he will spoil something again. He wants to know what comes back and what does not. He shows you a test on a scrap of paper."),
            by=PISAR,
            question=("Co se vypíše?", "What does it print?"),
            code="CREATE TABLE kniha(jmeno TEXT);\nINSERT INTO kniha VALUES ('Prokop');\nBEGIN;\nINSERT INTO kniha VALUES ('Matěj');\nROLLBACK;\nSELECT COUNT(*) FROM kniha;",
            answers=["1", "2", "0", "NULL"],
            hint=("Zpátky jde jen to, co se stalo po zahájení transakce.", "Only what happened after the transaction began goes back."),
            why=("Prokopa zapsali ještě před BEGIN, takže zůstal. Matěj přišel uvnitř a ROLLBACK ho smazal.",
                 "Prokop was written before BEGIN, so he stayed. Matthew came inside it and ROLLBACK removed him."),
            thanks=("Takže co ještě není potvrzené, jde zpátky. Dobře. Ty sklenice jsem nepotvrdil nikdy.",
                    "So whatever is not yet committed goes back. Good. I never committed those jars.")),
        cache(("Jedním rázem", "In One Stroke"),
            ("Jména ze sklenic musí do knihy všechna naráz. Brokův učeň to sepsal, jenže na konci všechno zase vrátil. Kolem bedny dupou golemové od kovadlin.",
             "The names must go from the jars into the book all at once. Brok's apprentice wrote it, but at the end he put everything back. Golems from the anvils "
             "stomp round the chest."),
            ("Přeskočila do knihy všechna najednou. Prokop, hajný, celá salaš, hvězdář i ostatní. Ráno už nikoho nezapomenou.",
             "They all jumped into the book at once. Prokop, the gamekeeper, the whole fold, the astronomer and the rest. Come morning, nobody will forget them."),
            enemy="golem", guards=2, found=("V bedně leží kniha otevřená na čisté straně.", "In the chest lies a book open at a clean page."),
            own=task(("Tabulky vyskrabana a kniha mají sloupec jmeno. V jedné transakci přesuň všechna jména z vyskrabana do kniha a potvrď ji.",
                      "The tables vyskrabana (scraped) and kniha (book) have the column jmeno. In one transaction move every name from vyskrabana into kniha and commit it."),
                starter="BEGIN;\nINSERT INTO kniha SELECT jmeno FROM vyskrabana;\nDELETE FROM vyskrabana;\nROLLBACK;\n",
                solution="BEGIN;\nINSERT INTO kniha SELECT jmeno FROM vyskrabana;\nDELETE FROM vyskrabana;\nCOMMIT;\n",
                tests=[show_rows({"vyskrabana": table("jmeno", ["Matěj"], ["Šimon"]), "kniha": table("jmeno", ["Otýlie"])},
                                 [["Otýlie", "kniha"], ["Matěj", "kniha"], ["Šimon", "kniha"]], check=PRESUN),
                       show_rows({"vyskrabana": table("jmeno", ["Zuzana"]), "kniha": table("jmeno", ["Prokop"])},
                                 [["Prokop", "kniha"], ["Zuzana", "kniha"]], check=PRESUN),
                       hide_rows({"vyskrabana": table("jmeno", ["Augustin"], ["Judita"], ["Norbert"]), "kniha": table("jmeno", ["Ráchel"])},
                                 [["Ráchel", "kniha"], ["Augustin", "kniha"], ["Judita", "kniha"], ["Norbert", "kniha"]], "víc jmen najednou", check=PRESUN)]),
            goal=("Bedna u kovadliny", "The chest by the anvil")),
        delivery(("Rukáv pro Otýlii", "A Sleeve for Ottilie"),
            ("Zbývá zkouška. Odnes Otýlii můj rukáv, ať ho drží v ruce, až mě uvidí. Já mezitím počkám za dveřmi.",
             "One test is left. Take Ottilie my sleeve so she is holding it when she sees me. I will wait behind the door."),
            to=OTYLIE, prompt=("Podat rukáv", "Hand over the sleeve"),
            found=("Otýlie: Matěji. Jak dlouho jsem tohle slovo neřekla? A už si nic nepiš na rukávy, koupím ti sešit.",
                   "Ottilie: Matthew. How long has it been since I said that word? And no more notes on your sleeves, I will buy you a notebook.")),
    ], guild=True)

    s.chain(13, person("Mistr kovář Brok", "Master Smith Brok", "npc_smith"),
        ("Ukovat se dá všechno. Kromě toho, co nikdy nebylo.", "Anything can be forged. Except what never was."), [
        repair(("Suchá káď", "The Dry Tub"),
            ("Balvan spadl na cestu, kudy nosíme vodu, a kalicí káď zůstala prázdná. Vnučka ho chce odčarovat, ale balvan se jen točí na místě.",
             "A boulder fell across the way we carry water and the quenching tub stands empty. My granddaughter tries to spell it away, but it only turns on the spot."),
            by=person("Brokova vnučka Týna", "Brok's granddaughter Tina", "npc_villager"), obstacle="rock_big", prompt=("Opravit Týnino kouzlo", "Fix Tina's spell")),
        scout(("Kovadlina, která mlčí", "The Silent Anvil"),
            ("Ten bledý stojí od rána u poslední kovadliny, čeká a nic neříká. Zeptej se ho, na co vlastně.",
             "That pale fellow has stood at the last anvil since morning, waiting and saying nothing. Ask him what for."),
            ("Má pravdu. Z ničeho neukuju nic. Nejdřív musíte zjistit, kdo to byl.",
             "He is right. I cannot forge something from nothing. First you must find out who he was."),
            object="event_forge_blocks", prompt=("Promluvit u kovadliny", "Speak at the anvil"),
            found=("Bílý písař: Čekám, jestli pro mě mistr něco ukuje. Vrátit se ale dá jen to, co bylo zapsané, a mě nikdo nezapsal.",
                   "The White Scribe: I am waiting to see whether the master can forge something for me. But only what was written down returns, and nobody ever wrote me down."),
            goal=("Poslední kovadlina", "The last anvil")),
    ])

    s.chain(13, person("Učednice Hanka", "Hannah the Apprentice", "npc_villager"),
        ("Prstýnek je hotový. Jméno v něm skoro.", "The ring is finished. The name inside it, almost."), [
        cache(("Truhlička u výhně", "The Box by the Hearth"),
            ("Truhličku s prstýnkem jsem nechala u výhně a usadili se na ní skřeti. Vyžeň je a otevři ji. Je tam něco, co musím dodělat.",
             "I left my box with the ring by the hearth and goblins have settled on it. Drive them off and open it. There is something in it I must finish."),
            ("Uvnitř je vyryté jen Ví a já týden nevím, komu prstýnek patří. Pod ním ale ležel účet za podkovy od Víta. Tak dopíšu t.",
             "Only Vi is engraved inside, and for a week I have not known whose ring it is. But under it lay a horseshoe bill from Vit. So I will add the t."),
            enemy="goblin", guards=3, goal=("Truhlička", "The little box")),
        delivery(("Tři písmena", "Three Letters"),
            ("Odnes ten prstýnek Vítovi. Já bych se u toho rozbrečela a kov pak rezaví.",
             "Take the ring to Vit. I would cry over it and then the metal rusts."),
            to=person("Podkovář Vít", "Vit the Farrier", "npc_smith"), prompt=("Podat prstýnek", "Hand over the ring"),
            found=("Vít: Tři písmena a všechna na místě. Celý týden na mě nikdo nezavolal. Řekni Hance, že ano.",
                   "Vit: Three letters and all in place. Nobody has called to me all week. Tell Hannah the answer is yes.")),
    ])

    s.chain(13, person("Brusič Kašpar", "Jasper the Grinder", "npc_elder"),
        ("Co jednou obrousíš, to už zpátky nepřibrousíš.", "What you have ground off, you cannot grind back on."), [
        hunt(("Ukradené brusy", "The Stolen Grindstones"),
            ("Skřeti mi odváleli brusy a vede je jeden zrezlý obr. Bez brusů jsou všechny nože v Kovárně tupé. Zažeň je.",
             "Goblins have rolled off my grindstones, led by a great rusty one. Without them every knife in the Forge is blunt. See them off."),
            ("Brusy zpátky. V jejich doupěti ležela hromádka papírových lodiček, skřeti je měli za peníze. Vzal jsem jednu. Je pečlivě složená.",
             "The stones are back. Their den held a pile of paper boats, the goblins took them for money. I kept one. It is very carefully folded."),
            enemy="goblin", count=5, champion=("Rezavec", "Rusty"), strength=3.5, goal=("Skřetí doupě", "The goblin den")),
        riddle(("Potvrzené podkovy", "Committed Horseshoes"),
            ("Počítám podkovy a učeň mi do toho pořád škrtá. Některé zápisy potvrdil a jiné vzal zpátky. Kolik jich tedy mám?",
             "I count horseshoes and the apprentice keeps crossing things out. Some entries he committed, others he took back. How many have I got?"),
            by=person("Kašparův učeň Toman", "Jasper's apprentice Tom", "npc_villager"),
            question=("Co se vypíše?", "What does it print?"),
            code="CREATE TABLE podkovy(kusu INTEGER);\nBEGIN;\nINSERT INTO podkovy VALUES (4);\nCOMMIT;\nBEGIN;\nINSERT INTO podkovy VALUES (2);\nROLLBACK;\nSELECT "
            "SUM(kusu) FROM podkovy;",
            answers=["4", "6", "2", "NULL"],
            hint=("Co už je potvrzené, pozdější ROLLBACK nevrátí.", "A later ROLLBACK cannot take back what is already committed."),
            why=("Čtyřka prošla s COMMIT. ROLLBACK vrátil jen druhou transakci s dvojkou.",
                 "The four went through with COMMIT. ROLLBACK undid only the second transaction with the two."),
            thanks=("Čtyři. Jednomu koni to stačí a druhý půjde bos.", "Four. That shoes one horse and the other goes barefoot.")),
    ])

    s.chain(13, person("Měchařka Sabina", "Sabina of the Bellows", "npc_villager"),
        ("Oheň neptá se, jak se jmenuješ. Proto ho mám ráda.", "The fire never asks your name. That is why I like it."), [
        defend(("Výheň nesmí vyhasnout", "The Hearth Must Not Die"),
            ("Z vlhka lezou slizové a chtějí se hřát přímo v ohni. Zhasnou ho a Brok nedokuje ani jedno jméno. Drž je dál.",
             "Slimes are crawling out of the damp to warm themselves right in the fire. They will put it out and Brok will not finish a single name. Hold them off."),
            ("Oheň drží. V popelu ležela nedohořelá lodička. Někdo je tu skládá i u ohně.",
             "The fire holds. A half burnt paper boat lay in the ash. Somebody folds them even by the fireside."),
            object="torch", prompt=("Rozfoukat výheň a bránit ji", "Blow up the hearth and guard it"),
            waves=[("slime", 3), ("slime_blue", 3), ("slime", 5)], goal=("Polní výheň", "The open hearth")),
        repair(("Uhlí přes cestu", "Coal across the Path"),
            ("Vůz s uhlím zůstal stát napříč cestou k výhni. Synek na něj zkouší kouzlo, ale uhlí se jen sype víc.",
             "A coal cart has stopped right across the path to the hearth. My boy tries a spell on it, but the coal only spills more."),
            by=person("Sabinin syn Vojta", "Sabina's son Voytek", "npc_villager"), obstacle="cart", prompt=("Opravit Vojtovo kouzlo", "Fix Voytek's spell")),
    ])
