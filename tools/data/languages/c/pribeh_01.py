"""Bratrstvo Hlubiny, oblast 1. Vzor vlastního příběhu jazyka (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout

LUDMILA = person("Mistryně Ludmila", "Foreman Ludmila", "npc_smith")
TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")


def fill(c):
    c.guild(("Bratrstvo Hlubiny", "The Brotherhood of the Deep"),
        ("Pod královstvím tiká prastarý stroj a začíná se zadrhávat. Bratrstvo Hlubiny hledá jeho šachty, jednu za druhou.",
         "An ancient machine ticks beneath the kingdom, and it has begun to stutter. The Brotherhood of the Deep is hunting for its shafts, one by one."),
        relic=("Lampa Hlubiny", "Lamp of the Deep"), slot="helmet")

    c.main("r1_main", ("Něco bouchá pod návsí", "Something Thumps under the Green"),
        ("Stařešina už tři noci nespal. Pod vesnicí to pravidelně buší a ve spížích padají hrnce z polic. Pomoz lidem s prací, "
         "která jim kvůli otřesům stojí. Stopa vede k pevnosti na severu, kde nad vchodem do hlubiny bdí Strážce Typů.",
         "The elder has not slept for three nights. Something beats under the village and pots keep falling off pantry shelves. "
         "Help people with the work the tremors have stopped. The trail leads to the northern fortress, where the Type Guardian watches the way down."))
    c.main("r1_boss", ("Strážce horního poklopu", "Keeper of the Upper Hatch"),
        ("Strážce Typů nepustí k poklopu nikoho z povrchu. Jeho štít propustí jen pětinu síly tvých kouzel. Když sešle vlastní kouzlo, "
         "stiskni F a uprav jeho kód. Pokažené kouzlo jen zhasne. Když mu ale přepíšeš cíl na strážce, vrátí se k němu, zraní ho a na pár vteřin ho omráčí. "
         "Teprve potom útoč naplno. Dvojitý náboj se vrátí, jen když mu zároveň ubereš sílu na 40 nebo méně.",
         "The Type Guardian lets nobody from the surface near the hatch. His shield lets through only a fifth of your spells' power. When he casts, "
         "press F and edit the code. A broken spell simply fizzles out. Point its target at the guardian, though, and it flies back, wounds him and stuns him for a few seconds. "
         "Strike with everything then. The Double Charge only turns back if you also cut its power to 40 or less."))
    c.main("r1_meadow_patrol", ("Brouci z prasklin", "Beetles from the Cracks"),
        ("Na jižní louce popraskala zem a z děr lezou brouci. Dva se usadili východně od hlídky. Zbav nás jich, než dojdou k ohradám.",
         "The ground has cracked on the south meadow and beetles crawl out of the holes. Two have settled east of the patrol. Get rid of them before they reach the pens."))

    c.chain(1, LUDMILA, ("Polož dlaň na zem. Cítíš to? Zase o kousek pomaleji než včera.", "Put your palm on the ground. Feel that? A touch slower than yesterday."), [
        scout(("Tep pod studnou", "The Pulse under the Well"),
            ("Slyšíš to? Každých pár vteřin to pod vesnicí bouchne, jako by tam dole bilo srdce. Na kraji vesnice trčí ze země starý kámen "
             "a při každém úderu se chvěje. Prohlédni ho a řekni mi, co je na něm vyryté.",
             "Hear that? Every few seconds something thumps under the village, like a heart. An old stone sticks out of the ground at the edge of the village "
             "and shivers with every beat. Take a look and tell me what is carved on it."),
            ("Adresa! Děda přísahal, že celé království stojí na jednom velkém stroji. Smáli se mu i na pohřbu. Tak už se nesmějeme.",
             "An address! My grandfather swore the whole kingdom stands on one great machine. They laughed at him even at his funeral. Nobody is laughing now."),
            object="rune_stone_0", prompt=("Přečíst nápis na kameni", "Read the carving"),
            found=("Na kameni stojí ŠACHTA 1 a pod tím číslo místa. Písmo je vybroušené, žádný kameník z vesnice.",
                   "The stone reads SHAFT 1 with a place number underneath. The lettering is machine-cut, not the work of any village mason."),
            goal=("Kámen, který se chvěje", "The shivering stone")),
        gather(("Vyklopený vůz", "The Tipped Cart"),
            ("Než slezu dolů, potřebuju nářadí. Toník ho vezl na voze, jenže poslední otřes vůz převrátil a bedny se rozkutálely. "
             "Posbírej je dřív, než si jich všimne někdo s lepkavýma rukama.",
             "I need my tools before I climb down. Tony was carting them here when the last tremor tipped the cart and the crates rolled everywhere. "
             "Gather them up before someone with sticky fingers notices."),
            ("Kladivo, zarážky, olovnice. Jen klika od rumpálu chybí. Bez ní to půjde ztuha, ale půjde.",
             "Hammer, wedges, plumb line. Only the winch handle is missing. Harder work without it, but we'll manage."),
            object="crate", prompt=("Sebrat bednu s nářadím", "Pick up the tool crate"), count=4,
            goal=("Rozkutálené bedny", "Scattered crates")),
        defend(("Lampa nad poklopem", "The Lamp above the Hatch"),
            ("Našla jsem poklop. Až ho otevřu, zaskřípe tak, že to uslyší každá potvora na míli daleko. Rozsviť lampu, ať trefím zpátky nahoru, "
             "a nikoho k ní nepouštěj, dokud dole nezatluču zarážku.",
             "I have found the hatch. When I open it, every creature for a mile will hear the creak. Light the lamp so I can find my way back up, "
             "and let nothing near it until I have hammered the wedge in."),
            ("Zarážka drží a bušení je zase pravidelné. Na vnitřní straně poklopu byla mapa: sedmnáct šachet, sedmnáct adres. Druhá leží v Lese. Vítej v Bratrstvu.",
             "The wedge holds and the beat is steady again. There was a map inside the hatch: seventeen shafts, seventeen addresses. The second lies in the Forest. Welcome to the Brotherhood."),
            object="lantern_post", prompt=("Rozsvítit lampu a bránit poklop", "Light the lamp and guard the hatch"),
            waves=[("slime", 2), ("bug", 3)], goal=("Poklop s lampou", "The hatch and its lamp")),
    ], guild=True)

    c.chain(1, person("Studnař Havel", "Gavin the Well-digger", "npc_guard"),
        ("Voda chutná po železe. To nikdy nevěstí nic dobrého.", "The water tastes of iron. That never bodes well."), [
        repair(("Dub přes pěšinu", "An Oak Beam across the Path"),
            ("Otřes shodil dubový trám přes pěšinu. Bětka ho zkouší odvalit kouzlem, jenže se ani nehne. Podívej se, "
             "kde dělá chybu.",
             "The tremor brought an oak beam down across the path. Betty tried to move it with a spell, but it won't "
             "budge. See where she's going wrong."),
            by=person("Havlova dcera Bětka", "Gavin's Daughter Betty", "npc_ada"), obstacle="log",
            prompt=("Opravit Bětčino kouzlo", "Fix Betty's spell")),
        riddle(("Kolik je to věder", "How Many Buckets"),
            ("Můj učedník si do hlíny napsal program na rozdělení vody a teď se hádá se sousedem, co z něj vlastně vyjde. Rozsuď je, mám práce nad hlavu.",
             "My apprentice scratched a water-sharing program into the mud and is now quarrelling with the neighbour over what it prints. Settle it, I am up to my ears in work."),
            by=person("Učedník Matouš", "Matthew the Apprentice", "npc_villager"),
            question=("Soused tvrdí, že nic nezbude. Co to podle tebe vypíše?", "The neighbour says nothing is left over. What do you think it prints?"),
            code="""
