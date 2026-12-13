"""Localized Python versions of scripted dialogue and documentation."""
import json
from python_quests import DATA

DIALOG = {
    "witch.done": ("Hydra je pryč. Na jihu se otevírá Propast Ozvěn. Naučíš se, kdy různé proměnné sdílejí stejný seznam.", "The Hydra is gone. The Abyss of Echoes opens to the south. Learn when different variables share a list."),
    "warden.start": ("Jsem Vesna a hlídám Propast Ozvěn. Dole žije Stín, který mění záznamy, i když čekáš, že jsou nezávislé.", "I'm Vesna, guardian of the Abyss of Echoes. Below lives a Shadow that changes records you thought were independent."),
    "warden.help": ("Ukážu ti dvě jména pro stejný seznam. Pomoz kartografovi, lampáři, kovářce a sběrateli.", "I'll show you two names for the same list. Help the cartographer, lamp keeper, smith and collector."),
    "warden.ready": ("Síň Stínu je na dně na jihu. Jeho kouzla mění seznamy a vybírají hodnoty podle klíče. Zkus je upravit klávesou F.", "The Shadow's Hall is below to the south. Its spells modify lists and select values by key. Try editing them with F."),
    "warden.boss": ("Síň je na jihu po lávce dolů. Zkontroluj, která položka slovníku dává Stínu sílu.", "The hall is south across the footbridge. Check which dictionary entry gives the Shadow its power."),
    "warden.done": ("Stín se rozplynul. Za propastí stojí Citadela Záznamů, kde slouží slovníky jako výstroj a seznam bojovníků.", "The Shadow has vanished. Beyond the abyss stands the Citadel of Records, where dictionaries describe gear and warriors."),
    "castellan.start": ("Vítej v Citadele Záznamů. Jsem Ilsa. Tady stavíme výzbroj ze záznamů a v sále čeká rytíř.", "Welcome to the Citadel of Records. I'm Ilsa. We model gear with records here, and a knight awaits in the hall."),
    "castellan.help": ("Ukážu ti záznam rytíře. Pak pomoz panošovi, zbrojíři, hlasateli a učenci.", "I'll show you a knight's record. Then help the squire, armourer, herald and scholar."),
    "castellan.ready": ("Trůnní sál je na severu. Zkus změnit klíč, podle kterého rytíř vybírá sílu zbraně.", "The throne room is to the north. Try changing the key the knight uses to choose weapon power."),
    "castellan.done": ("Rytíř padl. Na obzoru je Věž Algoritmů, kde se kouzla třídí a řadí.", "The knight has fallen. The Tower of Algorithms on the horizon teaches sorting and grouping."),
    "archmage.start": ("Vítej ve Věži Algoritmů. Jedna dobře napsaná funkce může zpracovat různé hodnoty.", "Welcome to the Tower of Algorithms. A well-written function can process different values."),
    "archmage.help": ("Ukážu ti jednu funkci pro čísla i text. Pak pomoz učni, zaklínačce, kováři golemů a věštkyni.", "I'll show you one function for numbers and text. Then help the apprentice, sorceress, golem smith and prophet."),
    "archmage.done": ("Mág padl. Teď zbývá Jádro, kde se naučíš zachytit chyby dřív, než zastaví kouzlo.", "The mage has fallen. The Core awaits, where you'll learn to handle errors before they stop a spell."),
    "apprentice.idle": ("Když chci přesnou polovinu, použiju /. Lektvar si pak zachová i desetinnou část.", "I use / for an exact half. The potion retains its fractional part."),
    "keeper.start": ("Vítej v Jádru. Než sestoupíš k nestvůře, nauč se, kdy Python vyvolá výjimku a jak ji zachytit.", "Welcome to the Core. Before you face its creature, learn when Python raises an exception and how to catch it."),
    "keeper.not_ready": ("Jádro ti děkuje. Před zkouškou ještě procvič: {missing}.", "The Core thanks you. Before the trial, practise: {missing}."),
    "keeper.done": ("Jádro je bezpečné a první dějství končí. Za Bránou Programů tě čeká vstup, výstup a samostatné programy v Pythonu.", "The Core is safe and Act 1 is over. Beyond the Program Gate you'll work with input, output and standalone Python programs."),
    "gatekeeper.start": ("Za Bránou Programů se naučíš zpracovat zprávy ze vstupu. Začni zkouškou v kovárně a pak se vrať za mnou.", "Beyond the Program Gate you'll process messages from input. Start with the forge exercise, then come back to me."),
    "gatekeeper.ready": ("Umíš číst vstup a opravit chybu Pythonu. Teď zkouška na hraniční případy objednávek.", "You can read input and fix Python errors. Now try the order boundary cases."),
    "gatekeeper.boss": ("Zkouška čeká v deníku. Ověř i prázdnou objednávku.", "The trial is in the journal. Remember to check an empty order."),
    "gatekeeper.done": ("Brána je otevřená. Za ní leží Město Funkčních Cechů.", "The gate is open. The City of Function Guilds awaits."),
    "forgemaster.idle": ("Výheň hoří. Teď můžeš zpracovávat číselné štítky přímo v Pythonu.", "The forge is burning. You can now process numeric labels in Python."),
    "linker.idle": ("Volání i jméno pomocné funkce konečně souhlasí.", "The call now matches the helper's name."),
    "mayor.start": ("Vítej v Městě Funkčních Cechů. Každý cech má vlastní úkol. Pomoz nám rozdělit program na malé funkce.", "Welcome to the City of Function Guilds. Every guild has its own job. Help us split a program into small functions."),
    "mayor.ready": ("Cechy spolupracují. Ve zkoušce najdeš titul v městské knihovně.", "The guilds are cooperating. In the trial, look up a title in the city library."),
    "mayor.done": ("Město má hotový katalog. Na východě začínají Sklady Algoritmů.", "The city has its catalogue. The Algorithm Warehouses start to the east."),
    "quartermaster.start": ("Jsem Mira, správkyně Skladů Algoritmů. Ukážu ti, jak počítat četnosti a urychlit opakované dotazy.", "I'm Mira, keeper of the Algorithm Warehouses. I'll show you how to count frequencies and speed up repeated queries."),
    "memsmith.boss": ("Zkouška čeká v deníku. Pořadí prvních výskytů při odstranění opakování zachovej.", "The trial is in the journal. Preserve first occurrence order when removing duplicates."),
    "judge.done": ("Program obstál. Za soudem je Dílna Nástrojů, kde budeš ladit a testovat Python.", "Your program passed. Beyond the court is the Tool Workshop, where you'll debug and test Python."),
    "toolmaster.start": ("Jsem Ida. V dílně budeme krokovat chybný kód a psát testy pro obyčejné vstupy i jejich hranice.", "I'm Ida. Here we'll step through broken code and test ordinary inputs and their boundaries."),
    "toolmaster.ready": ("Umíš najít chybu a zkontrolovat hranice. Zkouška prověří seznam vstupů.", "You can find errors and check boundaries. The trial will validate a list of inputs."),
    "toolmaster.done": ("Stroj běží a testy ho hlídají. Za dílnou je Akademie Pythonu.", "The machine is running and protected by tests. Beyond the workshop lies the Python Academy."),
    "inspector.idle": ("Hodnoty sedí i na hranicích, přesně tak to má být.", "The values are correct even at the boundaries."),
    "dean.start": ("Vítej v Akademii Pythonu. Jsem děkanka Moderna. Starý kód přepisujeme, aby se dal číst a testovat.", "Welcome to the Python Academy. I'm Dean Moderna. We rewrite old code so it can be read and tested."),
    "dean.ready": ("Píšeš čitelný Python. Ve zkoušce teď vyber kandidáta podle pravidel Akademie.", "You write readable Python. Now select a candidate according to the Academy's rules."),
    "grandmaster.start": ("Došel jsi do Síně Mistrů. Titul Arcimág Pythonu se nedává za slova. Předložíš Mistrovské dílo?", "You have reached the Hall of Masters. The title Python Archmage is not given for words. Will you present a Masterwork?"),
    "grandmaster.ready": ("Testy inventáře máš. Teď napiš celé dílo v Pythonu a ověř hraniční vstupy.", "You've checked the inventory tests. Now write the Masterwork in Python and verify boundary inputs."),
    "grandmaster.done": ("Rada uznává dílo. Zvládni celý Strom Znalostí pro titul Arcimág Pythonu. Tabule Mistrů už nabízí nové výzvy.", "The Council accepts your work. Master the whole Tree of Knowledge to earn Python Archmage. The Masters' Board now has new challenges."),
}


def main():
    variants = {id:{"cs":cs,"en":en} for id,(cs,en) in DIALOG.items()}
    (DATA / "python_dialogue.json").write_text(json.dumps(variants,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__ == "__main__":
    main()
