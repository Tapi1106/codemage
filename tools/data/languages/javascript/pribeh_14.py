"""Putovní divadlo Jiskra, oblast 14: Soud. Soudí se, komu patří hra, kterou napsali dva a hrálo deset."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

SEPTAL = person("Nápověda Šeptal", "Whisper the Prompter", "npc_monk")


def fill(js):
    js.main("r14_main", ("Přelíčení o jedné hře", "The Trial of a Play"),
        ("Echo si vzpomnělo na jméno Ignác Opona a Ignác se přihlásil k soudu dřív než my: tvrdí, že hra je jeho. Soudkyně Lex rozhoduje, co se stane, když se něco pokazí, "
         "a dobrý program špatný vstup nespadne, ale odmítne ho. Pomoz soudu, než přijde řada na náš spis.",
         "Echo remembered the name Ignac Curtain and Ignac brought the case to court before we could: he says the play is his. Judge Lex decides what happens when things go wrong, "
         "and a good program does not fall over on bad input but turns it away. Help the court before our file comes up."))

    js.chain(14, SEPTAL, ("Přísahal jsem, že budu mluvit nahlas. Je to nepříjemné, slyším se.", "I swore to speak up. It is unpleasant, I can hear myself."), [
        gather(("Staré plakáty jako důkaz", "Old Posters as Evidence"),
            ("Soud chce vědět, kdo hru napsal. Na starých plakátech stojí jména herců, ale autora nikde. Posbírej je po soudní chodbě, ať je soudkyně vidí pěkně za sebou.",
             "The court wants to know who wrote the play. The old posters list the players but never the author. Gather them from the court corridor so the judge sees them in order."),
            ("Čtyři plakáty, deset herců a žádný autor. Na tom nejstarším je pod jmény ustřižený kraj a na něm půlka slova: a napsal ho Ig…",
             "Four posters, ten players and no author. The oldest has a torn edge below the names with half a word on it: and written by Ig…"),
            object="banner_0", prompt=("Sebrat plakát", "Pick up the poster"), notes=[
                ("Plakát první sezony: Hraje Bára, Kašpar, Vendelín a sedm dalších.", "First season poster: Barbara, Kaspar, Wendel and seven others."),
                ("Plakát ze zimy: stejná jména a připsáno tužkou: moc dlouhý dialog.", "Winter poster: the same names and pencilled below: dialogue too long."),
                ("Plakát z jarmarku: jméno Ignác tu někdo začal psát a přeškrtl.", "Fair poster: somebody started writing Ignac and crossed it out."),
                ("Nejstarší plakát: pod jmény je ustřižený kraj a půlka slova.", "Oldest poster: under the names a torn edge and half a word.")],
            goal=("Plakáty v chodbě", "Posters in the corridor")),
        riddle(("Šeptalovo svědectví", "Whisper's Testimony"),
            ("Šeptal si sepsal, co řekne soudu, jako program, aby se nezakoktal. Advokát ale tvrdí, že mu vyjde něco jiného. Poraď mu, ať se před soudkyní nezakašle.",
             "Whisper has written his testimony as a program so he will not stammer. The advocate claims it prints something else. Tell him, so he does not cough before the judge."),
            by=SEPTAL,
            question=("Zašeptám to soudkyni. Co z programu vyjde?", "I shall whisper it to the judge. What does the program give?"),
            code="""
