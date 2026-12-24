"""Velký turnaj Sedmi praporů, oblast 2: Les Podmínek."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")
VAVRINEC = person("Rytíř Vavřinec Blýskavý", "Sir Lawrence Gleam", "npc_knight")


def fill(c):
    c.main("r2_main", ("Prapor Jelena", "The Stag Banner"),
        ("Druhý prapor visí v Lese Podmínek, kde se disciplína jmenuje rozhodnutí: komu pomoct a koho nepustit. Hraničářka Vela dohlíží na férovost "
         "a Vavřinec Blýskavý tvrdí, že les zná jako své brnění. Pomoz lesním lidem a pak se postav Dvouhlavému Vlkovi na severovýchodní mýtině.",
         "The second banner hangs in the Forest of Conditions, where the discipline is called deciding: whom to help and whom to stop. Ranger Vela watches for fair play "
         "and Sir Lawrence Gleam claims he knows the forest like his own armour. Help the forest folk, then face the Two-Headed Wolf on the north-eastern clearing."))
    c.main("r2_boss", ("Dvě hlavy, dva rozhodčí", "Two Heads, Two Referees"),
        ("Dvouhlavý Vlk je lesní kolo turnaje a každá jeho hlava sesílá kouzlo s jinou podmínkou. Když ho chytíš při seslání, rozbij podmínku klávesou F: "
         "prohoď „a zároveň“ s „nebo“, odstraň zápor, anebo oprav rozcestí s větvemi. Rozbité kouzlo vlka omráčí.",
         "The Two-Headed Wolf is the forest round of the tourney and each head casts a spell with a different condition. Catch it casting and break the condition with F: "
         "swap \"and\" with \"or\", remove the negation or fix the switch with its branches. A broken spell stuns the wolf."))

    c.chain(2, KORDULA, ("Paragraf dvanáct: kdo se ptá, kde je prapor, ten se ptá správně.", "Paragraph twelve: whoever asks where the banner is, asks correctly."), [
        scout(("Výsledky bez razítka", "Results without a Seal"),
            ("Na vývěsce u polí někdo nechal výsledkovou listinu, kterou jsem nevydala. Paragraf dvanáct dovoluje vyvěsit výsledky jedině pořadatelce. A to jsem já. Zjisti, co tam stojí.",
             "Someone left a results sheet on the noticeboard by the fields. I never issued it. Under rule twelve, only the marshal may post results. That would be me. Go and see what it says."),
            ("Zítřejší zápas, vyhraný dnes. Takovou rychlost řád nepřipouští. A to Jelení prapor ještě nikdo nezvedl.",
             "Tomorrow's bout, already won today. The rules allow no such speed. And nobody has even raised the Stag banner yet."),
            object="notice_board", prompt=("Přečíst listinu", "Read the sheet"),
            found=("Listina je žlutá a tvrdí, že souboj na mýtině vyhraje sir Vavřinec. Dole je vybledlý otisk palce a slovo sázky.",
                   "The sheet is yellow and says Sir Lawrence will win the bout on the clearing. Below is a faded thumbprint and the word bets."),
            goal=("Nepovolená listina", "The unauthorised sheet")),
        cache(("Skříňka s přihláškami", "The Entry Box"),
            ("Přihlášky do lesního kola jsou v skříňce u stromu a hlídá ji vlk, kterého nikdo nepřihlásil. Skříňka se otevře, jen když správně rozhodneš, kdo smí soutěžit: "
             "kdo má aspoň šestnáct let a má s sebou prapor nebo doporučení.",
             "The entries for the forest round are in a box by a tree, guarded by a wolf that nobody entered. The box opens only if you decide correctly who may compete: "
             "anyone at least sixteen who has a banner or a letter of recommendation."),
            ("Přihlášek je dvanáct. Jedna je od vlka, podepsaná tlapou, neberu ji. Jedna je od sira Vavřince a má na ní otisk z leštidla.",
             "There are twelve entries. One is from the wolf, signed with a paw, which I refuse. One is from Sir Lawrence and bears a smear of polish."),
            enemy="wolf", guards=1, prompt=("Rozhodnout, kdo smí soutěžit", "Decide who may compete"),
            own=task(("Vrať, zda smí soutěžit: věk aspoň 16 a zároveň má prapor nebo doporučení.", "Return whether one may compete: age at least 16 and either a banner or a recommendation."),
                entry="SmiSoutezit",
                starter=code("""
                    bool SmiSoutezit(int vek, bool prapor, bool doporuceni)
                    {
                        return vek >= 16 || prapor || doporuceni;
                    }
                """),
                solution=code("""
                    bool SmiSoutezit(int vek, bool prapor, bool doporuceni)
                    {
                        return vek >= 16 && (prapor || doporuceni);
                    }
                """),
                tests=[show([20, True, False], True), show([10, True, True], False), hide([16, False, True], True), hide([30, False, False], False)])),
    ], guild=True)

    c.chain(2, VAVRINEC, ("Brnění leštím i v lese. Kdyby na něj padl déšť, nebylo by to k neuvěření.", "I polish my armour even in the forest. If rain fell on it, that would be a scandal."), [
        hunt(("Rytířský souboj", "A Knightly Contest"),
            ("Vsaď se, že porazím víc vlků než ty. Jenže abych nevypadal nespravedlivě, začni ty, a ten největší, co se mu říká Šedý paragraf, patří tobě celý. "
             "Já si zatím srovnám pérko na přilbě.",
             "I bet I can beat more wolves than you. To keep things fair you go first, and the biggest one, known as Grey Paragraph, is all yours. "
             "I shall adjust the feather on my helmet meanwhile."),
            ("Vlk je pryč? Já bych ho porazil taky, jen mi slunce svítilo přímo do lesku. Zapiš to jako remízu.",
             "The wolf is gone? I would have beaten him too, only the sun was shining straight into my polish. Write it down as a draw."),
            enemy="wolf", count=2, champion=("Šedý paragraf", "Grey Paragraph"), strength=1.8, goal=("Vlčí mýtina", "The wolf clearing")),
        delivery(("Minci za lesk", "A Coin for a Shine"),
            ("Mé leštidlo zůstalo u rybářky Brony a bez něj jsem jen obyčejný muž v plechu. Dones jí tuhle minci a ona ti ho vydá. Nikomu neříkej, k čemu je.",
             "My polish was left with Bronwen the fishmonger and without it I am just an ordinary man in tin. Give her this coin and she will hand it over. Do not tell anyone what it is for."),
            to=person("Rybářka Brona", "Fishwife Bronwen", "npc_baker"), prompt=("Předat minci", "Give the coin"),
            found=("Brona: Leštidlo pro Blýskavého? Tady. A vyřiď mu, že mi dluží za minulé. A ať se má na pozoru, chodí tu takový s úsměvavou tváří a prodává zápasy.",
                   "Bronwen: Polish for Sir Gleam? Here. And tell him he owes me for last time. He should watch out too, a man with a smiling face is going round selling bouts.")),
    ])

    c.chain(2, person("Stopařka Jolana", "Jolana the Tracker", "npc_guard"),
        ("Každou stopu si ověřím dvakrát, jednou vpředu a jednou vzadu.", "I check every track twice, once from the front and once from behind."), [
        trial(("Vlk, nebo pocestný?", "Wolf or Wayfarer?"),
            ("Na stezce mezi mýtinami stojí runa, kterou si řád půjčil pro lesní kolo. Má zablokovat vlka, ale pocestného nechat projít, jinak nám tu soutěžící i kolemjdoucí "
             "skončí na jedné hromadě. Seřiď ji, ať správně rozhoduje.",
             "On the path between the clearings stands a rune the Order borrowed for the forest round. It must block the wolf but let a traveller pass, or competitors and passers-by "
             "will end up in one heap. Tune it so it decides correctly."),
            prompt=("Seřídit rozhodčí runu", "Tune the referee rune"),
            own=task(("Druh 1 je vlk a druh 2 pocestný. Vrať 1 jen pro vlka, pro ostatní 0.", "Type 1 is a wolf, type 2 a traveller. Return 1 only for the wolf and 0 for everyone else."),
                entry="Straz",
                starter=code("""
                    int Straz(int druh)
                    {
                        return 1;
                    }
                """),
                solution=code("""
                    int Straz(int druh)
                    {
                        return druh == 1 ? 1 : 0;
                    }
                """),
                tests=[show([1], 1), show([2], 0), hide([0], 0), hide([7], 0)])),
        gather(("Kdo běžel nočním lesem", "Who Ran through the Night Wood"),
            ("V noci mi někdo proběhl kolem runy a ztratil přitom pár papírů. Posbírej je, ať vím, co tam dělal. Vlk to nebyl, ten si po kapsách nic nenosí.",
             "Someone ran past the rune last night and dropped some papers. Collect them so I can work out what they were doing. It wasn't a wolf. Wolves don't carry anything in their pockets."),
            ("Takže dvě nohy, sázenka a spěch. Vlci nevsázejí, to lidi. Řekni to paní Kordule.",
             "So, two legs, a betting slip and a hurry. Wolves do not bet, people do. Tell Lady Cordula."),
            object="find_papers", prompt=("Zvednout volný list", "Pick up the loose sheet"), notes=[
                ("Na rubu je čárka od tábora k okraji lesa.", "A line on the back leads from the camp to the edge of the woods."),
                ("Papír je pomačkaný a na rohu roztržený, jako by ho někdo vyrval z kapsy.",
                 "The paper is creased and torn at one corner, as though someone snatched it out of a pocket."),
                ("Na žlutém útržku je nakreslený vlk a vedle něj částka.", "A wolf is drawn on the yellow scrap, with an amount beside it.")],
            goal=("Noční stezka", "The night path")),
        repair(("Kmen přes lesní cestu", "A Tree across the Forest Track"),
            ("Po bouřce leží kmen přes cestu a soutěžící se k mýtině nedostanou. Kamarádka na něj zkouší kouzlo, ale kmen se jen líně zhoupne a zůstane ležet. Podívej se na to.",
             "After the storm a fallen tree lies across the track and competitors cannot reach the clearing. My friend has tried a spell on it, but the trunk only rocks lazily and stays put. Have a look."),
            by=person("Zálesačka Ludka", "Ludka the Woodswoman", "npc_villager"), obstacle="log", prompt=("Opravit Ludčino kouzlo", "Fix Ludka's spell")),
    ])

    c.chain(2, person("Dřevorubec Matyáš", "Matthias the Woodcutter", "npc_smith"),
        ("Když padne strom, křičím POZOR dvakrát, jednou za sebe a jednou za strom.", "When a tree falls I shout LOOK OUT twice, once for me and once for the tree."), [
        riddle(("Výprodej dřeva", "A Sale of Timber"),
            ("Napsal jsem si na kůru, kterým hostům turnaje prodat dřevo a komu ne. Jenže sám nevím, co z toho vyjde. Rozlušti to dřív, než přijdou.",
             "I scratched on a bit of bark which tourney guests to sell wood to and which not. Trouble is, I cannot tell what comes out. Work it out before they arrive."),
            by=person("Dřevorubec Matyáš", "Matthias the Woodcutter", "npc_smith"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int polena = 8;
bool mokra = false;
if (polena > 5 && !mokra)
    Console.WriteLine("prodat");
else if (polena > 0 || mokra)
    Console.WriteLine("sušit");
""",
            answers=["prodat", "sušit", "prodat a sušit", "nic"],
            hint=("Vyzkoušej první podmínku po částech: kolik je polen a co dělá vykřičník.",
                  "Try the first condition piece by piece: how many logs are there and what does the exclamation mark do."),
            why=("První podmínka platí, a tak se druhá už ani nezkouší.", "The first condition holds, so the second one is never even tried."),
            thanks=("Aha, prodám. Ale jen suché, mokré si nechám na vlčí boudu.", "Right, I sell. Only dry wood though, the wet stuff goes on the wolf hut.")),
        defend(("Hromada dřeva v obležení", "The Woodpile under Siege"),
            ("Kůrovci a skřeti se mi nastěhovali k hranici dřeva. Jestli ji rozeberou, nebude z čeho stavět tribuny. Nepusť je k ní, než to vzdají.",
             "Bark beetles and goblins have moved in beside my woodpile. If they pull it apart, there is nothing to build the stands from. Keep them off until they give up."),
            ("Dřevník stojí a tribuny budou. Jen ta jedna prkna mi okousali, z těch uděláme lavičku pro sira Vavřince.",
             "The woodshed stands and the stands will be built. They only chewed one board, we shall make Sir Lawrence a bench of it."),
            object="woodpile", prompt=("Postavit se ke dřevu", "Stand by the woodpile"), waves=[("bug", 3), ("goblin", 2)],
            goal=("Hranice dřeva", "The stacked timber")),
        repair(("Vůz se dřevem v bahně", "The Timber Cart in the Mud"),
            ("Vůz s prkny zapadl a kola se nehnou. Syn na něj zkoušel kouzlo a teď se hádáme, kdo z nás ho naučil špatně. Ukaž mu, kde má chybu.",
             "The cart of planks has sunk and the wheels will not turn. My son tried a spell on it and now we argue which of us taught him wrong. Show him his mistake."),
            by=person("Syn Kryštůfek", "Little Chris", "npc_villager"), obstacle="cart", prompt=("Opravit Kryštůfkovo kouzlo", "Fix Chris's spell")),
    ])

    c.chain(2, person("Kořenářka Bětuše", "Bethany the Herbalist", "npc_monk"),
        ("Bylinky suším jen v pátek. Ostatní dny jsou pro nemocné.", "I dry herbs only on Fridays. The other days are for the sick."), [
        cache(("Lektvar pro zápasníky", "A Draught for the Fighters"),
            ("Připravila jsem pro soutěžící posilující odvar a zamkla ho do truhličky. Vlci ji našli dřív než já. Vyžeň je a vylom zámek, odvar se po poledni kazí.",
             "I made a strengthening draught for the competitors and locked it in a little chest. The wolves found it before I did. Chase them off and break the lock, it spoils after noon."),
            ("Odvar je v pořádku. Jen ho ochutnej lžičkou dřív, než ho vypije sir Vavřinec celý, on to u sebe nazývá přípravou.",
             "The draught is fine. Just taste a spoonful before Sir Lawrence drinks the lot, he calls that preparation."),
            enemy="wolf", guards=2, goal=("Truhlička s odvarem", "The draught chest")),
        gather(("Listí na obklad", "Leaves for Poultices"),
            ("Po zápasech budou modřiny. Nasbírej mi jitrocel a přesličku, dokud jsou ještě vlhké od rosy. Rozmačkám je na obklad.",
             "There'll be bruises after the bouts. Gather some plantain and horsetail while they're still damp with dew. I'll crush them for a poultice."),
            ("Dost na tucet obkladů a půl rytíře. Ta půlka je sir Vavřinec, ten má modřiny i z toho, jak se ohýbá.",
             "Enough for a dozen poultices and half a knight. The half is Sir Lawrence, he bruises just from bending over."),
            object="find_herbs", prompt=("Natrhat listí", "Pick the leaves"), count=4, goal=("Mokrá paseka", "The damp glade")),
    ])
