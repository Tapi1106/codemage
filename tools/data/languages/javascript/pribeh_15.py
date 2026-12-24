"""Putovní divadlo Jiskra, oblast 15: Dílna nástrojů. Soubor začíná psát konec, který režisér nemůže znát."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

KASPAR = person("Loutkář Kašpar Nit", "Kaspar Thread the Puppeteer", "npc_villager")


def fill(js):
    js.main("r15_main", ("Zkoušky před koncem", "Trials before the Ending"),
        ("Soud řekl, že hra patří tomu, kdo ji dohraje, a my máme první půlku. Mistryně Ida tu opravuje rozbité stroje nástroji, ne hádáním, a ty jí pomůžeš. "
         "Jevištní mašinerie pak musí vydržet i konec, který ještě nikdo nenapsal.",
         "The court ruled that the play belongs to whoever finishes it, and we have only the first half. Master Ida mends broken machines here with tools rather than guesswork, and you will help her. "
         "Then the stage machinery must hold up even for an ending nobody has written yet."))

    js.chain(15, KASPAR, ("Teď mluvím a nevím, kdy skončit. Trénuju to na koze.", "Now I talk and cannot tell when to stop. I practise on a goat."), [
        gather(("Věci, které nikdo neplánoval", "Things Nobody Planned"),
            ("Ignác uhodne všechno, co si sedneme a napíšeme. Konec proto složíme z věcí, které náhodou najdeme. Posbírej mi u kovárny tři lahvičky, zkusíme s nimi na jevišti něco vymyslet.",
             "Ignác guesses everything we sit down and write. So we'll build the ending out of things we find by chance. Gather three little bottles by the forge and we'll see what we can do with them on stage."),
            ("To je konec! Jedna lahvička cinká, jedna píská a třetí je úplně potichu. Tu nám Ignác do hry určitě nenapsal.",
             "That's our ending! One bottle rings, one whistles and the third is completely quiet. Ignác certainly didn't write that one into the play."),
            object="find_bottle", prompt=("Sebrat náhodnou rekvizitu", "Pick up a chance prop"), notes=[
                ("Když se s lahvičkou zatřese, cosi uvnitř zacinká.", "Shake the bottle and something inside jingles."),
                ("Druhá lahvička zapíská, když se foukne přes hrdlo.", "The second bottle whistles when you blow across the neck."),
                ("Tahle je prázdná. Konečně rekvizita, která vydrží mlčet.", "This one's empty. At last, a prop that knows how to stay quiet."),
            ],
            goal=("Lahvičky u kovárny", "Bottles by the forge")),
        cache(("Skříň se zdvihem opony", "The Curtain Winch Cabinet"),
            ("Ovládání opony je v zamčené skříni a golemové si z ní udělali lavičku. Zámek chce, aby opona vyjela jen po strop a ani o kousek výš. Zažeň je a otevři ji.",
             "The curtain control is in a locked cabinet that golems have made into a bench. The lock wants the curtain to rise only to the ceiling and not a hair further. Chase them off and open it."),
            ("Opona se zastaví přesně pod trámem. Kdyby vyjela skrz střechu, mohli bychom hrát rovnou na nebi, ale tam se nedají prodávat lístky.",
             "The curtain stops right below the beam. If it burst through the roof we could play in the sky, only you cannot sell tickets there."),
            enemy="golem", guards=2, prompt=("Nastavit zdvih opony", "Set the curtain lift"), goal=("Skříň opony", "The curtain cabinet"),
            own=task(("Opona se s každým krokem zvedne o 3 stopy, ale nikdy výš než ke stropu. Vrať její výšku po daném počtu kroků.",
                      "The curtain rises 3 feet with each step but never higher than the ceiling. Return its height after the given number of steps."),
                entry="vyska",
                starter="function vyska(kroky, strop) {\n    return kroky * 3;\n}\n",
                solution="function vyska(kroky, strop) {\n    return Math.min(kroky * 3, strop);\n}\n",
                tests=[show([2, 10], 6), show([5, 10], 10), hide([0, 10], 0), hide([4, 12], 12)])),
        defend(("Zkušební chod mašinerie", "A Test Run of the Machinery"),
            ("Zkoušíme venku točnu i znamení k oponě. Kostlivci si myslí, že je to pozvánka. Režisér jim poslal lístek: Vím, jak to skončí. Ubraň točnu, ať se nám nerozsype uprostřed zkoušky.",
             "We're testing the turntable and the curtain cue outdoors. The skeletons think it's an invitation. The director sent them a note: I know how it ends. Guard the turntable so it survives the rehearsal."),
            ("Dojela. Pod vzkazem zůstal řádek, na který režisér nic nenapsal. Tam patří naše tichá lahvička. V Akademii zjistíme, co na to řeknou ostatní.",
             "It made it all the way round. The director left a blank line under his note. That's where our silent bottle goes. At the Academy we'll see what everyone else makes of it."),
            object="find_gear", prompt=("Spustit točnu a bránit ji", "Start the turntable and guard it"),
            waves=[("skeleton", 4), ("golem", 2), ("skeleton", 4)], goal=("Převody zkušební točny", "Rehearsal turntable gears")),
    ], guild=True)

    js.chain(15, person("Tesař Benjamín Hoblina", "Benjamin Shaving the Carpenter", "npc_smith"),
        ("Tužku nosím za uchem a kreslím třikrát. Potřetí správně.", "I keep a pencil behind my ear and draw thrice. Third time right."), [
        repair(("Trám na cestě k truhlárně", "A Beam on the Carpenter's Road"),
            ("Hotový trám pro jeviště se svezl z vozíku a zatarasil cestu. Tovaryš ho zkouší kouzlem zdvihnout, ale pokus pokaždé selže. Pomoz mu, ať trám dostaneme na místo.",
             "A finished stage beam slid off the cart and blocked the road. My apprentice tries to lift it with a spell, but every attempt fails. Help him so we can get the beam into place."),
            by=person("Tovaryš Mirek", "Mirek the Journeyman", "npc_villager"), obstacle="log", prompt=("Opravit Mirkovo kouzlo", "Fix Mirek's spell")),
        gather(("Rozsypaná krabice hřebíků", "The Carpenter's Spilled Nails"),
            ("Krabice hřebíků se rozsypala a bez nich z jeviště nebude nic než prkna vedle sebe. Posbírej je dřív, než si z nich nějaký kostlivec navlékne náhrdelník.",
             "The nail box has spilled and without it the stage is just planks in a row. Gather them before a skeleton strings them for a necklace."),
            ("Skoro všechny. Jeden hřebík chybí, to vyřeším třetí kresbou.",
             "Nearly all of them. One is missing, I shall settle that with a third drawing."),
            object="find_tools", prompt=("Sebrat hřebíky", "Pick up the nails"), count=4, goal=("Hřebíky u cesty", "Nails by the road")),
    ])

    js.chain(15, person("Sklářka Šárka Bublina", "Sharon Bubble the Glassblower", "npc_ada"),
        ("Když přemýšlím, foukám bublinu. Dnes mám plný strop.", "When I think I blow a bubble. Today my ceiling is full of them."), [
        riddle(("Test, co prošel nadvakrát", "A Test That Passed Twice"),
            ("Učnice tvrdí, že její sčítačka je v pořádku, protože dva ze tří pokusů sedí. Já jí věřím jen na půl. Spočítej, kolik jich projde, a řekni mi, jestli si toho všimla.",
             "My apprentice says her adder is fine because two of her three trials pass. I only half believe her. Work out how many pass and tell me whether she noticed."),
            by=person("Učnice Bětuška", "Bess the Apprentice", "npc_villager"),
            question=("Kolik kontrol projde?", "How many checks pass?"),
            code="""
