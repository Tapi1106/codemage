"""Bratrstvo Hlubiny, oblast 2: šachta pod pařezem, první prázdné lůžko a vlci (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial

OLOVNICE = person("Zeměměřič Olovnice", "Surveyor Plumbline", "npc_teacher")
TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
ZUZANA = person("Hajná Zuzana", "Susan the Gamekeeper", "npc_guard")


def fill(c):
    c.main("r2_main", ("Druhá adresa je v lese", "The Second Address Is in the Forest"),
        ("Podle mapy z prvního poklopu leží šachta číslo 2 v Lese Podmínek. Hraničářka Vela tam ale nikoho nepustí, dokud lesní lidé "
         "nemají kouzla, která se umí rozhodnout. Pomoz jim a pak se postav Dvouhlavému Vlkovi na severovýchodní mýtině.",
         "The map from the first hatch puts shaft number 2 in the Forest of Conditions. Ranger Vela lets nobody through until the forest folk "
         "have spells that can make up their minds. Help them, then face the Two-headed Wolf in the north-eastern clearing."))
    c.main("r2_boss", ("Dvě hlavy, dvě nálady", "Two Heads, Two Moods"),
        ("Dvouhlavý Vlk hlídá cestu k hlubině a každá jeho hlava kouzlí podle jiné podmínky. Rozbij mu kouzla klávesou F. Prohoď „a zároveň“ "
         "s „nebo“, smaž zápor, nebo oprav větvení, které vybírá podle hodnoty. Rozbité kouzlo vlka omráčí a to je chvíle pro tebe.",
         "The Two-headed Wolf guards the way down, and each head casts by a different condition. Break the spells with F. Swap an \"and\" "
         "for an \"or\", strike out a \"not\", or mend the branch that picks by value. A broken spell stuns the wolf, and that is your moment."))

    c.chain(2, OLOVNICE, ("Já všechno měřím dvakrát. Napodruhé to bývá o trochu jinak.", "I measure everything twice. It tends to come out a bit different the second time."), [
        scout(("Pařez, nebo ne", "Stump or No Stump"),
            ("Mapa říká, že šachta 2 je přesně tady v lese. Měřil jsem to dvakrát a pokaždé mi to vyšlo o jeden pařez jinak. "
             "Prohlédni ten starší pařez a podívej se mu pod kořeny.",
             "The map says shaft 2 is right here in the forest. I measured twice and came out one tree stump apart each time. "
             "Take a look at the older stump and peer under its roots."),
            ("Mosazný štítek se správným číslem! Takže pařez byl správně a chyba byla moje. To si do sešitu zapíšu jen jednou.",
             "A brass plate with the right number! So the stump was correct and the mistake was mine. That goes into my notebook only once."),
            object="event_stump", prompt=("Nahlédnout pod kořeny", "Peer under the roots"),
            found=("Pod kořeny je mosazný štítek: ŠACHTA 2. Vedle něj vede do tmy úzký průlez.",
                   "Under the roots sits a brass plate: SHAFT 2. A narrow crawlway leads down into the dark beside it."),
            goal=("Starý pařez", "The old stump")),
        repair(("Smrk přes průlez", "A Spruce across the Crawlway"),
            ("Vichřice položila smrk rovnou přes vchod do šachty. Toník ho chtěl odtáhnout kouzlem, které má zabrat jen za sucha a zároveň "
             "na dvou lanech. Jenže tahá i v největším lijáku. Oprav mu ho.",
             "A gale has laid a spruce right across the shaft entrance. Tony tried to haul it off with a spell that should only pull when it is dry "
             "and on two ropes. Yet it hauls away even in a downpour. Fix it for him."),
            by=TONIK, obstacle="log", prompt=("Opravit Toníkovo tažné kouzlo", "Fix Tony's hauling spell"),
            own=task(("Kmen se smí táhnout jen tehdy, když je sucho (sucho je 1) a zároveň drží aspoň dvě lana. Vrať 1, když se smí táhnout, jinak 0.",
                      "The trunk may only be hauled when it is dry (dry is 1) and at least two ropes hold it. Return 1 if it may be hauled, otherwise 0."),
                entry="tahni",
                starter="int tahni(int sucho, int lana) {\n    return sucho || lana >= 2;\n}\n",
                solution="int tahni(int sucho, int lana) {\n    return sucho && lana >= 2;\n}\n",
                tests=[{"args": [1, 2], "expect": 1, "visible": True}, {"args": [0, 3], "expect": 0, "visible": True},
                       {"args": [1, 1], "expect": 0, "visible": False}, {"args": [0, 0], "expect": 0, "visible": False}])),
        defend(("Dvakrát měř, jednou braň", "Measure Twice, Guard Once"),
            ("Dole je lůžko na paměťový kámen a musím ho přeměřit. Dvakrát. Vlci to bohužel berou jako pozvání k večeři. "
             "Probuď u vchodu runový kámen a drž je ode mě, dokud to nedopočítám.",
             "There is a bed for a memory stone down there and I have to measure it. Twice. Unfortunately the wolves take that as an invitation to supper. "
             "Wake the rune stone at the entrance and keep them off me until I finish counting."),
            ("Obě měření souhlasí a to se mi stává málokdy. Kámen někdo vyjmul a nepoškrábal ani šroubek. Zloděj by to rozbil, tohle udělal někdo, kdo tomu rozumí.",
             "Both measurements agree, which hardly ever happens to me. Someone lifted the stone out without scratching a single screw. A thief would have smashed it. Whoever did this knows the machine."),
            object="rune_stone_2", prompt=("Probudit kámen a bránit vchod", "Wake the stone and guard the entrance"),
            waves=[("wolf", 2), ("wolf", 3)],
            found=("Lůžko je prázdné. Vedle otisku po kameni někdo udělal křídou jednu čárku.",
                   "The bed is empty. Beside the print left by the stone, someone has chalked a single stroke."),
            goal=("Vchod do šachty 2", "Entrance to shaft 2")),
    ], guild=True)

    c.chain(2, person("Dřevorubec Bohouš", "Barney the Woodcutter", "npc_villager"),
        ("Tenhle pařez má osmdesát tři let a dneska už třikrát zadrnčel.", "This stump is eighty-three years old and it has hummed three times today."), [
        repair(("Polena napříč cestou", "Logs across the Track"),
            ("Při tom posledním zachvění se mi vůz s poleny svezl přes cestu. Švagr na něj poslal kouzlo, to jen zablikalo a on od té doby tvrdí, "
             "že za to může vůz. Podívej se mu na to.",
             "That last shiver slid my cartload of logs right across the road. My brother-in-law cast a spell at it, it merely flickered, and he has "
             "been blaming the cart ever since. Have a look for him."),
            by=person("Švagr Pepa", "Pete the Brother-in-law", "npc_villager"), obstacle="cart",
            prompt=("Opravit Pepovo kouzlo", "Fix Pete's spell")),
        hunt(("Vlci kolem volů", "Wolves around the Oxen"),
            ("Od té doby, co se země chvěje, chodí vlci čím dál blíž k lidem. Dva mi včera obcházeli voly a ta třetí je velká jako vrata od stodoly. "
             "Zažeň je, ať můžu zapřáhnout.",
             "Ever since the ground began to shake, the wolves come closer and closer. Two circled my oxen yesterday and the third is as big as a barn door. "
             "Drive them off so I can yoke up."),
            ("Voli se přestali třást a já taky. Jen ten pařez drnčí dál. S tím si ale vlci nepohrají.",
             "The oxen have stopped trembling and so have I. The stump still hums, mind you. Wolves have nothing to do with that."),
            enemy="wolf", count=3, champion=("Stará Šedivka", "Old Greyback"), strength=1.8, goal=("Vlčí stopy", "Wolf tracks")),
    ])

    c.chain(2, person("Včelařka Dorota", "Dorothy the Beekeeper", "npc_ada"),
        ("Včelám už jsem řekla, že tu jsi, takže se neboj.", "I have already told the bees you are here, so fear not."), [
        gather(("Převrácené kláty", "Toppled Log Hives"),
            ("Úly mám ve vydlabaných kládách a to věčné třesení je poshazovalo mezi stromy. Posbírej mi je, ať je "
             "večer postavím na místo. A choď pomalu, včely nemají rády spěch.",
             "My hives are hollowed-out logs, and all that shaking tipped them over among the trees. Gather them up "
             "so I can set them right this evening. Walk slowly. Bees don't like a fuss."),
            ("Všechny jsou u mě. Včely bzučí, že to nebyl vítr, že se hýbala zem. Ony to poznají dřív než já.",
             "I have them all. The bees buzz that it was no wind, the ground itself moved. They always know before I do."),
            object="log", prompt=("Zvednout klát", "Pick up the log hive"), count=4, goal=("Převrácené úly",
                                                                                            "Overturned hives")),
        riddle(("Co řeknou včely", "What the Bees Will Say"),
            ("Na každý úl píšu, co se z něj bude brát. Napsala jsem na to i krátký program, jenže na mě z něj "
             "vykouklo víc, než jsem čekala. Podíváš se?",
             "I mark each hive with what we're taking from it. I wrote a little program for the labels, but it's "
             "giving me more than I expected. Will you have a look?"),
            by=person("Včelařka Dorota", "Dorothy the Beekeeper", "npc_ada"),
            question=("Máme dva úly. Co program vypíše?", "We have two hives. What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int uly = 2;
    switch (uly) {
        case 2: printf("med ");
        case 1: printf("vosk"); break;
        default: printf("nic");
    }
}
""",
            answers=["med vosk", "med", "vosk", "med vosknic"],
            hint=("Najdi větev, která nekončí slovem break, a sleduj, kam program pokračuje.",
                  "Find the branch that does not end with break and follow where the program goes next."),
            why=("Bez break program propadne do další větve, takže vypíše med i vosk a zastaví se až tam.",
                 "Without break the program falls through into the next branch, so it prints med and vosk and only then stops."),
            thanks=("Takže med i vosk! Včely budou nadšené, že jim zbude svíčka.", "Both honey and wax! The bees will be thrilled there is a candle in it.")),
    ])

    c.chain(2, person("Houbař Prokop", "Proko the Mushroom Picker", "npc_monk"),
        ("Před každým hřibem smekám. Ten tenhle týden smekl dřív než já.", "I doff my hat to every boletus. This week one doffed before I did."), [
        scout(("Hřiby jako podle pravítka", "Mushrooms in a Straight Line"),
            ("Přes noc mi vyrostly hřiby v dokonale rovné řadě. Takhle hřiby nerostou, to dělá něco pod nimi. "
             "Ta řada končí u starého kamene a tam já sám nepůjdu.",
             "Overnight the ceps came up in a perfectly straight row. Mushrooms do not grow like that, something underneath is doing it. "
             "The row ends at an old stone and I am not going there by myself."),
            ("Ťuká to tam? Pane jo. Tak to ty hřiby radši nenasmažím, dokud se to nevysvětlí.",
             "It taps down there? Good grief. I shall not fry those mushrooms until somebody explains it."),
            object="rune_stone_1", prompt=("Přiložit ucho ke kameni", "Put an ear to the stone"),
            found=("Kámen je teplý a v zemi pod ním něco pravidelně ťuká. Houby rostou přesně nad tím ťukáním.",
                   "The stone is warm and something taps steadily beneath it. The mushrooms grow exactly along the tapping."),
            goal=("Konec řady hřibů", "The end of the mushroom row")),
        cache(("Zimní zásoby v truhle", "Winter Stores in a Chest"),
            ("Sušené houby na zimu jsem si schoval do truhly a teď u ní leží slizové jako na pikniku. Zámek navíc po otřesu přeskočil. "
             "Odežeň je a truhlu otevři, ať mi nesežerou celou zimu.",
             "I put my dried mushrooms for winter in a chest, and now slimes lounge beside it as if at a picnic. The quake has slipped the lock too. "
             "Chase them off and open it before they eat my whole winter."),
            ("Všechny suché a voní! Za to ti prozradím tajemství houbařů: nikdy neber muchomůrku, která ti mává.",
             "All dry and fragrant! In return, the secret of every picker: never take a toadstool that waves at you."),
            enemy="slime_blue", guards=2, goal=("Prokopova truhla", "Proko's chest")),
    ])

    c.chain(2, person("Podomní kupec Šimon", "Simon the Pedlar", "npc_merchant"),
        ("Klobouk cinká, takže obchod jde.", "My hat jingles, so business is fine."), [
        trial(("Koho runa pustí", "Whom the Rune Lets Pass"),
            ("Chodím tudy s rancem a na stezce stojí strážná runa. Od otřesu zastaví i mě a vlka by nejspíš pustila s úklonou. "
             "Seřiď ji, ať zastaví zvíře na čtyřech nohách bez obojku. Lidi a hajné psy s obojkem musí pustit dál.",
             "I walk this trail with my pack, past a warding rune. Since the quake it stops even me, and it would likely bow a wolf through. "
             "Tune it so it halts a four-legged beast with no collar. People, and the gamekeepers' dogs with collars, must pass."),
            prompt=("Seřídit strážnou runu", "Tune the warding rune"),
            own=task(("Vrať 1 (zastavit), když má příchozí čtyři nohy a nemá obojek (obojek je 0). Jinak vrať 0 a nech ho projít.",
                      "Return 1 (stop) when the newcomer has four legs and no collar (collar is 0). Otherwise return 0 and let it pass."),
                entry="zastavit",
                starter="int zastavit(int nohy, int obojek) {\n    return nohy == 4 || obojek == 0;\n}\n",
                solution="int zastavit(int nohy, int obojek) {\n    return nohy == 4 && obojek == 0;\n}\n",
                tests=[{"args": [4, 0], "expect": 1, "visible": True}, {"args": [2, 0], "expect": 0, "visible": True},
                       {"args": [4, 1], "expect": 0, "visible": False}, {"args": [2, 1], "expect": 0, "visible": False}])),
        delivery(("Sůl pro hajnou", "Salt for the Gamekeeper"),
            ("Hajné jsem slíbil pytlík soli, jenže ona chodí po lese a mě nohy nesou k městečku. Dones jí ho ty. A nedrž ho dnem vzhůru, je plný.",
             "I promised the gamekeeper a bag of salt, but she roams the woods and my feet are bound for town. Take it to her. And do not hold it upside down, it is full."),
            to=ZUZANA, prompt=("Předat sůl", "Hand over the salt"),
            found=("Zuzana: Sůl! A dokonce plný pytlík. Šimonovi se to stává málokdy, mívá díru v kapse.",
                   "Susan: Salt! And a full bag, no less. That rarely happens with Simon, he usually has a hole in his pocket.")),
    ])

    c.chain(2, ZUZANA, ("Na opasku mám dneska sedm uzlů a je teprve poledne.", "I have tied seven knots in my belt today and it is only noon."), [
        cache(("Pytlácká truhla", "The Poacher's Chest"),
            ("Na kraji mýtiny stojí truhla plná pytláckých ok a hlídají ji lapkové, kteří zřejmě čekají na tmu. "
             "Vyžeň je a otevři zámek, ať ta oka spálím.",
             "A chest full of poachers' snares sits at the edge of the clearing, and bandits guard it, waiting for dusk I expect. "
             "Run them off and open the lock so I can burn those snares."),
            ("Osmnáct ok. Dnes v noci nebude v lese kulhat žádný zajíc. Ten lístek si ale nechám, nelíbí se mi.",
             "Eighteen snares. No hare will limp in my woods tonight. I am keeping that note, though, I do not like it."),
            enemy="bandit", guards=2,
            found=("Mezi oky leží lístek: „Na kameny v šachtě nesahejte, ty jsou naše. Dluh počká.“",
                   "Among the snares lies a note: \"Hands off the stones in the shaft, those are ours. The debt can wait.\""),
            goal=("Truhla s oky", "The chest of snares")),
        hunt(("Smečka nad vodou", "The Pack above the Water"),
            ("V lese nad vodou se sešla celá smečka a na opasku mi na ni nezbývají uzly. Rozežeň ji, ať se zase "
             "dostanu na obchůzku.",
             "A whole pack has gathered in the woods above the water, and I've no room left for knots on my belt. "
             "Drive them off so I can get back to my rounds."),
            ("Les je zase průchozí. Uvážu si jeden velký uzel za celou smečku, ať na ni nezapomenu.",
             "I can get through the woods again. I'll tie one big knot for the whole pack so I remember it."),
            enemy="wolf", count=4, champion=("Bezocasý", "Stumptail"), strength=2.0, goal=("Vlci v lese u vody",
                                                                                            "Wolves in the woods by the water")),
    ])
