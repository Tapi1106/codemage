"""Kávová kompanie, oblast 1: kapitánka Johana přichází pěšky a zakládá první stanici."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide, show

JOHANA = person("Kapitánka Johana Přístavní", "Captain Joanna Harbour", "npc_knight")
KILIAN = person("Pražič Kilián Zrno", "Kilian Bean the Roaster", "npc_baker")


def fill(j):
    j.guild(("Kávová kompanie", "The Coffee Company"),
        ("Kapitánka Johana chce spojit království stanicemi, kde pocestný dostane teplý hrnek, postel a čerstvé zprávy. Jenže někdo prodává zboží, které vypadá stejně a stejné není.",
         "Captain Joanna wants to join the kingdom with stations where a traveller gets a warm mug, a bed and fresh news. Somebody, though, is selling goods that look the same and are not."),
        relic=("Boty dálkových cest", "Boots of the Long Road"), slot="boots")

    j.main("r1_main", ("První hrnek na kraji mapy", "The First Mug at the Edge of the Map"),
        ("Johana Přístavní přišla pěšky, bez lodi, zato v kapitánském klobouku. Stanici tu otevře, jen když jí vesnice uvěří, proto pomoz lidem s jejich malými trápeními. "
         "Cestu na sever pro karavany drží Strážce Typů.",
         "Joanna Harbour arrived on foot, without a ship but with her captain's hat. She can only open a station here if the village trusts her, so help people with their small troubles. "
         "The road north for the caravans is held by the Type Guardian."))
    j.main("r1_boss", ("Mýtné u severní brány", "The Toll at the North Gate"),
        ("Strážce Typů nepustí na sever jediný pytel. Jeho štít propustí jen pětinu síly tvých kouzel. Když sešle vlastní kouzlo, stiskni F a uprav jeho kód. "
         "Pokažené kouzlo jen zhasne. Když mu ale přepíšeš cíl na strážce, vrátí se k němu, zraní ho a na pár vteřin ho omráčí, a teprve pak udeř naplno. "
         "Dvojitý náboj se vrátí, jen když mu zároveň ubereš sílu na 40 nebo méně.",
         "The Type Guardian will not let a single sack go north. His shield lets through only a fifth of your spells' power. When he casts, press F and edit the code. "
         "A broken spell simply fizzles out. Point its target at the guardian, though, and it flies back, wounds him and stuns him for a few seconds, and that is when you strike with everything. "
         "The Double Charge only turns back if you also cut its power to 40 or less."))
    j.main("r1_meadow_patrol", ("Brouci v první zásilce", "Beetles in the First Shipment"),
        ("Kilián složil pytle se zrním na jižní louce a dva brouci si z nich udělali jídelnu. Jsou východně od hlídky. Zbav nás jich, než bude z kávy jen děravá pytlovina.",
         "Kilian left his sacks of beans on the south meadow and two beetles turned them into a dining room. They are east of the patrol. Get rid of them before the coffee is nothing but holey sacking."))

    j.chain(1, JOHANA, ("Tyhle boty šly od pobřeží až sem. Ještě půjdou.", "These boots walked here from the coast. They are not done yet."), [
        scout(("Dům se studnou", "The House with a Well"),
            ("O loď mě připravilo moře, ale nápad mi nechalo: stanice po celém království, kde pocestný dostane hrnek, postel a zprávy. První chce střechu a vodu. "
             "Na kraji vsi stojí opuštěná kolna, běž zjistit, jestli se v ní dá topit.",
             "The sea took my ship but left me an idea: stations all over the kingdom where a traveller gets a mug, a bed and news. The first one needs a roof and water. "
             "There is an empty cart shed at the edge of the village, go and see whether you can light a fire in it."),
            ("Komín táhne a ve dvoře je studna? Tak tady začínáme. Na rámu nade dveřmi bude viset naše cedule.",
             "The chimney draws and there is a well in the yard? Then this is where we start. Our sign will hang over that door."),
            object="notice_board", prompt=("Prohlédnout kolnu", "Inspect the shed"),
            found=("Komín je zanesený jen ptačím hnízdem a voda ve studni je čistá. Na dveřích visí stará cedule NA PRODEJ.",
                   "Nothing blocks the chimney but a bird's nest and the well water is clear. An old FOR SALE sign hangs on the door."),
            goal=("Opuštěná kolna", "The empty shed")),
        gather(("Zrní z převržené káry", "Beans from the Tipped Barrow"),
            ("Můj pražič Kilián vezl první pytle a na posledním kopci mu ujela kára. Posbírej pytlíky dřív, než z nich budou mít vrabci snídani. Kilián pozná zrno po zvuku, tak s nimi netřes.",
             "My roaster Kilian was carting the first sacks when the barrow ran away from him on the last hill. Gather the bags before the sparrows have them for breakfast. Kilian knows beans by their sound, so do not shake them."),
            ("Kilián zatřásl jedním pytlíkem u ucha a řekl: jižní svah, sklizeň po dešti. Netuším, jak to dělá, ale nikdy se neplete.",
             "Kilian shook one bag by his ear and said: southern slope, picked after rain. I have no idea how he does it, but he is never wrong."),
            object="crate", prompt=("Sebrat pytlík zrní", "Pick up a bag of beans"), count=4, goal=("Rozsypaný náklad", "The spilled load")),
        defend(("Noc s pražírnou", "A Night with the Roaster"),
            ("Kilián rozpálil pražičku a vůně se line na míli daleko. Obávám se, že ji ucítí i ten, kdo o kávu nestojí, jen o náš kotlík. "
             "Rozsviť lucernu u kolny a nikoho k ohni nepouštěj, dokud nebude první várka hotová.",
             "Kilian has fired up the roaster and the smell carries for a mile. I am afraid it will reach someone who does not care for coffee, only for our kettle. "
             "Light the lantern by the shed and let nobody near the fire until the first batch is done."),
            ("Várka je hotová a voní jako přístav ráno. Jen mi posel přinesl zprávu: v sousedním kraji někdo skoupil všechny pytle, platil hotově a jméno neřekl.",
             "The batch is done and smells like a harbour at dawn. A messenger brought news, though: somebody in the next county bought up every sack, paid in coin and gave no name."),
            object="lantern_post", prompt=("Rozsvítit lucernu a hlídat oheň", "Light the lantern and guard the fire"),
            waves=[("slime", 2), ("bug", 2)], goal=("Pražírna u kolny", "The roaster by the shed")),
    ], guild=True)

    j.chain(1, person("Mlynářka Dorota Kolečková", "Dorothy Wheel the Miller", "npc_villager"),
        ("Pytle počítám zpěvem. Když se splete melodie, chybí mi jeden.", "I count sacks by singing. If the tune goes wrong, one is missing."), [
        repair(("Kláda na mlýnské cestě", "The Log on the Mill Road"),
            ("Přes cestu k mlýnu leží kláda a můj pomocník na ni čaruje od snídaně. Kouzlo se mu někde plete, podívej se mu na ně, ať se dá zase jezdit s moukou.",
             "A log lies across the road to the mill and my helper has been casting at it since breakfast. The spell goes wrong somewhere, take a look so the flour can roll again."),
            by=person("Pomocník Vašík", "Wally the Helper", "npc_villager"), obstacle="log", prompt=("Opravit Vašíkovo kouzlo", "Fix Wally's spell")),
        cache(("Truhla pod vantroky", "The Chest under the Millrace"),
            ("Po babičce zbyla pod mlýnským náhonem truhla s mlýnkem na kávu. Teď u ní sedí dva slizové a zámek zarezl. Odežeň je a prolom zámek, Johana ten mlýnek potřebuje.",
             "Grandmother left a chest with a coffee mill under the millrace. Now two slimes sit by it and the lock has rusted shut. Drive them off and break the lock, Joanna needs that mill."),
            ("Mlýnek mele! Babička vždycky říkala, že káva spraví i špatné sousedy. Vezmu ho Johaně sama.",
             "The mill grinds! Grandmother always said coffee mends even bad neighbours. I will take it to Joanna myself."),
            enemy="slime", guards=2, found=("V truhle leží mosazný mlýnek a lístek: Mel pomalu, mluv pomalu.", "In the chest lies a brass mill and a note: Grind slowly, speak slowly."),
            goal=("Babiččina truhla", "Grandmother's chest")),
    ])

    j.chain(1, person("Stájník Vojta Uzdička", "Victor Bridle the Stableman", "npc_guard"),
        ("Koně mi říkají všechno. Dneska že jim vadí pondělí.", "The horses tell me everything. Today they object to Mondays."), [
        delivery(("Hrnek pro nočního hlídače", "A Mug for the Night Watchman"),
            ("Hlídač Bedřich usnul pod plotem tři noci po sobě. Johana uvařila zkušební hrnek, dones mu ho horký. Kdyby se ptal, co to je, řekni: první stanice.",
             "Frederick the watchman has fallen asleep under the fence three nights running. Joanna brewed a test mug, take it to him hot. If he asks what it is, say: the first station."),
            to=person("Hlídač Bedřich", "Frederick the Watchman", "npc_guard"), prompt=("Podat hrnek", "Hand over the mug"),
            found=("Bedřich: Fuj, hořké! … A proč vidím celou louku najednou? Dejte mi ještě.", "Frederick: Ugh, bitter! … And why can I see the whole meadow at once? Give me another.")),
        hunt(("Kdo plaší koně", "Who Frightens the Horses"),
            ("Koně se v noci plaší a u stáje jsou stopy od vlků a jeden otisk tlapy velké jako talíř. Vyžeň je, jinak Johana nedostane ani jeden povoz.",
             "The horses panic at night and by the stable there are wolf tracks and one paw print as big as a plate. Drive them out or Joanna will not get a single cart."),
            ("Koně žerou oves a mlčí, to je u nich velká chvála. Povoz pro Johanu bude do rána zapřažený.",
             "The horses are eating their oats in silence, which is high praise from them. Joanna's cart will be harnessed by morning."),
            enemy="wolf", count=3, champion=("Talířová Tlapa", "Platepaw"), strength=1.5, goal=("Stopy u stáje", "Tracks by the stable")),
    ])

    j.chain(1, person("Švadlena Jarmila Nitková", "Jarmila Thread the Seamstress", "npc_ada"),
        ("Špendlíky mám v klobouku. Na klobouk se nikdo nedívá, takže tam vydrží.", "I keep pins in my hat. Nobody looks at a hat, so they stay put."), [
        cache(("Účet za hrnky a postel", "The Bill for Mugs and Bed"),
            ("Johana chce, abych účet za stanici vedla já: hrnek stojí 3 mince a postel 5. Schránka s pokladnou se zavřela a stráží ji dva brouci. Prolom zámek a srovnej účet, ať nikoho neošidíme.",
             "Joanna wants me to keep the station's bill: a mug costs 3 coins and a bed 5. The strongbox has jammed shut and two beetles guard it. Break the lock and set the bill right so we cheat nobody."),
            ("Účet sedí na minci. Teď ho vyšiju na plátno a pověsím nade dveře, ať se nikdo nehádá.",
             "The bill comes out to the coin. I will embroider it and hang it over the door, so nobody argues."),
            enemy="bug", guards=2, found=("Schránka povolila a uvnitř leží Johanin první zisk: dvě mince a jeden knoflík.", "The box gives way and inside lies Joanna's first profit: two coins and a button."),
            own=task(("Účet: hrnek stojí 3, postel 5 za každou noc. Vrať celkovou cenu za hrnky a noci.",
                      "The bill: a mug costs 3 and a bed 5 per night. Return the total for the mugs and nights."),
                     entry="ucet", starter="int ucet(int hrnky, int noci) {\n    return hrnky * 3 + 5;\n}\n",
                     solution="int ucet(int hrnky, int noci) {\n    return hrnky * 3 + noci * 5;\n}\n",
                     tests=[show([2, 1], 11), show([1, 3], 18), hide([4, 0], 12)]),
            goal=("Zaseknutá pokladna", "The jammed strongbox")),
        riddle(("Zaoblený drobný", "The Rounded Coin"),
            ("Učednice Anežka si spočítala, kolik hrnků jde koupit za stříbrňáky, a teď se hádá s Johanou o zbytek. Poslechni ji a řekni jim, kdo má pravdu.",
             "My apprentice Agnes worked out how many mugs silver will buy and now argues with Joanna about the change. Hear her out and tell them who is right."),
            by=person("Učednice Anežka", "Agnes the Apprentice", "npc_villager"),
            question=("Johana tvrdí, že zbyde drobná. Co to vypíše?", "Joanna says there will be change left. What does it print?"),
            code="""
