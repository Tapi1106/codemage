"""Kávová kompanie, oblast 5: pytle se stejnou pečetí a pilinami, Pepík musí přes vodu."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
PEPIK = person("Plavčík Pepík", "Joey the Deckhand", "npc_villager")


def fill(j):
    j.main("r5_main", ("Řada pytlů v bažině", "A Row of Sacks in the Swamp"),
        ("Do Bažiny Polí přišel celý vor pytlů s pečetí skoro jako od kompanie. Čarodějnice Runa říká, že Hydra v tůni má hlav celou řadu a za každou useknutou naroste další. "
         "Nauč se pracovat s celými řadami hodnot a pomoz lidem z bažiny, než se v pytlech utopí.",
         "A whole raft of sacks with a seal almost like the company's has arrived in the Swamp of Arrays. Witch Runa says the Hydra in the pool has a whole row of heads and grows another for each one cut off. "
         "Learn to work with whole rows of values and help the swamp folk before they drown in sacks."))
    j.main("r5_boss", ("Hydra nad nákladem", "The Hydra on the Cargo"),
        ("Hydra hlídá vor s pytli a útočí celými řadami: hlavu po hlavě z pole, jedem z textu a údery ze seznamu. "
         "Stiskni F a kouzla rozbij: změň meze cyklu, vyprázdni text, oslab údery v seznamu, nebo nech kouzlo sáhnout mimo pole.",
         "The Hydra guards the raft of sacks and attacks in whole rows: head after head from an array, poison from a string, strikes from a list. "
         "Press F and break the spells: change the loop bounds, empty the string, weaken the strikes in the list, or make a spell reach outside the array."))

    j.chain(5, PEPIK, ("Vodu nemusím. Moře mi už jednou ukázalo, jak umí být mokré.", "I do not like water. The sea has already shown me how wet it gets."), [
        gather(("Pytle v rákosí", "Sacks in the Reeds"),
            ("Kapitánka poslala mě, protože jsem prý drobný a opatrný. To druhé je pravda. V rákosí uvízly pytle s pečetí. Posbírej je, ať se na ně nemusím brodit.",
             "The captain sent me because I am small and careful. The second part is true. Sacks with the seal are stuck in the reeds. Gather them so I need not wade."),
            ("Uvnitř jsou samé piliny. Čichl jsem si a kýchl jako nikdy. Johana to musí vidět.",
             "It is sawdust inside. All of it. I sniffed and sneezed as never before. Joanna must see this."),
            object="find_pouch", prompt=("Vytáhnout pytel", "Fish out a sack"), count=4, found=("Z prvního pytle se sypou žluté piliny a na pečeti je místo hrnku ruka.",
                   "Yellow dust pours from the first sack, sawdust, and the seal has a hand instead of a mug."), goal=("Rákosí s pytli", "Reeds with sacks")),
        riddle(("Kolik je dřeva v pytlích", "How Much Wood Is in the Sacks"),
            ("Převozník Jetmar zvážil pytle a chce je spočítat programem. Zeptej se ho na to, než ho přemluvím, ať mě radši veze po souši.",
             "Jethro the ferryman has weighed the sacks and wants to count them with a program. Ask him, before I talk him into ferrying me across dry land."),
            by=person("Převozník Jetmar", "Jethro the Ferryman", "npc_merchant"),
            question=("Kolik pytlů je lehčích než deset?", "How many sacks are lighter than ten?"),
            code="""
