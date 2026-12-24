"""Velký turnaj Sedmi praporů, oblast 10: Brána kováren."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r10_main", ("Brána turnajového tábora", "The Gate of the Tourney Camp"),
        ("Za Jádrem se rozbíhá tábor finalistů a u brány se přestává hrát na kouzla z pohádek: tady se zapisuje do skutečného programu, který čte, co mu dáš, a píše, co vyšlo. "
         "Strážkyně Brány pustí dál jen toho, kdo to zvládne, a Kordula chce mít u každé zbraně v táboře papír.",
         "Beyond the Core the finalists' camp spreads out, and at the gate the fairy-tale spells stop: here one signs up in a real program that reads what you give it and writes what came out. "
         "The Gatekeeper lets through only those who manage it, and Cordula wants a paper for every weapon in camp."))

    c.chain(10, KORDULA, ("Paragraf třicet: kdo prochází bránou se zbraní, ukáže ji. Kdo dvě, ukáže obě.", "Paragraph thirty: whoever passes the gate with a weapon shows it. Whoever has two shows both."), [
        gather(("Vyměněné meče", "Swapped Swords"),
            ("Při zápisu jsem u tří soutěžících našla jiné meče, než přinesli. Projdi stojany a všímej si, kde něco nesedí. Sama se v čepelích nevyznám, jen v paragrafech.",
             "At registration I found three competitors carrying other swords than the ones they arrived with. Walk the racks and note where something is off. I know nothing of blades, only of paragraphs."),
            ("Takže někdo vyměnil zbraně, zatímco se soutěžící zapisovali. A sir Vavřinec zapomněl, že měl svůj na zádech. Zapomněl. To u něj nevěřím.",
             "So someone swapped the weapons while the competitors were signing in. And Sir Lawrence forgot he had his on his back. Forgot. I do not believe it of him."),
            object="barrel", prompt=("Prohlédnout stojan", "Check the rack"), notes=[
                ("Meč v pochvě s cizím monogramem.", "A sword in a scabbard with a stranger's monogram."),
                ("Čepel má na špičce čerstvě zatavený šev.", "The blade has a freshly fused seam near the tip."),
                ("Rukojeť obtočená žlutým papírkem.", "A yellow scrap is wound round the grip.")],
            goal=("Stojany se zbraněmi", "The weapon racks")),
        cache(("Zapisovací truhla", "The Register Chest"),
            ("Seznam přihlášených a jejich zbraní leží v truhle u vrat a zbrojní skřeti na ní sedí. Zaplatit za ni nechtějí a otevřít ji taky ne. Přinuť je odejít.",
             "The list of entrants and their weapons is in a chest by the gate and armoury goblins are sitting on it. They will neither pay for it nor open it. Make them leave."),
            ("Seznam má dvě verze stejné stránky. Jedna je pravá, druhá pro obecenstvo. To jsem ještě neviděla, a to jsem viděla mnoho.",
             "The list holds two versions of the same page. One true, one for the audience. I have not seen that before, and I have seen a lot."),
            enemy="goblin", guards=3, goal=("Truhla se seznamy", "The register chest")),
        riddle(("Kontrolní součet seznamu", "The Register's Total"),
            ("Zapsala jsem zbraně do programu, co čte čísla z jednoho řádku. Řekni mi, co vypíše, ať to mohu podepsat.",
             "I entered the weapons into a program that reads numbers from one line. Tell me what it prints so I can sign it."),
            by=KORDULA,
            question=("Co program vypíše?", "What does the program print?"),
            code="""
string radek = "3 5 2";
int soucet = 0;
foreach (var cast in radek.Split(' '))
    soucet += int.Parse(cast);
