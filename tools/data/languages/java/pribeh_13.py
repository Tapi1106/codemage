"""Kávová kompanie, oblast 13: v Kovárně Paměti se razí falešné pečetě."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
BENEDIKT = person("Notář Benedikt Paragraf", "Notary Benedict Clause", "npc_elder")


def fill(j):
    j.main("r13_main", ("Pečetě z Kovárny", "Seals from the Forge"),
        ("Stopa od pilinových pytlů i od sudů ve skladech vede do Kovárny Paměti, kde se nic neztrácí a nic nekove dvakrát. Mistr kovář Brok ti ukáže rozdíl mezi kopií a přesunem. "
         "Johana tam hledá kadlub, ze kterého vypadly falešné pečetě.",
         "The trail of the sawdust sacks and the casks leads to the Memory Forge, where nothing is lost and nothing is forged twice. Master smith Brok shows you the difference between a copy and a move. "
         "Joanna seeks the mould that spat out the false seals."))

    j.chain(13, BENEDIKT, ("Pečeť přiznám jen té, co má zuby na správném místě.", "I own only the seal with its teeth in the right place."), [
        scout(("Výheň pro dvě pečetě", "A Hearth for Two Seals"),
            ("Ve Skladech našli dvě pečetidla a lístek z Kovárny. Jdi se podívat do staré výhně, jestli tam není forma. Kompanie má svoji pečeť jen jednu a nesmí mít dvojníka.",
             "The Warehouses gave up two seal dies and a slip from the Forge. Go look in the old hearth whether a mould lies there. The company has one seal and must not have a twin."),
            ("Dvě formy vedle sebe, jedna s hrnkem, druhá s rukou. Jenže ta s rukou je udělaná odlitím z naší. Takže nejdřív kopírovali.",
             "Two moulds side by side, one with the mug, one with the hand. But the hand mould was cast off ours. So first they copied."),
            object="event_forge_blocks", prompt=("Prohlédnout formy", "Inspect the moulds"),
            found=("Formy leží vedle sebe. Ta s rukou nese v rohu i naši značku, přebroušenou pilníkem.", "The moulds lie side by side. The hand one still bears our mark in a corner, filed away."),
            goal=("Stará výheň", "The old hearth")),
        cache(("Formy pod zámkem", "Moulds under Lock"),
            ("Formu musíme dostat k soudu a je v bedně. Stráží ji kostlivci, které někdo pro jistotu postavil. Prolom zámek.",
             "We must get the mould to court and it is in a box. Skeletons someone posted guard it. Break the lock."),
            ("Forma je naše. Zapsal jsem do protokolu přesně, co jsme viděli, a zapečetil jsem ho pečetí s hrnkem. Tou pravou.",
             "The mould is ours. I noted exactly what we saw and sealed it with the mug seal. The real one."),
            enemy="skeleton", guards=3,
            own=task(("Dostaneš pole s původními údaji pečetě. Vrať první hodnotu po zkoušce, ale originál nesmí zůstat změněný.",
                      "You get an array with the seal's original data. Return the first value after a test, without leaving the original changed."),
                     entry="puvodni", starter="int puvodni(int[] vzor) {\n    int[] zkouska = vzor;\n    zkouska[0] = zkouska[0] + 1;\n    return vzor[0];\n}\n",
                     solution="int puvodni(int[] vzor) {\n    int[] zkouska = new int[] {vzor[0]};\n    zkouska[0] = zkouska[0] + 1;\n    return vzor[0];\n}\n",
                     tests=[show([[7, 2]], 7), show([[0]], 0), hide([[41, 1]], 41)]),
            goal=("Bedna s formou", "The mould box")),
        delivery(("Forma do rukou soudu", "The Mould to Court Hands"),
            ("Johana mě prosila, abych formu donesl soudnímu zapisovateli, ale mé koleno to nezvládne. Dones ji, ať ji zapíše dřív, než se ztratí.",
             "Joanna asked me to take the mould to the court's recorder, but my knee will not manage. Carry it so he records it before it goes missing."),
            to=person("Soudní zapisovatel Ctirad", "Clerk Conrad", "npc_teacher"), prompt=("Odevzdat formu", "Hand over the mould"),
            found=("Ctirad: Zapsáno. Kovárna Paměti, pečetidlo, svědectví. Sudí z toho udělá peklo, a to myslím v dobrém.",
                   "Conrad: Recorded. Memory Forge, seal die, testimony. The judge will raise hell, kindly meant."),
            goal=("Zapisovatel", "The recorder")),
    ], guild=True)

    j.chain(13, person("Mistr Jaromír Žíhaný", "Master Jerome Temper", "npc_smith"),
        ("Železo poznám po barvě. Lidi po tom, jak ho chytí.", "I know iron by colour. People by how they grab it."), [
        repair(("Vůz s uhlím", "The Coal Wagon"),
            ("Uhlíř mi zapadl do škváry před kovárnou. Jeho syn na vůz zkouší kouzlo a nic. Zkus mu poradit.",
             "A charcoal man bogged down in cinders by the forge. His son tries a spell on the cart and gets nothing. Give him a hand."),
            by=person("Uhlířův syn Vašek", "Walt the Charcoal Man's Son", "npc_villager"), obstacle="cart", prompt=("Opravit Vaškovo kouzlo", "Fix Walt's spell")),
        cache(("Nářadí pod popelem", "Tools under the Ash"),
            ("Mistrovské kleště mám v truhle zasypané popelem a sedí na ní golemové. Odežeň je a otevři.",
             "My master tongs are in a chest buried in ash with golems atop. Chase them off and open it."),
            ("Kleště jsou tu. Na jedné čelisti je rytina ruky, kterou jsem neudělal. Někdo si je půjčil. To bych rád věděl kdo.",
             "The tongs are here. One jaw bears a hand engraving I did not make. Someone borrowed them. I would love to know who."),
            enemy="golem", guards=2, goal=("Popelová truhla", "The ash chest")),
    ])

    j.chain(13, person("Tavič Hubert Kotlík", "Hubert Crucible the Melter", "npc_villager"),
        ("Kov taju v klidu. Když se spěchá, vypálí mi obočí.", "I melt in peace. Rush and it takes my brows."), [
        gather(("Úlomky pečetí", "Seal Fragments"),
            ("Do tavicího kotle spadla pečetidla a kousky se rozlétly po dílně. Posbírej je, ať je neroztaví někdo jiný.",
             "Seal dies fell into the melting pot and shards flew round the shop. Gather them before someone else melts them."),
            ("Všechny mají dlaň na rubu. Takže těch pečetidel byly celé řady. Sklad i kovárna pracovaly spolu.",
             "All have a palm on the back. So there were whole rows of dies. The store and the forge worked together."),
            object="crystal_2", prompt=("Sebrat úlomek", "Pick up a shard"), count=4, goal=("Rozlétlé úlomky", "Flying shards")),
        riddle(("Kopie a originál", "Copy and Original"),
            ("Klenotnice Ludmila potřebuje vědět, jestli jí padělaný prsten zůstane i po opravě pravého. Poslechni si její program.",
             "Jeweller Ludmila needs to know whether her forged ring changes when the real one is mended. Hear her program."),
            by=person("Klenotnice Ludmila Očková", "Ludmila Loop the Jeweller", "npc_merchant"),
            question=("Kopie vznikne před přidáním. Co se vypíše?", "The copy is made before the addition. What is printed?"),
            code="""