const secti = (a, b) => a - b;
let prosly = 0;
for (const [a, b, c] of [[2, 0, 2], [3, 3, 6], [5, 0, 5]]) {
    if (secti(a, b) === c) prosly++;
}
console.log(prosly);
""",
            answers=["2", "3", "1", "0"],
            hint=("Funkce ve skutečnosti odčítá. Zkus každou trojici a uvidíš, kde to nula zakryje.", "The function actually subtracts. Try each triple and see where a zero hides it."),
            why=("Ano. Dvě trojice mají druhé číslo nulu, a proto odčítání vyjde stejně jako sčítání. Třetí to odhalí.",
                 "Yes. Two triples have zero as the second number, so subtraction matches addition. The third one exposes it."),
            thanks=("Dva ze tří! Tak mě nuly podvedly. Od zítřka budu testovat s trojkou.", "Two out of three! The zeros fooled me. From tomorrow I test with a three.")),
        scout(("Baňka se stopou", "The Flask with a Mark"),
            ("Našla jsem u cesty baňku, kterou jsem nevyfoukla. Uvnitř se točí kouř a skládá se do písmen. Jdi se na ni podívat, mně z toho i bubliny praskají.",
             "I found a flask by the road that I didn't blow. The smoke inside twists into letters. Go and have a look. It's enough to make my bubbles burst."),
            ("Někdo neví, jak to skončí? To je dobře. Nevědění se nedá nacvičit.",
             "Someone doesn't know how it ends? Good. You can't rehearse not knowing."),
            object="find_bottle", prompt=("Prohlédnout baňku", "Look at the flask"),
            found=("Uvnitř baňky kreslí kouř písmena, která se hned rozplývají: nevím, jak to skončí.", "Smoke in the flask draws letters that fade at once: I do not know how it ends."),
            goal=("Baňka s kouřem", "Flask with smoke")),
    ])

    js.chain(15, person("Pružinářka Ilona Spirála", "Ilona Coil the Spring Maker", "npc_merchant"),
        ("Pružiny počítám tak, že je nechám odskočit. Některé neodskočí.", "I count springs by letting them bounce. Some do not."), [
        hunt(("Brouci v pružinách", "Beetles in the Springs"),
            ("V bedně s pružinami se usadili brouci a teď každá odskakuje do strany. Jeden je obrovský a kroutí se do spirály. Vyžeň je, ať mi opona neskáče.",
             "Beetles have settled in my spring box and now every spring jumps sideways. One is huge and curls into a coil. Drive them out before my curtain starts bouncing."),
            ("Pružiny zase skáčou rovně. Jeden brouk mi nechal ohnutý kus, nechám ho jako suvenýr.",
             "The springs bounce straight again. One beetle left me a bent piece, I shall keep it as a souvenir."),
            enemy="bug", count=4, champion=("Spirálník", "The Coiler"), strength=3.2, object="crate", goal=("Bedna s pružinami", "The spring box")),
        cache(("Truhlice s mírami", "The Gauge Chest"),
            ("Měrky na pružiny jsou v truhlici, kterou si přisvojili golemové. Zámek chce nejkratší z naměřených délek. Na prázdném seznamu řekne nula. Zažeň je a otevři.",
             "My spring gauges are in a chest the golems have claimed. The lock wants the shortest of the measured lengths. On an empty list it says zero. Drive them off and open it."),
            ("Měrky jsou celé. Tu nejkratší dám nahoru, ať ji mezi ostatními zase nehledám.",
             "The gauges are intact. I'll put the shortest one on top so I don't lose it among the others again."),
            enemy="golem", guards=2, prompt=("Zapsat nejkratší délku", "Enter the shortest length"), goal=("Truhlice s měrkami", "The gauge chest"),
            own=task(("Dostaneš seznam délek pružin. Vrať nejkratší z nich. Pro prázdný seznam vrať 0.",
                      "You get a list of spring lengths. Return the shortest one. Return 0 for an empty list."),
                entry="nejkratsi",
                starter="function nejkratsi(delky) {\n    let min = 0;\n    for (const d of delky) {\n        if (d < min) { min = d; }\n    }\n    return min;\n}\n",
                solution="function nejkratsi(delky) {\n    if (delky.length === 0) { return 0; }\n    let min = delky[0];\n    for (const d of delky) {\n        if (d < min) { min = d; }\n    }\n    return min;\n}\n",
                tests=[show([[5, 3, 9]], 3), show([[7]], 7), hide([[]], 0), hide([[4, 4]], 4)])),
    ])

    js.chain(15, person("Olejář Viktor Mazadlo", "Victor Grease the Oiler", "npc_elder"),
        ("Boty si mažu, ať nevržou. Potom klouzám.", "I oil my boots so they will not squeak. Then I slide."), [
        delivery(("Olej pro točnu", "Oil for the Turntable"),
            ("Točna vrže jako vrata do sklepa a při zkoušce to přehluší i repliku. Dones mechanikovu pomocníkovi konvičku, ať ji namaže, než se jim zadře kolo.",
             "The turntable creaks like a cellar door and drowns out the lines at rehearsal. Take the can to the mechanic's mate so he can grease it before the wheel seizes."),
            to=person("Mechanikův pomocník", "The Mechanic's Mate", "npc_smith"), prompt=("Předat konvičku", "Hand over the can"),
            found=("Pomocník: Olej! Točna teď ani nepípne. Jen se sama od sebe otočí o kousek dál, než jsme chtěli.", "Mate: Oil! The turntable does not make a peep now. Only it turns a little further than we meant, on its own.")),
        defend(("Sudy s olejem", "Barrels of Oil"),
            ("Slizové se mi valí k sudům s olejem. Kdyby ho spolkli, celé jeviště zarezne. Postav se k sudům a hlídej, ať se žádný sliz nedostane ke špuntu.",
             "Slimes are heading straight for my oil barrels. If they swallow it, the whole stage will rust. Stand by the barrels and keep the slimes away from the bungs."),
            ("Olej je v bezpečí. Jeden sliz se svezl po mé botě až k sousedům.",
             "The oil is safe. One slime slid right off my boot and into the neighbours' patch."),
            object="barrel", prompt=("Bránit sudy s olejem", "Guard the oil barrels"), waves=[("slime", 4), ("slime_blue", 3), ("slime", 4)],
            goal=("Sudy s mazacím olejem", "Barrels of lubricating oil")),
    ])

    js.chain(15, person("Nýtař Kazimír Šroubek", "Casimir Bolt the Riveter", "npc_guard"),
        ("Šrouby kontroluju po hmatu. Očima se nedá věřit.", "I check bolts by feel. Eyes cannot be trusted."), [
        repair(("Vůz s kulisami, který nechce couvat", "The Scenery Cart That Won't Back Up"),
            ("Vůz s novými kulisami se zasekl na dlažbě a nechce couvnout. Syn na něj volá kouzlo, které nikdy nezkusil nanečisto, a teď se mu to vymstilo. Spravíš mu ho?",
             "The new scenery cart got stuck on the paving and won't back up. My son tried a spell he'd never practised and now he's paying for it. Will you fix it for him?"),
            by=person("Syn Matěj", "Matthew the Son", "npc_villager"), obstacle="cart", prompt=("Opravit Matějovo kouzlo", "Fix Matthew's spell")),
        cache(("Bedna s nýty", "The Rivet Box"),
            ("Náhradní nýty ležely v bedně a vlci z ní udělali hnízdo. Bez nich se mi točna rozpadne zrovna uprostřed premiéry. Zažeň je a otevři ji.",
             "My spare rivets were in a box that wolves have turned into a den. Without them the turntable falls apart in the middle of the premiere. Chase them off and open it."),
            ("Nýty jsou suché a ostré, jak mají. Jeden vlk se tváří, že jeden spolkl, ale to už je jeho věc.",
             "The rivets are dry and sharp as they should be. One wolf looks as if he has swallowed one, but that is his affair."),
            enemy="wolf", guards=2, goal=("Bedna s nýty", "The rivet box")),
    ])
