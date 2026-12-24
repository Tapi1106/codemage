"""Velký turnaj Sedmi praporů, oblast 4: Funkcionální Město."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task
from kit import code, hide, show

KORDULA = person("Pořadatelka Kordula Praporcová", "Marshal Cordula Bannerly", "npc_teacher")


def fill(c):
    c.main("r4_main", ("Prapor Sovy", "The Owl Banner"),
        ("Čtvrtý prapor hlídá knihovna a disciplína se jmenuje štafeta: každý úsek odběhne jiný a výsledek se předává dál. Knihovnice Lexa dohlíží, aby si nikdo nepřipsal cizí úsek. "
         "Pomoz cechům města a pak vyzvi Archiváře, který drží turnajové záznamy zamčené v katalozích.",
         "The fourth banner is guarded by the library and the discipline is called the relay: each leg is run by someone else and the result is passed on. Librarian Lexa sees that nobody claims "
         "another's leg. Help the city's guilds, then challenge the Archivist, who keeps the tourney records locked in catalogues."))
    c.main("r4_boss", ("Zápas v katalozích", "A Bout among the Catalogues"),
        ("Archivář je městské kolo turnaje a útočí skládanými kouzly: katalogem, který volá sám sebe, kopií místo originálu a kletbou se stejným jménem v několika podobách. "
         "Když ho chytíš při seslání, rozbij ho klávesou F: změň předanou hodnotu, předej originál místo kopie, nebo nech zavolat jinou podobu funkce.",
         "The Archivist is the city round of the tourney and attacks with composed spells: a catalogue that calls itself, a copy instead of the original and a curse with one name in several shapes. "
         "Catch him casting and break it with F: change the value passed in, pass the original instead of a copy, or make it call another shape of the function."))

    c.chain(4, KORDULA, ("Paragraf třináct: štafetu nesmí běžet kolega za kolegu. Bohužel to tu nikdo nečte.", "Paragraph thirteen: no colleague may run another's leg. Sadly nobody here reads it."), [
        repair(("Vůz s pohárem uvízl", "The Trophy Cart Stuck"),
            ("Vůz s turnajovým pohárem uvízl mimo městskou dlažbu a kola se ani nehnou. Úředník na ně kouzlí a předává sílu špatně, takže vůz couvá. Oprav mu to.",
             "The cart carrying the tourney cup got stuck off the paved streets and its wheels will not budge. A clerk is casting at it and passes the force wrongly, so it rolls backwards. Fix it."),
            by=person("Úředník Bonifác", "Boniface the Clerk", "npc_merchant"), obstacle="cart", prompt=("Spravit Bonifácovo tlačení", "Mend Boniface's push"),
            own=task(("Vrať sílu tahu: dva koně táhnou spolu, sečti sílu obou.", "Return the pulling force: two horses pull together, add both strengths."),
                entry="Tah",
                starter=code("""
                    int Tah(int prvni, int druhy)
                    {
                        return prvni - druhy;
                    }
                """),
                solution=code("""
                    int Tah(int prvni, int druhy)
                    {
                        return prvni + druhy;
                    }
                """),
                tests=[show([3, 4], 7), show([10, 5], 15), hide([0, 0], 0), hide([6, 2], 8)])),
        cache(("Archivní schránka", "The Records Casket"),
            ("Ve schránce poblíž polí leží zápisy z minulého turnaje a hlídají ji hmyzí písaři. Zámek na ní je tak starý, že si už nikdo nepamatuje, jak se otevírá. Zažeň brouky a otevři ji.",
             "A casket near the fields holds the records of the last tourney, guarded by insect scribes. Its lock is so old that nobody remembers how it opens. Chase the bugs off and open it."),
            ("Tady to je: před třiceti lety prodával sázky na kola ještě před koly. Stejné jméno, stejný lístek. Ten chlapík má trpělivost.",
             "Here it is: thirty years ago he sold wagers on rounds before the rounds. Same name, same slip. That man has patience."),
            enemy="bug", guards=3, found=("Zápisy potvrzují, že poslední turnaj skončil hádkou o prodané výsledky. Pod tím stojí: už nikdy více, a podpis S. J.",
                "The records confirm the last tourney ended in a quarrel over sold results. Beneath it: never again, signed S. H."),
            goal=("Archivní schránka", "The records casket")),
    ], guild=True)

    c.chain(4, person("Pekařka Ludmila", "Ludmilla the Baker", "npc_baker"),
        ("Housky počítám po tuctech, na třináctou vždycky někdo čeká.", "I count rolls by the dozen, someone is always waiting for the thirteenth."), [
        delivery(("Rohlíky pro běžce", "Rolls for the Runners"),
            ("Štafetáři běží od rána a padají hlady. Zanes jim košík a dej ho rovnou kapitánovi, ať se o první rohlík nehádají.",
             "The relay runners have been at it since morning and are falling over with hunger. Take them the basket and give it straight to the captain so they do not quarrel over the first roll."),
            to=person("Kapitán štafety Metoděj", "Relay Captain Methodius", "npc_guard"), prompt=("Předat košík", "Hand over the basket"),
            found=("Metoděj: Rohlíky! Na drobcích doběhneme až do cíle. Vyřiď Ludmile, že jeden z nás prodal svůj úsek za tři groše.",
                   "Methodius: Rolls! Those crumbs will get us to the finish. Tell Ludmila one of us sold their leg of the race for three groats.")),
        gather(("Mouka za zlodějem", "A Trail of Flour"),
            ("Někdo mi odnesl tři sáčky mouky. Musel je cestou poztrácet, od pultu vede bílá stopa. Posbírej je, než mouka v dešti zhrudkovatí.",
             "Someone took three bags of flour from my stall. They must have dropped them on the way, because there's a white trail from the counter. Gather them up before the rain turns the flour to lumps."),
            ("Šlépěje vedou k hospodě U Tří žejdlíků a končí u stolu s účtem. Lojzíkův účet, pane jo. Ale ten lístek pod ním je žlutý.",
             "The prints lead to the Three Tankards and end at a table with a bill. Louie's bill, my goodness. But the slip under it is yellow."),
            object="find_pouch", prompt=("Zvednout sáček mouky", "Pick up the flour bag"), notes=[
                ("Z prvního sáčku se sype mouka dírou po hřebíku.", "Flour spills from a nail hole in the first bag."),
                ("Druhý sáček zvlhl od země, ale mouka uvnitř je suchá.", "The second bag is damp from the ground, but the flour inside is dry."),
                ("Ve šňůrce posledního sáčku uvízl žlutý lístek.", "A yellow slip is caught in the string of the last bag.")],
            goal=("Moučné šlépěje", "Floury footprints")),
        hunt(("Zloději chlebů", "Bread Thieves"),
            ("Skřeti mi kradou bochníky na turnaj a jejich šéf si dělá z bochníku štít. Vezmi mu ho zpátky, je ještě čerstvý.",
             "Goblins are stealing my tourney loaves and their boss is using one as a shield. Take it back from him, it is still fresh."),
            ("Bochník se vrátil, jen s otiskem zubů. Ten sním sama, na turnaj ho nedám.", "The loaf is back, only with a bite mark. I shall eat that one myself, it is not going to the tourney."),
            enemy="goblin", count=3, champion=("Bochníkový štítonoš", "The Loaf Shield"), strength=1.8, goal=("Zlodějský dvorek", "The thieves' yard")),
    ])

    c.chain(4, person("Alchymista Gervás", "Gervase the Alchemist", "npc_elder"),
        ("Zkumavky si popisuju na ruce, na skle to nikdy nedrží.", "I label my flasks on my arm, ink never sticks to glass."), [
        riddle(("Lektvar rychlosti", "A Draught of Speed"),
            ("Pro běžce jsem namíchal odvar a k němu program, který počítá dávku. Jenže metoda s ním nakládá po svém a já mu nevěřím. Co vypíše?",
             "I mixed a draught for the runners and a program to work out the dose. But the method does as it likes with the number and I do not trust it. What does it print?"),
            by=person("Alchymista Gervás", "Gervase the Alchemist", "npc_elder"),
            question=("Co program vypíše?", "What does the program print?"),
            code="""