void main() {
    int[] vahy = {12, 7, 10, 3, 15};
    int lehke = 0;
    for (int vaha : vahy) {
        if (vaha < 10) lehke++;
    }
    IO.println(lehke);
}
""",
            answers=["2", "3", "1", "4"],
            hint=("Desítka sama není menší než deset. Projdi řadu po jednom.", "Ten itself is not less than ten. Walk the row one by one."),
            why=("Přesně. Jen sedmička a trojka.", "Exactly. Only the seven and the three."),
            thanks=("Dva lehké pytle z pěti. Divná pilinová matematika.", "Two light sacks out of five. Strange sawdust arithmetic.")),
        cache(("Kompas mezi pytli", "The Compass among the Sacks"),
            ("V bedně mezi pytli cosi cinká a sedí na ní slizové. Kapitánka chce vědět, odkud pytle přišly a kolik jich je podezřele lehkých. Odežeň slizy a prolom zámek.",
             "Something clinks in a box among the sacks and slimes sit on it. The captain wants to know where the sacks came from and how many are suspiciously light. "
             "Drive the slimes off and break the lock."),
            ("Kompas a lístek: cesta je opsaná z druhé Felixovy mapy. Felix si nepamatuje, že by nějakou druhou kreslil.",
             "A compass and a slip: the route follows Felix's second map. Felix does not remember drawing any such thing."),
            enemy="slime", guards=3,
            own=task(("Pytel je podezřelý, když váží méně než 10. Vrať, kolik podezřelých pytlů je v poli.",
                      "A sack is suspicious if it weighs less than 10. Return how many suspicious sacks are in the array."),
                     entry="pilin", starter="int pilin(int[] vahy) {\n    int pocet = 0;\n    for (int i = 1; i < vahy.length; i++) {\n        if (vahy[i] < 10) pocet++;\n    }\n    return pocet;\n}\n",
                     solution="int pilin(int[] vahy) {\n    int pocet = 0;\n    for (int i = 0; i < vahy.length; i++) {\n        if (vahy[i] < 10) pocet++;\n    }\n    return pocet;\n}\n",
                     tests=[show([[3, 12, 8]], 2), show([[12, 15]], 0), hide([[]], 0)]),
            found=("Uvnitř je mosazný kompas a lístek s nákresem cesty přes bažinu.", "Inside are a brass compass and a slip sketching a route across the swamp."),
            goal=("Bedna mezi pytli", "The box among the sacks")),
    ], guild=True)

    j.chain(5, person("Rybářka Magdaléna Udičková", "Magdalene Hook the Fisher", "npc_villager"),
        ("Ryby nemluví, a proto je mám ráda.", "Fish do not talk, which is why I like them."), [
        delivery(("Uzený úhoř pro převozníka", "A Smoked Eel for the Ferryman"),
            ("Jetmar mi slíbil, že mě převeze, když mu dám uzeného úhoře. Já mám plné ruce sítí, dones mu ho ty.",
             "Jethro promised to ferry me if I give him a smoked eel. My hands are full of nets, so you take it to him."),
            to=person("Převozník Jetmar", "Jethro the Ferryman", "npc_merchant"), prompt=("Předat úhoře", "Hand over the eel"),
            found=("Jetmar: Tohle není úhoř, to je celá báseň. Zítra ji převezu dvakrát.", "Jethro: That is no eel, that is a poem. I shall ferry her twice tomorrow.")),
        cache(("Sítě pod pařezem", "Nets under the Stump"),
            ("Náhradní sítě mám v bedně u starého pařezu a teď ji obklíčili kostlivci. Prolom zámek, ať můžu zase lovit.",
             "My spare nets are in a box by the old stump and skeletons have surrounded it. Break the lock so I can fish again."),
            ("Sítě jsou celé. Kdyby se v nich chytila nějaká cizí pečeť, odnesu ji Johaně.",
             "The nets are whole. If some strange seal gets caught in them, I will take it to Joanna."),
            enemy="skeleton", guards=2, goal=("Bedna se sítěmi", "The net box")),
    ])

    j.chain(5, person("Kupec s bylinami Vavřín", "Lawrence Laurel the Herb Trader", "npc_merchant"),
        ("Bylinu poznám po čichu. Jednou jsem si přivoněl k rukavici a hned jsem věděl, co měl její majitel k obědu.", "I know a herb by its scent. Once I sniffed a glove and knew at once what its owner had had for lunch."), [
        repair(("Kláda v bažině", "The Log in the Swamp"),
            ("Na stezce bažinou mi leží kláda a s károu neprojdu. Kluk z chatrče na ni čaruje, ale jen se točí v blátě. Oprav to.",
             "A log lies across the path through the swamp and my barrow cannot pass. A lad from the hut casts at it but only spins about in the mud. Fix it."),
            by=person("Kluk z chatrče Luboš", "Lou from the Hut", "npc_villager"), obstacle="log", prompt=("Opravit Lubošovo kouzlo", "Fix Lou's spell")),
        hunt(("Slizáci v bylinách", "Slimes among the Herbs"),
            ("Tam, kde suším byliny, se usadili slizové a jeden už se na mě tváří jako majitel. Vyžeň je.",
             "Slimes have settled where I dry my herbs and one already looks at me as if he owned the place. Drive them out."),
            ("Byliny jsou v pořádku, jen pár listů načichlo slizem. Ty prodám levně Levné ruce, ať vědí, jaké to je.",
             "The herbs are fine, a few leaves smell of slime. Those I will sell cheap to the Cheap Hand, so they learn."),
            enemy="slime", count=4, champion=("Domácí Žbluňk", "Master Splosh"), strength=2.1, goal=("Sušárna bylin", "The drying ground")),
    ])

    j.chain(5, person("Koželužka Zdislava Podpadková", "Zdislava Heel the Tanner", "npc_baker"),
        ("Kůži hladím, dokud se neozve.", "I stroke the hide till it answers."), [
        cache(("Váčky na kávu", "Pouches for Coffee"),
            ("Johaně jsem slíbila kožené váčky na odměřenou kávu. Jsou v bedně, vedle které se uvelebil vlk, a já navíc zapomněla, jak se otevírá.",
             "I promised Joanna leather pouches for measured coffee. They are in a box with a wolf settled beside it, and on top of that I forget how it opens."),
            ("Váčky jsou tady. Dva si nechám a tři dostane Johana.",
             "The pouches are here. I keep two and Joanna gets three."),
            enemy="wolf", guards=2, prompt=("Prolomit bednu s váčky", "Break open the pouch box"), goal=("Bedna s váčky", "The pouch box")),
        scout(("Podivné značky na kůlech", "Odd Marks on the Posts"),
            ("Na kůlech u stezky se objevily značky křídou, vždycky dvě vedle sebe. Jdi se podívat, co znamenají, ať lidé nebloudí.",
             "Chalk marks have appeared on the posts by the path, always two side by side. See what they mean so folk do not stray."),
            ("Dvě stejné značky na dvou cestách? Kdo jde po jedné, skončí na druhé. Řeknu to v bažině každému.",
             "Two equal marks on two paths? Follow one and you end up on the other. I will tell everyone in the swamp."),
            object="mooring_post", prompt=("Porovnat křídové značky", "Compare the chalk marks"),
            found=("Obě značky ukazují na stejné místo, přestože vedou po různých stezkách.", "Both marks point to the same spot although they follow different paths."),
            goal=("Kůly s křídou", "The chalked posts")),
    ])

    j.chain(5, person("Runař Augustin Dlátko", "Augustine Chisel the Runesmith", "npc_smith"),
        ("Runy tesám po jedné. Celou řadu jsem ještě napoprvé nevytesal.", "I carve runes one by one. I have never got a row right first time."), [
        defend(("Runový kámen v tůni", "The Rune Stone in the Pool"),
            ("Runa na kameni brání vodě, aby zaplavila stezky a chatrče. Slizové ji chtějí odplavit. Postav se k ní a nepusť je blíž.",
             "A rune on the stone keeps the water from flooding the paths and huts. Slimes want to wash it away. Stand by it and keep them off."),
            ("Kámen stojí a chatrče jsou suché. Pepík říká, že do tůně by i vlezl, kdyby v ní nebyla voda.",
             "The stone stands and the huts are dry. Joey says he would even step into the pool, if there were no water in it."),
            object="rune_stone_1", prompt=("Aktivovat runový kámen", "Activate the rune stone"),
            waves=[("slime", 3), ("slime_blue", 2)], goal=("Runový kámen", "The rune stone")),
        repair(("Vůz s křídou", "The Chalk Wagon"),
            ("Vůz s křídou na runy zapadl v mokřině a dcera na něj čaruje, ale jen cáká bahnem. Pomoz jí.",
             "The wagon of chalk for runes has sunk in the mire and my daughter casts at it, only splashing mud. Help her."),
            by=person("Augustinova dcera Lída", "Augustine's Daughter Lida", "npc_ada"), obstacle="cart", prompt=("Opravit Lídino kouzlo", "Fix Lida's spell")),
    ])

    j.chain(5, person("Bahenní doktorka Ludmila Pijavková", "Doctor Ludmila Leech", "npc_monk"),
        ("Komáry nepočítám. Vedu si jen seznam těch drzých.", "I do not count mosquitoes. I only keep a list of the cheeky ones."), [
        scout(("Podivný polštář", "The Strange Pillow"),
            ("Jeden z mých pacientů kýchá od chvíle, co si koupil levný polštář. Jdi se podívat, čím je nacpaný. Tuším něco dřevěného.",
             "One of my patients has been sneezing since buying a cheap pillow. Go and see what it is stuffed with. I suspect something wooden."),
            ("Piliny se stejnou pečetí jako v pytlích? Takže Levná ruka prodává už i spaní.",
             "Sawdust under the same seal as the sacks? So the Cheap Hand now sells sleep too."),
            object="find_cloth", prompt=("Rozpárat polštář", "Unpick the pillow"),
            found=("V polštáři jsou piliny a lístek s nápisem: Vyspěte se levně.", "Inside the pillow are sawdust and a slip reading: Sleep cheaply."),
            goal=("Podivný polštář", "The strange pillow")),
        gather(("Léčivé mechy", "Healing Mosses"),
            ("Na to kýchání potřebuju mech ze tří pařezů, ale do bažiny sama nevlezu. Nasbírej mi ho, než mi pacient odkýchne střechu.",
             "For the sneezing I need moss from three stumps, but I will not wade in alone. Gather it before my patient sneezes the roof off."),
            ("Uvařím z něj odvar. Bude smrdět jako mokrý pes, takže zabere.",
             "I shall boil it down. It will stink like wet dog, so it is bound to work."),
            object="find_herbs", prompt=("Utrhnout mech", "Pick the moss"), count=3, goal=("Mech v bažině", "Swamp moss")),
    ])
