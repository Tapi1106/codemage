"""Bratrstvo Hlubiny, oblast 8: stroj krade sám sobě, co se nevrátí, začne v něm chybět (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

CTRNACTKA = person("Čtrnáctka", "Fourteen", "npc_knight")
OLOVNICE = person("Zeměměřič Olovnice", "Surveyor Plumbline", "npc_teacher")
LIBUSE = person("Zaklínačka Libuše", "Libby the Enchantress", "npc_ada")


def fill(c):
    c.main("r8_main", ("Štítek bez čísla", "The Plate without a Number"),
        ("Šachta číslo 8 leží pod Věží a Čtrnáctka hlásí, že její štítek zapomněl, jaké má číslo. Arcimág Tobiáš učí obecná kouzla, "
         "která poslouží na cokoli, a ta se Bratrstvu budou hodit. Pomoz učencům z Věže a pak vystoupej za Generickým Mágem.",
         "Shaft number 8 lies beneath the Tower, and Fourteen reports that its plate has forgotten which number it bears. Archmage Tobias teaches "
         "general spells that serve for anything, and the Brotherhood will need them. Help the scholars of the Tower, then climb to the Generic Mage."))
    c.main("r8_boss", ("Kouzlo na cokoli", "A Spell for Anything"),
        ("Generický Mág sídlí na vrcholu. Klávesou F uprav jeho kouzlo. Přesměruj ukazatel z funkce zesil na potlac, "
         "zvol nulový prvek v poli run nebo zmenši číslo předané funkci zdvoj.",
         "The Generic Mage lives at the top. Press F to edit his spell. Point to potlac instead of zesil, select the "
         "zero element in the rune array or pass a smaller number to zdvoj."))

    c.chain(8, CTRNACTKA, ("DOTAZ: kolik je jedna a jedna? Jednu jsem ráno ztratila.", "QUERY: what is one and one? I lost a one this morning."), [
        scout(("Prázdný štítek", "The Blank Plate"),
            ("ROZKAZ: obhlédni štítek šachty 8. Zapomněla jsem, co na něm mělo být, a to je špatně. DOTAZ: podíváš se za mě?",
             "ORDER: survey the plate of shaft 8. I have forgotten what it ought to say, and that is wrong. QUERY: will you look for me?"),
            ("Číslo tam není? Když se kámen nevrátí, stroj si vezme náhradu sám ze sebe. Z toho štítku. ZÁVĚR: stroj krade sám sobě.",
             "The number is gone? When a stone is not returned, the machine takes a replacement out of itself. Out of that plate. CONCLUSION: the machine is stealing from itself."),
            object="rune_stone_2", prompt=("Prohlédnout štítek", "Examine the plate"),
            found=("Na štítku je jen hladký kov. Kde bylo číslo, zůstal mělký otisk a nic víc.",
                   "The plate is smooth metal. Where the number was, only a shallow hollow remains."),
            goal=("Štítek šachty 8", "The plate of shaft 8")),
        repair(("Balvan na přístupu", "A Boulder on the Approach"),
            ("Přístup ke kameni 8 zavalil balvan a Olovnice na něj poslal kouzlo, které má předat správnou práci správné funkci. Předalo ji té špatné. Najdi chybu.",
             "A boulder has blocked the way to stone 8, and Plumbline sent a spell at it meant to hand the right job to the right function. It gave it to the wrong one. Find the fault."),
            by=OLOVNICE, obstacle="rock_big", prompt=("Opravit Olovnicovo kouzlo", "Fix Plumbline's spell"),
            own=task(("Když je kam větší než nula, má se kámen posunout o daný počet kroků dopředu, jinak o ten počet dozadu. Vrať novou polohu.",
                      "When kam is greater than zero, the stone should move that many steps forward, otherwise that many back. Return the new position."),
                entry="posun",
                starter="int vpred(int poloha, int kroky) { return poloha + kroky; }\nint vzad(int poloha, int kroky) { return poloha - kroky; }\n\nint posun(int poloha, int kroky, int kam) {\n    int (*funkce)(int, int) = vpred;\n    if (kam > 0) funkce = vzad;\n    return funkce(poloha, kroky);\n}\n",
                solution="int vpred(int poloha, int kroky) { return poloha + kroky; }\nint vzad(int poloha, int kroky) { return poloha - kroky; }\n\nint posun(int poloha, int kroky, int kam) {\n    int (*funkce)(int, int) = vzad;\n    if (kam > 0) funkce = vpred;\n    return funkce(poloha, kroky);\n}\n",
                tests=[{"args": [10, 3, 1], "expect": 13, "visible": True}, {"args": [10, 3, -1], "expect": 7, "visible": True},
                       {"args": [5, 2, 0], "expect": 3, "visible": False}, {"args": [0, 0, 1], "expect": 0, "visible": False}])),
        defend(("Jednou to vrátíme", "We Will Return It, Someday"),
            ("Dlužníci jdou pro kámen 8. ROZKAZ: nepustit. Zapal lucernu u kamene a drž je, dokud nezapečetím víko.",
             "The Debtors are coming for stone 8. ORDER: do not let them pass. Light the lantern by the stone and hold them off until I have sealed the lid."),
            ("Zapečetěno. Jeden na útěku volal: „Jednou to vrátíme!“ DOTAZ: co je to „jednou“? Ani stroj neví, kdy to je.",
             "Sealed. One called as he fled: \"We will return it someday!\" QUERY: what is \"someday\"? Not even the machine knows when that is."),
            object="lantern_post", prompt=("Zapálit lucernu a bránit kámen", "Light the lantern and guard the stone"),
            waves=[("bandit", 2), ("golem", 2), ("bandit", 3)],
            found=("Víko drží a kámen zůstává. Na zemi leží provázek se sedmi uzlíky, stejný, jakým se v Bratrstvu "
                   "kdysi značily směny.",
                   "The lid holds and the stone stays put. On the ground lies a string with seven knots, like the "
                   "ones the Brotherhood used to mark its shifts."),
            goal=("Víko kamene 8", "The lid of stone 8")),
    ], guild=True)

    c.chain(8, person("Učeň Slávek", "Sam the Apprentice", "npc_villager"),
        ("Dneska jsem rozbil jen jednu baňku. To je rekord, ale opačný.", "I broke only one flask today. That is a record, the other way round."), [
        delivery(("Omluva mistrovi", "An Apology to the Master"),
            ("Kvůli otřesům se rozbilo sedm baněk a mistr si myslí, že to byla má ruka. Dones mu střepy a lístek s časem otřesu, ať to vidí černé na bílém.",
             "The tremors broke seven flasks and my master thinks it was my hand. Take him the shards with a slip noting the time of the tremor, so he sees it in black and white."),
            to=person("Mistr alchymie Řehoř", "Gregory the Master Alchemist", "npc_elder"), prompt=("Předat střepy", "Hand over the shards"),
            found=("Řehoř: Sedm otřesů, sedm baněk. Čísla sedí. Tak to není Slávek, to je stroj. Toho já vyplísnit neumím.",
                   "Gregory: Seven tremors, seven flasks. The numbers match. So it is not Sam, it is the machine. That I cannot scold.")),
        cache(("Skříňka s náhradními baňkami", "The Spare Flask Box"),
            ("Mistr mi půjčil klíč od bedny s náhradními baňkami a ten klíč jsem vrátil jinam, než jsem měl. Teď u bedny sedí golem z věže. Odtáhni ho a otevři.",
             "My master lent me the key to the chest of spare flasks and I put it back somewhere else. Now a tower golem sits by the chest. Shift it and open up."),
            ("Baňky! A dokonce všechny celé. Do zítřka.",
             "Flasks! All of them whole. Until tomorrow."),
            enemy="golem", guards=1, goal=("Bedna s baňkami", "The flask chest")),
    ])

    c.chain(8, LIBUSE, ("Každému kouzlu šeptám jméno. Aby vědělo, že je moje.", "I whisper each spell its name. So it knows it is mine."), [
        riddle(("Kouzlo na poslání", "A Spell on Loan"),
            ("Mám dvě kouzla a ukazatel, který se rozhoduje, které z nich zavolá. Vsadila jsem se o to s učněm, tak mi poraď.",
             "I have two spells and a pointer that decides which one to call. I have a bet on it with the apprentice, so advise me."),
            by=LIBUSE, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int dvakrat(int x) { return x * 2; }
int plus3(int x) { return x + 3; }
int main(void) {
    int (*kouzlo)(int) = dvakrat;
    printf("%d ", kouzlo(4));
    kouzlo = plus3;
    printf("%d", kouzlo(4));
}
""",
            answers=["8 7", "8 8", "7 7", "7 8"],
            hint=("Ukazatel může mířit na jinou funkci. Sleduj, na kterou míří při každém volání.", "A pointer can aim at another function. Watch which one it aims at on each call."),
            why=("Při prvním volání ukazuje kouzlo na dvakrat, takže čtyřku zdvojnásobí. Po přiřazení ukazuje na "
                 "plus3, která přičte tři.",
                 "At the first call, kouzlo points to dvakrat, which doubles four. After the assignment it points to "
                 "plus3, which adds three."),
            thanks=("Osm a sedm! Vyhrála jsem. Učeň teď tři dny čistí kotlík.", "Eight and seven! I win. The apprentice scrubs the cauldron for three days.")),
        gather(("Runy vysypané u cesty", "Runes Spilled by the Road"),
            ("Otřes mi u cesty vysypal krabičku run. Posbírej je, než si na ně někdo šlápne a omylem se změní v žábu.",
             "A tremor spilled my box of runes by the road. Gather them before someone treads on one and turns "
             "themselves into a frog."),
            ("Pět krystalů zpátky v krabičce. Jeden tiše bzučí. Ten byl ze šachty, tam ho radši vrátím.",
             "Five crystals back in the box. One hums quietly. That one came from the shaft, I had better send it home."),
            object="crystal_1", prompt=("Zvednout runový krystal", "Pick up the rune crystal"), count=5, goal=("Runové krystaly u cesty",
                                                                                                                "Rune crystals by the road")),
    ])

    c.chain(8, person("Kovář golemů Radim", "Roderick the Golemsmith", "npc_smith"),
        ("Každému golemovi uplétám čepici. Bez čepice se stydí.", "I knit every golem a cap. They are shy without one."), [
        repair(("Vůz s hlínou na golemy", "The Cart of Golem Clay"),
            ("Vozík s hlínou na golemy se zasekl na cestě k peci. Pomocník na něj kouzlil a hlína jen zakřupala. Oprav mu to.",
             "The clay for my golems is stuck in a cart on the way to the kiln. My helper cast at it and the clay only crunched. Mend it for him."),
            by=person("Pomocník Ota", "Otto the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Otovo kouzlo", "Fix Otto's spell")),
        hunt(("Golem bez čepice", "The Golem without a Cap"),
            ("Jeden z mých golemů se utrhl a s ním dva kamarádi. Ten hlavní je bez čepice a tváří se, že mě nezná. Zastav je, než rozšlapou zahradu.",
             "One of my golems has broken loose and taken two friends with him. The leader has no cap and pretends not to know me. Stop them before they trample the garden."),
            ("Čepice sedí zpátky na hlavě. Bez ní jsou všichni golemové trochu lapkové.",
             "The cap is back on his head. Without one every golem turns a bit bandit."),
            enemy="golem", count=3, champion=("Holohlavec", "Baldpate"), strength=2.8, goal=("Zahrada s golemy", "The golem garden")),
    ])

    c.chain(8, person("Věštkyně Agáta", "Agatha the Seer", "npc_monk"),
        ("Čtu z čajových lístků. Dneska z nich leze samá díra.", "I read tea leaves. Today they show nothing but holes."), [
        scout(("Díra v čajových lístcích", "A Hole in the Tea Leaves"),
            ("Čajové lístky mi ukazují prázdnou kamennou jámu mezi stromy. Jdi se podívat dovnitř. Když bude prázdná, "
             "přiznám, že mám pravdu.",
             "The tea leaves show me an empty stone pit among the trees. Go and look inside. If it's empty, I'll "
             "admit I was right."),
            ("Prázdná! A na dně tikot. Tak já mám pravdu a stroj problém.",
             "Empty! And a ticking at the bottom. So I am right and the machine is in trouble."),
            object="sarcophagus", prompt=("Nahlédnout do hlubiny", "Peer into the depths"),
            found=("Ve staré kamenné jámě není nic, jen z hloubky se ozývá tikot, který občas vynechá.",
                   "The old stone pit is empty, but from below comes a ticking that now and then skips a beat."),
            goal=("Kamenná jáma v lese", "Stone pit in the woods")),
        cache(("Skříňka s čaji", "The Tea Box"),
            ("Vzácné čaje si schovávám do skříňky. Teď ji obklopili kostlivci a jeden z nich je očividně fajnšmekr. Zažeň je a otevři ji.",
             "I keep my rare teas in a box. Now skeletons have surrounded it, and one is plainly a connoisseur. Chase them off and open it."),
            ("Všechny lístky suché. Ten znalec po sobě nechal jen prázdnou konvici.",
             "Every leaf is dry. The connoisseur left behind only an empty pot."),
            enemy="skeleton", guards=2, goal=("Agátina skříňka", "Agatha's box")),
    ])

    c.chain(8, person("Hvězdář Kvído", "Quentin the Stargazer", "npc_elder"),
        ("Hvězdy počítám na prstech. Od desíti si pomáhám botami.", "I count stars on my fingers. Past ten I enlist my boots."), [
        defend(("Dalekohled mezi stromy", "A Telescope among the Trees"),
            ("Dalekohled jsem schoval do bedny mezi stromy. Golemové po ní jdou, jako by v ní bylo zlato. Zůstaň u "
             "bedny, dokud se pro ni nevrátím.",
             "I put my telescope in a crate among the trees. The golems are after it as though it's full of gold. "
             "Stay with the crate till I come back for it."),
            ("Bednu jsem odnesl a dalekohled je celý. Teď už mi stačí najít místo, odkud uvidím na oblohu.",
             "I've moved the crate and the telescope is intact. Now I just need a spot with a view of the sky."),
            object="crate", prompt=("Hlídat bednu s dalekohledem", "Guard the telescope crate"),
            waves=[("golem", 1), ("golem", 2), ("golem", 2)], goal=("Bedna s dalekohledem",
                                                                    "The telescope crate")),
        repair(("Trám v cestě na vyhlídku", "A Beam on the Lookout Track"),
            ("Na cestě k vyhlídce leží trám a já přes něj dalekohled nepřenesu. Učeň na něj zkusil kouzlo, ale trám "
             "drží. Mrkni na to.",
             "A beam's lying across the lookout track and I can't carry the telescope past it. My apprentice tried a "
             "spell, but the beam held fast. Take a look."),
            by=person("Žák Matěj", "Matt the Pupil", "npc_villager"), obstacle="log", prompt=("Opravit Matějovo kouzlo", "Fix Matt's spell")),
    ])
