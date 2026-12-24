"""Kávová kompanie, oblast 8: rozbor kávy ve Věži odhalí zapomněnku."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
KILIAN = person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker")


def fill(j):
    j.main("r8_main", ("Šablona na zapomínání", "A Template for Forgetting"),
        ("Rozálie se neozvala a lidé po jejím hrnku přicházejí o celý včerejšek. Kilián chce její kávu rozebrat ve Věži Šablon, kde arcimág Tobiáš učí psát obecná kouzla. "
         "Na vrcholu sídlí Generický Mág. Pomoz učencům Věže.",
         "Rosalie sent no reply and people lose a whole yesterday to her mug. Kilian wants to take her coffee apart in the Tower of Templates, where Archmage Tobias teaches general spells. "
         "The Generic Mage sits at the top. Help the Tower's scholars."))
    j.main("r8_boss", ("Mág s libovolnou příchutí", "The Mage of Any Flavour"),
        ("Generický Mág kouzlí obecnými kouzly, lambdou, která si půjčila násobek, a runami z proudu. Stiskni F a kouzla rozbij: vnuť obecnému kouzlu jinou hodnotu, "
         "změň půjčený násobek, nebo nepusť runy sítem.",
         "The Generic Mage casts with general spells, a lambda that borrowed a multiplier and runes drawn from a stream. Press F and break them: force another value on the general spell, "
         "change the borrowed multiplier, or let the runes fail the sieve."))

    j.chain(8, KILIAN, ("Dneska zrníčka šustí divně. Jedno šustí jako cizí jazyk.", "The beans rustle strangely today. One rustles like a foreign tongue."), [
        gather(("Vzorky z obou stánků", "Samples from Both Stalls"),
            ("Johana mi poslala pytlík z Rozáliina stánku, jenže jsem ho rozsypal cestou po schodech. Posbírej zrnka i sedlinu ze všech podest, potřebuju celý vzorek.",
             "Joanna sent me a bag from Rosalie's stall and I spilled it on the way up. Gather the beans and dregs from every landing, I need the whole sample."),
            ("Po zvuku poznám pražírnu, ale tenhle vzorek šustí jako papír. Je v něm sušená bylina.",
             "I can tell a roastery by sound, but this sample rustles like paper. There is a dried herb in it."),
            object="crystal_0", prompt=("Sebrat vzorek", "Pick up a sample"), count=4, goal=("Rozsypaný vzorek", "The spilled sample")),
        riddle(("Sito na byliny", "The Herb Sieve"),
            ("Učenka Tereza má sito na runy a chce jím protřídit byliny. Poslechni její program, než mi vyhodí tu správnou.",
             "Scholar Teresa has a rune sieve and wants to sort herbs with it. Hear her program before she throws the right one out."),
            by=person("Učenka Tereza Sítková", "Teresa Sieve the Scholar", "npc_teacher"),
            question=("Sítem projdou jen dlouhá jména. Kolik jich zbyde?", "Only long names pass the sieve. How many remain?"),
            code="""