class SpisChyba extends Error {}
let r = "";
try { throw new SpisChyba("bez autora"); }
catch (e) {
    if (e instanceof SpisChyba) r = `zamítnuto ${e.message}`;
} finally { r += " hotovo"; }
console.log(r);
""",
            answers=["zamítnuto bez autora hotovo", "zamítnuto bez autora", "bez autora hotovo", "hotovo"],
            hint=("Zjisti, co se přiřadí po zachycení vlastní chyby, a nezapomeň na blok, který běží vždycky.", "See what gets assigned once the custom error is caught, and do not forget the block that always runs."),
            why=("Ano. Vlastní chyba se pozná podle třídy, zpráva se dosadí a finally vždycky připíše své hotovo.", "Yes. The custom error is recognised by its class, the message is put in and finally always adds its hotovo."),
            thanks=("Zamítnuto bez autora, hotovo. Tak zněl i můj sen o premiéře, když mi vypadl hlas.", "Rejected without author, done. My dream of the premiere sounded the same when my voice gave out.")),
        defend(("Spis pod ochranou", "Guard the File"),
            ("Skřeti, co prý pracují pro režiséra, chtějí spis s plakáty spálit dřív, než soudkyně domluví. Mám trému a neumím křičet. Ubraň stůl s důkazy.",
             "Goblins said to work for the director mean to burn the file of posters before the judge is done. I have stage fright and cannot shout. Defend the evidence table."),
            ("Soudkyně Lex rozhodla: hra patří tomu, kdo ji dohraje. Ignác odešel beze slova a Bára za ním běžela, no, ne dost rychle. Musíme napsat konec dřív než on.",
             "Judge Lex has ruled: the play belongs to whoever plays it to the end. Ignac left without a word and Barbara ran after him, well, not fast enough. We must write the ending before he does."),
            object="event_lectern", prompt=("Zavřít spis a bránit stůl", "Close the file and guard the table"),
            waves=[("goblin", 3), ("bandit", 2), ("goblin", 4)], goal=("Stůl s důkazy", "The evidence table")),
    ], guild=True)

    js.chain(14, person("Vrátný soudu Leopold Závada", "Leopold Snag the Porter", "npc_guard"),
        ("Na jméno se ptám dvakrát. Poprvé obvykle lžou.", "I ask a name twice. The first time people usually lie."), [
        repair(("Trám v soudní bráně", "The Beam in the Court Gate"),
            ("Ze stropu soudní brány spadl trám a nikdo se nedostane k přelíčení. Kolega to zkouší kouzlem, ale to se zadrhne na prvním špatném vstupu a dál nepokračuje. Opravíš mu ho?",
             "A beam fell from the court gate roof and nobody can get in for the hearing. A colleague tries a spell, but it chokes on the first bad input and goes no further. Will you mend it?"),
            by=person("Kolega Vilík", "Willie the Colleague", "npc_villager"), obstacle="log", prompt=("Opravit Vilíkovo kouzlo", "Fix Willie's spell")),
        delivery(("Jméno do seznamu", "A Name for the List"),
            ("Sestřenice stojí ve frontě s ranečkem a nemůže dál, dokud nedostanu její jméno. Ona mi ho ale nechce říct, protože jí ho režisér ukradl z plakátu. Dones jí moji cedulku, ať ho na ni napíše.",
             "My cousin waits in the queue with her bundle and cannot go on until I have her name. She will not tell me, the director stole it off a poster. Take her my slip so she can write it there."),
            to=person("Sestřenice Róza", "Rose the Cousin", "npc_villager"), prompt=("Předat cedulku", "Hand over the slip"),
            found=("Róza: Cedulka! Napíšu tam své jméno velkými písmeny, ať ho nikdo neukradne podruhé.", "Rose: A slip! I shall write my name in big letters so nobody steals it twice.")),
    ])

    js.chain(14, person("Kreslířka Antonie Uhlíková", "Antonia Charcoal the Court Artist", "npc_ada"),
        ("Kreslím všechny, i židle. Židle drží nejlépe.", "I draw everyone, chairs included. Chairs sit still best."), [
        gather(("Rozházené uhlíky", "Scattered Charcoal"),
            ("Při výslechu mi někdo kopl do krabičky a uhlíky se rozběhly po chodbě. Bez nich nenakreslím Ignáce, a jeho chci, protože se vůbec nehýbe. Posbírej je.",
             "During the questioning somebody kicked my box and the charcoal rolled down the corridor. Without it I cannot draw Ignac, and I want him, he never moves. Collect it."),
            ("Mám je. Teď ho nakreslím: smutný obličej a opona v ruce. Vypadá jako někdo, koho nikdo nepochválil.",
             "I have them. Now I shall draw him: a sad face and a curtain in his hand. He looks like someone nobody ever praised."),
            object="rock", prompt=("Sebrat uhlík", "Pick up the charcoal"), count=4, goal=("Uhlíky po chodbě", "Charcoal in the corridor")),
        scout(("Portrét, co mrká", "The Portrait That Blinks"),
            ("Nechala jsem na lavici nedokončený portrét Báry, a když jsem se vrátila, Bára na něm měla zavřené oči. To jsem nenakreslila. Podívej se, kdo mi do něj sahal.",
             "I left an unfinished portrait of Barbara on the bench and when I came back her eyes were shut. I did not draw that. Go and see who touched it."),
            ("Takže mi do kresby sahal ten druhý. Chce mít Báru se zavřenýma očima, a to mu nedovolíme.",
             "So it was the other one who meddled with my drawing. He wants Barbara with her eyes shut, and we shall not allow it."),
            object="bench", prompt=("Prohlédnout portrét", "Look at the portrait"),
            found=("Na portrétu má Bára zavřené oči a v koutě stojí tenkou tužkou: nevšimla si.", "In the portrait Barbara has shut eyes, and in the corner in fine pencil: she never noticed."),
            goal=("Lavice s portrétem", "The bench with the portrait")),
    ])

    js.chain(14, person("Vězeňský kuchař Bedřich Kaše", "Frederick Porridge the Gaol Cook", "npc_baker"),
        ("Solím od oka. Oko se někdy plete.", "I salt by eye. Sometimes the eye is wrong."), [
        hunt(("Brouci v kuchyni", "Beetles in the Kitchen"),
            ("V kuchyni se rozlezli brouci a skáčou do kaše, když se nedívám. Ten hlavní nosí na krovkách vařečku jako odznak. Vyžeň je, než je vydám u soudu.",
             "Beetles have spread through my kitchen and jump in the porridge when I look away. Their chief wears a spoon on its back like a badge. Drive them out before I serve them at court."),
            ("Kaše je bez hmyzu a bez soli. Obojí se dá napravit.",
             "The porridge is free of insects and free of salt. Both can be put right."),
            enemy="bug", count=4, champion=("Vařečkový Kapitán", "Spoon Captain"), strength=3.0, object="barrel", goal=("Vězeňská kuchyně", "The gaol kitchen")),
        cache(("Spižní truhla s porcemi", "The Rations Chest"),
            ("Porce pro svědky mám v truhle a zámek chce počet zapsaný jako text. Někdo sem napsal mínus dvě porce a brouci mu fandí. Zažeň je a otevři ji.",
             "The witnesses' rations are in a chest and the lock wants the count typed as text. Somebody typed minus two portions and the beetles cheered. Chase them off and open it."),
            ("Porce se vejdou, i ta pro Ignáce. Nenecháme nikoho u soudu o hladu, ani toho, kdo nás žaluje.",
             "The rations fit, even the one for Ignac. We leave nobody hungry at court, not even the one suing us."),
            enemy="bug", guards=2, prompt=("Zapsat počet na zámek", "Enter the count on the lock"), goal=("Spižní truhla", "The rations chest"),
            own=task(("Dostaneš počet porcí jako text. Vrať ho jako číslo. Když text není číslo nebo je číslo záporné, vrať -1. Nula je v pořádku.",
                      "You get the number of portions as text. Return it as a number. If the text is not a number or the number is negative return -1. Zero is fine."),
                entry="porce",
                starter="function porce(text) {\n    const n = Number(text);\n    if (Number.isNaN(n)) { return -1; }\n    return n;\n}\n",
                solution="function porce(text) {\n    const n = Number(text);\n    if (Number.isNaN(n) || n < 0) { return -1; }\n    return n;\n}\n",
                tests=[show(["5"], 5), show(["-2"], -1), hide(["abc"], -1), hide(["0"], 0)])),
    ])

    js.chain(14, person("Opisovačka Agáta Kopie", "Agatha Duplicate the Copyist", "npc_teacher"),
        ("Opisuju i svůj podpis. Pro jistotu dvakrát.", "I copy even my own signature. Twice to be safe."), [
        riddle(("Kdy spis zůstane otevřený", "When the File Stays Open"),
            ("Pomocnice mi napsala program na uzavírání spisů a tvrdí, že spis se zavře, i když se cestou něco pokazí. Podívej se, než to uvidí soudkyně.",
             "My assistant wrote a program for closing files and claims the file is shut even if something goes wrong on the way. Check before the judge sees it."),
            by=person("Pomocnice Dana", "Dana the Assistant", "npc_villager"),
            question=("Co program vypíše o spisu?", "What does the program print about the file?"),
            code="""
