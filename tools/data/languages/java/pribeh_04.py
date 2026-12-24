"""Kávová kompanie, oblast 4: notář sepisuje smlouvu a v archivu pečetí se objeví dvojník."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
BENEDIKT = person("Notář Benedikt Paragraf", "Notary Benedict Clause", "npc_elder")


def fill(j):
    j.main("r4_main", ("Smlouva podle jedné šablony", "One Contract for Every Station"),
        ("Po třech stanicích chce Johana jednu smlouvu pro všechny, aby každá dělala totéž, jako když pokaždé voláš stejnou metodu. "
         "Notář Benedikt ji sepíše ve Městě, jenže knihovnu střeží Archivář a jeho nekonečné katalogy. Pomoz cechům města skládat kouzla z menších kouzel.",
         "After three stations Joanna wants one contract for all, so that each does the same thing, like calling the same method every time. "
         "Notary Benedict will draw it up in the City, but the library is held by the Archivist and his endless catalogues. "
         "Help the city's guilds build spells from smaller spells."))
    j.main("r4_boss", ("Katalog bez konce", "The Catalogue without End"),
        ("Archivář drží smlouvu zavřenou v katalogu, který se volá sám do sebe. Útočí metodami, kopiemi místo originálů a kletbami s více verzemi pod stejným jménem. "
         "Stiskni F a jeho kouzla rozbij: změň, co metodě posíláš, nebo zavolej jinou přetíženou verzi.",
         "The Archivist keeps the contract shut in a catalogue that calls itself. "
         "He attacks with methods, with copies instead of originals and with curses of several versions under one name. "
         "Press F and break his spells: change what you pass to the method, or call a different overload."))

    j.chain(4, BENEDIKT, ("Smlouvu umím i zazpívat. Refrén je paragraf čtyři.", "I can sing a contract. The refrain is clause four."), [
        gather(("Listy z větru", "Pages from the Wind"),
            ("Kapitánka mi poslala smlouvu a ta mi při čtení vyletěla oknem. Posbírej listy, ať nechybí paragraf o poslední konvi mléka. Ten je nejdůležitější.",
             "The captain sent me her contract and it flew out of the window while I was reading. Gather the pages so the clause on the last can of milk is not missing. "
             "It is the most important one."),
            ("Listy jsou tu, i ten o konvi mléka. Zazpívám ho na slavnosti.",
             "The pages are all here, the milk can clause too. I shall sing it at the feast."),
            object="find_papers", prompt=("Zvednout list smlouvy", "Pick up a contract page"), count=4, goal=("Rozfoukané listy", "Scattered pages")),
        riddle(("Jak se sčítají stanice", "Counting the Stations"),
            ("Písař Vít mi počítá, kolik stanic vznikne, když každá založí dvě další. Tvrdí, že to volá sebe sama a nikdy neskončí. Ověř, co opravdu vypíše.",
             "My scribe Vit counts how many stations arise if each founds two more. He claims it calls itself and never ends. Check what it really prints."),
            by=person("Písař Vít Inkoust", "Vit Ink the Scribe", "npc_teacher"),
            question=("Metoda volá sama sebe. Co program vypíše?", "The method calls itself. What does the program print?"),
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
            why=("Přesně. Zarážka vrátí jedničku a cestou zpátky se zdvojí na dvojku, čtyřku a osmičku.", "Exactly. The stop returns one, and on the way back it doubles to two, four and eight."),
            thanks=("Takže to skončí. Zapíšu si, že zarážka se vyplácí.", "So it does stop. I shall note that a stop pays off.")),
        scout(("Pečetní skříň", "The Seal Cabinet"),
            ("Smlouvu je potřeba opečetit a pečetě se v knihovně evidují. Jdi se podívat do evidence, jestli naše pečeť s hrnkem je ještě volná. Mám divný pocit.",
             "The contract needs sealing and seals are registered in the library. Go and look in the register whether our mug seal is still free. I have an odd feeling."),
            ("Skoro stejná pečeť, jen s rukou místo hrnku, a zapsal ji jakýsi R. L. Johaně jsem to řekl. Zbledla, vzala klobouk do ruky a beze slova odešla.",
             "Nearly the same seal, only a hand in place of the mug, registered by one R. L. I told Joanna. She went pale, took her hat in her hands and left without a word."),
            object="event_lectern", prompt=("Listovat v evidenci", "Leaf through the register"),
            found=("Na řádku pod naší pečetí stojí druhá: stejný kruh, stejná vlna, jen místo hrnku otevřená dlaň. Majitel R. L.",
                   "Under our seal is a second: same ring, same wave, only an open palm instead of the mug. Owner R. L."),
            goal=("Pečetní evidence", "The seal register")),
    ], guild=True)

    j.chain(4, person("Pekař Metoděj Kváskový", "Methodius Leaven the Baker", "npc_baker"),
        ("Kvásek krmím jako kočku. Ten ale nemňouká.", "I feed my sourdough like a cat. It does not meow."), [
        delivery(("Rohlíky pro první stolek", "Rolls for the First Table"),
            ("Mapař Felix si pro kompanii rozložil stolek a nemá na něm nic k jídlu. Upekl jsem mu tucet rohlíků, dones je, dokud křupou.",
             "Felix the mapmaker has set up the company's little table with nothing on it to eat. I baked him a dozen rolls, take them while they are still crisp."),
            to=person("Mapař Felix Kompas", "Felix Compass the Mapmaker", "npc_teacher"), prompt=("Podat rohlíky", "Hand over the rolls"),
            found=("Felix: Dvanáct. Ne, jedenáct. Jeden jsem snědl, směrem na sever.", "Felix: Twelve. No, eleven. I ate one northwards.")),
        cache(("Recept v mouce", "The Recipe in the Flour"),
            ("Recept na kmínový chléb jsem schoval do bedny s moukou a teď ji hlídají dva brouci. Zámek je jednoduchý, ale já jsem z nich nesvůj.",
             "I hid my caraway bread recipe in a flour box and two beetles now guard it. The lock is simple, but they make me nervous."),
            ("Recept je v pořádku, jen voní po brouku. Přiložím ho ke smlouvě jako dodatek.",
             "The recipe is safe, only it smells of beetle. I shall attach it to the contract as an appendix."),
            enemy="bug", guards=2, found=("V mouce leží svitek s receptem a přes něj vedou stopy brouka, který ho zjevně četl.", "In the flour lies the recipe scroll, crossed by the tracks of a beetle that clearly read it."),
            goal=("Bedna s moukou", "The flour box")),
    ])

    j.chain(4, person("Lampářka Bohumila Plechová", "Bohumila Tin the Lamplighter", "npc_guard"),
        ("Lampy zapaluju popořadě. Jednou jsem začala od konce a celé město bylo zmatené.", "I light the lamps in order. I once began at the end and the whole town was confused."), [
        repair(("Balvan na obchůzce", "The Boulder on My Round"),
            ("Kámen ze staré zdi spadl na cestu, kudy chodím se žebříkem. Sousedovic kluk na něj čaruje, ale zatím jen funí. Podívej se na jeho kouzlo.",
             "A stone from the old wall fell on the path where I carry my ladder. The neighbours' boy is casting at it, but so far he only huffs and puffs. Look at his spell."),
            by=person("Sousedovic Honzík", "Johnny from Next Door", "npc_villager"), obstacle="rock_big", prompt=("Opravit Honzíkovo kouzlo", "Fix Johnny's spell")),
        defend(("Poslední lampa", "The Last Lamp"),
            ("Po setmění chodí kolem lucerny pobudové a rozbíjejí sklo. Dnes rozsvěcím i novou lampu pro stolek kompanie, tak ji ubraň.",
             "After dark, ruffians circle the lamp and smash the glass. Tonight I am also lighting a new one for the company's table, so defend it."),
            ("Sklo je celé a stolek svítí. Kdo pije v noci, ať vidí, co pije.",
             "The glass is whole and the table glows. Whoever drinks at night should see what is in the mug."),
            object="lantern_post", prompt=("Zapálit lampu a hlídat ji", "Light the lamp and guard it"),
            waves=[("bandit", 2), ("goblin", 2)], goal=("Nová lampa", "The new lamp")),
    ])

    j.chain(4, person("Alchymista Kryštof Baňka", "Christopher Flask the Alchemist", "npc_monk"),
        ("Všechno nejdřív přiliju na sůl. Pak se uvidí.", "I pour everything onto salt first. Then we shall see."), [
        cache(("Recept na trvanlivou smetanu", "The Lasting Cream"),
            ("Vymyslel jsem smetanu, která vydrží celý den na voze. Recept je ve skřínce a u ní slizové, co chtějí ochutnat. "
             "Otevři ji a spočítej mi, kolik stanic ji bude brát, až se rozrostou.",
             "I invented a cream that lasts a whole day on a cart. The recipe is in a casket and slimes wait beside it, wanting a taste. "
             "Open it and work out how many stations will be buying once they spread."),
            ("Recept i počty sedí. Kompanie dostane smetanu a já hrnek denně.",
             "The recipe and the numbers check out. The company gets cream and I get a mug a day."),
            enemy="slime", guards=2, prompt=("Uvolnit skřínku", "Free the casket"),
            own=task(("Stanice se zakládá rekurzí: v nultém kroku je jedna, v každém dalším dvojnásobek. Vrať počet stanic po daném počtu kroků.",
                      "Stations spread by recursion: at step zero there is one, each further step doubles it. Return the number of stations after the given steps."),
                     entry="sit", starter="int sit(int kroky) {\n    if (kroky == 0) return 0;\n    return 2 * sit(kroky - 1);\n}\n",
                     solution="int sit(int kroky) {\n    if (kroky == 0) return 1;\n    return 2 * sit(kroky - 1);\n}\n",
                     tests=[show([0], 1), show([3], 8), hide([1], 2)]),
            goal=("Skřínka s recepty", "The recipe casket")),
        hunt(("Brouci v cukru", "Raiders of the Sugar"),
            ("Do mé spižírny vtrhli zloději na šesti nohách. Brouci mi žerou cukr, který jsem slíbil kompanii. Vyžeň je.",
             "Six-legged thieves broke into my pantry. Beetles are eating the sugar I promised the company. Drive them out."),
            ("Cukr je z poloviny zachráněný. Druhá polovina je už v broucích, tak na zdraví.",
             "Half the sugar is saved. The other half is inside the beetles, so here's to their health."),
            enemy="bug", count=4, champion=("Cukrový Kmotr", "The Sugar Baron"), strength=2.0, goal=("Cukrová spižírna", "The sugar pantry")),
    ])

    j.chain(4, person("Kočí Ondřej Ohlávka", "Andrew Halter the Coachman", "npc_merchant"),
        ("S koňmi mluvím, na lidi jen troubím.", "I talk to horses. At people I only toot."), [
        repair(("Vůz s knihami", "The Book Cart"),
            ("Vezu do knihovny plný vůz knih a zapadl jsem s ním uprostřed cesty. Knihovní pomocník na kola čaruje, ale jen vržou.",
             "I am hauling a cartload of books to the library and have bogged down in the middle of the road. The library helper casts at the wheels but they only creak."),
            by=person("Pomocník Bartoloměj", "Barty the Helper", "npc_villager"), obstacle="cart", prompt=("Opravit Bartovo kouzlo", "Fix Barty's spell")),
        scout(("Cizí praporec", "The Stranger's Banner"),
            ("U cesty někdo vyvěsil praporec s otevřenou rukou a lidé ho mají za náš. Jdi se podívat, co na něm stojí, než si ho splete i kapitánka.",
             "Someone has put up a banner with an open hand by the road and people take it for ours. Go see what it says before even the captain mixes them up."),
            ("Levná ruka, káva za polovinu? To nebude nic dobrého. Ale lidé se o ni poperou.",
             "Cheap Hand, coffee at half price? That will be nothing good. But people will fight for it."),
            object="banner_2", prompt=("Přečíst praporec", "Read the banner"),
            found=("Praporec hlásá: Levná ruka, hrnek za polovinu, už brzy. Barva ještě lepí.", "The banner reads: Cheap Hand, a mug at half price, coming soon. The paint is still tacky."),
            goal=("Praporec u cesty", "The banner by the road")),
    ])

    j.chain(4, person("Knihovní sluha Jaroslav Záložka", "Jerome Bookmark the Page", "npc_ada"),
        ("Záložky dávám do každé knihy, i do té, co nečtu.", "I put a bookmark in every book, including ones I never read."), [
        gather(("Vrácené knihy", "Overdue Books"),
            ("Kompanie si půjčila knihy o cestách a cestou zpátky je poztrácela. Posbírej je, než přijde Lexa a udělá z toho kázeňský spis.",
             "The company borrowed books on roads and dropped them all the way back. Gather them before Lexa arrives and makes a disciplinary file of it."),
            ("Všechny kromě jedné, ta zůstala u Felixe pod hrnkem. To je u map obvyklé.",
             "All but one, which stayed under Felix's mug. That is usual with maps."),
            object="find_book", prompt=("Sebrat knihy", "Pick up the books"), count=3, goal=("Rozházené knihy", "Scattered books")),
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
