"""Kancelář ztracených záznamů, oblast 1: u dolní pece peče pekař, kterého ves nezná (docs/LANGUAGE_STORIES.md).

Pravidla světa, která drží všechny kapitoly:
- Koho někdo vyškrábe z královských knih, toho do rána všichni zapomenou. Žije dál, jen ho nikdo nezná,
  a když ho nikdo neosloví, zapomíná i sám na sebe.
- Hráč v žádné knize není, proto nezapomíná. Věci a psi si pamatují taky.
- Vymazaní vidí Bílého písaře: tichý člověk se jich ptá „Jak ti říkali doma?“, brouká ukolébavku s mezerou
  na místě jména a nechává po sobě bílý prach a papírovou lodičku.

Celá časová osa (ať kapitoly sedí):
- Před čtyřiceti lety, při Velké vodě: učeň Blažej Kolek škrtá zatopené domy a s nimi každého, kdo nemá dům
  zapsaný. Osmiletý Emil ho zapsaný neměl, Blažej ho měl doplnit „zítra“. Jeho matka Rozálie zapomene,
  jen dál prostírá pro dva a skládá lodičky, jako je skládala synovi.
- Dnes: Emil poprvé někoho vymaže a ten ho uvidí. Od té doby maže, aby nejedl sám.
- Noc na neděli (salaš, oblast 3): Blažej tvrdí, že byl do půlnoci sám v archivu. O půlnoci ale kupoval
  u Norberta pergamen (druhá účetní kniha). Po půlnoci se v archivu svítilo (Judita) a v půl jedné odtud vyšla
  bílá lucerna (Augustin). Ze čtyř klíčníků tam nebyl nikdo, takže tam byl pátý (oblasti 5 a 6).
- 7: vymazán Matěj, zbyl rukáv. 8 a 9: klíčníci mizí ze záznamů pod dohledem, takže to nejsou oni.
  10 až 12: prázdný řádek jako pozvánka, stopa lodiček, sklad jmen. 13: záznamy se vracejí celé.
  14: soud. 15: Blažejovo razítko a prázdná kolonka. 16: Rozálie. 17: jméno Emil.
"""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
PROKOP = person("Pekař Prokop", "Baker Prokop", "npc_baker")