#include <stdio.h>

int main(void) {
    int vedra = 23;
    int domy = 5;
    printf("%d a %d\\n", vedra / domy, vedra % domy);
    return 0;
}
""",
            answers=["4 a 3", "4.6 a 3", "5 a 3", "3 a 4"],
            hint=("Obě čísla jsou celá. Rozděl vědra poctivě po jednom a spočítej, co zůstane na voze.",
                  "Both numbers are whole. Hand the buckets out one by one and count what stays on the cart."),
            why=("Dělení dvou kladných hodnot typu int dá jen celý podíl. Operátor % vrátí zbytek: 23 je čtyřikrát "
                 "pět a tři navíc.",
                 "Dividing two positive ints gives the whole-number quotient. The % operator gives the remainder: 23 "
                 "is four lots of five with three left over."),
            thanks=("Takže tři vědra zbyla! Já věděl, že mě soused šidí.", "So three buckets were left! I knew the neighbour was cheating me.")),
    ])

    c.chain(1, person("Husopaska Rozárka", "Rosie the Goose Girl", "npc_villager"),
        ("Husy se bojí. Když bouchne, lehnou si všechny naráz.", "The geese are scared. When it thumps, they all lie down at once."), [
        gather(("Hejno se rozprchlo", "The Flock Has Scattered"),
            ("Po ranní ráně mi husy vzaly do zaječích a já po nich našla jen hnízda v trávě. Projdi je, prosím, a zapamatuj si, co v nich je. Podle toho poznám, kam utekly.",
             "After this morning's bang my geese took to their heels and left only nests in the grass. Please check them and remember what is inside. It will tell me where they went."),
            ("Peříčko, mokrá tráva, hliněná stopa… Jsou u rybníka! Celá Klotylda, ta vždycky vede.",
             "A feather, wet grass, a muddy print… They are by the pond! That is Clotilda all over, she always leads."),
            object="event_nest", prompt=("Nahlédnout do hnízda", "Look into the nest"), notes=[
                ("Hnízdo je ještě teplé. Leží v něm jedno bílé pírko.", "The nest is still warm. A single white feather lies in it."),
                ("Tráva kolem je mokrá, ačkoli nepršelo.", "The grass around it is wet, although it has not rained."),
                ("V bahně je otisk plovací blány a míří z kopce.", "A webbed footprint in the mud points downhill.")],
            goal=("Opuštěná hnízda", "Abandoned nests")),
        hunt(("Kdo žere vejce", "Who Is Eating the Eggs"),
            ("Husy jsou doma, ale vejce mizí. V noci jsem viděla velikého slizkého nenasytu, co je polyká i se slámou. Má kolem sebe celou družinu. Vyžeň je.",
             "The geese are home, but the eggs keep vanishing. Last night I saw a huge slimy glutton swallowing them straw and all. It travels with a whole retinue. Drive them out."),
            ("Děkuju! Klotylda ti posílá vejce. Tedy, posílám ho já, ona o tom neví.",
             "Thank you! Clotilda sends you an egg. Well, I send it, she does not know."),
            enemy="slime", count=3, champion=("Nenasyta", "The Glutton"), strength=1.8, goal=("Slizká stezka", "The slimy trail")),
    ])

    c.chain(1, person("Hostinský Kryštof", "Christopher the Innkeeper", "npc_baker"),
        ("Dneska je guláš. Ten hrnec aspoň nespadl.", "It is goulash today. At least that pot did not fall."), [
        delivery(("Večeře pro hlídku", "Supper for the Watch"),
            ("Hlídka stojí u prasklin od svítání a nikdo ji nevystřídal. Zabalil jsem jí pekáč s knedlíky. Dones ho, dokud se z něj kouří, a neochutnávej.",
             "The watch has stood by the cracks since dawn and nobody has relieved it. I packed a roasting tin with dumplings. Take it over while it steams, and no tasting."),
            to=person("Hlídač Ambrož", "Ambrose the Watchman", "npc_guard"), prompt=("Předat pekáč", "Hand over the tin"),
            found=("Ambrož: Knedlíky! A jeden chybí… No nic, byla to dlouhá cesta.", "Ambrose: Dumplings! And one is missing… Never mind, it was a long way.")),
        cache(("Výměna za soudek", "A Keg for a Chest"),
            ("Ze sklepa mi někdo odnesl soudek a místo něj nechal bednu, která tiká. Vyhodil jsem ji za humna, jenže se kolem ní slezli brouci. "
             "Odežeň je, otevři zámek a pověz mi, jestli to bouchne.",
             "Somebody took a keg from my cellar and left a ticking chest in its place. I threw it out past the barns, but beetles have gathered round it. "
             "Chase them off, open the lock and tell me whether it is going to explode."),
            ("Mosazné kolečko, které se točí samo? To ukaž Ludmile, ne mně. Já chci zpátky svůj soudek.",
             "A brass cog that turns by itself? Show that to Ludmila, not me. I just want my keg back."),
            enemy="bug", guards=2, found=("V bedně se samo otáčí mosazné kolečko. Tiká ve stejném rytmu jako zem.",
                "A brass cog turns by itself inside. It ticks in the same rhythm as the ground."), goal=("Tikající bedna", "The ticking chest")),
    ])

    c.chain(1, person("Kořenářka Apolena", "Apolena the Herb Woman", "npc_monk"),
        ("Kořeny rostou od středu země pryč. To ještě nikdo neviděl.", "The roots are growing away from the ground's middle. Nobody has ever seen that."), [
        scout(("Teplý kámen v trávě", "The Warm Stone in the Grass"),
            ("U cesty se přes noc udělal kruh povadlé trávy. Uprostřed trčí kámen. Zkus, jestli je ještě teplý. Mně "
             "se k němu nechce.",
             "A ring of wilted grass appeared by the path overnight, with a stone sticking up in the middle. See if "
             "it's still warm. I'd rather keep my distance."),
            ("Teplo jde zespodu? Potom chci vědět, co se pod námi tak zahřálo.",
             "Heat from below? Then I'd like to know what's been getting so hot down there."),
            object="rune_stone_1", prompt=("Sáhnout na kámen", "Touch the stone"),
            found=("Kámen je na dotek teplý. Ze škvíry pod ním stoupá horký vzduch.",
                   "The stone is warm to the touch. Hot air rises from a crack beneath it."),
            goal=("Kruh povadlé trávy", "The wilted ring")),
        cache(("Semínka za úsvitu", "Seeds at Dawn"),
            ("Schovala jsem truhličku se semeny poblíž pole, aby ji otřesy nerozbily. Teď u ní spí dva slizové a "
             "zámek se zadřel. Bez semen nebude na jaře heřmánek.",
             "I hid a little chest of seeds near the field to keep it safe from the tremors. Now two slimes sleep "
             "beside it and the lock has jammed. Without the seeds there'll be no camomile in spring."),
            ("Všechna jsou v pořádku, i ta modrá. Ta modrá nikdy nesázej po dešti, pamatuj si to.",
             "They are all fine, even the blue ones. Never plant the blue ones after rain, remember that."),
            enemy="slime", guards=2, prompt=("Uvolnit zadřený zámek", "Free the jammed lock"), goal=("Apolenina truhlička", "Apolena's little chest")),
    ])

    c.chain(1, TONIK, ("Ludmila říká, že do šachty smím až za rok. Už ho odpočítávám.", "Ludmila says I may go down the shaft in a year. I am counting."), [
        repair(("Vůz vzhůru koly", "Wheels to the Sky"),
            ("Při otřesu jsem převrátil vůz a teď s ním nikdo nehne. Bratranec Jíra to zkusil kouzlem. Můžeš mu "
             "pomoct, než mi za ten vůz zase někdo vynadá?",
             "My cart overturned in the tremor and nobody can move it. Cousin George tried with a spell. Can you help "
             "him before I get another earful about the cart?"),
            by=person("Bratranec Jíra", "Cousin George", "npc_villager"), obstacle="cart", prompt=("Opravit Jírovo kouzlo", "Fix George's spell")),
        hunt(("Klika od rumpálu", "The Winch Handle"),
            ("Ludmila mi svěřila kliku od rumpálu a skřeti mi ji sebrali. Zkoušejí jí roztáčet všechno, co má díru. "
             "Zažeň je a já ji Ludmile vrátím.",
             "Ludmila put me in charge of the winch handle and the goblins pinched it. They're trying to crank "
             "anything with a hole in it. Drive them off and I'll take it back to her."),
            ("Mám ji! Ludmila neřekla nic, ale dala mi vlastní přilbu. To u ní znamená hodně.",
             "Got it! Ludmila did not say a word, but she gave me a helmet of my own. From her, that means a lot."),
            enemy="goblin", count=2, goal=("Skřeti s klikou", "Goblins with the handle")),
    ])
