"""Kávová kompanie, oblast 16: Kilián hledá směs, která nikomu nic nevezme."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

KILIAN = person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker")
ROZALIE = person("Madam Levná", "Madame Bargain", "npc_merchant")


def fill(j):
    j.main("r16_main", ("Směs, která nikomu nic nevezme", "A Blend that Takes Nothing"),
        ("Stanice běží, jen káva chutná, jako by v každém hrnku něco chybělo. "
         "Kilián jde hledat novou směs do Akademie Moderního Kouzlení, kde se ukazuje, že staré věci jdou dělat líp. Pomoz děkance a studentům.",
         "The station runs, only the coffee tastes as if something were missing from every mug. "
         "Kilian goes to find a new blend at the Academy, where old things are shown to be done better. Help the dean and her students."))

    j.chain(16, KILIAN, ("Tahle zrnka šustí jako stará písnička. Jen si nevzpomenu která.", "These beans rustle like an old song. Only I do not know which."), [
        gather(("Vzorky ze všech stanic", "Samples from Every Station"),
            ("Johana mi poslala po zrnku ze všech sedmnácti cest a kurýr je cestou rozsypal. Posbírej je, potřebuju slyšet každé zvlášť.",
             "Joanna sent a bean from every one of seventeen roads and the courier spilled them on the way. Gather them, I must hear each one alone."),
            ("Jedno šustí jako maminčina kuchyně. To je ono. Smíchám ho s horskou a lesní.",
             "One rustles like a mother's kitchen. That is it. I shall mix it with mountain and forest."),
            object="find_pouch", prompt=("Sebrat zrnko", "Pick up a bean"), notes=[
                ("Zrnko z vesnice. Voní po studni.", "A bean from the village. Smells of the well."),
                ("Horské zrnko. Voní po mracích.", "A mountain bean. Smells of clouds."),
                ("Zrnko z přístavu. Slané.", "A harbour bean. Salty."),
                ("Zrnko bez původu. Voní po mamince.", "A bean of no origin. Smells of mother.")],
            goal=("Rozsypaná zrnka", "The spilled beans")),
        riddle(("Dvě stejná zrnka", "Two Identical Beans"),
            ("Děkanka tvrdí, že dvě stejná zrnka nejsou totéž zrnko, a přesto si jsou rovna. Ať mi to docentka Lenka předvede.",
             "The dean says two identical beans are not the same bean, and yet they are equal. Let Dr Lena show me."),
            by=person("Docentka Lenka Výběrová", "Dr Lena Pick", "npc_teacher"),
            question=("Porovnává se dvakrát, pokaždé jinak. Co program vypíše?", "Compared twice, each time differently. What does the program print?"),
            code="""
