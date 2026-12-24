"""Bratrstvo Hlubiny, oblast 5: zatopená šachta v Bažině Polí a řada lůžek, ve které poslední chybí (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

OLOVNICE = person("Zeměměřič Olovnice", "Surveyor Plumbline", "npc_teacher")
KRYSPIN = person("Převozník Kryšpín", "Crispin the Ferryman", "npc_elder")
OLDRICH = person("Sběrač pijavic Oldřich", "Ulric the Leech Collector", "npc_villager")


def fill(c):
    c.main("r5_main", ("Šachta pod hladinou", "The Shaft below the Waterline"),
        ("Šachta číslo 5 je zatopená uprostřed Bažiny Polí a lůžka v ní stojí v dlouhé řadě. Čarodějnice Runa ví, jak se v bažině pracuje "
         "s celými řadami hodnot. Pomoz lidem z bažiny a pak se postav Hydře, která se usadila v tůni nad šachtou.",
         "Shaft number 5 lies flooded in the middle of the Swamp of Arrays, its stone beds set in one long row. Witch Runa knows how to handle whole "
         "rows of values out here. Help the swamp folk, then face the Hydra that has settled in the pool above the shaft."))
    c.main("r5_boss", ("Hydra nad šachtou", "The Hydra over the Shaft"),
        ("Hydra sedí v tůni nad pátou šachtou a její kouzla útočí celými řadami. Klávesou F uprav kód. Zkrať cyklus, "
         "zkrať text jedovatého dechu nebo zmenši druhou hodnotu v poli úderů. Druhý prvek má index 1.",
         "The Hydra sits in a pool above the fifth shaft and casts with arrays. Press F to edit the code. Shorten the "
         "loop, shorten the text for its poisonous breath or reduce the second number in its array of blows. The "
         "second element has index 1."))

    c.chain(5, OLOVNICE, ("Já počítám od jedničky a stroj od nuly. Jednou se shodneme.", "I count from one and the machine counts from zero. One day we shall agree."), [
        defend(("Světlo pro čerpadlo", "A Light for the Pump"),
            ("Než se dostanu k šachtě, musím vyčerpat vodu. Pumpa dělá kravál a kravál v bažině znamená návštěvy. "
             "Zapal u pumpy louče a drž slizy od ní, dokud nebude dno vidět.",
             "Before I can reach the shaft I have to pump the water out. The pump makes a racket, and a racket in the swamp means visitors. "
             "Light the torches by the pump and hold the slimes off until the bottom shows."),
            ("Dno je vidět! A na něm celá řada lůžek, rovná jako podle pravítka. Tu budu měřit s radostí.",
             "There is the bottom! And along it a whole row of beds, straight as a ruler. Measuring that will be a joy."),
            object="torch", prompt=("Zapálit louče u pumpy", "Light the torches by the pump"),
            waves=[("slime", 2), ("slime_blue", 3)], goal=("Pumpa", "The pump")),
        cache(("Číselník na víku", "The Dial on the Lid"),
            ("U vody jsem si nechal zamčenou skříňku s nářadím. Zámek chce vědět, kolik lůžek v šachtě je prázdných, "
             "a já se dvakrát přepočítal. Spočítej to za mě. První lůžko má číslo nula.",
             "I left my locked toolbox by the water. Its lock asks how many sockets in the shaft are empty, and I've "
             "miscounted twice. Count them for me. The first socket is numbered zero."),
            ("Sedí to! Ještě jsem zapomněl na lůžko číslo nula. Na to se zapomíná nejsnáz.",
             "It fits! I had forgotten bed number nought as well. That is the easiest one to forget."),
            enemy="slime", guards=2, prompt=("Spočítat prázdná lůžka", "Count the empty beds"),
            own=task(("V poli je 1 za každý kámen v lůžku a 0 za prázdné lůžko. Vrať, kolik z prvních n lůžek je prázdných.",
                      "The array holds 1 for each bed with a stone and 0 for an empty one. Return how many of the first n beds are empty."),
                entry="prazdnych",
                starter="int prazdnych(const int luzka[], int n) {\n    int pocet = 0;\n    for (int i = 1; i < n; i++) {\n        if (luzka[i] == 0) pocet++;\n    }\n    return pocet;\n}\n",
                solution="int prazdnych(const int luzka[], int n) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (luzka[i] == 0) pocet++;\n    }\n    return pocet;\n}\n",
                tests=[{"args": [[1, 0, 1, 0], 4], "expect": 2, "visible": True}, {"args": [[0, 1, 1], 3], "expect": 1, "visible": True},
                       {"args": [[0], 1], "expect": 1, "visible": False}, {"args": [[1, 1], 2], "expect": 0, "visible": False}]),
            goal=("Skříňka s nářadím", "The tool box")),
        scout(("Osmé lůžko", "The Eighth Bed"),
            ("Lůžek je osm, čísla nula až sedm, a poslední mi nesedí. Prohlédni ho zblízka. Já se nakláním dost daleko na to, abych do bahna spadl.",
             "There are eight beds, numbered nought to seven, and the last one bothers me. Look at it up close. I am leaning quite far enough to fall in the mud."),
            ("Tři čárky. V lese jedna, v horách dvě, tady tři. Ten, kdo bere, si to poctivě počítá. Jen ne to, že by někdy vracel.",
             "Three strokes. One in the forest, two in the mountains, three here. Whoever takes them keeps honest count. Just never of giving them back."),
            object="rune_stone_0", prompt=("Prohlédnout poslední lůžko", "Examine the last bed"),
            found=("V lůžku číslo sedm chybí kámen. Vedle jsou tři křídové čárky a v bahně stopy, které vedou do rákosí.",
                   "The stone is missing from bed number seven. Beside it are three chalk strokes, and footprints run off into the reeds."),
            goal=("Poslední lůžko", "The last bed")),
    ], guild=True)

    c.chain(5, KRYSPIN, ("Na pramici vezu přesně tolik, kolik spočítám. Ani o komára víc.", "I carry exactly as much as I count on my punt. Not one gnat more."), [
        delivery(("Zpráva přes bažinu", "A Message across the Swamp"),
            ("Sběrač pijavic mi poslal účet a jedna položka mi nesedí. Dones mu moje poznámky, ať si to přepočítá. Na "
             "moje počty stejně nikdy nedá.",
             "The leech gatherer sent me a bill and one line looks wrong. Take him my notes so he can check the "
             "figures. He never takes my word for it anyway."),
            to=OLDRICH, prompt=("Předat poznámky", "Hand over the notes"),
            found=("Oldřich: Tady píše devět, ale pět a pět je deset. Jedna pijavice mu utekla z účtu. Pošlu mu nový.",
                   "Ulric: He's put nine here, but five and five make ten. One leech slipped out of his reckoning. "
                   "I'll send a new bill.")),
        repair(("Kláda na blátivé cestě", "A Log on the Muddy Track"),
            ("Po posledním zachvění zůstala přes blátivou cestu kláda. S pytli ji nepřelezu. Lída na ni zkusila "
             "kouzlo a kláda se ani nehnula.",
             "After the last tremor, a log ended up across the muddy track. I can't climb over it with sacks. Lydia "
             "tried a spell and it didn't move."),
            by=person("Sestřenice Lída", "Cousin Lydia", "npc_ada"), obstacle="log", prompt=("Opravit Lídino kouzlo", "Fix Lydia's spell")),
    ])

    c.chain(5, person("Rybářka Stázka", "Stacey the Fisher", "npc_merchant"),
        ("Každou rybu si pojmenuju. Potom mi ji je líto a pouštím ji.", "I name every fish I catch. Then I feel sorry for it and let it go."), [
        gather(("Smotky u mělčiny", "Coils by the Shallows"),
            ("Vlna mi strhla síť a na břehu po ní zbyly smotky lana. Posbírej je, ať ji mám čím přivázat, až ji "
             "vytáhnu.",
             "A wave tore my net loose, leaving coils of rope along the bank. Gather them so I've something to tie it "
             "with when I pull it out."),
            ("Čtyři smotky. Teď vytáhnu síť a kapr Vojtěch mi může zase klidně uplavat.",
             "Four coils. Now I can haul in the net and let Adalbert the carp swim away again."),
            object="find_rope", prompt=("Sebrat smotek lana", "Pick up a coil of rope"), count=4, goal=("Smotky lana u vody",
                                                                                                                     "Coils of rope by the water")),
        hunt(("Bahňák u tůně", "The Mudlump by the Pool"),
            ("V mělčině se válí slizi a ten největší už spolkl dvě moje vrše. Zbav mě jich, než spolkne i loďku.",
             "Slimes are wallowing in the shallows and the biggest has already swallowed two of my fish traps. Deal with them before it swallows my boat too."),
            ("Vrše jsou zpátky, jen trochu ulepené. Teď si musím pojmenovat i je.",
             "I have my traps back, only a bit sticky. Now I shall have to name them as well."),
            enemy="slime", count=3, champion=("Bahňák", "Mudlump"), strength=2.3, goal=("Mělčina", "The shallows")),
    ])

    c.chain(5, OLDRICH, ("Když počítám pijavice, hvízdám. Jinak se zapomenu na nule.", "I whistle while I count leeches. Otherwise I forget I am at nought."), [
        riddle(("Uříznuté slovo", "The Chopped Word"),
            ("Na sklenici mám napsané, co v ní plave. Zkoušel jsem tam dát kratší jméno a od té doby se s ním hádám.",
             "I write on each jar what swims in it. I tried shortening a name and have been arguing with it ever since."),
            by=OLDRICH, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
#include <string.h>
int main(void) {
    char slovo[] = "hydra";
    slovo[3] = '\\0';
    printf("%d %s", (int)strlen(slovo), slovo);
}
""",
            answers=["3 hyd", "5 hydra", "4 hydr", "5 hyd"],
            hint=("Kde v C končí text? Najdi místo, kam program zapsal speciální znak.", "Where does a text end in C? Find where the program wrote the special character."),
            why=("Text v C končí u prvního znaku s nulou. Ta leží na indexu 3, takže zbývají tři písmena a zbytek se ignoruje.",
                 "A C string ends at the first zero character. It sits at index 3, so three letters remain and the rest is ignored."),
            thanks=("Takže na sklenici je jenom hyd. To vysvětluje, proč se ten hadík tváří uraženě.",
                    "So the jar only says hyd. That explains why the creature inside looks offended.")),
        scout(("Stopy v rákosí", "Prints in the Reeds"),
            ("Když jsem minule hvízdal, něco mi odpovědělo z rákosí. Podívej se, co tam po sobě nechalo, já už mám plné ruce sklenic.",
             "Last time I whistled, something whistled back from the reeds. Go and see what it left behind, my hands are full of jars."),
            ("Podrážka se záplatou? Ten, kdo tam chodí, šetří. A chodí tam pravidelně.",
             "A patched sole? Whoever comes here makes things last. And they come here a lot."),
            object="event_stump", prompt=("Prohlédnout pařez v rákosí", "Search the stump in the reeds"),
            found=("Na pařezu sedí hromádka pláten a kolem jsou hluboké stopy se záplatovanou podrážkou. Vedou od šachty a zpátky.",
                   "A pile of sacking lies on a stump, and deep prints with patched soles surround it. They lead from the shaft and back again."),
            goal=("Pařez v rákosí", "The stump in the reeds")),
    ])

    c.chain(5, person("Učednice Amálka", "Amelia the Apprentice", "npc_teacher"),
        ("Na kůly v molu vážu mašličky, ať je vidět, že je někdo má rád.", "I tie ribbons on the mooring posts, so someone can see they are loved."), [
        repair(("Balvan cestou pro lektvar", "A Boulder on the Potion Run"),
            ("Runa mě poslala pro lektvar a cestu mi mezitím zatarasil balvan. Zkusila jsem na něj kouzlo z učebnice. "
             "Ukaž mi, kde jsem se spletla, ať Runa nečeká do večera.",
             "Runa sent me for a potion and a boulder fell across the way. I tried a spell from my textbook. Show me "
             "where I went wrong so Runa isn't waiting all evening."),
            by=person("Učednice Amálka", "Amelia the Apprentice", "npc_teacher"), obstacle="rock_big", prompt=("Opravit Amálčino kouzlo", "Fix Amelia's spell")),
        cache(("Truhla pod mašličkami", "The Chest under the Ribbons"),
            ("U vody leží truhla, kterou si Runa šetří na deštivé dny. Hlídají ji kostry, co do bažiny vůbec nepatří. "
             "Zažeň je a otevři ji, ať zjistíme, jestli do ní nenateklo.",
             "Runa keeps that chest by the water for rainy days. Skeletons are standing guard as though they belong "
             "in the marsh. Drive them off and open it to see if water got in."),
            ("Suchá! Jen uvnitř chybí jedna svíčka. Runa si ji jistě vzala sama. Snad.",
             "Dry! Only one candle is missing. Runa surely took it herself. I hope."),
            enemy="skeleton", guards=2, goal=("Truhla u vody", "Chest by the water")),
    ])

    c.chain(5, person("Hrázný Jarmil", "Jarvis the Dyke Warden", "npc_guard"),
        ("Každou hodinu píchnu do vody rákosku. Dneska stoupá, a to není déšť.", "Every hour I stick a reed in the water. Today it rises, and it is not the rain."), [
        defend(("Poplach u hráze", "Alarm at the Bank"),
            ("Voda stoupla a brouci začali hrabat do břehu. Zazvoň na výstrahu a drž je od něj, dokud díry nevycpu "
             "jílem.",
             "The water rose and beetles started burrowing into the bank. Ring the warning bell and keep them off it "
             "while I pack the holes with clay."),
            ("Díry drží. Voda už se jimi netlačí a brouci si našli měkčí práci jinde.",
             "The clay's holding. The water has stopped seeping through, and the beetles have found softer work "
             "elsewhere."),
            object="event_bell", prompt=("Zazvonit na výstrahu u břehu", "Ring the warning bell by the bank"),
            waves=[("bug", 3), ("bug", 4)], goal=("Výstražný zvonec u vody", "Warning bell by the water")),
        repair(("Náklad jílu v bahně", "A Load of Clay in the Mud"),
            ("Vůz s jílem se zabořil přesně tam, kde ho potřebuju. Vozka na něj použil kouzlo a vůz se zabořil ještě o kousek hlouběji. Oprav ho, ať vyjede.",
             "The clay cart sank exactly where I need it. The carter used a spell and the cart sank a little deeper. Mend it so it drives out."),
            by=person("Vozka Honza", "Jack the Carter", "npc_villager"), obstacle="cart", prompt=("Opravit Honzovo kouzlo", "Fix Jack's spell")),
    ])