void main() {
    var pravy = new ArrayList<>(List.of("hrnek"));
    var kopie = new ArrayList<>(pravy);
    pravy.add("ruka");
    IO.println(kopie.size() + " " + pravy.size());
}
""",
            answers=["1 2", "2 2", "1 1", "2 1"],
            hint=("Nový ArrayList si prvky opíše v tu chvíli. Co se změní potom?", "A new ArrayList takes its own copy at that moment. What changes later?"),
            why=("Přesně. Kopie vznikla dřív, než přibyla ruka.", "Exactly. The copy was made before the hand was added."),
            thanks=("Kopie zůstala poctivá. To je víc, než mohu říct o některých prstenech.", "The copy stayed honest. More than I can say of some rings.")),
    ])

    j.chain(13, person("Zkoušeč Šárka Prubířová", "Sarah Assay the Assayer", "npc_ada"),
        ("Zlato poznám kousnutím. Dnes mi vypadla plomba.", "I know gold by a bite. Today I lost a filling."), [
        hunt(("Golemí stráže", "Golem Sentries"),
            ("Falzifikátoři postavili ke dveřím golemy. Ti se neumějí ptát, jen mlátit. Vyřiď je, ať můžeme projít k váze.",
             "The forgers set golems at the door. They cannot ask, only clobber. Deal with them so we reach the scales."),
            ("Dveře jsou volné. Vážení ukáže, že jejich mince jsou z poloviny olovo.",
             "The door is clear. Weighing shows their coins are half lead."),
            enemy="golem", count=3, champion=("Kadlubový Obr", "Mould Giant"), strength=2.9, goal=("Střežené dveře", "The guarded door")),
        cache(("Váhy v bedně", "Scales in a Box"),
            ("Jemné váhy mám v bedně. Obsadili je slizové a zámek prská. Otevři to, než mi přiberou.",
             "My fine scales are in a box slimes occupy, the lock spitting. Open it before they gain weight."),
            ("Váhy jsou přesné. První mince z Levné ruky váží polovinu. A to je k soudu.",
             "The scales are true. The first Cheap Hand coin weighs half. That goes to court."),
            enemy="slime_blue", guards=2, goal=("Bedna s váhami", "The scales box")),
    ])

    j.chain(13, person("Pazourník Bořek Křesadlo", "Borek Flint the Fire Steward", "npc_guard"),
        ("Jiskru si schovávám v dlani. Pálí, ale drží.", "I keep a spark in my palm. It burns but stays."), [
        defend(("Obrana výhně", "Defence of the Hearth"),
            ("Padělatelé se vrátili s partou, aby rozbili formu. Zapal ochranný oheň a nepusť je k ní.",
             "The forgers came back with a gang to smash the mould. Light the ward fire and keep them off."),
            ("Forma v celku, parta pryč. Vrátit se už nezkusí, ví, že tu někdo nespí.",
             "The mould is whole, the gang gone. They will not try again knowing someone is awake."),
            object="torch", prompt=("Zapálit ochranný oheň", "Light the ward fire"),
            waves=[("bandit", 3), ("bandit", 4), ("golem", 2)], goal=("Výheň kovárny", "The forge hearth")),
        delivery(("Uhlí pro Broka", "Coal for Brok"),
            ("Mistr Brok potřebuje uhlí a ve dvou pytlích ho mám akorát. Zanes mu ho, já musím hlídat jiskru.",
             "Master Brok needs charcoal and I have just two sacks. Take it, I must mind the spark."),
            to=person("Mistr kovář Brok", "Master smith Brok", "npc_smith"), prompt=("Předat uhlí", "Hand over the coal"),
            found=("Brok: Pěkně pálí. V mé kovárně se nic neztrácí, i ty falešné formy jsem měl schované v zásuvce. Ber si je.",
                   "Brok: Burns well. Nothing is lost in my forge, the false moulds sat in a drawer. Take them.")),
    ])

    j.chain(13, person("Učnice Agáta Kadlubová", "Agatha Mould the Forge Girl", "npc_villager"),
        ("Kadluby čistím hřebíkem. Kladivo mi ještě nesvěří.", "I clean moulds with a nail. They do not trust me with a hammer yet."), [
        cache(("Otisky v hlíně", "Prints in the Clay"),
            ("V bedně jsou hliněné otisky všech pečetí, které mistr kdy udělal. Brouci je okousávají. Prolom zámek, ať se dá srovnat pravá s falešnou.",
             "A box holds clay prints of every seal the master ever made. Beetles gnaw them. Break the lock so the true and false can be compared."),
            ("Otisky sedí. Náš hrnek nikdo v kovárně neodlil dvakrát, ta ruka je cizí.",
             "The prints match. No one in the forge ever cast our mug twice, the hand is foreign."),
            enemy="bug", guards=2, goal=("Bedna s otisky", "The print box")),
        gather(("Zlomené hřebíky", "Bent Nails"),
            ("Po hádce padělatelů zůstala na zemi fůra zohýbaných hřebíků z jejich bedny. Seber je, než si na nich někdo propíchne boty.",
             "After the forgers quarrelled, a heap of bent nails from their crate lies about. Gather them before someone pierces a boot."),
            ("Hřebíky jsou pryč a na jednom je kus látky s rukou. Ten dám Benediktovi.",
             "The nails are gone and one carries a scrap of cloth with a hand. That goes to Benedict."),
            object="woodpile", prompt=("Sebrat hrst hřebíků", "Pick up a handful of nails"), count=3, goal=("Rozsypané hřebíky", "Spilled nails")),
    ])
