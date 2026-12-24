"""Kávová kompanie, oblast 4: notář sepisuje smlouvu a v archivu pečetí se objeví dvojník."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
BENEDIKT = person("Notář Benedikt Paragraf", "Notary Benedict Clause", "npc_elder")


def fill(j):
    j.main("r4_main", ("Smlouva podle jedné šablony", "One Contract for Every Station"),
        ("Po třech stanicích chce Johana jednu smlouvu pro všechny, aby každá postup opakovala jako tatáž metoda. Notář Benedikt ji sepíše ve Městě, jenže knihovnu střeží Archivář a jeho nekonečné katalogy. "
         "Pomoz cechům města skládat kouzla z menších kouzel.",
         "After three stations Joanna wants one contract for all, so each repeats the same steps like the same method. Notary Benedict will draw it up in the City, but the library is held by the Archivist and his endless catalogues. "
         "Help the city's guilds build spells from smaller spells."))
    j.main("r4_boss", ("Katalog bez konce", "The Catalogue without End"),
        ("Archivář drží smlouvu zavřenou v katalogu, který se volá sám do sebe. Útočí metodami, kopiemi místo originálů a kletbami s více verzemi pod stejným jménem. "
         "Stiskni F a jeho kouzla rozbij: změň, co metodě posíláš, vezmi si zpátky, co vrací, nebo zavolej jinou přetíženou verzi.",
         "The Archivist keeps the contract shut in a catalogue that calls itself. He attacks with methods, with copies instead of originals and with curses of several versions under one name. "
         "Press F and break his spells: change what you pass the method, take back what it returns, or call a different overload."))

    j.chain(4, BENEDIKT, ("Smlouvu umím i zazpívat. Refrén je paragraf čtyři.", "I can sing a contract. The refrain is clause four."), [
        gather(("Listy z větru", "Pages from the Wind"),
            ("Kapitánka mi poslala smlouvu z hor a ta mi při čtení vylétla oknem. Posbírej listy, ať nechybí paragraf o poslední mléčné konvi. Ten je nejdůležitější.",
             "The captain sent me her contract from the hills and it flew out of the window while I was reading. Gather the pages so the clause on the last milk can is not missing. It is the most important one."),
            ("Listy jsou tu, i ten o mléčné konvi. Zazpívám ho při slavnosti.",
             "The pages are all here, the milk can clause too. I shall sing it at the feast."),
            object="bush", prompt=("Zvednout list smlouvy", "Pick up a contract page"), count=4, goal=("Rozfoukané listy", "Scattered pages")),
        riddle(("Jak se sčítají stanice", "Counting the Stations"),
            ("Písař Vít mi počítá, kolik stanic vznikne, když každá založí dvě další. Tvrdí, že to volá sebe sama a nikdy neskončí. Ověř, co opravdu vypíše.",
             "My scribe Vit counts how many stations arise if each founds two more. He claims it calls itself and never ends. Check what it really prints."),
            by=person("Písař Vít Inkoust", "Vit Ink the Scribe", "npc_teacher"),
            question=("Zarážka je na nule. Co program vypíše?", "The stop is at zero. What does the program print?"),
            code="""
int sit(int kroky) {
    if (kroky == 0) return 1;
    return 2 * sit(kroky - 1);
}

