"""Bratrstvo Hlubiny, oblast 3: šachta ve Smyčkových horách, kolo bez konce a tři runy (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial

LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")


def fill(c):
    c.main("r3_main", ("Šachta pod vrcholem", "The Shaft below the Summit"),
        ("Šachta číslo 3 je vysoko ve Smyčkových horách a její kolo se točí a točí bez konce. Horský mudrc Orm tě naučí kouzla, "
         "která se opakují. Pomoz horníkovi, pastevkyni, staviteli mostů a strážci průsmyku a pak se postav Lavinovému Golemovi na vrcholu.",
         "Shaft number 3 sits high in the Loop Mountains, and its wheel turns round and round without end. The mountain sage Orm will teach you "
         "spells that repeat. Help the miner, the shepherdess, the bridge builder and the pass guard, then face the Avalanche Golem on the summit."))
    c.main("r3_boss", ("Balvany bez konce", "Boulders without End"),
        ("Lavinový Golem stojí nad šachtou a valí kameny pořád dokola. Rozbij mu kouzlo klávesou F. Buď nedovol, aby cyklus proběhl byť jen jednou, "
         "nebo ho zacykli donekonečna. Nekonečnou smyčku hra zastaví a kouzlo se rozpadne.",
         "The Avalanche Golem stands above the shaft and rolls stones round and round. Break its spell with F. Either stop the loop from running even once, "
         "or make it loop forever. The game halts an endless loop and the spell falls apart."))

    c.chain(3, LUDMILA, ("Kladivko mi řekne o skále víc než mapa.", "My little hammer tells me more about rock than any map."), [
        repair(("Balvan na štole", "A Boulder across the Adit"),
            ("Cesta k šachtě vede starou štolou a přímo na koleji sedí balvan. Ťukla jsem na něj třikrát, neodpověděl. "
             "Toník na něj zkouší kouzlo, které ho má po kouskách odsunout, ale zasekne se. Oprav mu ho.",
             "The way to the shaft runs through an old adit, and a boulder squats right on the rail. I tapped it three times, it did not answer. "
             "Tony is trying a spell that should shove it along bit by bit, but it jams. Mend it for him."),
            by=TONIK, obstacle="rock_big", prompt=("Opravit Toníkovo posouvací kouzlo", "Fix Tony's shoving spell")),
        trial(("Tři runy u šachty", "Three Runes at the Shaft"),
            ("Ke kolu se nedá přiblížit, dokud nehoří tři hlídací runy. Každá chce o jeden pulz víc než ta před ní. "
             "Nastav kouzlo tak, aby je nakrmilo všechny, a já ohlídám, jestli nás nic nesleduje.",
             "Nobody gets near the wheel until three warding runes are lit. Each one wants one pulse more than the last. "
             "Set the spell so it feeds them all, and I will watch that nothing is watching us."),
            prompt=("Seřídit tři runy", "Tune the three runes"),
            own=task(("První runa dostane start pulzů, druhá o jeden víc a třetí o dva víc. Vrať, kolik pulzů spolykají dohromady.",
                      "The first rune gets start pulses, the second one more and the third two more. Return how many pulses they swallow altogether."),
                entry="pulzy",
                starter="int pulzy(int start) {\n    int soucet = 0;\n    for (int i = 1; i < 3; i++) {\n        soucet += start + i;\n    }\n    return soucet;\n}\n",
                solution="int pulzy(int start) {\n    int soucet = 0;\n    for (int i = 0; i < 3; i++) {\n        soucet += start + i;\n    }\n    return soucet;\n}\n",
                tests=[{"args": [1], "expect": 6, "visible": True}, {"args": [4], "expect": 15, "visible": True},
                       {"args": [0], "expect": 3, "visible": False}, {"args": [10], "expect": 33, "visible": False}])),
        scout(("Kolo, které nedojde", "The Wheel That Never Stops"),
            ("Kolo se točí od prvního otřesu a nikdo ho neumí zastavit. Jdi k němu a podívej se, proč nemá zarážku. "
             "Pozor na prsty, netočí se schválně pomalu.",
             "The wheel has been spinning since the first tremor and nobody can stop it. Go and see why it has no stop pin. "
             "Mind your fingers, it is not spinning slowly on purpose."),
            ("Zarážka chybí a lůžko na kámen zase zeje prázdnotou. A křídové čárky jsou dvě. Někdo si vede účet a my jen koukáme.",
             "The stop pin is gone and the stone bed gapes empty again. And the chalk strokes are two now. Somebody is keeping a tally while we merely gawp."),
            object="event_crystal_socket", prompt=("Prohlédnout lůžko u kola", "Inspect the bed by the wheel"),
            found=("Kolík, který měl kolo zastavit, je ulomený. Vedle prázdného lůžka jsou dvě křídové čárky.",
                   "The pin meant to stop the wheel has snapped off. Two chalk strokes mark the empty bed."),
            goal=("Prázdné lůžko", "The empty bed")),
    ], guild=True)

    c.chain(3, person("Pastevec Vašek", "Wat the Shepherd", "npc_villager"),
        ("Ovce počítám nahlas. Kolem čtyřiceti se mi vždycky začne chtít spát.", "I count my sheep out loud. Somewhere around forty I always nod off."), [
        gather(("Zvonky po svahu", "Bells on the Slope"),
            ("Zemí to zatřáslo a ovce se rozběhly tak rychle, že poztrácely zvonky. Posbírej je po svahu, jinak v mlze nepoznám, kde která bloudí.",
             "The ground shook and the sheep bolted so fast they lost their bells. Gather them off the slope, or in fog I will not know who is straying where."),
            ("Pět zvonků! Teď už mi stačí jen najít k nim zbytek ovcí. To bude na dlouho.",
             "Five bells! Now I only need to find the rest of the sheep. That may take a while."),
            object="event_bell", prompt=("Sebrat zvonek", "Pick up the bell"), count=5, goal=("Svah se zvonky", "The bell slope")),
        riddle(("Ovce po desítkách", "Sheep by the Tens"),
            ("Aby mě nepřemohl spánek, nechal jsem počítat cyklus. Jenže teď nevím, jestli mu věřit.",
             "So that sleep would not get me, I let a loop do the counting. Now I am not sure I can trust it."),
            by=person("Pastevec Vašek", "Wat the Shepherd", "npc_villager"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int main(void) {
    int ovce = 40;
    do {
        printf("[%d]", ovce);
        ovce += 10;
    } while (ovce < 40);
}
""",
            answers=["[40]", "[40][50]", "nic", "[50]"],
            hint=("Podívej se, kdy se tenhle cyklus poprvé zeptá na podmínku.", "Look at when this loop first asks its condition."),
            why=("Cyklus do napřed tělo provede a podmínku zkontroluje až potom. Čtyřicítka se tedy vypíše, i když už podmínka neplatí.",
                 "A do loop runs its body first and checks the condition afterwards. So forty is printed even though the condition already fails."),
            thanks=("Takže aspoň jedna čtyřicítka se vždycky vypíše. To mám stejné jako se spánkem.", "So forty always gets said at least once. Same as me and naps.")),
    ])

    c.chain(3, person("Horník Rudla", "Rudd the Miner", "npc_smith"),
        ("Než vlezu do štoly, třikrát si odplivnu. Zatím to vždycky vyšlo.", "I spit three times before entering the adit. So far it has always worked."), [
        repair(("Kláda ve štole", "A Log in the Adit"),
            ("Výdřeva v mé štole povolila a kláda zůstala ležet v průchodu. Kamarád Tonda na ni kouzlil a kláda se jen urazila. "
             "Mrkni se na to, než mi tam zaschne lopata.",
             "A timber prop gave way in my adit and left a log lying across the passage. My mate Tom cast at it and the log merely took offence. "
             "Have a look before my shovel goes stale in there."),
            by=person("Kamarád Tonda", "Tom the Mate", "npc_guard"), obstacle="log", prompt=("Opravit Tondovo kouzlo", "Fix Tom's spell")),
        cache(("Dynamit, nebo sýr", "Dynamite or Cheese"),
            ("Na konci štoly stojí bedna a kolem se motá golem. Buď je v ní dynamit, nebo můj sýr. Obojí tam zraje. "
             "Golema odežeň, bednu otevři a ukaž mi, co jsem tam vlastně schoval.",
             "A chest sits at the end of the adit and a golem is pottering around it. It holds either dynamite or my cheese. Both mature in there. "
             "Drive the golem off, open the chest and show me what I actually hid."),
            ("Sýr! A vedle něj zapomenutá lucerna mého dědy. Tak to odplivování k něčemu je.",
             "Cheese! And beside it my grandad's forgotten lantern. So the spitting does work after all."),
            enemy="golem", guards=1, goal=("Bedna na konci štoly", "The chest at the adit's end")),
    ])

    c.chain(3, person("Mostařka Anežka", "Agnes the Bridge Builder", "npc_ada"),
        ("Na každé prkno si ťuknu. Kdo ťukne podruhé, má podezření.", "I knock on every plank. A second knock means suspicion."), [
        defend(("Most v noci", "The Bridge at Night"),
            ("Skřeti si v noci chodí pro hřebíky z mého mostu a ráno se po něm nedá přejít. Rozsviť louče na mostě a nepusť je k němu, "
             "dokud se nerozední.",
             "Goblins come by night to help themselves to the nails in my bridge, and by morning it cannot be crossed. Light the torches on the bridge "
             "and keep them away until daybreak."),
            ("Hřebíky jsou, kde mají být. A skřet, který utíkal bez bot, se sem jen tak nevrátí.",
             "The nails are where they belong. And the goblin who fled without his boots will not be back soon."),
            object="torch", prompt=("Rozsvítit louče a bránit most", "Light the torches and guard the bridge"),
            waves=[("goblin", 2), ("goblin", 3)], goal=("Most s loučemi", "The torch-lit bridge")),
        delivery(("Prkno pro strážce", "A Plank for the Guard"),
            ("Strážce průsmyku mě prosil o náhradní prkno do stráže. Vybrala jsem mu nejrovnější. Dones mu ho a řekni, ať si na něj nejdřív ťukne.",
             "The pass guard asked me for a spare plank for his post. I have picked him the straightest one. Take it to him and tell him to knock on it first."),
            to=person("Strážce Klement", "Clement the Pass Guard", "npc_guard"), prompt=("Předat prkno", "Hand over the plank"),
            found=("Klement: Ťuk. Ťuk. Zní to poctivě. Řekni Anežce, že tohle prkno nikomu nepřenechám.",
                   "Clement: Knock. Knock. Sounds honest. Tell Agnes I am not lending this plank to anyone.")),
    ])

    c.chain(3, person("Salašnice Běta", "Bett the Cheese Maker", "npc_merchant"),
        ("Sníh poznám po chuti vzduchu. Dneska chutná po železe.", "I can taste snow in the air. Today it tastes of iron."), [
        repair(("Kámen u salaše", "The Stone by the Sheepfold"),
            ("Ze stráně se utrhl kámen a zastavil se přesně na pěšině k salaši. Synovec na něj poslal kouzlo, které ho má odvalit kus po kuse, "
             "jenže se kámen nehne ani o chlup.",
             "A stone broke off the slope and stopped dead on the path to my sheepfold. My nephew sent a spell to roll it away bit by bit, "
             "and it has not budged a hair."),
            by=person("Synovec Ondra", "Andy the Nephew", "npc_villager"), obstacle="rock_big", prompt=("Opravit Ondrovo kouzlo", "Fix Andy's spell")),
        hunt(("Kulhavec u ohrady", "The Limper at the Pen"),
            ("Kolem ohrady chodí vlci a ten jejich vůdce kulhá, ale sýr si odnese rychleji než já. Zažeň je, než přijdou pro jehňata.",
             "Wolves prowl around the pen. Their leader limps, yet still makes off with my cheese faster than I can. Chase them off before they come for the lambs."),
            ("Jehňata jsou v pořádku a sýr taky. Vzduch pořád chutná po železe, to ale vlci neudělali.",
             "The lambs are fine and so is the cheese. The air still tastes of iron, though, and that was never the wolves."),
            enemy="wolf", count=3, champion=("Kulhavec", "The Limper"), strength=2.0, goal=("Ohrada", "The pen")),
    ])

    c.chain(3, person("Zvonař Matěj", "Matthew the Bell-ringer", "npc_monk"),
        ("Zvon nad svahem hlídá laviny. Když mlčí, broukám si, aby nebylo ticho.", "The bell on the slope watches for avalanches. When it is silent I hum, so it is not."), [
        scout(("Lano ke zvonu", "The Bell Rope"),
            ("Zvon dneska zvonil sám, a přitom žádná lavina nepadá. Vyšlap k němu a zkontroluj lano. Jestli ho někdo tahá, chci vědět kdo.",
             "The bell rang by itself today, though no avalanche was falling. Climb up and check the rope. If someone is pulling it, I want to know who."),
            ("Nikdo netáhl, jen se pod ním chvěla skála. Tak hora dýchá čím dál častěji. To zapíšu do kroniky i s časem.",
             "Nobody pulled it, the rock was just trembling below. So the mountain breathes faster and faster. That goes in the chronicle with the hour."),
            object="event_bell", prompt=("Zkontrolovat lano", "Check the rope"),
            found=("Lano visí volně a nikdo na něm není. Zvon se ale třese sám, v pravidelných dávkách.",
                   "The rope hangs loose with nobody on it. The bell shakes on its own, in regular bursts."),
            goal=("Zvon nad svahem", "The bell above the slope")),
        cache(("Skříňka se srdcem zvonu", "The Box with the Clapper"),
            ("Náhradní srdce zvonu mám v okované skříňce u cesty a teď se u ní potloukají kostlivci. Kostmi klapou v rytmu, "
             "což mě znervózňuje. Odežeň je a skříňku otevři.",
             "The spare clapper lives in an iron-bound box by the path, and skeletons are loitering round it. They rattle in time, "
             "which unsettles me. Send them off and open the box."),
            ("Srdce je celé. Kostlivcům nedůvěřuju, ale rytmus měli přesný. Skoro jako to pod námi.",
             "The clapper is whole. I do not trust skeletons, but they kept perfect time. Almost like the thing below us."),
            enemy="skeleton", guards=2, goal=("Okovaná skříňka", "The iron-bound box")),
    ])
