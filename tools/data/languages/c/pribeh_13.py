"""Bratrstvo Hlubiny, oblast 13: Toník se v noci ztratí, Vilma Dlužná se prozradí a Bratrstvo si vzpomene na Vojtu (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
VILMA = person("Vilma Dlužná", "Wilma Owing", "npc_messenger")
VLASTA = person("Klenotnice Vlasta", "Vera the Jeweller", "npc_merchant")


def fill(c):
    c.main("r13_main", ("Kovárna, která si pamatuje", "The Forge that Remembers"),
        ("Šachta číslo 13 leží pod Kovárnou Paměti, kde se nic neztrácí a nic se nekove dvakrát. Mistr kovář Brok učí, jak si paměť vypůjčit a jak ji beze zbytku vrátit. "
         "Právě tady se Dlužníci nemají kam schovat, protože Kovárna si pamatuje každého, kdo něco odnesl.",
         "Shaft number 13 lies under the Memory Forge, where nothing is lost and nothing is forged twice. Master smith Brok teaches how to borrow memory "
         "and give every scrap of it back. Here the Debtors have nowhere to hide, for the Forge remembers everyone who ever carried something off."))

    c.chain(13, LUDMILA, ("Ťuk. Ťuk. Když kladívko mlčí, je zle.", "Knock. Knock. When the hammer goes quiet, things are bad."), [
        scout(("Prázdný slamník", "The Empty Pallet"),
            ("Toník se šel v noci dívat na šachtu sám a ráno jeho slamník zůstal prázdný. Jdi k šachtě 13 a hledej, co po sobě nechal. Mně by se třásly ruce.",
             "Tony went to look at the shaft alone last night, and this morning his pallet was empty. Go to shaft 13 and see what he left behind. My hands would shake too much."),
            ("Stopy vedou nahoru, ne dolů. A Toník mezitím dorazil na snídani, prý ho vytáhla ženská v záplatovaných botách. Ta zná naše šachty líp než já.",
             "The tracks go up, not down. And Tony has since turned up for breakfast, saying a woman in patched boots pulled him out. She knows our shafts better than I do."),
            object="event_stump", prompt=("Prohledat okraj šachty", "Search the rim of the shaft"),
            found=("V prachu leží Toníkova přilba a vedle stopy záplatovaných bot. Vedou od šachty nahoru a ven.",
                   "Tony's helmet lies in the dust beside prints with patched soles. They lead from the shaft upwards and out."),
            goal=("Okraj šachty 13", "The rim of shaft 13")),
        cache(("Kovová schránka v popelu", "A Metal Box in the Ash"),
            ("V popelu pod kovadlinou je schránka Dlužníků a zámek na ní počítá z vypůjčené paměti. Vrátí se to, jen když po sobě kouzlo uklidí. Zažeň stráže a otevři ji.",
             "In the ash under the anvil lies the Debtors' box, and its lock counts in borrowed memory. It opens only if the spell cleans up after itself. Drive off the guards and open it."),
            ("Uvnitř list papíru, na každém řádku jméno jednoho kamene. A na konci ruční písmo, které znám od dětství. Vilmino.",
             "Inside is a sheet with one stone named on every line. And at the end a hand I have known since childhood. Wilma's."),
            enemy="golem", guards=2, prompt=("Uklidit po kouzle a otevřít", "Clean up after the spell and open it"),
            own=task(("Kouzlo sečte čísla od 1 do n ve vypůjčeném poli z haldy. Musí vrátit správný součet a všechnu vypůjčenou paměť zase vrátit.",
                      "The spell adds the numbers 1 to n in an array borrowed from the heap. It must return the right sum and give all the borrowed memory back."),
                entry="soucet_do",
                starter="#include <stdlib.h>\n\nint soucet_do(int n) {\n    int *cisla = malloc(n * sizeof(int));\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        cisla[i] = i + 1;\n        soucet += cisla[i];\n    }\n    return soucet;\n}\n",
                solution="#include <stdlib.h>\n\nint soucet_do(int n) {\n    int *cisla = malloc(n * sizeof(int));\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        cisla[i] = i + 1;\n        soucet += cisla[i];\n    }\n    free(cisla);\n    return soucet;\n}\n",
                tests=[{"args": [3], "expect": 6, "visible": True}, {"args": [5], "expect": 15, "visible": True},
                       {"args": [1], "expect": 1, "visible": False}, {"args": [10], "expect": 55, "visible": False}]),
            found=("Ve schránce je seznam kamenů a u každého datum. Na konci stojí: „Vrátím, až ho uslyším. Vilma.“",
                   "The box holds a list of stones with a date by each. At the end it says: \"I shall give them back once I hear him. Wilma.\""),
            goal=("Schránka pod kovadlinou", "The box under the anvil")),
        delivery(("Vojtova přilba", "Voyta's Helmet"),
            ("Vojta byl Vilmin bratr a šachta si ho vzala. Jeho přilbu jsem celé roky schovávala, protože jsem nevěděla, jak s ní za Vilmou přijít. Dones ji Vilmě. Já zatím nemůžu.",
             "Voyta was Wilma's brother, and a shaft took him. I kept his helmet all these years because I did not know how to give it to her. Take it to Wilma. I cannot yet."),
            to=VILMA, prompt=("Předat přilbu", "Hand over the helmet"),
            found=("Vilma dlouho drží přilbu v dlaních. „Půjčovala jsem si kameny, protože v jednom z nich by mohl být jeho hlas,“ řekne. „Řekni Ludmile, že přijdu. Ne dnes.“",
                   "Wilma holds the helmet in her hands for a long time. \"I borrowed stones because his voice might be in one of them,\" she says. \"Tell Ludmila I will come. Not today.\"")),
    ], guild=True)

    c.chain(13, person("Tavič Zbyšek", "Zeb the Smelter", "npc_smith"),
        ("Tavím jen to, co si nikdo nenárokuje. Nenárokovaného je málo.", "I melt only what nobody claims. Very little is unclaimed."), [
        repair(("Vůz s rudou", "The Ore Cart"),
            ("Vůz s rudou se mi zasekl před pecí. Pomocník na něj zakouzlil a z kouzla nezbylo nic, ani ten vůz se nepohnul. Oprav mu ho.",
             "My ore cart is stuck in front of the furnace. My helper cast at it, nothing was left of the spell and nothing moved of the cart. Mend it for him."),
            by=person("Pomocník Libor", "Libor the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Liborovo kouzlo", "Fix Libor's spell")),
        hunt(("Golem, který zapomněl", "The Golem that Forgot"),
            ("Golem se odtrhl od výhně a s ním dva mladší. Ten starý neví, komu patří, a tak bere všechno. Zastav je, než odnesou kovadlinu.",
             "A golem has broken away from the hearth with two younger ones. The old one forgets whom it belongs to, so it takes everything. Stop them before they carry off the anvil."),
            ("Kovadlina stojí a golem spí v koutě. Až se probudí, řeknu mu, že je náš. Zase.",
             "The anvil stands and the golem sleeps in the corner. When it wakes I shall tell it that it is ours. Again."),
            enemy="golem", count=3, champion=("Starý Zapomínač", "Old Forgetter"), strength=3.4, goal=("Golemové u výhně", "Golems by the hearth")),
    ])

    c.chain(13, VLASTA, ("Každý kámen do prstenu si pamatuju. Jména zákazníků ne.", "I remember every stone I set. Customers' names, not so much."), [
        riddle(("Dva prsteny, jedna paměť", "Two Rings, One Memory"),
            ("Vystřihla jsem z jednoho vzoru dvě kopie a teď se mi mění obě najednou. Řekni mi, co to udělá.",
             "I made two copies from one pattern and now they both change at once. Tell me what it does."),
            by=VLASTA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int *a = calloc(3, sizeof(int)), *b = a;
    b[1] += 5;
    printf("%d %d %d", a[0], a[1], b[1]);
    free(a);
}
""",
            answers=["0 5 5", "0 0 5", "5 0 5", "1 5 5"],
            hint=("calloc nenechává v paměti smetí. A pozor, kolik kusů paměti tu vlastně vzniklo.", "calloc leaves no junk in memory. And mind how many pieces of memory were actually made."),
            why=("calloc vynuluje paměť. b ukazuje na stejný kus jako a, takže obě jména vidí stejnou změnu.",
                 "calloc zeroes the memory. b points at the same piece as a, so both names see the same change."),
            thanks=("Jeden kus paměti a dvě jména. Zákazníkům to asi vysvětlím, až si je zapamatuju.", "One piece of memory with two names. I shall explain it to customers once I remember who they are.")),
        cache(("Šperkovnice v popelu", "The Jewel Case in the Cinders"),
            ("Vypadla mi šperkovnice do popela pod výhní a teď nad ní sedí lapek. Zažeň ho a otevři ji, ať zjistíme, co v ní zbylo.",
             "My jewel case fell into the ash bin below the hearth and now a bandit perches over it. Chase him off and open it, so we know what is left."),
            ("Všechny prsteny! Jen jeden kamínek chybí a na jeho místě je lístek „vrátím“. Ten už mi ani nevadí, ten sliby plní.",
             "Every ring! Only one little stone is gone, with a slip reading \"I will return it\" in its place. I hardly mind, that one keeps promises."),
            enemy="bandit", guards=2, goal=("Šperkovnice v popelu", "The jewel case in the cinders")),
    ])

    c.chain(13, person("Zkoušeč Bohdan", "Bogdan the Assayer", "npc_elder"),
        ("Kousnu do každé mince. Zuby mám po dědovi.", "I bite every coin. I have my grandfather's teeth."), [
        delivery(("Vzorek pro klenotnici", "A Sample for the Jeweller"),
            ("Našel jsem v kovárně kámen, který není zlato, stříbro ani železo. Vlasta pozná, co to je. Dones jí vzorek a nekousej do něj, to je moje práce.",
             "I found a stone at the forge that is not gold, silver or iron. Vera will know what it is. Take her the sample and do not bite it, that is my job."),
            to=VLASTA, prompt=("Předat vzorek", "Hand over the sample"),
            found=("Vlasta: Tohle je paměťový kámen. Bzučí, jako by si něco broukal. Bohdanovi řekni, ať do něj raději nekouše.",
                   "Vera: This is a memory stone. It hums as if it were singing to itself. Tell Bogdan not to bite it.")),
        defend(("Zkušebna v obležení", "The Assay Room Besieged"),
            ("Kámen přilákal golemy, co na něj mají chuť. Zapal louč ve zkušebně a ubraň ji, než ho zamknu do bedny.",
             "The stone has drawn golems with an appetite for it. Light the torch in the assay room and hold it while I lock it in the chest."),
            ("Zamčeno. Golemové se vrátili do pece smutní. Do bedny jsem pro jistotu kousl.",
             "Locked. The golems trudged back to the furnace, downcast. I bit the chest, to be sure."),
            object="torch", prompt=("Zapálit louč a bránit zkušebnu", "Light the torch and guard the assay room"),
            waves=[("golem", 2), ("golem", 3), ("bandit", 3)], goal=("Zkušebna", "The assay room")),
    ])

    c.chain(13, person("Uhlíř Radek", "Rowan the Charcoal Burner", "npc_villager"),
        ("Kouř čtu jako písmo. Dnes píše dlouhou větu.", "I read smoke like writing. Today it writes a long sentence."), [
        gather(("Uhlí po lese", "Charcoal through the Woods"),
            ("Otřes rozkutálel polena od mého milíře po celém okolí a bez nich Kovárna nevyhřeje. Posbírej je, ať nezhasne.",
             "The tremor scattered logs from my charcoal kiln all round, and without them the Forge will not heat. Gather them so it does not go out."),
            ("Pět polínek zpátky. Kouř píše „díky“, i když to dost koktá.",
             "Five logs back. The smoke spells out \"thank you\", stammering a fair bit."),
            object="woodpile", prompt=("Sebrat polena", "Pick up the logs"), count=5, goal=("Rozsypaná polena", "The scattered logs")),
        repair(("Balvan u milíře", "A Boulder by the Kiln"),
            ("Balvan stojí v cestě od milíře k výhni. Můj kluk na něj zakouzlil a balvan se uraženě otočil zády. Najdi v jeho kouzle chybu.",
             "A boulder blocks the path from my kiln to the forge. My lad cast at it and the boulder turned its back in a huff. Find the fault in his spell."),
            by=person("Uhlířův syn Vilík", "Willie the Burner's Son", "npc_villager"), obstacle="rock_big", prompt=("Opravit Vilíkovo kouzlo", "Fix Willie's spell")),
    ])

    c.chain(13, person("Babička Ludvika", "Granny Louisa", "npc_elder"),
        ("Pamatuju si to jako včera. Jen nevím, které včera.", "I remember it like yesterday. I just cannot say which yesterday."), [
        scout(("Stará cedule u šachty", "The Old Sign by the Shaft"),
            ("Kdysi tu stála cedule se jmény horníků, co se nevrátili. Jdi se podívat, jestli tam ještě je. Jméno mého bratrance si nevybavím.",
             "A sign once stood here with the names of miners who never came back. Go and see if it is still there. I cannot recall my cousin's name."),
            ("Vojta Dlužný. Ano, to byl chlapec od Dlužných, co se vždycky smál. Bratranec stál hned nad ním. Díky, už to vím.",
             "Voyta Owing. Yes, that was the Owing boy who was always laughing. My cousin was listed just above him. Thank you, I have it now."),
            object="notice_board", prompt=("Přečíst ceduli", "Read the sign"),
            found=("Na ceduli je několik jmen. Úplně dole stojí „Vojta Dlužný, šachta 13“ a pod tím čerstvě položená kytička.",
                   "The sign lists several names. At the very bottom stands \"Voyta Owing, shaft 13\", with a fresh posy laid beneath."),
            goal=("Stará cedule", "The old sign")),
    ])