void main() {
    IO.println(sit(3));
}
""",
            answers=["8", "6", "4", "16"],
            hint=("Projdi volání po jednom. Každá úroveň zdvojnásobí to, co dostane zdola.",
                  "Walk the calls one by one. Each level doubles what comes back from below."),
            why=("Přesně. Jedna, dvě, čtyři, osm a zarážka to zastaví.", "Exactly. One, two, four, eight, and the stop ends it."),
            thanks=("Takže to skončí. Zapíšu si, že zarážka se vyplácí.", "So it does stop. I shall note that a stop pays off.")),
        scout(("Pečetní skříň", "The Seal Cabinet"),
            ("Smlouvu je potřeba opečetit a pečetě se v knihovně evidují. Jdi se podívat do evidence, jestli naše pečeť s hrnkem je ještě volná. Mám divný pocit.",
             "The contract needs sealing and seals are registered in the library. Go and look in the register whether our mug seal is still free. I have an odd feeling."),
            ("Skoro stejná pečeť, jen místo hrnku je ruka, zapsal R. L. Johana zbledla, vzala klobouk do ruky a odešla bez jediného slova.",
             "Nearly the same seal, only a hand in place of the mug, registered by R. L. Joanna went pale, took her hat in her hands and left without a word."),
            object="event_lectern", prompt=("Listovat v evidenci", "Leaf through the register"),
            found=("Na řádku pod naší pečetí stojí druhá: stejný kruh, stejná vlna, jen místo hrnku otevřená dlaň. Majitel R. L.",
                   "Under our seal is a second: same ring, same wave, only an open palm instead of the mug. Owner R. L."),
            goal=("Pečetní evidence", "The seal register")),
    ], guild=True)

    j.chain(4, person("Pekař Metoděj Kváskový", "Methodius Leaven the Baker", "npc_baker"),
        ("Kvásek krmím jako kočku. Ten ale nemňouká.", "I feed my sourdough like a cat. It does not meow."), [
        delivery(("Rohlíky pro první stolek", "Rolls for the First Table"),
            ("Mapař Felix má u kašny rozložený stolek pro kompanii a nic k jídlu. Upekl jsem mu tucet rohlíků, dones je, dokud křupou.",
             "Felix the mapmaker has set up the company's little table by the fountain with nothing to eat. I baked him a dozen rolls, take them while they crunch."),
            to=person("Mapař Felix Kompas", "Felix Compass the Mapmaker", "npc_teacher"), prompt=("Podat rohlíky", "Hand over the rolls"),
            found=("Felix: Dvanáct. Ne, jedenáct. Jeden jsem snědl na sever.", "Felix: Twelve. No, eleven. I ate one northwards.")),
        cache(("Recept v mouce", "The Recipe in the Flour"),
            ("Recept na kmínový chléb jsem schoval do bedny s moukou a teď ji hlídají dva brouci. Zámek je jednoduchý, ale já jsem z nich nesvůj.",
             "I hid my caraway bread recipe in a flour box and two beetles now guard it. The lock is simple, but they make me nervous."),
            ("Recept je v pořádku, jen voní po brouku. Upeču ho do smlouvy jako přílohu.",
             "The recipe is safe, only it smells of beetle. I shall bake it into the contract as an appendix."),
            enemy="bug", guards=2, found=("V mouce leží svitek s receptem a kresbou brouka, kterou nikdo nenakreslil.", "In the flour lies the recipe scroll with a drawing of a beetle that nobody drew."),
            goal=("Bedna s moukou", "The flour box")),
    ])

    j.chain(4, person("Lampářka Bohumila Plechová", "Bohumila Tin the Lamplighter", "npc_guard"),
        ("Lampy zapaluju popořadě. Jednou jsem začala od konce a celé město bylo zmatené.", "I light the lamps in order. I once began at the end and the whole town was confused."), [
        repair(("Balvan v uličce", "The Boulder in the Lane"),
            ("Kámen ze staré zdi spadl do uličky, kudy chodím se žebříkem. Sousedovic kluk na něj čaruje a jen se nadýmá. Podívej se na jeho kouzlo.",
             "A stone from the old wall fell into the lane where I carry my ladder. The neighbours' boy is casting at it and only puffs himself up. Look at his spell."),
            by=person("Sousedovic Honzík", "Johnny from Next Door", "npc_villager"), obstacle="rock_big", prompt=("Opravit Honzíkovo kouzlo", "Fix Johnny's spell")),
        defend(("Poslední lampa", "The Last Lamp"),
            ("Po setmění chodí kolem lucerny pobudové a rozbíjejí sklo. Dnes zapalujeme i nad novým stolkem kompanie, tak ji ubraň.",
             "After dark, ruffians circle the lamp and smash the glass. Tonight we also light one over the company's table, so hold it."),
            ("Sklo celé a stolek svítí. Kdo pije v noci, ať vidí, co pije.",
             "The glass is whole and the table glows. Whoever drinks at night should see what he drinks."),
            object="lantern_post", prompt=("Zapálit lampu a hlídat ji", "Light the lamp and guard it"),
            waves=[("bandit", 2), ("goblin", 2)], goal=("Lampa na rohu", "The corner lamp")),
    ])

    j.chain(4, person("Alchymista Kryštof Baňka", "Christopher Flask the Alchemist", "npc_monk"),
        ("Všechno nejdřív přiliju na sůl. Pak se uvidí.", "I pour everything onto salt first. Then we shall see."), [
        cache(("Recept na trvanlivou smetanu", "The Lasting Cream"),
            ("Vymyslel jsem smetanu, která vydrží celý den v povozu. Recept je ve skřínce a u ní slizové, co ji chtěli ochutnat. Otevři ji, ať můžu kompanii prodávat.",
             "I invented a cream that lasts a whole day on a cart. The recipe is in a casket and slimes wait beside it, wanting a taste. Open it so I can sell to the company."),
            ("Recept sedí, i poměry. Kompanie dostane smetanu, a já dostanu hrnek denně.",
             "The recipe checks out, ratios and all. The company gets cream and I get a mug a day."),
            enemy="slime", guards=2, prompt=("Uvolnit skřínku", "Free the casket"),
            own=task(("Stanice se zakládá rekurzí: v nultém kroku je jedna, v každém dalším dvojnásobek. Vrať počet stanic po daném počtu kroků.",
                      "Stations spread by recursion: at step zero there is one, each further step doubles it. Return the number of stations after the given steps."),
                     entry="sit", starter="int sit(int kroky) {\n    if (kroky == 0) return 0;\n    return 2 * sit(kroky - 1);\n}\n",
                     solution="int sit(int kroky) {\n    if (kroky == 0) return 1;\n    return 2 * sit(kroky - 1);\n}\n",
                     tests=[show([0], 1), show([3], 8), hide([1], 2)]),
            goal=("Skřínka s recepty", "The recipe casket")),
        hunt(("Vosí útok na cukr", "Raiders of the Sugar"),
            ("Do mé spižírny vtrhli potkaní zloději. Ne, brouci. Ti mi žerou cukr, který jsem slíbil kompanii. Vyžeň je.",
             "Rat thieves broke into my pantry. No, beetles. They are eating the sugar I promised the company. Drive them out."),
            ("Cukr je z poloviny zachráněný. Druhá polovina je už v broucích, ať je jim sladko.",
             "Half the sugar is saved. The other half is in the beetles, may they be sweet."),
            enemy="bug", count=4, champion=("Cukrový Kmotr", "The Sugar Baron"), strength=2.0, goal=("Cukrová spižírna", "The sugar pantry")),
    ])

    j.chain(4, person("Kočí Ondřej Ohlávka", "Andrew Halter the Coachman", "npc_merchant"),
        ("S koňmi mluvím, s lidmi jen troubím.", "I talk to horses. At people I only toot."), [
        repair(("Vůz s knihami", "The Book Cart"),
            ("Vezu do knihovny celý povoz knih a zapadl v bahně před branou. Knihovní pomocník na kola čaruje, ale kola jen vržou.",
             "I am hauling a whole cart of books to the library and it has bogged down by the gate. The library helper casts at the wheels but they only creak."),
            by=person("Pomocník Bartoloměj", "Barty the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Bartovo kouzlo", "Fix Barty's spell")),
        scout(("Vývěsní štít", "The Hanging Sign"),
            ("U kašny někdo pověsil štít s otevřenou rukou a lidé ho považují za náš. Jdi se podívat, co na něm stojí, než si ho splete i kapitánka.",
             "Someone hung a sign with an open hand by the fountain and people take it for ours. Go see what it says before even the captain mixes them up."),
            ("LEVNÁ RUKA, káva za polovic? Na nic, to nebude kvalitní. Ale lidé se o to poperou.",
             "CHEAP HAND, coffee half price? That will not be good stuff. But people will fight for it."),
            object="banner_2", prompt=("Přečíst štít", "Read the sign"),
            found=("Štít hlásá: Levná ruka, hrnek za polovic, už brzy. Stojí na čerstvě natřeném dřevě.", "The sign reads: Cheap Hand, a mug for half, coming soon. The wood is freshly painted."),
            goal=("Cizí štít u kašny", "The stranger's sign")),
    ])

    j.chain(4, person("Knihovní sluha Jaroslav Záložka", "Jerome Bookmark the Page", "npc_ada"),
        ("Záložky dávám do každé knihy, i do té, co nečtu.", "I put a bookmark in every book, including ones I never read."), [
        gather(("Vrácené knihy", "Overdue Books"),
            ("Kompanie si půjčila knihy o cestách a po celém nádvoří je rozházela. Posbírej je, než přijde Lexa a udělá z toho kázeňský spis.",
             "The company borrowed books on roads and strewed them all over the courtyard. Gather them before Lexa arrives and makes a disciplinary file of it."),
            ("Všechny kromě jedné, ta zůstala u Felixe pod hrnkem. To je u map obvyklé.",
             "All but one, which stayed under Felix's mug. That is usual with maps."),
            object="crate", prompt=("Sebrat knihy", "Pick up the books"), count=3, goal=("Rozházené knihy", "Scattered books")),
        riddle(("Kletba o dvou podobách", "A Curse of Two Faces"),
            ("Mistr Knihař má dvě metody se stejným jménem a učedníci se hádají, která se zavolá. Poslechni ho a zakonči hádku, než dojde na lepidlo.",
             "Master Binder has two methods of the same name and his apprentices quarrel over which one gets called. Hear him and end the quarrel before glue is involved."),
            by=person("Knihař Kornel", "Cornelius the Binder", "npc_smith"),
            question=("Stejné jméno, jiné parametry. Co se vypíše?", "Same name, different parameters. What is printed?"),
            code="""
String druh(int x) { return "cele"; }
String druh(double x) { return "necele"; }

void main() {
    int stran = 7;
    IO.println(druh(stran) + " " + druh(stran / 2.0));
}
""",
            answers=["cele necele", "cele cele", "necele necele", "necele cele"],
            hint=("Typ argumentu určí verzi metody. Co udělá dělení číslem 2.0?", "The argument type chooses the method. What does dividing by 2.0 give?"),
            why=("Přesně. Celé číslo jde k první, výsledek s desetinnou čárkou ke druhé.", "Exactly. The integer goes to the first, the decimal result to the second."),
            thanks=("Lepidlo zůstane v nádobě. Učedníci jdou zpátky k hřbetům.", "The glue stays in the pot. The apprentices return to their spines.")),
    ])
