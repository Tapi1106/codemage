"""Kávová kompanie, oblast 14: soud dvou sester a starší smlouva od maminky."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
BENEDIKT = person("Notář Benedikt Paragraf", "Notary Benedict Clause", "npc_elder")
ROZALIE = person("Madam Levná", "Madame Bargain", "npc_merchant")


def fill(j):
    j.main("r14_main", ("Sestry před soudem", "The Sisters before the Court"),
        ("Falešná forma z Kovárny přivedla obě sestry na Soud Výjimek. Soudkyně Lex rozhoduje, co se stane, když se něco pokazí: špatný vstup, chybějící důkaz, spis, který zůstal otevřený. "
         "Dobrý program na špatný vstup nespadne. Pomoz spisy uzavřít.",
         "The false mould from the Forge has brought both sisters to the Court of Exceptions. Judge Lex decides what happens when something goes wrong: bad input, missing evidence, a file left open. "
         "A good program does not crash on bad input. Help close the files."))

    j.chain(14, BENEDIKT, ("Zapamatuj si: smlouva bez dvou podpisů je jen dopis.", "Remember: a contract without two signatures is only a letter."), [
        scout(("Truhla po mamince", "Mother's Chest"),
            ("Formu máme a soud začíná zítra. Jenže Johana si vzpomněla na maminčinu truhlu, kterou prý nikdy nikdo neotevřel. Postavili ji tu na lavici, běž se na ni podívat.",
             "We have the mould and the trial starts tomorrow. But Joanna has remembered her mother's chest, supposedly never opened. It has been set on a bench here, go and look at it."),
            ("Na víku jsou vyryté dvě vlnky a hrnek a nápis: Otevřít spolu. Dojdu za Johanou, ať přivede sestru.",
             "Two waves and a mug are carved on the lid, with the words: Open together. I shall go to Joanna and have her fetch her sister."),
            object="bench", prompt=("Prohlédnout truhlu", "Inspect the chest"),
            found=("Truhla má dvě klíčové dírky a na víku dvě jména: Johana a Rozálie.", "The chest has two keyholes and two names on the lid: Joanna and Rosalie."),
            goal=("Lavice s truhlou", "The bench with the chest")),
        cache(("Dva zámky, jedna truhla", "Two Locks, One Chest"),
            ("Truhlu jsem nechal odnést stranou, jenže ji obsedli brouci a sestry se hádají, kdo odemkne první. Vyřeš to za ně. "
             "Zámek je od soudu a chce verdikt, který nespadne ani na prázdné jméno.",
             "I had the chest carried aside, but beetles have settled on it and the sisters argue who unlocks first. Settle it for them. "
             "The lock is a court one and wants a verdict that survives even a missing name."),
            ("Uvnitř je starší smlouva, o které nevěděla ani jedna. Co jedna postaví, patří oběma. A kdo nalije, řekne, co nalil.",
             "Inside is an older contract neither knew of. What one builds belongs to both. And whoever pours says what she pours."),
            enemy="bug", guards=3, found=("V truhle leží pergamen s maminčiným písmem: Co jedna postaví, patří oběma. Kdo nalije, řekne co.",
                   "A parchment in their mother's hand: What one builds belongs to both. Whoever pours names what."),
            own=task(("Když je jméno prázdné (null), vrať verdikt „neznámý“. Jinak „vinen“ pro Levnou ruku a „nevinen“ pro ostatní.",
                      "If the name is null return \"neznámý\". Otherwise \"vinen\" for the Cheap Hand and \"nevinen\" for others."),
                     entry="verdikt",
                     starter="String verdikt(String jmeno) {\n    return jmeno.equals(\"Levná ruka\") ? \"vinen\" : \"nevinen\";\n}\n",
                     solution="String verdikt(String jmeno) {\n    if (jmeno == null) return \"neznámý\";\n    return jmeno.equals(\"Levná ruka\") ? \"vinen\" : \"nevinen\";\n}\n",
                     tests=[show(["Levná ruka"], "vinen"), show([None], "neznámý"), hide(["Johana"], "nevinen")]),
            goal=("Maminčina truhla", "Mother's chest")),
        delivery(("Smlouva pro soudkyni", "The Contract for the Judge"),
            ("Soudkyně Lex nesmí dostat opis, jen originál. Dones jí ho, a kdyby se ptala na svědka, pošli ji za Pepíkem.",
             "Judge Lex must get no copy, only the original. Take it, and if she asks for a witness, send her to Joey."),
            to=person("Soudkyně Lex", "Judge Lex", "npc_elder"), prompt=("Předat smlouvu", "Hand over the contract"),
            found=("Lex: Přečteno. Starší smlouva ruší novější pečetě, a padělanou obzvlášť. Zkušební stanici postaví obě sestry spolu. Kdo nesouhlasí, dostane výjimku.",
                   "Lex: Read. An older contract voids newer seals, forged ones especially. Both sisters will build a trial station together. Anyone who objects gets an exception.")),
    ], guild=True)

    j.chain(14, person("Obhájce Bedřich Slovíčko", "Frederick Word the Advocate", "npc_teacher"),
        ("Obhajuju i kýbl. Ještě jsem nepotkal nevinný.", "I defend buckets too. I have never met an innocent one."), [
        riddle(("Kdo dostane poslední slovo", "Who Gets the Last Word"),
            ("Můj program hlásí, jak skončí spis. Bojím se, že skončí špatně. Zeptej se mé asistentky.",
             "My program reports how a file ends. I fear it ends badly. Ask my assistant."),
            by=person("Asistentka Olga", "Olga the Assistant", "npc_villager"),
            question=("V bloku try se sáhne do pole. Co se vypíše?", "Inside try the program reaches into an array. What is printed?"),
            code="""