record Zrno(String kraj) {}
void main() {
    var a = new Zrno("les");
    var b = new Zrno("les");
    IO.println((a == b) + " " + a.equals(b));
}
""",
            answers=["false true", "true true", "false false", "true false"],
            hint=("Dvě rovnítka se ptají, jestli je to tentýž objekt. Equals u záznamu porovná obsah.", "Two equals signs ask whether it is the same object. On a record, equals compares the contents."),
            why=("Přesně. Jsou to dva objekty se stejným obsahem.", "Exactly. Two objects with the same contents."),
            thanks=("Dva objekty a jeden obsah. Kilián ta zrnka může klidně smíchat.", "Two objects, one content. Kilian may mix those beans with a clear conscience.")),
        cache(("Pražička v klenutí", "The Roaster in the Vault"),
            ("Akademie má v bedně starou pražičku, která umí pražit potichu, a sedí u ní golem. Zámek chce vědět, jak silná směs z ní vyjde. Prolom ho, než si golem udělá kávu.",
             "The academy keeps an old quiet roaster in a box with a golem beside it. The lock wants to know how strong the blend will come out. Break it before the golem brews his own."),
            ("Pražička je jako nová. A první dávka voní po moři jako tehdy na Kometě. Takže to je ono. Budu jí říkat Pamětnice.",
             "The roaster is like new. And the first batch smells of the sea, as it did aboard Kometa. So that is it. I shall call it Remembrancer."),
            enemy="golem", guards=2,
            own=task(("Směs dostane sílu zrna. Nad 6 je „silná“, od 3 do 6 „jemná“ a pod 3 „slabá“. Použij switch nebo podmínky.",
                      "The blend gets the bean strength. Above 6 is \"silná\", from 3 to 6 \"jemná\", below 3 \"slabá\". Use a switch or conditions."),
                     entry="smes", starter="String smes(int sila) {\n    if (sila > 6) return \"silná\";\n    if (sila > 3) return \"jemná\";\n    return \"slabá\";\n}\n",
                     solution="String smes(int sila) {\n    if (sila > 6) return \"silná\";\n    if (sila >= 3) return \"jemná\";\n    return \"slabá\";\n}\n",
                     tests=[show([9], "silná"), show([3], "jemná"), hide([2], "slabá")]),
            goal=("Klenutí akademie", "The academy vault")),
    ], guild=True)

    j.chain(16, person("Děkanka Moderna", "Dean Moderna", "npc_elder"),
        ("Staré svitky skládám do krabic. Nové do hlavy.", "Old scrolls go in boxes. New ones into my head."), [
        repair(("Sloup v nádvoří", "A Column in the Court"),
            ("Kus sloupu spadl na cestu k posluchárně a studenti stojí venku. Můj asistent na něj kouzlí postaru. Pomoz mu to udělat po novém.",
             "A piece of column fell on the way to the lecture hall and students wait outside. My assistant casts the old way. Help him do it the new way."),
            by=person("Asistent Štěpán", "Steven the Assistant", "npc_villager"), obstacle="rock_big", prompt=("Opravit Štěpánovo kouzlo", "Fix Steven's spell")),
        delivery(("Referát o kávě", "A Paper on Coffee"),
            ("Napsala jsem, proč si po zapomněnce člověk nedokáže vybrat. Odnes to zkoušejícímu, ať to přečte dřív, než vypije další hrnek.",
             "I wrote why, after forgetwort, one cannot choose. Take it to the examiner before he drinks another mug."),
            to=person("Zkoušející Matylda", "Mathilda the Examiner", "npc_teacher"), prompt=("Předat referát", "Hand over the paper"),
            found=("Matylda: Skvělé. Zapomenutí nebere volbu, bere to, co by ji řídilo. Tu větu si přepíšu na čelo.", "Mathilda: Excellent. Forgetting takes not choice but what guides it. I shall write that on my brow.")),
    ])

    j.chain(16, person("Student Vlastimil Krabička", "Val Box the Student", "npc_villager"),
        ("Učím se na chodbě, v knihovně mi nechutná.", "I study in the corridor, the library does not suit me."), [
        scout(("Vývěska s recepty", "The Recipe Board"),
            ("Na vývěsce někdo nechal recept, který se jmenuje Pamatuj. Opiš mi ho, ať vím, jestli nepatří Levné ruce.",
             "Someone left a recipe named Remember on the board. Copy it so I know whether it belongs to the Cheap Hand."),
            ("Stojí tam jen: Kdo nalije, řekne co. Nic nezamlčí. To přece není recept, to zní jako slib.",
             "It says only: Whoever pours says what. Hides nothing. That is no recipe, it sounds like a promise."),
            object="notice_board", prompt=("Opsat recept", "Copy the recipe"),
            found=("Na papíru stojí jen: Kdo nalije, řekne co. Nic nezamlčí.", "The paper says only: Whoever pours says what. Hides nothing."),
            goal=("Vývěska", "The board")),
        hunt(("Havěť v knihovně", "Vermin in the Library"),
            ("Brouci mi z knih vytahali celou kapitolu o kávě. Vyžeň je, dnes večer mám zkoušku.",
             "Beetles have dragged the whole coffee chapter out of my books. Drive them off, my exam is tonight."),
            ("Kapitola je zpátky, i s otisky nožiček. Zkoušející to ocení, kafe miluje.",
             "The chapter is back with footprints. The examiner will like it, loving coffee as she does."),
            enemy="bug", count=6, champion=("Knižní Král", "Bookworm King"), strength=3.3, goal=("Broučí skrýš", "The beetle stash")),
    ])

    j.chain(16, person("Lektorka Apolena Tabulová", "Apolena Slate the Lecturer", "npc_ada"),
        ("Křídu lámu po každé větě. Přestávka je, když dojde.", "I snap chalk after each sentence. Break comes when it runs out."), [
        cache(("Křída za mřížkou", "Chalk behind Bars"),
            ("Mám zásobu křídy v bedně a hlídají ji kostlivci z anatomie. Prolom zámek, ať můžu učit.",
             "My chalk supply is in a box guarded by skeletons from anatomy. Break the lock so I can teach."),
            ("Křída je celá. Z jedné napíšu na zeď: Pamatujte si, za co platíte.",
             "The chalk is whole. With one I shall write on the wall: Remember what you pay for."),
            enemy="skeleton", guards=3, goal=("Bedna s křídou", "The chalk box")),
        defend(("Ochrana pražičky", "Guard the Roaster"),
            ("Kilián chce na nádvoří pražit novou směs a kdosi z bývalých prodavačů Levné ruky chce ukrást recept. Ubraň pražení.",
             "Kilian means to roast his new blend in the yard and some former Cheap Hand seller wants to steal the recipe. Guard the roasting."),
            ("Nová směs voní po celé Akademii. Zbojníci seděli a vzpomínali, kde nechali boty. Dobré znamení.",
             "The new blend scents the whole Academy. The bandits sat recalling where they had left their boots. A good sign."),
            object="event_crystal_socket", prompt=("Zapálit ochranný krystal", "Light the warding crystal"),
            waves=[("bandit", 4), ("golem", 2), ("bandit", 4)], goal=("Pražení na nádvoří", "Roasting in the yard")),
    ])

    j.chain(16, person("Knihovník Teodor Listovat", "Theodore Leaf the Librarian", "npc_monk"),
        ("Listuju pomalu a nahlas. Ostatní to prý ruší.", "I turn pages slowly and aloud. It disturbs others, I hear."), [
        delivery(("Směs pro tu druhou", "A Blend for the Other One"),
            ("Kilián poslal Madam hrneček nové směsi, dřív než ji ochutná kdokoli jiný. Zanes jí ho. Neříkej, co v něm je, to pozná sama.",
             "Kilian has sent Madame a cup of the new blend before anyone else tastes it. Take it to her. Say nothing of what is in it, she will know herself."),
            to=ROZALIE, prompt=("Podat hrneček", "Offer the cup"),
            found=("Madam Levná drží hrnek v dlaních, přičichne a postaví ho na zem. Řekne: Až budu sama.", "Madame Bargain holds the cup, sniffs and sets it down. She says: When I am alone."),
            goal=("Rozálie", "Rosalie")),
        repair(("Kmen na příjezdu", "The Trunk on the Drive"),
            ("Strom z parku spadl přes příjezd do knihovny a povozy s knihami čekají. Mladý knihař na něj kouzlí a nic. Pomoz mu.",
             "A park tree fell across the library drive and book carts wait. A young binder casts in vain. Help him."),
            by=person("Knihař Ondra", "Ollie the Binder", "npc_villager"), obstacle="log", prompt=("Opravit Ondrovo kouzlo", "Fix Ollie's spell")),
    ])

    j.chain(16, person("Kvestor Alois Sčítací", "Alan Tally the Bursar", "npc_merchant"),
        ("Šetřím na všem, hlavně na úsměvu.", "I save on everything, chiefly on smiles."), [
        cache(("Akademická pokladna", "The Academy Coffer"),
            ("Pokladna s příspěvkem na Kiliánovu směs se zasekla a sedí u ní zbojníci, kteří si myslí, že jim patří. Prolom zámek.",
             "The coffer with the money for Kilian's blend jammed and bandits sit by it as if it were theirs. Break it."),
            ("Peníze jsou v pořádku. Šetřím na všem, na paměti ale ne.",
             "The money is fine. I economise on everything, but not on memory."),
            enemy="bandit", guards=3, goal=("Akademická pokladna", "The academy coffer")),
        gather(("Rozsypané mince", "Spilled Coins"),
            ("Jak jsem běžel za zbojníky, rozsypal jsem cestou hrst mincí. Posbírej je, ať mi pokladna sedí.",
             "Chasing bandits I spilled a handful of coins along the way. Gather them so my coffer adds up."),
            ("Všechny. Jedna je s rukou, tu vrátím Rozálii. Jako vzpomínku, ne jako platidlo.",
             "All here. One bears a hand, I return it to Rosalie as a keepsake, not as money."),
            object="find_coins", prompt=("Sebrat minci", "Pick up a coin"), count=3, goal=("Mince podél cesty", "Coins along the way")),
    ])