let stav = "otevřen";
function cti() {
    try { throw new Error("škrt"); }
    finally { stav = "zavřen"; }
}
try { cti(); } catch (e) { stav += `, ${e.message}`; }
console.log(stav);
""",
            answers=["zavřen, škrt", "otevřen, škrt", "zavřen", "otevřen"],
            hint=("finally běží, než se chyba dostane ven z funkce, a teprve pak ji chytá volající.", "finally runs before the error leaves the function, and only then does the caller catch it."),
            why=("Ano. finally nejprve spis zavře a teprve potom chyba doputuje k catch, který připíše svou zprávu.", "Yes. finally shuts the file first and only then the error reaches the catch, which adds its message."),
            thanks=("Zavřen, škrt. Přesně tak to píšu do knih, zavřeno a škrt za tím.", "Closed, strike. Exactly how I enter it in the ledger, closed, and a strike after it.")),
        cache(("Skříňka se soudními pečetěmi", "The Court Seal Cabinet"),
            ("Pečetě mám zamčené ve skříňce a vlci se u ní tváří, že jsou advokáti. Bez pečeti není žádný opis platný. Zažeň je a otevři ji.",
             "The seals are locked in a cabinet and wolves beside it are pretending to be advocates. No copy is valid without a seal. Drive them off and open it."),
            ("Pečetě jsou celé. Jednu otisknu Echu na záda, ať se ví, že patří jen sama sobě.",
             "The seals are whole. I shall press one on Echo's back, to show she belongs to nobody but herself."),
            enemy="wolf", guards=2, goal=("Skříňka s pečetěmi", "The seal cabinet")),
    ])

    js.chain(14, person("Šatnář Vilibald Věšák", "Wilibald Peg the Cloakroom Man", "npc_elder"),
        ("Kabáty věším podle barvy. Černých mám nejvíc, a ty jsou nejhorší.", "I hang coats by colour. I have mostly black ones, the worst."), [
        repair(("Balvan u šatny", "The Boulder by the Cloakroom"),
            ("Od hradby se odlomil balvan a zavalil šatnu, kde si Ignác odložil kabát z plakátů. Vnuk ho chce odsunout kouzlem, ale kouzlo ani nezačne. Pomůžeš mu?",
             "A boulder broke from the rampart and blocked the cloakroom where Ignac left his poster coat. My grandson wants to move it with a spell but it never even starts. Will you help him?"),
            by=person("Vnuk Kubík", "Jimmy the Grandson", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kubíkovo kouzlo", "Fix Jimmy's spell")),
        defend(("Kabáty a kulisy", "Coats and Scenery"),
            ("Kostlivci si chtějí vzít z věšáku kabát z plakátů a dát si ho na sebe. Kdyby si ho oblékli, budou tvrdit, že jsou autoři. Ubraň šatnu.",
             "Skeletons want to take the poster coat from my peg and put it on. If they do they will claim to be authors. Defend the cloakroom."),
            ("Kabát visí, kde má. V jeho kapse jsem našel lístek: Kdybyste mě jednou pochválili, neukradl bych nic.",
             "The coat hangs where it belongs. In its pocket I found a note: If you had praised me once, I would have stolen nothing."),
            object="banner_2", prompt=("Zavřít šatnu a bránit ji", "Shut the cloakroom and defend it"), waves=[("skeleton", 3), ("skeleton", 3), ("golem", 2)],
            goal=("Šatna soudu", "The court cloakroom")),
    ])
