"""Bratrstvo Hlubiny, oblast 14: soud nad Vilmou Dlužnou a Toníkovo svědectví (docs/LANGUAGE_STORIES.md)."""
from errands import cache, defend, delivery, gather, hunt, person, repair, riddle, scout, task

TONIK = person("Toník Krtek", "Tony Mole", "npc_villager")
LEX = person("Soudkyně Lex", "Judge Lex", "npc_elder")
OSKAR = person("Zapisovatel Oskar", "Oscar the Recorder", "npc_teacher")


def fill(c):
    c.main("r14_main", ("Před soudem", "Before the Court"),
        ("Šachta číslo 14 leží pod soudní budovou a Vilma Dlužná se sama přihlásila, že bude odpovídat. Soudkyně Lex rozhoduje, co se stane, "
         "když se něco pokazí, a Vilma toho pokazila hodně. Toník chce svědčit v její prospěch, jenže nejdřív musíme pomoct soudu dát spisy do pořádku.",
         "Shaft number 14 lies beneath the court house, and Wilma Owing has come forward of her own accord to answer. Judge Lex decides what happens "
         "when something goes wrong, and Wilma has made plenty go wrong. Tony wants to speak for her, but first we must help the court put its files in order."))

    c.chain(14, TONIK, ("Vytáhla mě ze šachty. To si nenechám vymazat ze spisu.", "She pulled me out of the shaft. Nobody is striking that from the record."), [
        gather(("Vilminy úpisy", "Wilma's IOUs"),
            ("Když si Vilma půjčila kámen, pokaždé to zapsala. Cestou k soudu se jí listy rozletěly a vítr je žene po "
             "trávě. Posbírej je, ať soud vidí, jak to bylo.",
             "Vilma wrote down every stone she borrowed. The pages slipped from her hands on the way to court and the "
             "wind is carrying them over the grass. Gather them so the court can see what happened."),
            ("Skoro u každého je datum. A u dvou stojí „vráceno“. Ona některé vracela! To nikdo nevěděl, ani my.",
             "Nearly every one is dated. And two say \"returned\". She did give some back! Nobody knew, not even us."),
            object="find_papers", prompt=("Sebrat úpis", "Pick up the IOU"), notes=[
                ("Úpis: „Kámen ze šachty dvě. Půjčen v únoru. Vrátím, až uslyším bratra.“", "IOU: \"Stone from shaft two. Borrowed in February. I will return it when I hear my brother.\""),
                ("Úpis: „Kámen ze šachty tři. Vráceno v dubnu, nezněl jako on.“", "IOU: \"Stone from shaft three. Returned in April, it did not sound like him.\""),
                ("Úpis: „Kámen ze šachty šest. Vráceno. Byl tam jen vítr.“", "IOU: \"Stone from shaft six. Returned. There was only wind in it.\""),
                ("Úpis: „Kámen ze šachty devět. Zatím u mě. Omlouvám se.“", "IOU: \"Stone from shaft nine. Still with me. I am sorry.\"")],
            goal=("Rozfoukané úpisy", "Windblown loan records")),
        cache(("Zapečetěný spis", "The Sealed File"),
            ("Soudní truhlu s protokolem o Vilmě hlídají lapkové, kterým se nelíbí, že by Dlužníci nebyli všichni za mřížemi. Zámek vrací chybové číslo, když je něco špatně. Vyžeň je a otevři.",
             "Bandits guard the court chest with Wilma's protocol, unhappy that not every Debtor should end behind bars. The lock returns an error number when something is wrong. Run them off and open it."),
            ("Přečetl jsem celý protokol. Nikdo do něj nenapsal, že mě Vilma vytáhla ze šachty. To napravím.",
             "I've read the whole report. Nobody wrote down that Wilma pulled me out of the shaft. I'll put that "
             "right."),
            enemy="bandit", guards=3, prompt=("Vyřídit zámek se spisem", "Work the lock on the file"),
            own=task(("Do spisu má jít kamen a jeho stav. Vrať 1, když je číslo kamene mimo rozsah 1 až 17, 2, když stav není 0 ani 1, jinak 0.",
                      "A file entry holds a stone and its state. Return 1 if the stone number is outside 1 to 17, 2 if the state is neither 0 nor 1, otherwise 0."),
                entry="zapis",
                starter="int zapis(int kamen, int stav) {\n    if (kamen < 1 && kamen > 17) return 1;\n    if (stav != 0 && stav != 1) return 2;\n    return 0;\n}\n",
                solution="int zapis(int kamen, int stav) {\n    if (kamen < 1 || kamen > 17) return 1;\n    if (stav != 0 && stav != 1) return 2;\n    return 0;\n}\n",
                tests=[{"args": [5, 1], "expect": 0, "visible": True}, {"args": [20, 0], "expect": 1, "visible": True},
                       {"args": [0, 1], "expect": 1, "visible": False}, {"args": [17, 2], "expect": 2, "visible": False}]),
            found=("Uvnitř je protokol s jedinou větou o Vilmě: „Kradla.“ Víc tam nestojí.",
                   "Inside is the protocol with a single sentence about Wilma: \"She stole.\" There is nothing more."),
            goal=("Truhla se spisem", "The chest with the file")),
        delivery(("Svědectví pro soudkyni", "A Testimony for the Judge"),
            ("Napsal jsem, jak to bylo: jak jsem uvízl v šachtě a jak mě Vilma vytáhla. Dones to soudkyni. Já bych se před ní zakoktal.",
             "I have written how it was: how I got stuck in the shaft and how Wilma pulled me out. Take it to the judge. I would stammer in front of her."),
            to=LEX, prompt=("Předat svědectví", "Hand over the testimony"),
            found=("Soudkyně Lex: „Obžalovaná vrátí všechny kameny. Bratrstvo ručí, že jí s tím pomůže. A chlapec Krtek dostane pochvalu a sklenici vody, protože se klepe.“",
                   "Judge Lex: \"The accused shall return every stone. The Brotherhood stands surety and will help her. And the Mole boy gets a commendation and a glass of water, as he is shaking.\"")),
    ], guild=True)

    c.chain(14, OSKAR, ("Píšu rychleji, než lidé mluví, takže někdy zapíšu, co teprve řeknou.", "I write faster than people speak, so sometimes I take down what they are about to say."), [
        riddle(("Spis, který zůstal otevřený", "The File Left Open"),
            ("V programu značí A otevření spisu a C jeho zavření. Když je zápis chybný, funkce skončí dřív. Podívej "
             "se, jestli se při tom stihne spis zavřít.",
             "In my program, A means opening the file and C means closing it. The function leaves early if an entry "
             "is invalid. See whether it closes the file first."),
            by=OSKAR, question=("Co program vypíše?", "What does the program print?"),
            code="""
#include <stdio.h>
int spis(int zapis) {
    printf("A");
    if (zapis < 0) return 1;
    printf("C");
    return 0;
}
int main(void) { int kod = spis(-1); printf("%d", kod); }
""",
            answers=["A1", "AC1", "AC0", "A0"],
            hint=("Sleduj, co se stane s řádky, které stojí pod místem, kde funkce skončí.", "Watch what happens to the lines below the place where the function ends."),
            why=("return ukončí funkci hned. Řádek s C se při chybném zápisu nikdy neprovede, takže spis zůstane otevřený.",
                 "return ends the function at once. For a bad entry the line with C never runs, so the file stays open."),
            thanks=("A a jednička. Takže ten spis tam leží otevřený už od rána. Jdu ho zavřít.", "A and a one. So that file has been lying open since morning. I shall go and close it.")),
        delivery(("Zápis pro advokátku", "A Record for the Advocate"),
            ("Advokátka Irma potřebuje dnešní zápis, než vstoupí do síně. Dones jí ho a neptej se, proč je v něm o pět minut víc, než se stalo.",
             "Advocate Irma needs today's record before she enters the hall. Take it to her and do not ask why it covers five more minutes than have happened."),
            to=person("Advokátka Irma", "Advocate Irma", "npc_merchant"), prompt=("Předat zápis", "Hand over the record"),
            found=("Irma: Námitka! Ne, to říkám ze zvyku. Díky za zápis, teď vím, co kdo teprve řekne.",
                   "Irma: Objection! No, that is just habit. Thank you for the record, now I know what everybody is going to say.")),
    ])

    c.chain(14, person("Soudní sluha Jakub", "Jacob the Court Usher", "npc_villager"),
        ("Dveře otevírám jen po zaklepání. Na tichý pozdrav neslyším.", "I open the door only on a knock. I do not hear polite greetings."), [
        repair(("Vůz s knihami zákonů", "The Cart of Law Books"),
            ("Vůz se zákoníky se převrátil na cestě k soudu. Písař na něj zkusil kouzlo a teď leží zákony všude. Vůz "
             "pořád na stejném místě. Pomoz mu.",
             "The cart with the law books overturned on its way to court. The clerk tried a spell and now the laws "
             "are everywhere. The cart's still in the same place. Give him a hand."),
            by=person("Písař Mikuláš", "Nicholas the Clerk", "npc_monk"), obstacle="cart", prompt=("Opravit Mikulášovo kouzlo", "Fix Nicholas's spell")),
        defend(("Zvonec proti skřetům", "A Bell to Fend Off Goblins"),
            ("Skřeti jdou k soudu, protože si myslí, že tam rozdávají zlato. Zazvoň na výstrahu a zadrž je mezi "
             "stromy, dokud lidi nedojdou do bezpečí.",
             "Goblins are heading for the courthouse because they think there's gold being handed out. Ring the "
             "warning bell and hold them in the woods until people are safe."),
            ("Lidé jsou v bezpečí. Jeden skřet se ptal, jestli může podat stížnost. Ukázal jsem mu cestu do lesa.",
             "Everyone's safe. One goblin asked if he could lodge a complaint. I showed him the way into the woods."),
            object="event_bell", prompt=("Zazvonit na výstrahu", "Ring the warning bell"),
            waves=[("goblin", 3), ("goblin", 4)], goal=("Výstražný zvonec mezi stromy",
                                                        "Warning bell in the woods")),
        repair(("Kláda cestou od soudu", "A Log on the Road from Court"),
            ("Na cestě od soudu leží padlá kláda a soudkyně se přes ni nedostane na oběd. Šimek na ni zkusil kouzlo a "
             "kláda se ani nezachvěla. Vyřiď to.",
             "A fallen log blocks the road from court, and the judge can't get past it for lunch. Simmons tried a "
             "spell and it didn't even shake. See to it, will you?"),
            by=person("Vrátný Šimek", "Porter Simmons", "npc_guard"), obstacle="log", prompt=("Opravit Šimkovo kouzlo", "Fix Simmons's spell")),
    ])

    c.chain(14, person("Kuchařka soudu Hedva", "Hetty the Court Cook", "npc_baker"),
        ("Vařím spravedlivě. Všem stejnou porci, i soudkyni.", "I cook fairly. Everyone gets the same portion, the judge included."), [
        cache(("Spíž pro svědky", "The Witness Larder"),
            ("Jídlo pro svědky mám zamčené v truhle a teď u ní čichají kostlivci, kteří nemají co jíst a taky nemají čím. Zažeň je a otevři ji.",
             "The witnesses' food is locked in a chest, and skeletons are sniffing round it, with nothing to eat and nothing to eat it with. Chase them off and open it."),
            ("Chleba, sýr a okurky. Dám porci každému, kdo čeká na výslech. S kručícím žaludkem se špatně vzpomíná.",
             "Bread, cheese and cucumbers. I'll feed everyone waiting to be heard. It's hard to remember anything on "
             "an empty stomach."),
            enemy="skeleton", guards=2, goal=("Truhla s jídlem", "The food chest")),
        scout(("Krabička na lavici", "The Box on the Bench"),
            ("Když jsem nesla jídlo svědkům, zahlédla jsem na lavici u cesty krabičku. Podívej se, jestli je na ní "
             "jméno. Nerada bych ji dala nesprávnému člověku.",
             "I spotted a little box on a bench by the road while taking food to the witnesses. See if it has a name "
             "on it. I'd hate to hand it to the wrong person."),
            ("Tak to bude pro písaře. Minule si zaznamenával pořadí svědků špičkou nože do lavice.",
             "That'll be for the clerk. Last time he scratched the names of the witnesses into the bench with his "
             "knife."),
            object="bench", prompt=("Prohlédnout lavici", "Look at the bench"),
            found=("V krabičce je křída a lístek: „Pro toho, kdo zapisuje výpovědi.“",
                   "The little box holds chalk and a note: ‘For whoever writes down the testimony.’"),
            goal=("Lavice u cesty", "Bench by the road")),
    ])

    c.chain(14, person("Archivář Bořivoj", "Bernard the Archivist", "npc_teacher"),
        ("Každý spis voní jinak. Ten o Dlužnících po kouři.", "Every file smells different. The Debtors' one smells of smoke."), [
        hunt(("Brouci u soudních lejster", "Beetles in the Court Papers"),
            ("Brouci se slétli na lejstra, která mi vypadla cestou do archivu. Jeden už ohlodal půlku nadpisu. Zbav "
             "mě jich, ať aspoň poznám, který spis je který.",
             "Beetles swarmed over papers I dropped on the way to the archive. One's already chewed through half a "
             "heading. Get rid of them while I can still tell the files apart."),
            ("Spisy se ještě dají přečíst. Jen na jednom zbyla z celého nadpisu tři písmena. S tím si poradím.",
             "The papers are still readable. One heading is down to three letters, but I'll manage."),
            enemy="bug", count=5, champion=("Kousač spisů", "The File Muncher"), strength=3.4, goal=("Brouci u ztracených lejster",
                                                                                                       "Beetles by the lost papers")),
        gather(("Krabice se spisy", "Boxes of Files"),
            ("Po otřesu se mi z nákladu sesypaly krabice se spisy. Posbírej je, dokud si je brouci nespletou se "
             "svačinou.",
             "The tremor sent boxes of records tumbling off my load. Gather them before the beetles mistake them for "
             "lunch."),
            ("Čtyři krabice. V té poslední leží starý spis o šachtě 13 a jméno Vojta. Ten založím zvlášť, s úctou.",
             "Four boxes. In the last lies an old file on shaft 13 bearing the name Voyta. I shall file that one apart, with respect."),
            object="crate", prompt=("Sebrat krabici se spisy", "Pick up the file box"), count=4, goal=("Popadané krabice se spisy",
                                                                                                       "Fallen boxes of records")),
    ])