void main() {
    var byliny = java.util.List.of("mata", "hermanek", "anyz");
    long n = byliny.stream()
        .filter(b -> b.length() > 4)
        .count();
    IO.println(n);
}
""",
            answers=["1", "2", "3", "0"],
            hint=("Spočítej písmena. Délka přesně čtyři neprojde.", "Count the letters. A length of exactly four does not pass."),
            why=("Přesně. Jen heřmánek má víc než čtyři znaky.", "Exactly. Only the camomile has more than four letters."),
            thanks=("Zůstal heřmánek. Takže tu druhou bylinu musím hledat jinde.", "Camomile stays. So the other herb must be elsewhere.")),
        scout(("Záhon pod věží", "The Bed beneath the Tower"),
            ("V zahrádce pod věží někdo nedávno ostříhal celý záhon. Jdi se podívat, co tam rostlo. Mám tušení, že tam najdeme naši zapomnětlivou kávu.",
             "Someone recently cut down a whole bed in the little garden below the tower. Go see what grew there. I suspect we shall find our forgetful coffee."),
            ("Zapomněnka. Jeden lístek a člověk nemá včerejšek. Objednávka byla po pytlích na jméno R. L. Johaně to řekni opatrně.",
             "Forgetwort. One leaf and you lose yesterday. It was ordered by the sackload under the name R. L. Tell Joanna gently."),
            object="flowerbed", prompt=("Prohlédnout záhon", "Examine the flower bed"),
            found=("Cedulka u záhonu hlásí ZAPOMNĚNKA, NEPÍT. Pod ní leží účtenka na dvacet pytlů.", "A sign by the bed reads FORGETWORT, DO NOT DRINK. Below lies a receipt for twenty sacks."),
            goal=("Ostříhaný záhon", "The cropped bed")),
    ], guild=True)

    j.chain(8, person("Kovář golemů Radovan Klouboun", "Roland Joint the Golemsmith", "npc_smith"),
        ("Golema zapínám potřesením. Vypíná se sám, když se urazí.", "I switch golems on with a shake. They switch off when offended."), [
        repair(("Golemova noha", "The Golem's Foot"),
            ("Jeden golemí díl spadl na stezku a váží jako kus hory. Můj učeň na něj volá kouzlo, ale díl se jen otočí. Oprav mu to.",
             "A golem part landed on the path and weighs like a chunk of mountain. My apprentice casts at it and the part only turns round. Fix it."),
            by=person("Učeň Bořivoj", "Boris the Apprentice", "npc_villager"), obstacle="rock_big", prompt=("Opravit Bořivojovo kouzlo", "Fix Boris's spell")),
        cache(("Ozubená kola", "Cogs"),
            ("Ozubená kola jsem schoval do bedny a usídlili se u ní kostlivci. Bez nich golem neumí zatáčet. Prolom zámek.",
             "I hid the cogs in a box and skeletons have moved in next to it. Without them the golem cannot turn. Break the lock."),
            ("Kola jsou tu, golem zatočil a narazil jen do jediné zdi. Pokrok.",
             "The cogs are back, the golem turned and hit just one wall. Progress."),
            enemy="skeleton", guards=2,
            own=task(("Vrať, kolik čísel v poli je aspoň tak velkých jako zadaný práh.",
                      "Return how many numbers in the array are at least the given threshold."),
                     entry="silnych", starter="int silnych(int[] davky, int prah) {\n    int n = 0;\n    for (int d : davky) {\n        if (d > prah) n++;\n    }\n    return n;\n}\n",
                     solution="int silnych(int[] davky, int prah) {\n    int n = 0;\n    for (int d : davky) {\n        if (d >= prah) n++;\n    }\n    return n;\n}\n",
                     tests=[show([[2, 5, 9], 5], 2), show([[1, 1], 5], 0), hide([[5], 5], 1)]),
            goal=("Bedna s koly", "The cog box")),
    ])

    j.chain(8, person("Věštkyně Sibyla Kuličková", "Sybil Orb the Oracle", "npc_ada"),
        ("Vidím budoucnost jen do čtvrtka. Ve čtvrtek chodím na trh.", "I see the future up to Thursday. Thursdays I go to market."), [
        delivery(("Sklo pro věštkyni", "Glass for the Oracle"),
            ("Koule mi zmatněla a Tobiáš ji chce vyleštit, než se ptáme na Rozálii. Vem mu ji, já na schody nevylezu.",
             "My orb has gone cloudy and Tobias wants to polish it before we ask about Rosalie. Take it up to him, I cannot climb the stairs."),
            to=person("Arcimág Tobiáš", "Archmage Tobias", "npc_elder"), prompt=("Předat kouli", "Hand over the orb"),
            found=("Tobiáš: Uvidíme. Vidím hrnek. A pak pořád další hrnek. To je asi moje vlastní.", "Tobias: We shall see. I see a mug. Then another. That may be mine.")),
        hunt(("Rušivé vidiny", "Troubling Visions"),
            ("V mé věži straší slizové, co do mé koule lezou zevnitř. Vyžeň je, než mi začnou předpovídat.",
             "Slimes haunt my tower and climb into my orb from inside. Drive them out before they start prophesying."),
            ("Koule je čistá. Vidím, že Rozálie jde pěšky někam na pobřeží. To bylo před čtvrtkem.",
             "The orb is clear. I see Rosalie walking to the coast. That was before Thursday."),
            enemy="slime_blue", count=4, champion=("Vidinový Glum", "Mist Glug"), strength=2.4, goal=("Zakalená síň", "The clouded hall")),
    ])

    j.chain(8, person("Studentka Magdaléna Sešítková", "Madge Notebook the Student", "npc_villager"),
        ("Sešity mám podle barev. Obsah už podle nálady.", "My notebooks are sorted by colour. The contents by mood."), [
        gather(("Listy ze zkoušky", "Exam Sheets"),
            ("Po šoku jsem rozsypala listy na schodech. Po jejím hrnku si nepamatuju, co jsem v noci psala. Posbírej je, ať vím aspoň, co vědět mám.",
             "I dropped my sheets on the stairs. After her mug I cannot recall what I wrote last night. Gather them so I at least know what I am supposed to know."),
            ("Listy jsou tu. Většinu jsem napsala sama, i když si to nepamatuju. To je děsivé a zároveň milé.",
             "They are all here. I wrote most of it, though I do not remember. That is frightening and also sweet."),
            object="bush", prompt=("Zvednout list", "Pick up a sheet"), count=3, goal=("Rozsypané listy", "Scattered sheets")),
        repair(("Kmen přes schodiště", "A Trunk across the Stair"),
            ("Kmen z dílny spadl přes schody do zkušební síně. Spolužák na něj zkouší kouzlo, ale praská mu hlas. Pomoz mu, zkouška začíná hned.",
             "A trunk from the workshop fell across the stairs to the exam hall. A classmate tries a spell, his voice cracking. Help him, the exam starts at once."),
            by=person("Spolužák Vincenc", "Vincent the Classmate", "npc_villager"), obstacle="log", prompt=("Opravit Vincencovo kouzlo", "Fix Vincent's spell")),
    ])

    j.chain(8, person("Zaklínačka Dobromila Řetízková", "Dorothy Chain the Enchantress", "npc_monk"),
        ("Kletby šeptám, aby si mě všimly.", "I whisper curses so they notice me."), [
        defend(("Laboratoř v obležení", "The Lab under Siege"),
            ("Kilián mi v noci rozebírá kávu a venku se sešli zbojníci, kteří mají na zboží od Levné ruky zakázku. Ubraň vzorky.",
             "Kilian analyses coffee by night while bandits gather outside, hired to protect the Cheap Hand's goods. Guard the samples."),
            ("Vzorky jsou v lahvičkách a zbojníci pryč. Jeden se ptal, co je dnes za den. Odpověděla jsem, že středa.",
             "The samples are bottled and the bandits gone. One asked what day it was. I said Wednesday."),
            object="event_crystal_socket", prompt=("Rozsvítit krystal", "Light the crystal"),
            waves=[("bandit", 3), ("bandit", 3), ("golem", 1)], goal=("Laboratoř", "The laboratory")),
        cache(("Lahvičky s paměti", "The Memory Vials"),
            ("Do bedny jsem uložila lahvičky, do nichž jsem na pokus chytila zapomenuté dny. Teď ji hlídá slizový strážce a neví, komu patří.",
             "In a box I keep vials in which I tried to catch forgotten days. A slime now guards it and does not know whose they are."),
            ("Jedna lahvička šumí. Patří pocestnému z rozcestí v lese. Vrátím mu ho.",
             "One vial hums. It belongs to a traveller from the forest crossroads. I will return it to him."),
            enemy="slime_blue", guards=3, goal=("Lahvičky ve skříňce", "Vials in a casket")),
    ])

    j.chain(8, person("Sklepník Vavřinec Korkový", "Lawrence Cork the Cellarman", "npc_merchant"),
        ("Lahve třídím podle zvuku. Plná zní tupě, prázdná smutně.", "I sort bottles by sound. Full ones are dull, empty ones sad."), [
        delivery(("Láhev pro učence", "A Bottle for the Scholar"),
            ("Docent ve věži čeká na láhev vody na rozbor. Mám v rukou sud, tak mu ji zanes, ať nepije z té zapomnětlivé.",
             "A lecturer in the tower waits for a bottle of water for testing. My arms hold a barrel, so take it to him before he drinks the forgetful one."),
            to=person("Docent Otakar Lupa", "Dr Otto Glass", "npc_teacher"), prompt=("Předat láhev", "Hand over the bottle"),
            found=("Otakar: Čistá voda. Po té druhé jsem si na chvíli myslel, že jsem čáp.", "Otto: Clean water. After the other I briefly believed I was a stork.")),
        repair(("Vůz plný sudů", "A Cart of Casks"),
            ("Vůz se sudy se zabořil do trávy u věže a sklepnický učeň na něj kouzlí marně. Pomoz mu.",
             "The cart of casks has sunk in the grass by the tower and the cellar boy casts in vain. Help him."),
            by=person("Učeň Kryšpín", "Crispin the Cellar Boy", "npc_villager"), obstacle="cart", prompt=("Opravit Kryšpínovo kouzlo", "Fix Crispin's spell")),
    ])
