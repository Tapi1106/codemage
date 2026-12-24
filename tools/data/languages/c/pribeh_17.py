"""Bratrstvo Hlubiny, oblast 17: poslední šachta pod Síní Mistrů, chybějící strážce a konec příběhu (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

CTRNACTKA = person("Čtrnáctka", "Fourteen", "npc_knight")
LEX = person("Soudkyně Lex", "Judge Lex", "npc_elder")
VELA = person("Mistrová Vela", "Artisan Vela", "npc_teacher")
ALFONS = person("Dveřník Alfons", "Alfons the Doorkeeper", "npc_guard")


def fill(c):
    c.main("r17_main", ("Mistrovské dílo Bratrstva", "The Brotherhood's Masterwork"),
        ("Poslední šachta leží pod Síní Mistrů, kde zasedá Rada mágů a od každého chce mistrovské dílo. Naše dílo je Srdcostroj, "
         "kterému chybí jediná součást. Pomoz lidem kolem Rady a potom sejdi s Bratrstvem až na dno.",
         "The last shaft lies beneath the Hall of Masters, where the Council of Mages sits and asks a masterwork of everyone. Ours is the Heart-engine, "
         "which is missing one single part. Help the folk around the Council, then go down with the Brotherhood to the very bottom."))

    c.chain(17, CTRNACTKA, ("ROZKAZ: žádný. DOTAZ: půjdeš se mnou až dolů?", "ORDER: none. QUERY: will you come all the way down with me?"), [
        scout(("Poslední poklop", "The Last Hatch"),
            ("Na výkresu v Akademii bylo prázdné místo ve tvaru mého pancíře. Poklop pod Síní Mistrů je otevřený a mně nechtějí nohy. DOTAZ: podíváš se dolů dřív než já?",
             "The drawing at the Academy had a blank shaped like my breastplate. The hatch under the Hall of Masters is open and my legs will not go. QUERY: will you look down before I do?"),
            ("ZÁVĚR: chybějící součást jsem já. DOTAZ: musím tam zůstat navždy? Tentokrát se nejdřív zeptám ostatních.",
             "CONCLUSION: the missing part is me. QUERY: must I stay down there for ever? This time I shall ask the others first."),
            object="rune_stone_1", prompt=("Nahlédnout do lůžka", "Look into the socket"),
            found=("Na dně je lůžko ve tvaru pancíře a pod ním nápis: STRÁŽCE PŮJČÍ JEN TO, CO MÁ, A VÍ, KDO DLUŽÍ.",
                   "At the bottom is a socket shaped like a breastplate, and beneath it the words: THE KEEPER LENDS ONLY WHAT IT HAS, AND KNOWS WHO OWES."),
            goal=("Lůžko strážce", "The keeper's socket")),
        gather(("Čtyři vzkazy", "Four Messages"),
            ("Požádala jsem o radu a ani mi neztuhly ruce. Ludmila, Olovnice, Toník a Vilma mi nechali dopisy kolem "
             "poklopu. DOTAZ: posbíráš je se mnou?",
             "I asked for advice and my hands didn't even stiffen. Ludmila, Plumbline, Tony and Wilma left letters "
             "round the hatch. QUERY: will you gather them with me?"),
            ("ZÁVĚR: do lůžka patří moje destička a pravidlo, ne celá já. DOTAZ: proč mám z toho takovou radost?",
             "CONCLUSION: the socket needs my plate and a rule, not the whole of me. QUERY: why does that make me so glad?"),
            object="find_letter", prompt=("Přečíst vzkaz", "Read the message"), notes=[
                ("Ludmila: Kladivo se nestane kovadlinou tím, že na ní leží. Nemusíš v tom lůžku zůstat.",
                 "Ludmila: A hammer does not become an anvil by lying on one. You need not stay in that socket."),
                ("Olovnice: Změřil jsem to dvakrát. Na dně je zářez přesně na tvou destičku.",
                 "Plumbline: I measured it twice. There is a slot at the bottom exactly the size of your plate."),
                ("Toník: Jestli tam zůstaneš, kdo mi bude říkat vojíne? Vrať se.",
                 "Tony: If you stay down there, who will call me private? Come back."),
                ("Vilma: Vojtův kámen jsem vrátila jako poslední. Slyšela jsem ho a stačilo to. Teď se vrať ty.",
                 "Wilma: I gave Voyta's stone back last of all. I heard him and it was enough. Now you come back.")],
            goal=("Dopisy u poklopu", "Letters by the hatch")),
        cache(("Pravidlo strážce", "The Keeper's Rule"),
            ("Než destičku vložím, musí Srdcostroj dostat správné pravidlo půjčování. To staré je zamčené ve skříňce a hlídají ji golemové. DOTAZ: vyženeš je a pomůžeš mi ho opravit?",
             "Before I set the plate in, the Heart-engine must be given the right rule of lending. The old one is locked in a box that golems guard. QUERY: will you drive them off and help me mend it?"),
            ("Stroj půjčí jen to, co má, a dluh si zapíše. ZÁVĚR: pravidlo drží. Teď destička.",
             "The engine lends only what it has and notes the debt down. CONCLUSION: the rule holds. Now the plate."),
            enemy="golem", guards=4, prompt=("Opravit pravidlo", "Mend the rule"),
            own=task(("Když je kolik větší než 0 a ve *stroj je tolik kamenů, přesuň je: odečti od *stroj a přičti k *dluh. Jinak neměň nic.",
                      "If kolik is greater than 0 and *stroj holds that many stones, move them: take them from *stroj and add them to *dluh. Otherwise change nothing."),
                entry="pujc",
                starter="void pujc(int *stroj, int *dluh, int kolik) {\n    if (kolik > 0 && kolik <= *stroj) {\n        *stroj -= kolik;\n        dluh += kolik;\n    }\n}\n",
                solution="void pujc(int *stroj, int *dluh, int kolik) {\n    if (kolik > 0 && kolik <= *stroj) {\n        *stroj -= kolik;\n        *dluh += kolik;\n    }\n}\n",
                tests=[{"args": [[5], [0], 3], "expect_args": [[2], [3], 3], "visible": True}, {"args": [[2], [1], 5], "expect_args": [[2], [1], 5], "visible": True},
                       {"args": [[3], [1], 3], "expect_args": [[0], [4], 3], "visible": False}, {"args": [[4], [2], -1], "expect_args": [[4], [2], -1], "visible": False}]),
            goal=("Skříňka s pravidlem", "The rule box")),
        defend(("Tři rovné údery", "Three Even Beats"),
            ("Vložím destičku do lůžka. Až stroj srovná krok, vyplaší to všechno, co v šachtě spí. DOTAZ: udržíš to "
             "od lůžka, než uslyšíme tři údery ve stejném rytmu?",
             "I'll fit the plate into its seat. When the machine finds its rhythm, it'll startle everything asleep in "
             "the shaft. QUERY: will you keep it clear of the seat until we hear three steady beats?"),
            ("Ludmila ti podá Lampu Hlubiny a řekne: „Zítra v šest na šachtě, Vilma i Toník taky.“ DOTAZ: a já? „Jestli budeš chtít.“",
             "Ludmila hands you the Lamp of the Deep and says: \"Six tomorrow at the shaft, Wilma and Tony too.\" QUERY: and me? \"If you like.\""),
            object="event_crystal_socket", prompt=("Vložit destičku a bránit lůžko", "Set the plate in and guard the socket"),
            waves=[("golem", 3), ("skeleton", 4), ("bug", 5)],
            found=("Ťuk. Ťuk. Ťuk. Poprvé přesně stejně daleko od sebe, a Čtrnáctka stojí vedle lůžka, ne v něm.",
                   "Tap. Tap. Tap. For the first time exactly evenly spaced, and Fourteen stands beside the socket, not in it."),
            goal=("Srdce stroje", "The heart of the engine")),
    ], guild=True)

    c.chain(17, VELA, ("Mistrovské dílo nemusí být velké. Stačí, když ho po tobě nikdo nemusí opravovat.", "A masterwork need not be large. It is enough if nobody has to mend it after you."), [
        riddle(("Kam teď ukazuje", "Where Does It Point Now"),
            ("Jeden uchazeč odevzdal jako mistrovské dílo osm řádků a tvrdí, že jim nikdo v Radě nerozumí. Vyvrať mu to.",
             "One candidate has handed in eight lines as a masterwork and claims nobody on the Council understands them. Prove him wrong."),
            by=VELA, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
void presun(int **p, int *kam) { *p = kam; }
int main(void) {
    int sklad = 3, stroj = 8;
    int *ukazatel = &sklad;
    presun(&ukazatel, &stroj);
    *ukazatel += 1;
    printf("%d %d", sklad, stroj);
}
""",
            answers=["3 9", "4 8", "3 8", "9 3"],
            hint=("Funkce dostane adresu ukazatele. Rozmysli si, kam ukazatel míří ve chvíli, kdy se k hodnotě na té "
                  "adrese přičítá jednička.",
                  "The function receives the address of the pointer. Work out where the pointer points when one is "
                  "added to the value at that address."),
            why=("Funkce přes dvojitý ukazatel přesměruje ukazatel na stroj, takže se zvětší stroj a sklad zůstane.",
                 "Through the double pointer the function redirects the pointer to stroj, so stroj grows and sklad stays put."),
            thanks=("Přesně tak. Uchazeči vrátím dílo s poznámkou, že jeden člověk mu už rozumí.", "Exactly. I shall return the work with a note that one person understands it now.")),
        cache(("Truhla s odevzdanými díly", "The Chest of Submitted Works"),
            ("Nedaleko je truhla, kam Rada schovala odevzdaná díla. Seběhli se k ní brouci a chutná jim cizí práce. "
             "Vyžeň je a otevři truhlu, ať vidím, co zbylo.",
             "There's a chest nearby where the Council put the submitted works. Beetles have gathered round it with "
             "an appetite for other people's work. Drive them off and open it so I can see what's left."),
            ("Díla jsou skoro celá. Jedno je tak okousané, že konečně vypadá zajímavě.",
             "The works are nearly whole. One is so nibbled that at last it looks interesting."),
            enemy="bug", guards=3, goal=("Truhla s díly", "Chest of submitted works")),
    ])

    c.chain(17, person("Písař Rady Servác", "Servace the Council Scribe", "npc_merchant"),
        ("Rada mluví dlouho a já zapisuju krátce. Zatím si nikdo nevšiml.", "The Council talks at length and I write it down briefly. Nobody has noticed yet."), [
        repair(("Vozík se spisy", "The Cart of Records"),
            ("Vozík se spisy uvízl na cestě k Síni a bez nich Rada nemá nad čím zasedat. Poslíček ví o kouzle na odvalení, jenom ne, jak ho napsat.",
             "The cart of records is stuck on the way to the Hall, and without them the Council has nothing to sit over. The messenger boy knows of a spell to shift it, just not how to write it."),
            by=person("Poslíček Vendelín", "Wendel the Messenger Boy", "npc_villager"), obstacle="cart", prompt=("Opravit Vendelínovo kouzlo", "Fix Wendel's spell")),
        delivery(("Zpráva pro soudkyni", "Word for the Judge"),
            ("Mám zprávu o několika kamenech, které už jsou na svých místech. Dones ji soudkyni Lex, ať může tyhle "
             "položky odškrtnout dřív, než se spisem začne zabývat Rada.",
             "I've a report on several stones that are back in place. Take it to Judge Lex so she can mark them off "
             "before the Council takes up the case."),
            to=LEX, prompt=("Předat zprávu", "Hand over the report"),
            found=("Soudkyně Lex: „Tyhle kameny jsou tedy doma. Přidám to do spisu, ať máme při jednání z čeho "
                   "vycházet.“",
                   "Judge Lex: ‘So these stones are home. I'll add that to the file so we have it to hand for the "
                   "hearing.’")),
    ])

    c.chain(17, ALFONS, ("Do Síně pustím každého, kdo si otře boty. Mágy hlídám dvojnásob.", "I let anyone into the Hall who wipes their boots. Mages I watch twice as hard."), [
        hunt(("Samozvaní arcimágové", "Self-made Archmages"),
            ("Parta lapků si řekla, že titul se dá získat i bez díla, stačí sebrat Radě pečeť. Jejich šéf už si ušil klobouk. Zastav je.",
             "A band of cutthroats decided the title can be had without any work, you just take the Council's seal. Their boss has already sewn himself a hat. Stop them."),
            ("Pečeť zůstala v Síni. Klobouk si nechám na mokré boty, je dost hluboký.",
             "The seal stays in the Hall. I am keeping the hat for wet boots, it is deep enough."),
            enemy="bandit", count=5, champion=("Arcimág Samozvanec", "Archmage Self-Appointed"), strength=4.0, goal=("Lapkové před Síní", "Cutthroats before the Hall")),
        repair(("Balvan na přístupu k Síni", "A Boulder on the Way to the Hall"),
            ("Po posledním otřesu zůstal na přístupu k Síni balvan. Starší mágové ho neobejdou. Zkusil jsem kouzlo a "
             "balvan se ani nezachvěl. Najdi chybu.",
             "The last tremor left a boulder blocking the way to the Hall. The older mages can't get past. I tried a "
             "spell and it didn't shift an inch. Find the fault."),
            by=ALFONS, obstacle="rock_big", prompt=("Opravit Alfonsovo kouzlo", "Fix Alfons's spell")),
        scout(("Němý zvon", "The Silent Bell"),
            ("Zvonem svolávám Radu a od rána nevydal ani cink. Mně už kolena neslouží. Dojdi k němu a mrkni, co mu "
             "je.",
             "I use the bell to call the Council and it hasn't made a sound all morning. My knees aren't up to the "
             "walk. Go and see what's wrong with it."),
            ("Vrabec! Tak Rada počká, dokud nevyvede mladé. Nikdo si nebude stěžovat.",
             "A sparrow! Then the Council waits until the chicks have flown. Nobody will complain."),
            object="event_bell", prompt=("Nahlédnout do zvonu", "Peer into the bell"),
            found=("Ve zvonu je hnízdo a srdce zvonu je omotané trávou. Vrabec na tebe kouká jako předseda.",
                   "There is a nest in the bell and the clapper is wrapped in grass. A sparrow eyes you like a chairman."),
            goal=("Zvon Síně", "The Hall bell")),
    ])

    c.chain(17, person("Kuchařka Božena", "Bozena the Cook", "npc_baker"),
        ("Rada vydrží zasedat do noci. Moje polévka ne.", "The Council can sit into the night. My soup cannot."), [
        gather(("Praporky na hostinu", "Flags for the Feast"),
            ("Chci uvařit hostinu pro lidi, co se starají o stroj. Mám už i praporky, jenže mi je vítr rozfoukal po "
             "nádvoří a k polím. Posbírej je.",
             "I want to cook a feast for the people who look after the machine. I've got flags for it, but the wind "
             "blew them across the courtyard and towards the fields. Please gather them."),
            ("Čtyři praporky a ani jeden v polévce. To je letos nejlepší výsledek.",
             "Four flags and not one in the soup. That is the best result this year."),
            object="banner_0", prompt=("Zvednout praporek", "Pick up the flag"), count=4, goal=("Nádvoří s praporky", "The flag courtyard")),
        delivery(("Miska pro Velmistra", "A Bowl for the Grand Master"),
            ("Velmistr od včerejška nejedl, protože čeká na dokonalé dílo. Zanes mu polévku. Dokonalá není, ale je teplá.",
             "The Grand Master has eaten nothing since yesterday, for he awaits the perfect work. Take him some soup. It is not perfect, but it is hot."),
            to=person("Velmistr Teodor", "Grand Master Theodore", "npc_elder"), prompt=("Podat polévku", "Serve the soup"),
            found=("Velmistr ochutná a dlouho mlčí. „Tohle prošlo,“ řekne a nastaví misku ještě jednou.",
                   "The Grand Master tastes it and is silent a long while. \"This passes,\" he says, and holds out his bowl again.")),
    ])