Console.WriteLine(soucet);
""",
            answers=["10", "352", "3 5 2", "5"],
            hint=("Řetězec se rozdělí na tři kousky a každý se převede na číslo.", "The text splits into three pieces and each is turned into a number."),
            why=("Po převodu na čísla se sčítají hodnoty, ne znaky.", "Once converted they are added as numbers, not glued as characters."),
            thanks=("Deset. Takže deset zbraní, ne tři sta padesát dva. Vydechla jsem.", "Ten. So ten weapons, not three hundred and fifty-two. I can breathe.")),
    ], guild=True)

    c.chain(10, person("Kovář Radim", "Radim the Gate Smith", "npc_smith"),
        ("Podkovu poznám po zvuku, když ji hodím na zem.", "I can tell a horseshoe by the sound it makes hitting the ground."), [
        repair(("Vůz se zbraněmi u brány", "The Weapon Cart at the Gate"),
            ("Vůz se zbraněmi uvízl před bránou. Můj tovaryš kouzlí program, který čte zprávu o váze, ale sčítá text místo čísel. Spravit.",
             "The weapon cart is stuck before the gate. My journeyman is casting a program that reads the weight report but glues text instead of adding numbers. Mend it."),
            by=person("Tovaryš Dušan", "Dustin the Journeyman", "npc_villager"), obstacle="cart", prompt=("Opravit Dušanovo kouzlo", "Fix Dustin's spell"),
            own=task(("Vrať součet dvou čísel zapsaných v textu s mezerou mezi nimi.", "Return the sum of two numbers written in a text with a space between them."),
                entry="Vaha",
                starter=code("""
                    int Vaha(string radek)
                    {
                        var c = radek.Split(' ');
                        return int.Parse(c[0] + c[1]);
                    }
                """),
                solution=code("""
                    int Vaha(string radek)
                    {
                        var c = radek.Split(' ');
                        return int.Parse(c[0]) + int.Parse(c[1]);
                    }
                """),
                tests=[show(["3 4"], 7), show(["10 5"], 15), hide(["0 0"], 0), hide(["1 99"], 100)])),
        cache(("Kovárna u brány", "The Gate Forge"),
            ("Mé nejlepší nýty jsou zavřené v bedně za kovadlinou a skřeti z ní dělají sedátko. Bez nýtů neopravím ani jeden meč před finále.",
             "My best rivets are locked in a chest behind the anvil and goblins are using it as a stool. Without rivets I cannot mend a single sword before the final."),
            ("Nýty jsou tu. A s nimi forma na meč, co nevypadá jako moje. Takových jsem nikdy tolik nedělal.",
             "The rivets are here. And with them a sword mould that does not look like mine. I never made so many of those."),
            enemy="goblin", guards=2, goal=("Bedna za kovadlinou", "The chest behind the anvil")),
        hunt(("Lupiči zbrojního skladu", "Thieves at the Armoury"),
            ("Lupiči vybírají sklad, kde čekají zbraně na finalisty, a mají vlastní seznam. Zastav je, než budou finalisté bojovat vařečkou.",
             "Thieves are emptying the store where the finalists' weapons wait, and they have their own list. Stop them before finalists fight with wooden spoons."),
            ("Vrátili všechno, i vařečku. Tu jim nechám.", "Everything is back, even a wooden spoon. I shall let them keep that."),
            enemy="bandit", count=3, champion=("Seznamový lupič", "The Listed Thief"), strength=2.8, goal=("Sklad u brány", "The gate store")),
    ])

    c.chain(10, person("Tlumočnice Olga", "Olga the Interpreter", "npc_monk"),
        ("Jedno slovo si přeložím třikrát, až pak odpovím.", "I translate a word three times before I answer."), [
        delivery(("Poselství z ciziny", "A Message from Abroad"),
            ("Šampion z jihu poslal dopis, ale nikdo mu nerozumí. Přeložila jsem ho. Dones překlad Kordule, než si ho vyloží po svém.",
             "A champion from the south has sent a letter nobody understands. I translated it. Take it to Cordula before she reads it her own way."),
            to=person("Kordulina posluhovačka Pavla", "Paula, Cordula's Maid", "npc_villager"), prompt=("Předat překlad", "Hand over the translation"),
            found=("Pavla: Píše, že mu po cestě vyměnili kopí a že na to má svědky. Paní to čte dvakrát. To u ní znamená zlost.",
                   "Paula: He writes that someone swapped his lance on the road and he has witnesses. My mistress reads it twice. That means she is angry.")),
        gather(("Vypadlé stránky slovníku", "Lost Dictionary Pages"),
            ("Vítr mi rozevřel slovník a listy se rozlétly k bráně. Posbírej je, jinak příště přeložím kopí jako polévku.",
             "The wind has opened my dictionary and the pages flew to the gate. Gather them or next time I will translate lance as soup."),
            ("Všechny čtyři. Na jednom je cizí poznámka o dvou stejných zbraních. To není můj rukopis.",
             "All four. One bears a stranger's note about two identical weapons. It is not my hand."),
            object="event_lectern", prompt=("Sebrat stránku", "Pick up the page"), count=4, goal=("Rozlétlé stránky", "Flown pages")),
    ])

    c.chain(10, person("Spojovač Miloš", "Milo the Linker", "npc_elder"),
        ("Všechno svážu provázkem, i to, co drží samo.", "I tie everything with string, even what holds by itself."), [
        repair(("Trám přes telegrafní lano", "The Beam on the Message Line"),
            ("Trám spadl na lano, po kterém chodí zprávy do tábora. Neteř kouzlí, ale trám se nehne a zprávy stojí ve frontě. Poraď jí.",
             "A beam fell on the line that carries messages into camp. My niece is casting, but the beam will not move and the messages are queuing up. Advise her."),
            by=person("Neteř Anežka", "Agnes", "npc_villager"), obstacle="log", prompt=("Opravit Anežčino kouzlo", "Fix Agnes's spell")),
        defend(("Zprávy v obležení", "The Message Post Besieged"),
            ("Někdo chce přerušit zprávy z tábora, aby se rozhodčí nic nedozvěděli. Ubraň stanoviště, dokud nezavěsím nové lano.",
             "Somebody wants to cut the camp's messages so the referees learn nothing. Hold the post while I hang a new line."),
            ("Zprávy chodí. První z nich říká, že se koupil zítřek. Znovu. Tentokrát ho neprodali.",
             "Messages flow. The first says tomorrow has been bought again. This time it was not sold."),
            object="lantern_post", prompt=("Zvednout lucernu a bránit", "Raise the lantern and defend"), waves=[("bandit", 2), ("skeleton", 3), ("bandit", 3)],
            goal=("Stanoviště zpráv", "The message post")),
    ])

    c.chain(10, person("Kurýrka Bedřiška", "Frederica the Courier", "npc_messenger"),
        ("Běžím jen po rovině, kopce si nechávám na pondělí.", "I run only on the flat, I save hills for Mondays."), [
        scout(("Otevřená zásilka", "The Opened Parcel"),
            ("Nesla jsem balík pro finalisty a někdo mi ho cestou otevřel a zase zalepil. Podívej se, co v něm zbylo, mně to kontrolovat nedovolili.",
             "I carried a parcel for the finalists and someone opened it on the way and sealed it again. See what is left inside, they would not let me check."),
            ("Takže dva stejné opasky a jeden je z lepenky. Pošta mi dala dýku, já ji nechci.",
             "So two identical belts and one is cardboard. The post gave me a dagger for this and I do not want it."),
            object="event_cargo", prompt=("Prohlédnout balík", "Inspect the parcel"),
            found=("V balíku jsou dva opasky se stejným znakem, jeden kožený a druhý z malované lepenky.", "Inside are two belts with the same crest, one leather and one painted cardboard."),
            goal=("Zásilka u brány", "The parcel at the gate")),
        delivery(("Falešný opasek pro Kovaříka", "The Fake Belt for the Smith"),
            ("Zanes ten lepenkový opasek kováři, on pozná řemeslo po zápachu. A nedej ho nikomu jinému, já už mu nevěřím ani poště.",
             "Take the cardboard belt to the smith, he can tell workmanship by smell. And give it to nobody else, I no longer trust even the post."),
            to=person("Kovář Radim", "Radim the Gate Smith", "npc_smith"), prompt=("Předat opasek", "Hand over the belt"),
            found=("Radim: Lepidlo, barva a spěch. Tohle se vyrábí ve velkém, a ne u mě.",
                   "Radim: Glue, paint and haste. This is made in bulk, and not by me.")),
        hunt(("Lupiči zásilek", "Parcel Snatchers"),
            ("Na cestě mě přepadávají zloději zásilek a vůdce si vybírá podle pečeti. Vyžeň je, ať můžu chodit i v pondělí.",
             "Parcel snatchers ambush me on the road and their leader picks by the seal. Drive them off so I can run even on Mondays."),
            ("Cesta je volná. Dneska poběžím i do kopce.", "The road is clear. Today I shall even run uphill."),
            enemy="wolf", count=3, champion=("Vlk Zásilkář", "The Parcel Wolf"), strength=2.7, goal=("Cesta od brány", "The road from the gate")),
    ])