void main() {
    int[] dukazy = {1, 2};
    try {
        IO.println(dukazy[2]);
    } catch (ArrayIndexOutOfBoundsException e) {
        IO.println("chybi");
    }
}
""",
            answers=["chybi", "2", "1", "3"],
            hint=("Pole má dvě hodnoty a indexy začínají nulou.", "The array has two values and indices start at zero."),
            why=("Přesně. Index dva je za koncem a výjimku chytne catch.", "Exactly. Index two is past the end and the catch takes the exception."),
            thanks=("Takže chybí důkaz. Budeme si ho muset opatřit.", "So evidence is missing. We must get some.")),
        repair(("Balvan před soudní síní", "The Stone before the Court"),
            ("Balvan se svalil přímo před dveře síně. Můj písař na něj čaruje a kámen jen mrká. Pomoz mu, ať nepropásneme stání.",
             "A boulder rolled right to the court door. My clerk casts at it and the stone only blinks. Help him, or we miss the hearing."),
            by=person("Písař Bonifác", "Boniface the Clerk", "npc_monk"), obstacle="rock_big", prompt=("Opravit Bonifácovo kouzlo", "Fix Boniface's spell")),
    ])

    j.chain(14, person("Soudní sluha Kliment Zvonek", "Clement Peal the Bailiff", "npc_guard"),
        ("Zvoním, když se má vstát. Vstanou i ti, co spí.", "I ring when they should rise. Folk rise even asleep."), [
        cache(("Obálky s důkazy", "Evidence Envelopes"),
            ("Důkazy jsou v bedně a tu teď obsadili kostlivci. Otevři ji, než soud začne.",
             "Evidence sits in a box skeletons now occupy. Open it before the court sits."),
            ("Obálky jsou celé. V jedné je list z Rozáliina sešitu. Ten bude mluvit za všechno.",
             "The envelopes are whole. One holds a page from Rosalie's notebook. It will say all there is to say."),
            enemy="skeleton", guards=2, goal=("Bedna s důkazy", "The evidence box")),
        defend(("Klacky před soudem", "Sticks at the Court"),
            ("Ze stanic obou sester sem přišli lidé a někteří si přinesli klacky. Zastav je, ať se k soudu dostanou jen se slovy.",
             "Folk from both sisters' stations have come, some with sticks. Stop them, so that only words get to court."),
            ("Dav si sedl na zem a čeká. Jeden roznáší chléb. Poprvé se nehádají.",
             "The crowd sat down on the ground to wait. One hands round bread. No quarrel for once."),
            object="banner_2", prompt=("Vztyčit soudní prapor", "Raise the court banner"),
            waves=[("bandit", 3), ("goblin", 4), ("wolf", 3)], goal=("Cesta k soudu", "The way to court")),
    ])

    j.chain(14, person("Zapisovatelka Vilemína Brková", "Wilma Quill the Recorder", "npc_teacher"),
        ("Zapisuju i vzdechy. Soudkyně říká, že je to moc.", "I record sighs too. The judge says it is too much."), [
        gather(("Spisy v trávě", "Files in the Grass"),
            ("Vítr mi sebral stránky protokolu. Posbírej je, ať soud ví, co kdo řekl.",
             "The wind snatched pages of my record. Gather them so the court knows who said what."),
            ("Mám všechny. Na jedné stojí, že Rozálie třikrát řekla nevím a pokaždé plakala.",
             "All here. One says Rosalie said I do not know thrice, and wept each time."),
            object="find_papers", prompt=("Zvednout list", "Pick up a page"), count=3, goal=("Stránky protokolu", "Pages of the record")),
        hunt(("Broučí sudiči", "Beetle Judges"),
            ("Brouci se mi nastěhovali pod lavici a ujídají slova z protokolu. Vyžeň je, ať soudkyně nečte díry.",
             "Beetles have moved in under my bench and are eating words off the record. Drive them out so the judge does not have to read holes."),
            ("Protokol je skoro celý, jen ve slově nevinen někdo ukousl první dvě písmena. Hned to opravím.",
             "The record is nearly whole, only somebody bit the word not off not guilty. I shall mend it at once."),
            enemy="bug", count=5, champion=("Slovožrout", "Word Eater"), strength=3.0, goal=("Broučí hnízdo", "The beetle nest")),
    ])

    j.chain(14, person("Stará svědkyně Barbora Kotvičková", "Barbara Anchor the Old Witness", "npc_villager"),
        ("Byla jsem na tom břehu, když ta loď šla dolů. Pamatuju si to, a to je moje smůla.", "I stood on that shore when the ship went down. I remember it, and that is my misfortune."), [
        delivery(("Dopis pro Rozálii", "A Letter for Rosalie"),
            ("Viděla jsem tu holku, jak ji sestra táhne z vody za límec. Napsala jsem to. Dej jí to do ruky.",
             "I saw that girl being dragged from the water by the collar. I wrote it. Put it in her hand."),
            to=ROZALIE, prompt=("Předat dopis", "Hand over the letter"),
            found=("Madam Levná čte dlouho. Pak dopis schová a řekne: Ne. Ještě ne.", "Madame Bargain reads long. Then hides the letter and says: No. Not yet."),
            goal=("Rozálie", "Rosalie")),
        scout(("Vrak na pobřeží", "The Wreck on the Shore"),
            ("Po té noci zbyl z Komety kus trupu. Leží u vysoké mohyly na břehu. Jdi se podívat, co na něm zůstalo.",
             "Of Kometa a piece of hull is left. It lies by the high cairn on the shore. Go see what remains on it."),
            ("Přeříznuté lano? Někdo ho řízl, aby tu druhou vytáhl. Na to se soud bude ptát.",
             "A cut rope? Somebody cut it to pull the other one out. The court will want to hear of that."),
            object="mountain_cairn", prompt=("Prohlédnout vrak", "Inspect the wreck"),
            found=("Na prkně stojí KOMETA a visí z něj přeříznuté lano.", "A plank reads KOMETA with a cut rope hanging."),
            goal=("Kus trupu", "The piece of hull")),
    ])

    j.chain(14, person("Soudní kovář Metod Zámečník", "Method Keys the Court Locksmith", "npc_smith"),
        ("Zámky nezlobí, jen se urážejí.", "Locks do not misbehave, they merely take offence."), [
        repair(("Vůz s důkazy", "The Evidence Wagon"),
            ("Vůz se sudy z Kovárny zapadl cestou k soudu a soud čeká. Vozka na něj kouzlí, ale kola jen skřípou. Pomoz mu.",
             "The wagon of casks from the Forge has sunk on the way to court and the court is waiting. The driver casts and the wheels only creak. Help him."),
            by=person("Vozka Cyril", "Cyril the Carter", "npc_merchant"), obstacle="cart", prompt=("Opravit Cyrilovo kouzlo", "Fix Cyril's spell")),
        cache(("Skříňka svědků", "The Witnesses' Casket"),
            ("Skříňka se starými výpověďmi svědků zůstala stát venku a sedí na ní slizový čmuchal. Zámek je starý a náladový. Otevři ho.",
             "The casket of old witness statements was left standing outside and a sniffing slime sits on it. The lock is old and moody. Open it."),
            ("Listiny jsou suché. Na poslední je Rozáliin dětský podpis s kulatým písmenem R.",
             "The papers are dry. The last bears Rosalie's childish signature with a round letter R."),
            enemy="slime", guards=2, goal=("Skříňka s protokoly", "The records casket")),
    ])
