"""Kancelář ztracených záznamů, oblast 4: ke knihám mají klíč čtyři lidé. Všichni se tváří nevinně, každý jinak."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import hide_rows, show_rows, table

OTYLIE = person("Inspektorka Otýlie Rejstříková", "Inspector Ottilie Register", "npc_ada")
BLAZEJ = person("Archivář Blažej Kolek", "Blaise Peg the Archivist", "npc_elder")


def fill(s):
    s.main("r4_main", ("Archivář a čtyři klíče", "The Archivist and Four Keys"),
        ("Knihovnice Lexa spravuje Velkou knihovnu a v ní obchází Archivář, papírová obluda, která zamyká kouzla do katalogů bez konce. "
         "Neplést s Blažejem Kolkem z královského archivu, ten se od něj liší aspoň tím, že jí chleba. Nauč se skládat kouzla z menších částí a pomoz cechům.",
         "Librarian Lexa runs the Great Library, where the Archivist walks, a paper monster that locks spells into endless catalogues. "
         "Do not confuse it with Blaise Peg of the royal archive, who at least eats bread. Learn to build spells from smaller pieces and help the guilds."))
    s.main("r4_boss", ("Papírový Archivář", "The Paper Archivist"),
        ("Archivář útočí katalogy, které se volají samy, kopiemi místo originálů a kletbami na více způsobů. Stiskni F a rozbij je. "
         "Změň, s jakou hodnotou kouzlo počítá, nech ho sáhnout na originál místo kopie, nebo ať zavolá jinou verzi téhož výpočtu.",
         "The Archivist attacks with catalogues that call themselves, copies instead of originals and curses that come in several forms. Press F and break them. "
         "Change the value the spell works with, make it reach for the original instead of the copy, or let it call a different version of the same sum."))

    s.chain(4, OTYLIE, ("Klíč k archivu váží víc než rozum. Proto ho nosím jenom ve snech.", "An archive key weighs more than common sense, so I only carry one in my dreams."), [
        cache(("Kniha klíčníků", "The Book of Keyholders"),
            ("Kdo smí do královských knih, je sám zapsaný v Knize klíčníků. Zámek na ní chce jména psaná velkými písmeny, jinak neuslyší. "
             "V knihovním sklepě ji obsadili kostlivci. Zažeň je.",
             "Whoever may open the royal books is written in the Book of Keyholders. Its lock wants the names in capital letters or it will not listen. "
             "Skeletons have settled on it in the library cellar. Chase them off."),
            ("Čtyři jména. Blažej Kolek, Norbert Váha, Judita Pečetní, Ota Kruh. Jedno z nich nám lže, nebo všechna mluví pravdu a chybí pátý.",
             "Four names. Blaise Peg, Norbert Scales, Judith Seal, Otto Circle. One of them is lying to us, or all are telling the truth and there is a fifth."),
            enemy="skeleton", guards=2, found=("Uvnitř leží seznam čtyř klíčníků a pod ním prázdný pátý řádek, ještě nikdy nepopsaný.",
                "Inside lies a list of four keyholders and under it a fifth line, never written on."),
            own=task(("Tabulka klice má sloupec jmeno. Vypiš všechna jména velkými písmeny.", "The table klice has the column jmeno (name). Print every name in capital letters."),
                starter="SELECT jmeno\nFROM klice;\n",
                solution="SELECT UPPER(jmeno)\nFROM klice;\n",
                tests=[show_rows({"klice": table("jmeno", ["Kolek"], ["Kruh"])}, [["KOLEK"], ["KRUH"]]),
                       show_rows({"klice": table("jmeno", ["Norbert"])}, [["NORBERT"]]),
                       hide_rows({"klice": table("jmeno")}, [], "žádný klíčník")]),
            goal=("Kniha klíčníků", "The Book of Keyholders")),
        gather(("Zápisky o klíčnících", "Notes on the Keyholders"),
            ("Než za nimi půjdu, chci vědět, co si o nich šušká město. Posel Matěj zápisky roznesl po čtyřech pultících a nepamatuje si nic, "
             "dokud si to nepřečte z rukávu. Posbírej je a čti mi je.",
             "Before I visit them I want to know what the town whispers. Matthew the messenger has left the notes on four lecterns and recalls nothing "
             "until he reads it off his sleeve. Gather them and read them to me."),
            ("Razítka, dvoje knihy, mlčení, hvězdy. Každý z nich má něco, co před ostatními tají, a nikdo z nich zřejmě neví o ostatních všechno.",
             "Stamps, two books, silence, stars. Each of them hides something from the others, and it seems none of them knows everything about the others."),
            object="event_lectern", prompt=("Přečíst zápisek", "Read the note"), notes=[
                ("Archivář Kolek orazítkuje všechno, i krajíc chleba, datem a hodinou.", "Archivist Peg stamps everything with the date and hour, even a slice of bread."),
                ("Kupec Váha vede dvě účetní knihy. Jednu pro výběrčího, druhou pravdivou.", "Merchant Scales keeps two account books, one for the tax man and one that is true."),
                ("Notářka Pečetní nikdy nelže. Když nechce odpovědět, mlčí.", "Notary Seal never lies. When she will not answer, she stays silent."),
                ("Hvězdář Kruh zapisuje hvězdy, které kromě něj nikdo nevidí.", "Astronomer Circle records stars that nobody but he can see.")],
            goal=("Zápisky po knihovně", "Notes about the library")),
        delivery(("Předvolání s datem", "A Summons with a Date"),
            ("Začneme archivářem. Vezmi předvolání a dones mu ho. Nediv se, až si ho před přečtením orazítkuje.",
             "We begin with the archivist. Take the summons to him. Do not be surprised if he stamps it before reading it."),
            to=BLAZEJ, prompt=("Doručit předvolání", "Serve the summons"),
            found=("Blažej: Nejdřív razítko, datum, hodina. Hotovo. Že nějaký Archivář zamyká knihy? To není já, ten je z papíru. Já jsem z masa a razítkovacího inkoustu.",
                   "Blaise: Stamp first, date and hour. Done. Some Archivist is locking up books? That is not me, he is paper. I am flesh and stamping ink.")),
    ], guild=True)

    s.chain(4, person("Tiskařka Olga", "Olga the Printer", "npc_ada"),
        ("Sazbu si čtu pozpátku, tak se chyby schovají hůř.", "I read my type backwards, so mistakes find it harder to hide."), [
        repair(("Kámen před tiskárnou", "The Stone by the Print Shop"),
            ("Před dílnou mi sedí balvan a papír nemá kudy projít. Můj sazeč na něj má kouzlo, ale zapomněl v něm na něco.",
             "A boulder sits outside my shop and the paper cannot get in. My typesetter has a spell for it, but he has forgotten something."),
            by=person("Sazeč Kvido", "Guido the Typesetter", "npc_villager"), obstacle="rock_big", prompt=("Opravit Kvidovo kouzlo", "Fix Guido's spell")),
        riddle(("Cechovní kalendář", "The Guild Calendar"),
            ("Tisknu kalendář a mistry rozděluju podle let v cechu. Syn mi to napsal na tabulku. Jestli tam má chybu, budou se prát. Co vypíše?",
             "I am printing a calendar and sorting masters by years in the guild. My son wrote it out on a slate. If it is wrong there will be fighting. What does it print?"),
            by=person("Synek Fanda", "Young Freddie", "npc_villager"),
            question=("Co se vypíše?", "What gets printed?"),
            code="SELECT CASE WHEN roky > 10 THEN 'mistr'\n  ELSE 'tovaryš' END\nFROM cech\nWHERE jmeno = 'Anna';",
            tables={"cech": table("jmeno roky", ["Anna", 10], ["Bohuš", 14])},
            answers=["tovaryš", "mistr", "NULL", "Anna"],
            hint=("Deset let není víc než deset. Podmínka je ostrá.", "Ten years is not more than ten. The condition is strict."),
            why=("Anna má deset let a „více než deset“ to není, takže zatím tovaryš.", "Anna has ten years and that is not more than ten, so for now she is a journeyman."),
            thanks=("Anna tovaryš. Tak ať si počká rok a upeče koláč na oslavu.", "Anna stays a journeyman. She can wait a year and bake a cake to celebrate.")),
    ])

    s.chain(4, person("Holič Bohumil", "Boris the Barber", "npc_merchant"),
        ("Holím, stříhám a vím o všem, co se ve městě nedoslechne.", "I shave, I cut and I hear everything the town is not supposed to."), [
        delivery(("Zrcátko pro notářku", "A Mirror for the Notary"),
            ("Notářka Judita u mě nechala kapesní zrcátko. Obchází okolo jako stín a nic neříká. Odnes jí ho, ať se v něm aspoň podívá, komu mlčí.",
             "Notary Judith left a pocket mirror at my shop. She walks around like a shadow and says nothing. Take it to her, so she can at least look at who she keeps quiet for."),
            to=person("Notářka Judita Pečetní", "Judith Seal the Notary", "npc_villager"), prompt=("Vrátit zrcátko", "Return the mirror"),
            found=("Judita: Děkuju. Kdysi se mě někdo ptal, jak se zapisuje člověk. Odpověděla jsem, jménem. Víc neřeknu, ne proto, že bych lhala.",
                   "Judith: Thank you. Long ago somebody asked me how one writes a person down. I said, by name. I will say no more, and not because I would lie.")),
        cache(("Břitvy ve skříňce", "Razors in the Cabinet"),
            ("Skříňku s břitvami mi obsadili brouci a cvakají na mě kusadly. Holím jen s ostrými. Zažeň je a skříňku otevři.",
             "Beetles have taken over my razor cabinet and snap their jaws at me. I only shave with sharp blades. Chase them off and open it."),
            ("Břitvy ostré a o jednu víc. Na té cizí je bílý prach. Kdo si sem chodil holit a neplatil?",
             "Razors sharp and one too many. The strange one is dusted white. Who has been coming here for a shave and not paying?"),
            enemy="bug", guards=2, goal=("Skříňka s břitvami", "The razor cabinet")),
    ])

    s.chain(4, person("Kloboučník Šebestián", "Sebastian the Hatter", "npc_baker"),
        ("Na věšáku mi visí klobouk, pro který si nikdo nepřijde.", "There is a hat on my peg that nobody ever comes for."), [
        gather(("Krabice bez adresáta", "Hatboxes with No Owner"),
            ("Vítr mi roznesl krabice s klobouky po náměstí. Na krabicích jsou jména a u jedné jen bílé místo. Posbírej je dřív, než mi někdo klobouk nasadí.",
             "The wind has blown my hatboxes around the square. There are names on them, except for one with a bare white patch. Gather them before somebody tries one on."),
            ("Všechny zpátky, i ta beze jména. Ten klobouk je bledě šedý a úplně nový. Kdo nosí klobouk a neplatí ho, ten se ve městě nepozná.",
             "All back, including the nameless one. That hat is pale grey and brand new. A man who wears a hat and does not pay is a man nobody knows."),
            object="crate", prompt=("Posbírat krabici", "Pick up the hatbox"), count=4, goal=("Rozfoukané krabice", "The scattered boxes")),
        hunt(("Pan Kapsář", "Mister Cutpurse"),
            ("Jeden lapka mi chodí po klobouky a tváří se, že mu patří. Vyžeň ho i s kumpány, než mi vybere sklad.",
             "A certain bandit comes for hats and behaves as if they were his. Chase him off with his mates before he empties the store."),
            ("Kapsář utekl, klobouky zůstaly. Ten šedý si nechám na polici, pro toho, kdo si ho objednal.",
             "Cutpurse has fled and the hats remain. I will keep the grey one on the shelf, for whoever ordered it."),
            enemy="bandit", count=3, champion=("Pan Kapsář", "Mister Cutpurse"), strength=2.2, goal=("Kapsářův úkryt", "Cutpurse's hideout")),
    ])

    s.chain(4, person("Květinářka Stázka", "Stacey the Flower Seller", "npc_villager"),
        ("Fialky jdou od rána. Smutné lidi poznám podle toho, že kupují bílé.", "Violets sell all morning. I spot the sad ones, they buy white."), [
        defend(("Záhony na náměstí", "The Beds on the Square"),
            ("Skřeti mi šlapou po záhonech, protože jim voní med z květů. Než je rozežerou, braň je, dokud nezalijí.",
             "Goblins are trampling my beds, they like the honey smell of the flowers. Guard them until I have watered, before they eat the lot."),
            ("Záhony stojí. A víš, co mezi nimi roste? Bílé kvítky, co jsem nikdy nesázela. Někdo tu často sedává.",
             "The beds are standing. And do you know what grows among them? Little white flowers I never planted. Somebody sits here often."),
            object="banner_2", prompt=("Vytyčit záhony a bránit je", "Stake out the beds and guard them"),
            waves=[("goblin", 3), ("goblin", 2), ("bug", 3)], goal=("Záhony na náměstí", "The flower beds")),
        repair(("Vůz přes uličku", "The Cart across the Lane"),
            ("Květinový vůz zůstal stát napříč uličkou. Bratr na něj zkouší zdvihací kouzlo, ale kolo jen točí a nic. Pomoz mu.",
             "The flower cart is standing across the lane. My brother is trying a lifting spell on it, but the wheel only spins. Help him out."),
            by=person("Stázčin bratr Mirek", "Stacey's brother Mick", "npc_villager"), obstacle="cart", prompt=("Opravit Mirkovo kouzlo", "Fix Mick's spell")),
    ])

    s.chain(4, person("Fontánník Arnošt", "Ernest the Fountain Keeper", "npc_guard"),
        ("Voda v kašně si pamatuje mince. Lidi ne.", "The water in the fountain remembers coins. It does not remember people."), [
        scout(("Mince na dně", "Coins at the Bottom"),
            ("Do kašny se hází mince pro štěstí a já je jednou týdně počítám. Dneska vidím mezi nimi něco divného. Koukni se, já si nechci namočit boty.",
             "People toss coins into the fountain for luck and I count them weekly. Today I can see something odd among them. Have a look, I would rather not wet my boots."),
            ("Lodička z pergamenu, co neklesá. Kdo ji tam dal, nechtěl štěstí, chtěl, aby plula. Tak pluj.",
             "A parchment boat that will not sink. Whoever put it in did not want luck, he wanted it to float. Float it shall."),
            object="mooring_post", prompt=("Sáhnout po lodičce", "Reach for the boat"),
            found=("Mezi mincemi plave suchá pergamenová lodička a na jejím boku je bílá skvrna.",
                   "Among the coins floats a dry parchment boat with a white stain on its side."),
            goal=("Kašna na náměstí", "The square fountain")),
        repair(("Kláda v odtoku", "The Log in the Drain"),
            ("V odtoku kašny uvízla kláda a voda začíná lézt na dlažbu. Dcera na ni má kouzlo, jen ho čte s chybou.",
             "A log is stuck in the fountain's drain and water is creeping over the paving. My daughter has a spell for it, but she reads it wrong."),
            by=person("Arnoštova dcera Nela", "Ernest's daughter Nell", "npc_ada"), obstacle="log", prompt=("Opravit Nelino kouzlo", "Fix Nell's spell")),
    ])