void main() {
    int mince = 17;
    int cena = 3;
    IO.println(mince / cena + " a " + mince % cena);
}
""",
            answers=["5 a 2", "5.66 a 0", "6 a 1", "2 a 5"],
            hint=("Obě čísla jsou celá, takže dělení zahodí zlomek. Zbytek je to, co na hrnek už nestačí.",
                  "Both numbers are whole, so division throws the fraction away. The remainder is what no longer buys a mug."),
            why=("Přesně tak. Pět hrnků a dvě mince zbudou v kapse.", "Exactly. Five mugs, and two coins stay in your pocket."),
            thanks=("Takže Johana měla pravdu. Nebudu to jí říkat dvakrát.", "So Joanna was right. I will not tell her twice.")),
    ])

    j.chain(1, person("Zvoník Prokop Hlásný", "Procopius Peal the Bell-ringer", "npc_elder"),
        ("Na jedno ucho neslyším. Proto zvoním oběma rukama.", "I am deaf in one ear. So I ring with both hands."), [
        gather(("Pozvánky ve větru", "Invitations on the Wind"),
            ("Johana mi dala pozvánky na otevření stanice a vítr mi je sebral z okna. Posbírej je z trávy, ať se o hrnku zdarma dozví i ti, co neslyší zvon.",
             "Joanna gave me invitations to the station's opening and the wind snatched them off my sill. Gather them from the grass so even those who cannot hear the bell learn of the free mug."),
            ("Všechny jsou tu, jen jedna je poslintaná od kozy. Ta už o otevření ví.",
             "All here, though one has been slobbered on by a goat. She already knows about the opening."),
            object="bush", prompt=("Vytáhnout pozvánku z keře", "Pull an invitation from a bush"), count=3,
            goal=("Poletující pozvánky", "Fluttering invitations")),
        repair(("Vůz s židlemi", "The Cart of Chairs"),
            ("Truhlář veze židle pro stanici, jenže mu vůz zapadl přesně doprostřed pěšiny a jeho kouzlo nic nezvedne. Pomoz mu, ať má pocestný na čem sedět.",
             "The carpenter is bringing chairs for the station, but his cart has sunk in the very middle of the path and his spell will not lift anything. Help him so travellers have somewhere to sit."),
            by=person("Truhlář Jindra", "Harry the Carpenter", "npc_smith"), obstacle="cart", prompt=("Opravit Jindrovo kouzlo", "Fix Harry's spell")),
    ])

    j.chain(1, person("Pradlena Bětka Mýdlová", "Betsy Suds the Washerwoman", "npc_baker"),
        ("Mydlím od rána. Kdo pije z mého hrnku, ten ho taky myje.", "I soap from dawn. Whoever drinks from my mug washes it too."), [
        delivery(("Čisté ručníky pro lůžko", "Clean Towels for the Bed"),
            ("Johana chce ve stanici postel a k posteli patří ručník. Mám jich pět vypraných, ale nesu koš prádla a nedám je z ruky na zem. Dones je cestářce, ať je pověsí.",
             "Joanna wants a bed at the station and a bed needs a towel. I have five washed ones, but my arms are full of laundry and they are not going on the ground. Take them to the road mender to hang up."),
            to=person("Cestářka Vlasta", "Vlasta the Road Mender", "npc_ada"), prompt=("Předat ručníky", "Hand over the towels"),
            found=("Vlasta: Voní po mýdle. Jeden si nechám na zpocené čelo, ostatní pověsím.", "Vlasta: They smell of soap. I will keep one for my sweaty brow and hang the rest.")),
        scout(("Bílá skvrna na prádle", "The Stain on the Washing"),
            ("Na šňůře za plotem mám prostěradlo se skvrnou, která tam ráno nebyla. Voní po kávě, ale Johana tam nechodí. Podívej se, co tam někdo nechal.",
             "A sheet on my line behind the fence has a stain that was not there this morning. It smells of coffee, yet Joanna never goes there. Have a look at what somebody left."),
            ("Cizí hrnek s nalepenou pečetí? Takovou pečeť jsem v téhle vsi neviděla. Ukážu ji Johaně.",
             "A stranger's mug with a stuck-on seal? I have never seen that seal in this village. I will show it to Joanna."),
            object="bush", prompt=("Prohledat keř pod šňůrou", "Search the bush below the line"),
            found=("V keři leží hliněný hrnek s vylisovanou rukou. Na dně zaschlá tmavá sedlina.", "In the bush lies a clay mug stamped with a hand. Dark dregs are dried to the bottom."),
            goal=("Prádelní šňůra", "The washing line")),
    ])