int davka = 4;
Zdvoj(davka);
Console.WriteLine(davka);

void Zdvoj(int x)
{
    x = x * 2;
}
""",
            answers=["4", "8", "Žádný výpis / No output"],
            hint=("Zamysli se, jestli metoda dostala samotnou proměnnou, nebo jen její hodnotu.", "Think whether the method got the variable itself, or only its value."),
            why=("Metoda dostala kopii čísla, takže původní proměnná zůstala čtyři.", "The method got a copy of the number, so the original stayed four."),
            thanks=("Takže dávka zůstala malá. To vysvětluje, proč běžci šli pěšky.", "So the dose stayed small. That explains why the runners walked.")),
        scout(("Bedna u vody", "A Crate by the Water"),
            ("U vody jsem zahlédl bednu a u ní fialový prášek. Stejná barva byla na sázkovém lístku, který mi nabízeli. Podívej se, co je v bedně, mně jako alchymistovi by to nevěřili.",
             "I spotted a crate by the water with purple powder beside it. It was the same colour as a betting slip someone offered me. Look inside the crate. Nobody would take an alchemist's word for it."),
            ("Barevný inkoust a kopie listin po sto. Takže lístky se tisknou dřív než zápasy. To je výrobní postup.",
             "Coloured ink and copies of the sheets by the hundred. So the slips are printed before the bouts. That is a production line."),
            object="crate", prompt=("Nahlédnout do bedny", "Look into the crate"),
            found=("V bedně leží celé archy žlutých lístků, ještě vlhké od barvy.", "The crate holds whole sheets of yellow slips, still wet with ink."),
            goal=("Kouřící dílna", "The smoking workshop")),
        repair(("Kmen v cestě pro vodu", "A Fallen Tree on the Water Run"),
            ("Na cestě, kudy mi nosí vodu na lektvary, leží kmen. Sousedka na něj kouzlí, ale on se jí snad vysmívá. Pomoz jí, ať můžu zase míchat.",
             "A tree is blocking the road we use to fetch water for my draughts. My neighbour keeps trying her spell, but you'd think the tree was laughing at her. Give her a hand so I can get back to mixing."),
            by=person("Sousedka Cecilie", "Cecily next door", "npc_villager"), obstacle="log", prompt=("Opravit Cecilčino kouzlo", "Fix Cecily's spell")),
    ])

    c.chain(4, person("Posel Šebestián", "Sebastian the Runner", "npc_messenger"),
        ("Říkám všechno dvakrát, pro jistotu.", "I say everything twice, to be safe."), [
        defend(("Štafetové stanoviště", "The Relay Post"),
            ("Na stanovišti, kde se předává štafeta, se sešli zlodějíčci a chtějí ji sebrat. Bez štafety není kolo, dvakrát říkám, není kolo. Ubraň stanoviště.",
             "Light-fingered folk have gathered at the post where the baton changes hands and want to snatch it. No baton, no round, I say it twice, no round. Hold the post."),
            ("Štafeta je celá. Celá. Poběžím s ní sám, než ji zase někdo prodá.", "The baton is safe. Safe. I shall run it myself before someone sells it again."),
            object="event_bell", prompt=("Zazvonit a bránit stanoviště", "Ring the bell and hold the post"), waves=[("bandit", 2), ("goblin", 3)],
            goal=("Předávací stanoviště", "The handover post")),
        cache(("Pošta pro rozhodčí", "Mail for the Referees"),
            ("Vak s dopisy pro rozhodčí někdo ukradl a schoval do truhly u hradby. Hlídají ji lapkové. Zažeň je a vylom zámek, v jednom je výsledkový list.",
             "Somebody stole the referees' mailbag and hid it in a chest by the wall, with bandits guarding it. Chase them off and break the lock, one of the letters is a results sheet."),
            ("Dopisy jsou v pořádku, zaplaťpánbůh. Jeden byl pro Vavřince a smrdí po leštidle a strachu.",
             "The letters are safe, thank goodness. One was for Sir Lawrence and it smells of polish and fear."),
            enemy="bandit", guards=2, goal=("Skrytá truhla", "The hidden chest")),
    ])

    c.chain(4, person("Stavitel Jeroným", "Jerome the Builder", "npc_smith"),
        ("Každou cihlu si odklepnu a jednu navíc pro jistotu.", "I tap every brick, and one extra to be sure."), [
        gather(("Nářadí pro tribunu", "Tools for the Stands"),
            ("Tribuna má stát do večera, ale z povozu mi vypadla kladiva a hřebíky. Na stavbě si zatím vystačím s provázkem a nadávkami. Posbírej mi nářadí, ať se máme čím pustit do práce.",
             "The stands need to be up by evening, but my hammers and nails fell off the cart. For now I've got string and a few choice words. Pick up my tools so we can actually get started."),
            ("Všechny cihly, i ta, na které sedal hrobník. Na tribuně bude sedět Vavřinec, ten to ani nepozná.",
             "Every brick, even the one the gravedigger sat on. Sir Lawrence will sit on it in the stand and never notice."),
            object="find_tools", prompt=("Zvednout nářadí", "Pick up the tools"), count=4, goal=("Rozsypaný náklad", "The spilled load")),
        hunt(("Vybírač vstupného", "The Toll Taker"),
            ("U příchozí cesty se usadila banda, co vybírá vstupné na zápas, který ještě nebyl. Jejich vůdce říká, že je pokladník řádu. Pokladník řádu neexistuje.",
             "A gang has settled by the approach road, charging admission to a bout that has not happened yet. Their leader says he is the Order's treasurer. The Order has no treasurer."),
            ("Utekli a pokladnu nechali tady. Je v ní jeden knoflík a mnoho sebevědomí.", "They fled and left the till behind. It holds one button and a great deal of confidence."),
            enemy="bandit", count=3, champion=("Falešný pokladník", "The False Treasurer"), strength=1.9, goal=("Místo výběru vstupného", "The toll spot")),
    ])