def fill(s):
    s.guild(("Kancelář ztracených záznamů", "The Office of Lost Records"),
        ("Z královských knih mizí lidé a do rána si na ně nikdo nevzpomene. Kancelář ztracených záznamů hledá Bílého písaře, který je škrábe.",
         "People are vanishing from the royal books, and by morning nobody remembers them. The Office of Lost Records is hunting the White Scribe who scrapes them away."),
        relic=("Pečeť nalezených jmen", "Seal of Found Names"), slot="ring")

    s.main("r1_main", ("Strážce Typů na severu", "The Type Guardian in the North"),
        ("Stařešina přepočítal obyvatele a vychází mu o jednoho víc, než stojí v knize. Pomoz vesničanům s jejich drobnými kouzly, ať mají hlavu klidnou. "
         "Inspektorka z Kanceláře říká, že cesta za knihami vede na sever, kde v pevnosti čeká Strážce Typů.",
         "The elder has counted the villagers and gets one more than the book does. Help the villagers with their little spells so they can rest easy. "
         "The inspector from the Office says the trail of the books leads north, where the Type Guardian waits in his fortress."))
    s.main("r1_boss", ("Štít před severní cestou", "The Shield before the North Road"),
        ("Strážce Typů nepustí nikoho k severní cestě bez zkoušky. Jeho štít propustí jen pětinu síly tvých kouzel. Když sešle vlastní kouzlo, stiskni F "
         "a uprav ho. Pokažené kouzlo jen zhasne. Když mu ale místo sebe dáš jako cíl strážce, vrátí se k němu, ubere mu svou sílu a na pár vteřin ho omráčí. "
         "Teprve potom útoč naplno. Dvojitý náboj se odrazí jen tehdy, když mu zároveň stáhneš sílu nejvýš na 40.",
         "The Type Guardian lets nobody onto the north road without a trial. His shield lets through only a fifth of your spells' power. When he casts, press F "
         "and edit the spell. A broken spell just fizzles out. Make the guardian its target instead of yourself, though, and it flies back, takes its power out of "
         "him and stuns him for a few seconds. "
         "Then strike with all you have. The double charge only turns back if you also bring its power down to 40 at most."))
    s.main("r1_meadow_patrol", ("Brouci na louce", "Beetles on the Meadow"),
        ("Hlídka z jižní louky hlásí dva brouky. Sežrali jí zápisník se jmény pocestných, a to se teď nehodí. Najdeš je východně od hlídky.",
         "The patrol on the south meadow reports two beetles. They have eaten its notebook of travellers' names, which is bad timing just now. You will find them east of the patrol."))

    s.chain(1, OTYLIE, ("Tři páry brýlí a žádné nejsou na správném nose.", "Three pairs of spectacles and none of them on the right nose."), [
        scout(("Bílé místo v knize", "The White Spot in the Book"),
            ("Inspektorka Rejstříková, Kancelář ztracených záznamů. U dolní pece stojí člověk, tvrdí, že tu peče od dětství, a nikdo ve vsi ho nezná. "
             "Otevři na pultíku obecní knihu a hledej, jestli tam někdo nechybí. Já mám zrovna nasazené špatné brýle.",
             "Inspector Register, Office of Lost Records. There is a man at the lower oven who says he has baked here since he was a boy, and nobody in the village knows him. "
             "Open the village book on the lectern and see whether somebody is missing. I happen to have the wrong spectacles on."),
            ("Vyškrábané, ne vytržené. Ten, kdo to udělal, má knihy rád. Komu zmizí jméno, na toho všichni do rána zapomenou. Tebe v žádné knize nemám, takže ty nezapomeneš.",
             "Scraped, not torn. Whoever did this is fond of books. Whoever loses their name is forgotten by everyone by morning. I have you in no book at all, so "
             "you will not forget."),
            object="event_lectern", prompt=("Nalistovat obecní knihu", "Leaf through the village book"),
            found=("Mezi kovářem a švadlenou zeje bílý vyškrábaný řádek. V hřbetu knihy leží lodička složená z ústřižku pergamenu.",
                   "Between the smith and the seamstress gapes a white, scraped line. A boat folded from a sliver of parchment sits in the spine."),
            goal=("Obecní kniha", "The village book")),
        delivery(("Lístek se jménem", "A Slip with a Name"),
            ("Zapomenutý člověk začne časem zapomínat i sám na sebe, pokud ho nikdo neosloví. Na lístek píšu: Prokop, pekař od dolní pece. "
             "Dones mu ho, ať si ho připíchne nad díži, a řekni to jméno nahlas.",
             "A forgotten person slowly forgets themselves too, unless someone calls them by name. I am writing on this slip: Prokop, baker at the lower oven. "
             "Take it to him so he can pin it above his trough, and say the name out loud."),
            to=PROKOP, prompt=("Oslovit Prokopa a dát mu lístek", "Greet Prokop and hand him the slip"),
            found=("Prokop: Prokop. Jo, to jsem já. Včera u mě seděl takový bledý člověk, chtěl kůrku a ptal se, jak mi říkali doma. Potom si šeptal, že jemu taky nějak říkali.",
                   "Prokop: Prokop. Yes, that is me. Yesterday a pale sort of fellow sat by my oven, asked for a crust and wanted to know what they called me at "
                   "home. Then he whispered that they used to call him something too.")),
        cache(("Výuční list pod moukou", "The Certificate under the Flour"),
            ("Skřeti usoudili, že truhla po někom, koho nikdo nezná, nepatří nikomu, a odtáhli ji za humna. Uvnitř je Prokopův výuční list. "
             "Zažeň je a otevři zámek. Chce slyšet jméno i řemeslo v jedné řádce, s čárkou mezi nimi.",
             "The goblins decided that a chest belonging to nobody anyone knows belongs to nobody, and dragged it out past the barns. Prokop's certificate is inside. "
             "Chase them off and open the lock. It wants the name and the trade on one line, with a comma between them."),
            ("Papír si pamatuje, co ves zapomněla. Tu větu si zapiš. Z lesa mi právě píšou o chlapovi se psem, kterému prý nikdy žádný hajný nepatřil.",
             "Paper remembers what the village forgot. Write that sentence down. A letter has just come from the forest about a man with a dog, where apparently "
             "there never was a gamekeeper."),
            enemy="goblin", guards=2, found=("Výuční list: Prokop, pekař. Razítko cechu, datum a otisk palce od mouky.",
                "A journeyman's certificate: Prokop, baker. A guild stamp, a date and a floury thumbprint."),
            own=task(("Tabulka listek má sloupce jmeno a remeslo. Vypiš z každého řádku jeden text ve tvaru Prokop, pekař.",
                      "The table listek has the columns jmeno (name) and remeslo (trade). Print one text per row in the shape Prokop, pekař."),
                starter="SELECT jmeno\nFROM listek;\n",
                solution="SELECT jmeno || ', ' || remeslo\nFROM listek;\n",
                tests=[show_rows({"listek": table("jmeno remeslo", ["Prokop", "pekař"])}, [["Prokop, pekař"]]),
                       show_rows({"listek": table("jmeno remeslo", ["Zdena", "tkadlena"], ["Vít", "kolář"])}, [["Zdena, tkadlena"], ["Vít, kolář"]]),
                       hide_rows({"listek": table("jmeno remeslo")}, [], "prázdný lístek")]),
            goal=("Prokopova truhla", "Prokop's chest")),
    ], guild=True)

    s.chain(1, person("Mlynářka Dorota", "Dorothy the Miller", "npc_villager"),
        ("V účtech mi straší odběratel, kterého neznám.", "A customer I have never heard of is haunting my accounts."), [
        gather(("Pytle bez odběratele", "Sacks with No Buyer"),
            ("Semlela jsem tucet pytlů a teď nevím pro koho. Vůz mi je cestou vysypal a na každém je něco křídou. "
             "Posbírej je a čti, co tam stojí. Písmo je moje, jen si na něj nevzpomínám.",
             "I milled a dozen sacks and now I cannot tell for whom. My cart spilled them along the way and each one has something chalked on it. "
             "Gather them and read what it says. The handwriting is mine, I just do not remember writing it."),
            ("Pondělí, pátek, každý týden po tři roky. Takže existuje pekař, kterému meluju, a já ho neznám. Pošlu mu mouku dál, ať je to, kdo je.",
             "Mondays and Fridays, every week for three years. So there is a baker I mill for and I do not know him. I will keep sending the flour, whoever he is."),
            object="find_pouch", prompt=("Zvednout pytel", "Pick up the sack"), notes=[
                ("Na pytli stojí křídou: Dolní pec, jako vždycky.", "Chalked on the sack: Lower oven, as usual."),
                ("Tady je napsáno: hrubá, na chléb s kmínem.", "This one says: coarse, for the caraway bread."),
                ("A na posledním kolečko a pod ním: Prokopovi do pondělka.", "And on the last one a circle with: for Prokop by Monday.")],
            goal=("Vysypané pytle", "The spilled sacks")),
        repair(("Vůz s moukou mezi stromy", "The Flour Cart among the Trees"),
            ("Teď mi ten vůz uvázl napříč mezi stromy a sedláci na mouku čekají. Můj Péťa se ho snaží odsunout kouzlem, ale vůz se ani nehne. Podívej se mu na to.",
             "Now the cart is wedged among the trees and the farmers are waiting for their flour. My Peter is trying to push it with a spell, but it will not budge. "
             "Have a look for him."),
            by=person("Dorotin syn Péťa", "Dorothy's son Peter", "npc_villager"), obstacle="cart", prompt=("Opravit Péťovo kouzlo", "Fix Peter's spell")),
    ])

    s.chain(1, person("Zvoník Václav", "Wenceslas the Bell-ringer", "npc_elder"),
        ("Zvoním v šest, ať se děje, co se děje.", "I ring at six, come what may."), [
        scout(("Uzlík navíc", "One Knot Too Many"),
            ("U zvonu visí šňůra a na ní za každého obyvatele jeden uzlík. Mám to tak po dědovi. Dneska mi jeden přebývá. "
             "Dojdi tam a spočítej je, kolena už mě neposlouchají.",
             "A cord hangs by the bell with one knot for every villager. My grandfather did it that way. Today there is one too many. "
             "Go over and count them, my knees have stopped taking orders."),
            ("Takže o jednoho víc než v knize. Uzlík neškrábu. Kdo ho tam má, ten tu žije, i kdybych na jeho jméno nepřišel.",
             "One more than in the book, then. I will not untie it. Whoever has a knot there lives here, even if I cannot think of his name."),
            object="event_bell", prompt=("Spočítat uzlíky", "Count the knots"),
            found=("Uzlíků je o jeden víc než lidí v obecní knize. Ten přebytečný je celý od mouky.",
                   "There is one knot more than there are people in the village book. The spare one is white with flour."),
            goal=("Zvon se šňůrou", "The bell with the cord")),
        hunt(("Lepkavé provazy", "The Sticky Ropes"),
            ("Slizy se uhnízdily v provazech, co suším venku, a olizují je. Ráno jsem zazvonil a zvon udělal jenom čvacht. Vyžeň je i s tím velkým.",
             "Slimes have settled on the ropes I hung out to dry and they are licking them. This morning I rang and the bell only went splotch. Drive them out, the big one too."),
            ("Zvon zase zvoní a ne čvachtá. Zítra v šest se probudí celá ves, i ti, co by radši spali.",
             "The bell rings again instead of squelching. Tomorrow at six the whole village will wake, even those who would rather not."),
            enemy="slime", count=3, champion=("Lepkavý Kostelník", "The Sticky Sexton"), strength=1.5, goal=("Sušené provazy", "The drying ropes")),
    ])

    s.chain(1, person("Švadlena Liduška", "Liddy the Seamstress", "npc_villager"),
        ("Komu jsem to proboha šila tu zástěru s písmenem P?", "Whoever did I sew that apron with a P for?"), [
        cache(("Knoflíky v truhličce", "Buttons in the Little Chest"),
            ("Truhličku s knoflíky mi obsadili brouci a zámek se zakousl. Bez knoflíků nedošiju ani jedny kalhoty. Zažeň je a zámek přemluv.",
             "Beetles have taken over my button chest and the lock has bitten shut. Without buttons I cannot finish a single pair of trousers. Chase them off and talk the lock round."),
            ("Všechny knoflíky tu jsou. I jeden navíc, bílý od mouky. Ten si nechám na tu zástěru.",
             "All the buttons are here. And one extra, white with flour. I will keep it for that apron."),
            enemy="bug", guards=2, goal=("Truhlička s knoflíky", "The button chest")),
        riddle(("Látka na zástěry", "Cloth for Aprons"),
            ("Na zástěru padnou tři lokte látky. Neteř mi to spočítala na tabulce a já jí nevěřím. Co vypíše její dotaz?",
             "One apron takes three ells of cloth. My niece worked it out on a slate and I do not believe her. What does her query print?"),
            by=person("Neteř Anička", "Niece Annie", "npc_ada"),
            question=("Co se vypíše?", "What gets printed?"),
            code="SELECT jmeno || ' ' || (lokty / 3)\nFROM latka;",
            tables={"latka": table("jmeno lokty", ["Liduška", 11])},
            answers=["Liduška 3", "Liduška 3.66666666666667", "Liduška 4", "Liduška|3"],
            hint=("Obě čísla jsou celá. A dvě svislé čáry nedělají nový sloupec.", "Both numbers are whole. And two vertical bars do not make a new column."),
            why=("Jedenáct děleno třemi jsou v celých číslech tři celé zástěry a zbytek zahodí.", "In whole numbers eleven divided by three is three full aprons and "
            "the rest is dropped."),
            thanks=("Tři zástěry! A dva lokty zbydou na kapsy. Teta mi teď musí koupit koláč.", "Three aprons! And two ells left for pockets. Auntie owes me a cake now.")),
    ])

    s.chain(1, person("Včelař Jindřich", "Henry the Beekeeper", "npc_merchant"),
        ("Včely poznají každého. Žádnou knihu k tomu nepotřebují.", "Bees know everybody. They need no book for it."), [
        defend(("Úly u vody", "The Hives by the Water"),
            ("Včely letí k dolní peci jako každé ráno a brouci si toho všimli. Táhnou na úly. Postav se k nim a nepusť je k medu.",
             "My bees fly to the lower oven every morning as usual, and the beetles have noticed. They are marching on the hives. Stand by them and keep them off the honey."),
            ("Med je náš. A víš co? Včely dál létají pro drobky ke dveřím toho neznámého pekaře. Ty vědí, ke komu patří.",
             "The honey is ours. And do you know what? The bees still fly to that stranger's door for crumbs. They know whose door it is."),
            object="barrel", prompt=("Zazvonit na plech a bránit úly", "Bang the tin and guard the hives"),
            waves=[("bug", 3), ("bug", 2), ("slime", 2)], goal=("Včelín", "The apiary")),
        repair(("Balvan na cestě za vodou", "The Boulder on the Water Path"),
            ("Včelám nosím vodu a na cestu, kudy s ní chodím, se skutálel balvan. Sousedka má na něj kouzlo, jenže někde v něm drhne.",
             "I carry water to my bees and a boulder has rolled onto the path I take. My neighbour has a spell for it, but something in it snags."),
            by=person("Sousedka Madlenka", "Neighbour Maud", "npc_ada"), obstacle="rock_big", prompt=("Opravit sousedčino kouzlo", "Fix the neighbour's spell")),
    ])

    s.chain(1, person("Pasáček Honzík", "Johnny the Shepherd Boy", "npc_villager"),
        ("Ovce počítám po dvou, jinak u toho usnu.", "I count sheep in twos, otherwise I fall asleep."), [
        riddle(("Ovce do dvojic", "Sheep in Pairs"),
            ("Stříhám ovce ve dvojicích a chci vědět, kolik dvojic mám a jestli některá zbude sama. Napsal jsem si to do hlíny. Co to vypíše?",
             "I shear the sheep in pairs and want to know how many pairs I have and whether one is left alone. I scratched it in the dirt. What does it print?"),
            by=person("Honzíkův dědeček", "Johnny's grandad", "npc_elder"),
            question=("Ve stádu je 17 ovcí. Co dotaz vypíše?", "There are 17 sheep in the flock. What does the query print?"),
            code="SELECT ovce / 2, ovce % 2\nFROM stado;",
            tables={"stado": table("ovce", [17])},
            answers=["8|1", "8.5|1", "9|0", "8|0.5"],
            hint=("Celé číslo děleno celým zůstane celé. Procento řekne, kolik zbylo.", "Whole divided by whole stays whole. The percent sign tells what is left."),
            why=("Osm dvojic a jedna ovce sama. Ta se bude tvářit důležitě.", "Eight pairs and one sheep on its own. She will look very important."),
            thanks=("Jedna zbyde, to bude Rozinka. Ta se stejně stříhat nenechá.", "One left over, that will be Raisin. She never lets anyone shear her anyway.")),
        repair(("Kmen přes průhon", "The Trunk across the Drove Road"),
            ("Do průhonu spadl kmen a ovce si myslí, že je to nové pravidlo, a neprojdou. Teta to zkouší kouzlem. Pomoz jí.",
             "A trunk has fallen across the drove road and the sheep think it is a new rule and will not pass. My auntie is trying a spell. Give her a hand."),
            by=person("Teta Pavla", "Auntie Paula", "npc_ada"), obstacle="log", prompt=("Opravit tetino kouzlo", "Fix the auntie's spell")),
    ])
