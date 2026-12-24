"""Kávová kompanie, oblast 2: druhá stanice na rozcestí v lese a pravidla smlouvy."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task, trial
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")


def fill(j):
    j.main("r2_main", ("Stanice na lesním rozcestí", "A Station at the Forest Crossroads"),
        ("Druhou stanici chce Johana u rozcestí v Lese Podmínek, jenže tady se na každém kroku rozhoduje, kdo smí dál. Pomoz lesním lidem, ať se to kompanie naučí taky. "
         "Na severovýchodní mýtině hlídá Dvouhlavý Vlk, který žádný náklad nepustí.",
         "Joanna wants the second station by the crossroads in the Forest of Conditions, where at every step something decides who may go on. "
         "Help the forest folk so the company learns it too. In the north-eastern glade the Two-Headed Wolf lets no cargo pass."))
    j.main("r2_boss", ("Dvouhlavé mýto", "The Two-Headed Toll"),
        ("Vlk roztrhá každý pytel, který přes mýtinu projde. Každá hlava sesílá kouzlo s jinou podmínkou. "
         "Stiskni F a kouzla rozbij: změň nebo (||) na a zároveň (&&), smaž vykřičník, nebo přepiš větev ve switchi. Rozbité kouzlo vlka omráčí.",
         "The wolf tears up every sack that crosses the glade. Each head casts a spell with a different condition. "
         "Press F and break them: change or (||) to and (&&), delete the exclamation mark, or rewrite a branch in the switch. A broken spell stuns the wolf."))

    j.chain(2, JOHANA, ("Smlouvu nosím v klobouku. Tam ji nikdo nepromočí.", "I keep the contract in my hat. Nobody can get it wet there."), [
        scout(("Pařez na rozcestí", "The Stump at the Crossroads"),
            ("Vesnická stanice běží a hajný mi napsal, že vůně kávy došla až do lesa a u rozcestí by se hodila druhá. Stanice se otevře jen tomu, kdo splní smlouvu. "
             "Prohlédni velký pařez u křižovatky, chci vědět, jestli by unesl pult.",
             "The village station is running, and a gamekeeper wrote that the smell of coffee has reached the forest and a second one would do well at the crossroads. "
             "A station opens only to those who keep the contract. Look at the big stump by the junction, I want to know whether it could carry a counter."),
            ("Pevný jako smlouva. Sem přijde pult a nad něj cedule s pravidly.",
             "Solid as a contract. The counter goes here with a sign of rules above it."),
            object="event_stump", prompt=("Prozkoumat pařez", "Examine the stump"),
            found=("Do pařezu někdo vyřezal šipky do tří stran a u čtvrté křížek.", "Someone carved arrows into the stump for three directions and a cross for the fourth."),
            goal=("Rozcestní pařez", "The crossroads stump")),
        riddle(("Kdo dostane postel", "Who Gets the Bed"),
            ("Mapař Felix se k nám přidal, protože umí kreslit cesty, a hned se pohádal o pravidlo: postel dostane ten, kdo má smlouvu a zároveň pečeť. "
             "Poslechni si to pravidlo v kódu, ať ho napíšeme správně.",
             "Felix the mapmaker has joined us because he can draw roads, and is already arguing about a rule: a bed goes to whoever has a contract and also a seal. "
             "Hear the rule in code so we write it down right."),
            by=person("Mapař Felix Kompas", "Felix Compass the Mapmaker", "npc_teacher"),
            question=("Felix ukazuje na sever palcem a ptá se: co to vypíše?", "Felix points north with his thumb and asks: what does it print?"),
            code="""
void main() {
    boolean smlouva = true;
    boolean pecet = false;
    if (smlouva && pecet) IO.println("postel");
    else if (smlouva || pecet) IO.println("lavice");
    else IO.println("venku");
}
""",
            answers=["lavice", "postel", "venku", "lavice\nvenku"],
            hint=("Operátor && chce obě věci. Operátoru || stačí jedna.",
                  "The && operator wants both. The || operator needs only one."),
            why=("Přesně. Chybí pečeť, takže postel ne, ale smlouva stačí na lavici.", "Exactly. No seal means no bed, but a contract is enough for the bench."),
            thanks=("Lepší lavice než mráz. Napíšu to na tabuli.", "A bench beats frost. I will put it on the board.")),
        hunt(("Vlčí stopy u pultu", "Wolf Tracks at the Counter"),
            ("V noci se k našemu novému pultu přikradli vlci a jeden ukousl roh cedule. Kompanie chce, aby k nám pocestní chodili, ne aby od nás utíkali. Vyžeň je.",
             "Wolves crept up to the new counter overnight and one bit the corner off our sign. The company wants travellers coming to us, not running away. Drive them out."),
            ("Cedule je ohlodaná, ale čitelná. Včera u nás spal pocestný a ráno nevěděl, kudy přišel. Cestou si prý dal laciný hrnek kávy. Divné.",
             "The sign is gnawed but readable. A traveller slept here yesterday and in the morning could not say which way he had come. "
             "He said he had drunk a cheap mug of coffee on the road. Odd."),
            enemy="wolf", count=4, champion=("Ohryzaný", "Gnawer"), strength=1.8, goal=("Vlčí brloh", "The wolves' den")),
    ], guild=True)

    j.chain(2, person("Hajný Radim Parůžek", "Radim Antler the Gamekeeper", "npc_guard"),
        ("Vlk a pocestný se ve tmě pletou. Jen jeden z nich se ale ptá na cestu.", "A wolf and a traveller look alike in the dark. Only one of them asks the way."), [
        trial(("Runa na vlky", "The Wolf Rune"),
            ("Na stezce mám starou runu, která má varovat před vlky, jenže spustí poplach i na toho, kdo jen vrčí nebo jen chodí po čtyřech. Vlk dělá obojí najednou. Seřiď ji.",
             "I have an old rune on the trail that should warn of wolves, but it raises the alarm at anyone who only growls or only walks on four legs. "
             "A wolf does both at once. Tune it."),
            prompt=("Seřídit varovnou runu", "Tune the warning rune"),
            own=task(("Runa dostane, zda tvor vrčí, a počet nohou. Vlk vrčí a zároveň má čtyři nohy: vrať „vlk“, jinak „pocestný“.",
                      "The rune learns whether a creature growls and how many legs it has. A wolf growls and has four legs: return \"vlk\", otherwise \"pocestný\"."),
                     entry="hlas", starter="String hlas(boolean vrci, int nohy) {\n    return vrci || nohy == 4 ? \"vlk\" : \"pocestný\";\n}\n",
                     solution="String hlas(boolean vrci, int nohy) {\n    return vrci && nohy == 4 ? \"vlk\" : \"pocestný\";\n}\n",
                     tests=[show([True, 4], "vlk"), show([False, 4], "pocestný"), hide([True, 2], "pocestný")])),
        repair(("Zlomený smrk", "The Snapped Spruce"),
            ("Vichr mi položil smrk přes pěšinu do hájovny a kurýr s poštou se nedostane dál. Studentka lesnictví na něj kouzlí, ale marně. Pomoz jí.",
             "A gale laid a spruce across the path to my lodge and the courier with the post cannot get past. A forestry student is casting at it without luck. Help her."),
            by=person("Studentka Liběna", "Libby the Student", "npc_villager"), obstacle="log", prompt=("Opravit Liběnino kouzlo", "Fix Libby's spell")),
    ])

    j.chain(2, person("Houbař Cyril Lupínek", "Cyril Flake the Mushroom Picker", "npc_villager"),
        ("Čichám k houbám dřív, než je ochutnám. Některé to mají radši.", "I sniff mushrooms before I taste them. Some prefer it."), [
        gather(("Koše po lese", "Baskets about the Wood"),
            ("Když jsem utíkal před divočákem, vysypaly se mi tři koše. Posbírej houby dřív, než je ochutná někdo, kdo nečte varování. I ty červené s puntíky, jen je neolizuj.",
             "Fleeing a boar, I spilled three baskets. Gather the mushrooms before someone who ignores warnings tastes them. The red spotted ones too, just do not lick them."),
            ("Muchomůrky zahrabu, zbytek dostane Johana do polévky ke kávě. Zvláštní spojení.",
             "I will bury the toadstools, and Joanna gets the rest for a soup with the coffee. A strange pairing."),
            object="find_mushroom", prompt=("Sebrat houby", "Pick up the mushrooms"), count=3, goal=("Rozsypané koše", "Spilled baskets")),
        cache(("Houbařova skrýš", "The Mushroom Stash"),
            ("Sušené houby mám v bedně stranou od stezek a hlídají je dva vlci, jako by jim patřily. Zámek povolí jen dobře mířenému kouzlu.",
             "I keep my dried mushrooms in a box away from the paths, and two wolves guard them as if they owned them. The lock only gives way to a well-aimed spell."),
            ("Všechny jsou suché a voní lesem. Celou zimu budu Johaně za kávu platit houbami.",
             "Every one is dry and smells of the forest. I will pay Joanna in mushrooms for a whole winter of coffee."),
            enemy="wolf", guards=2, goal=("Bedna s houbami", "The mushroom box")),
    ])

    j.chain(2, person("Voskařka Hedvika Plamínková", "Hedwig Wick the Chandler", "npc_baker"),
        ("Svíčku poznám podle kouře. Těm, co čoudí, nevěřím.", "I know a candle by its smoke. I do not trust the smoky ones."), [
        delivery(("Lojové svíčky na noc", "Tallow Candles for the Night"),
            ("Na rozcestí bude po setmění tma jako v pytli a Johaně jsem slíbila svíčky. Vem je mapaři Felixovi, co jí tu kreslí cesty, ať je rozestaví, až bude stát pult.",
             "After dark the crossroads will be black as a sack and I promised Joanna candles. Take them to Felix, the mapmaker drawing her roads, to set out once the counter stands."),
            to=person("Mapař Felix Kompas", "Felix Compass the Mapmaker", "npc_teacher"), prompt=("Předat svíčky", "Hand over the candles"),
            found=("Felix: Osm svíček a jeden nedopalek. Nedopalek dám na sever, ať se nikdo neztratí.", "Felix: Eight candles and one stub. The stub goes on the north side so nobody gets lost.")),
        riddle(("Jak dlouho hoří", "How Long It Burns"),
            ("Můj pomocník si spočítal, na jak dlouho svíčky vystačí, a chce to mít zaplacené. Zkontroluj ho dřív, než mu zaplatím za nic.",
             "My helper has worked out how long the candles will last and wants to be paid for it. Check him before I pay for nothing."),
            by=person("Pomocník Slávek", "Stan the Helper", "npc_villager"),
            question=("Svíčky jsou tři. Co program vypíše?", "There are three candles. What does the program print?"),
            code="""
void main() { int svicky = 3;
    String zprava = switch (svicky) {
        case 1 -> "jedna noc";
        case 2 -> "víkend";
        case 3 -> "tři dny";
        default -> "celý týden";
    };
    IO.println(zprava);
}
""",
            answers=["tři dny", "víkend", "celý týden", "jedna noc"],
            hint=("Šipka ve switchi nepropadá dál. Hledej case, kde je číslo tři.",
                  "The arrow of a switch does not fall through. Look for the case that holds three."),
            why=("Přesně tak. Svíčky jsou tři, takže se použije jen větev pro trojku.", "Exactly. There are three candles, so only the branch for three runs."),
            thanks=("Takže tři dny. A já počítal s týdnem.", "So three days. And I was counting on a week.")),
    ])

    j.chain(2, person("Lesní kovář Oldřich Jiskra", "Old Spark the Woodland Smith", "npc_smith"),
        ("Kuju, dokud to zvoní. Tupé kladivo nezvoní.", "I strike while it rings. A blunt hammer does not ring."), [
        repair(("Vůz s kotlíkem", "The Cart with the Kettle"),
            ("Vezu do stanice nový měděný kotlík a kola se zasekla v koleji. Můj syn čaruje a kotlík ani necinkne. Oprav mu to, než se mu řemeslo znechutí.",
             "I am hauling a new copper kettle for the station and the wheels are stuck in a rut. My son is casting and the kettle does not even clink. Fix it for him before he sours on the craft."),
            by=person("Kovářův syn Mikeš", "Mike the Smith's Son", "npc_villager"), obstacle="cart", prompt=("Opravit Mikešovo kouzlo", "Fix Mike's spell")),
        defend(("Kovárna pod tlakem", "The Forge under Siege"),
            ("Zbojníci se dozvěděli, že kuju kotlík z mědi, a jdou si pro něj. Nesmí ho dostat, jinak bude Johana vařit kávu v botě.",
             "Bandits learned I am hammering a copper kettle and came for it. It must not fall into their hands or Joanna will be brewing coffee in a boot."),
            ("Kotlík je náš. Kdo chce pít z boty, ať si poslouží.",
             "The kettle stays ours. Whoever wants to drink from a boot is welcome to."),
            object="event_forge_blocks", prompt=("Postavit se ke kovárně", "Stand by the forge"),
            waves=[("bandit", 2), ("bandit", 3)], goal=("Kovářská výheň", "The smith's hearth")),
    ])

    j.chain(2, person("Cestovní kněz Silvestr", "Silvester the Wandering Priest", "npc_monk"),
        ("Žehnám všemu, co se hýbe. Co se nehýbe, prostě přeskočím.", "I bless whatever moves. What stays still I walk past."), [
        scout(("Zvon bez zvonice", "A Bell without a Tower"),
            ("V lese visí starý zvon na větvi a lidé říkají, že zvoní sám před bouří. Kompanie by ho mohla zavěsit u stanice. Podívej se, jestli drží.",
             "An old bell hangs from a branch in the wood and people say it rings by itself before a storm. The company could hang it at the station. See whether it holds."),
            ("Drží a je celý. Ať zvoní pocestným, když se blíží déšť.",
             "It holds and is sound. Let it ring for travellers when rain is coming."),
            object="event_bell", prompt=("Zkusit zvon", "Test the bell"),
            found=("Na srdci zvonu visí zapomenuté závaží s obrázkem ruky.", "A forgotten weight with the image of a hand hangs on the clapper.")),
        gather(("Poutní lístky", "Pilgrim Notes"),
            ("Poutníci nechávali u rozcestí vzkazy na kůře pro Johanu, jenže vítr je roznesl. Posbírej je a přečti, co píšou. Ať Johana ví, co jim chybí.",
             "Pilgrims left notes for Joanna on bark at the crossroads, but the wind scattered them. Gather them and read what they say. Joanna should know what they lack."),
            ("Chtějí teplo a suché boty a dva dokonce pravidlo, komu patří poslední knedlík. To nechám na Johaně.",
             "They want warmth, dry boots and, twice, a ruling on who gets the last dumpling. I shall leave that one to Joanna."),
            object="find_letter", prompt=("Přečíst kůru", "Read the bark"), notes=[
                ("Hrnek teplý, ale cestu jsem si ráno nepamatoval.", "The mug was warm, but in the morning I could not remember the road."),
                ("Postel ve vsi byla suchá. Děkuji, Johano.", "The bed in the village was dry. Thank you, Joanna."),
                ("Kdo má smlouvu a žádné mince, ať dostane aspoň lavici.", "Whoever has a contract and no coin should get a bench at least.")],
            goal=("Vzkazy na kůře", "Notes on bark")),
    ])
    j.chain(2, person("Sběračka borůvek Terezka", "Tess the Bilberry Picker", "npc_villager"),
        ("Jazyk mám fialový od rána do večera. Nikdo mi nevěří, že sbírám do koše.", "My tongue is purple from morning to night. Nobody believes I pick into the basket."), [
        cache(("Džem pro pocestné", "Jam for the Travellers"),
            ("Zásobu džemu jsem schovala do truhličky na kraji polí a našli ji dva skřeti. Johaně jsem slíbila skleničku ke snídani pro pocestné, tak mi ji vysvoboď.",
             "I hid my store of jam in a little chest at the edge of the fields and two goblins found it. I promised Joanna a jar for the travellers' breakfast, so please rescue it."),
            ("Džem je celý, jen skřeti ochutnali víčko. Ať se Johaně snídá sladce.",
             "The jam is whole, the goblins only licked the lid. May Joanna breakfast sweetly."),
            enemy="goblin", guards=2, goal=("Truhlička s džemem", "The jam chest")),
    ])
