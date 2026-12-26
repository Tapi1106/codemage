#!/usr/bin/env python3
"""Data pro výuku začátečníků podle DESIGN_ONBOARDING.md.

Spuštění: python tools/data/onboarding_content.py → přepíše
  game/data/codex/tokens.json      tooltipy na každém slově v editoru (§5)
  game/data/codex/mistakes.json    přátelské chyby: název, jak opravit, odkaz do Kodexu (§5)
  game/data/tutorial/prologue.json prolog kroky 0–12 s referenčními řešeními (§3, §11)
  game/data/balance/difficulty.json režimy Učeň / Kouzelník / Arcimág + adaptivní pomoc (§6)
  game/data/knowledge/concepts.json Strom Znalostí – všechny pojmy osnovy (§7, §14)
  game/data/knowledge/challenges.json šablony výzev na nástěnce (§7)
"""
from __future__ import annotations

import json
import pathlib

GAME = pathlib.Path(__file__).resolve().parents[2] / "game"


def write(rel: str, data) -> None:
    p = GAME / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- tooltipy (§5)

def tok(cs: str, en: str, codex: str = "") -> dict:
    return {"cs": cs, "en": en, "codex": codex}


TOKENS = {
    # typy
    "int": tok("celé číslo (integer), např. 5 nebo -3. Desetinnou část nemá.", "whole number (integer), e.g. 5 or -3.", "types"),
    "double": tok("desetinné číslo, např. 2.5. V C++ se píše tečka, ne čárka.", "decimal number, e.g. 2.5.", "types"),
    "bool": tok("pravda/nepravda: true nebo false.", "true or false.", "bool"),
    "char": tok("jeden znak v apostrofech, např. 'A'. Uvnitř je to malé číslo.", "a single character, e.g. 'A'.", "char"),
    "void": tok("„nic“ – funkce nic nevrací.", "'nothing' – the function returns nothing.", "functions_basics"),
    "unsigned": tok("celé číslo bez znaménka (jen ≥ 0). Při přetečení se přetočí na 0.", "unsigned whole number (≥ 0); wraps around.", "overflow"),
    "long": tok("větší celé číslo. Ve hře má 32 bitů jako int; ve skutečném C++ záleží na platformě (Windows 32, Linux/macOS 64).", "bigger integer; 32 bits in the game, platform dependent in real C++.", "game_vs_cpp"),
    "long long": tok("velké celé číslo (64 bitů), asi ±9,2 × 10^18.", "big integer (64 bits).", "game_vs_cpp"),
    "main": tok("hlavní funkce skutečného programu – tady program začíná. Když skončí bez return, vrátí 0.", "the program's entry point.", "real_world_r1"),
    "std::cout": tok("standardní výstup: std::cout << x; vypíše x (bool jako 1/0).", "standard output.", "real_world_r1"),
    "cout": tok("standardní výstup (s using namespace std;).", "standard output.", "real_world_r1"),
    "std::cin": tok("standardní vstup: std::cin >> x; načte slovo nebo číslo do x.", "standard input.", "real_world_r1"),
    "cin": tok("standardní vstup (s using namespace std;).", "standard input.", "real_world_r1"),
    "std::endl": tok("konec řádku (jako \"\\n\").", "end of line.", "real_world_r1"),
    "endl": tok("konec řádku (jako \"\\n\").", "end of line.", "real_world_r1"),
    "<<": tok("pošli do výstupu: std::cout << x. (S čísly je to bitový posun.)", "insert into output (or bit shift).", "real_world_r1"),
    ">>": tok("načti ze vstupu: std::cin >> x. (S čísly je to bitový posun.)", "extract from input (or bit shift).", "real_world_r1"),
    "auto": tok("„typ si odvoď sám“ podle hodnoty: auto x = 2.5; je double.", "'deduce the type': auto x = 2.5; is a double.", "auto"),
    "const": tok("konstanta – hodnota se po vytvoření už nesmí změnit.", "constant – the value can't change after creation.", "const"),
    "static_cast": tok("převod typu napsaný naschvál: static_cast<double>(7) je 7.0.", "explicit conversion: static_cast<double>(7) is 7.0.", "static_cast"),
    # klíčová slova
    "return": tok("vrať hodnotu tomu, kdo funkci zavolal, a funkci ukonči.", "give a value back to the caller and end the function.", "return"),
    "if": tok("„když“ – provede příkaz jen tehdy, když platí podmínka v závorce.", "'if' – runs only when the condition holds.", "conditions"),
    "else": tok("„jinak“ – provede se, když podmínka if neplatí.", "'otherwise' – runs when the if condition is false.", "conditions"),
    "for": tok("cyklus: opakuj tělo, dokud platí podmínka (s počítadlem).", "loop with a counter.", ""),
    "while": tok("cyklus „dokud“: opakuj, dokud platí podmínka.", "loop 'while' the condition holds.", ""),
    "true": tok("pravda (hodnota typu bool).", "true (a bool value).", "bool"),
    "false": tok("nepravda (hodnota typu bool).", "false (a bool value).", "bool"),
    "nullptr": tok("„nic“ – ukazatel, který neukazuje nikam.", "a pointer to nothing.", ""),
    "struct": tok("vlastní typ; jeho členy jsou standardně veřejné.", "a user-defined type; its members are public by default.", "classes"),
    "class": tok("vlastní typ; jeho členy jsou standardně soukromé.", "a user-defined type; its members are private by default.", "classes"),
    "public": tok("zpřístupní následující členy i zvenku.", "makes the following members accessible from outside.", "classes"),
    "sizeof": tok("velikost typu nebo hodnoty v bajtech; výraz uvnitř se nevyhodnotí.", "size of a type or value in bytes; the expression inside is not evaluated.", "sizeof"),
    "explicit": tok("konstruktor se nepoužije pro skrytý převod typu.", "the constructor is not used for implicit conversions.", "constructors"),
    "noexcept": tok("slib, že funkce nevyhodí výjimku (u přesouvacího konstruktoru je důležitý pro std::vector).", "a promise that the function throws no exceptions.", "rule_of_three"),
    "virtual": tok("metodu přepisuje potomek; volání přes ukazatel či referenci zavolá verzi podle skutečného objektu.", "a method derived classes override; calls through a pointer or reference use the real object's version.", "inheritance"),
    "override": tok("tahle metoda přepisuje virtuální metodu předka (překladač to ohlídá).", "this method overrides a virtual base method (the compiler checks it).", "inheritance"),
    "protected": tok("člen vidí třída a její potomci, zvenku ne.", "the member is visible to the class and its descendants, not outside.", "inheritance"),
    "template": tok("šablona: kód s typovým parametrem T, ze kterého překladač vytvoří verzi pro každý použitý typ.", "template: code with a type parameter T; the compiler creates a version for each type used.", "templates"),
    "typename": tok("typename T v template<…> zavádí typový parametr šablony (stejně jako class T).", "typename T in template<…> introduces a template type parameter (same as class T).", "templates"),
    "mutable": tok("mutable u lambdy dovolí měnit kopie zachycených proměnných (ve hře zatím nejde).", "mutable on a lambda lets it change its captured copies (not in the game yet).", "lambdas"),
    "sort": tok("std::sort(v.begin(), v.end()) seřadí prvky podle < (nebo podle tvé lambdy).", "std::sort(v.begin(), v.end()) sorts the elements by < (or by your lambda).", "stl_algorithms"),
    "find_if": tok("std::find_if vrátí iterátor na první prvek, pro který lambda vrátí true (jinak end()).", "std::find_if returns an iterator to the first element the lambda accepts (otherwise end()).", "stl_algorithms"),
    "count_if": tok("std::count_if spočítá prvky, pro které lambda vrátí true.", "std::count_if counts the elements the lambda accepts.", "stl_algorithms"),
    "accumulate": tok("std::accumulate(v.begin(), v.end(), 0) sečte prvky; typ výsledku určuje počáteční hodnota.", "std::accumulate(v.begin(), v.end(), 0) adds the elements; the start value decides the result type.", "stl_algorithms"),
    "transform": tok("std::transform zapíše výsledek lambdy pro každý prvek do jiného rozsahu.", "std::transform writes the lambda's result for each element into another range.", "stl_algorithms"),
    "try": tok("try { … } hlídá blok: když v něm (nebo ve volané funkci) vznikne výjimka, skočí se do odpovídajícího catch.", "try { … } guards a block: an exception thrown inside jumps to the matching catch.", "exceptions"),
    "catch": tok("catch (const T& e) { … } zachytí výjimku typu T nebo jeho potomka; catch (...) zachytí cokoli.", "catch (const T& e) { … } catches T or a derived type; catch (...) catches anything.", "exceptions"),
    "throw": tok("throw hodnota; vyhodí výjimku – funkce končí a hledá se nejbližší catch. Samotné throw; ji v catch pošle dál.", "throw value; throws an exception – functions end until a catch is found. A bare throw; rethrows inside catch.", "exceptions"),
    "map": tok("std::map<Klic, Hodnota> – slovník: m[klic] vrátí hodnotu (a chybějící klíč vytvoří), prvky jsou seřazené podle klíče.", "std::map<Key, Value> – a dictionary: m[key] returns the value (and creates a missing key); elements are sorted by key.", "containers"),
    "set": tok("std::set<T> – množina: každý prvek nejvýš jednou, seřazené.", "std::set<T> – a set: each element at most once, sorted.", "containers"),
    "pair": tok("std::pair<A, B> – dvojice hodnot .first a .second (prvek std::map).", "std::pair<A, B> – a pair .first and .second (an element of std::map).", "containers"),
    "optional": tok("std::optional<T> – buď hodnota typu T, nebo nic (std::nullopt). if (o) zjistí, jestli tam je; *o nebo o.value() ji vrátí.", "std::optional<T> – either a T or nothing (std::nullopt). if (o) checks; *o or o.value() returns it.", "optional"),
    "nullopt": tok("std::nullopt – „žádná hodnota“ pro std::optional (return std::nullopt;).", "std::nullopt – 'no value' for std::optional (return std::nullopt;).", "optional"),
    "operator": tok("přetížení operátoru: a + b pro vlastní typ zavolá funkci operator+.", "operator overloading: a + b on a user type calls operator+.", "operators"),
    "private": tok("omezí přístup k následujícím členům na samotnou třídu.", "limits access to the following members to the class itself.", "classes"),
    "this": tok("ukazatel na objekt, na kterém právě běží metoda.", "a pointer to the object this method is running on.", "encapsulation"),
    # herní API
    "me": tok("ty – kouzelník (objekt typu Mage). Přes tečku používáš jeho schopnosti: me.shoot(…).", "you – the mage (a Mage object).", "game_vs_cpp"),
    "world": tok("svět kolem tebe (objekt typu World): nepřátelé, čas, vzdálenosti.", "the world around you (World object).", "game_vs_cpp"),
    "Mage": tok("typ „kouzelník“ – herní API, ve skutečném C++ neexistuje.", "the 'mage' type – game API, not in real C++.", "game_vs_cpp"),
    "World": tok("typ „svět“ – herní API.", "the 'world' type – game API.", "game_vs_cpp"),
    "Enemy": tok("typ „nepřítel“ – herní API. Enemy* je ukazatel na nepřítele.", "the 'enemy' type – game API.", "game_vs_cpp"),
    "Spell": tok("struktura kouzla (hit, damage, element, target) – herní API.", "the spell struct – game API.", "hacking"),
    "Stats": tok("struktura vlastností mága pro build() – herní API.", "the stats struct for build() – game API.", "build"),
    "Vec2": tok("bod nebo směr se dvěma čísly (x, y) – herní API.", "a 2D point or direction – game API.", "game_vs_cpp"),
    "Target": tok("cíl kouzla bosse – herní API.", "a boss spell target – game API.", "hacking"),
    "shoot": tok("vystřel kouli: shoot(element, směr, síla). Čím větší síla, tím větší koule (a víc many).", "fire a bolt: shoot(element, direction, power).", "elements"),
    "heal": tok("vyléč se o zadaný počet životů.", "heal yourself.", ""),
    "shield": tok("vytvoř štít: shield(síla, sekundy).", "raise a shield: shield(strength, seconds).", ""),
    "facing": tok("směr, kterým se díváš (Vec2).", "the direction you face (Vec2).", ""),
    "nearestEnemy": tok("nejbližší nepřítel, nebo nullptr, když žádný není.", "the nearest enemy or nullptr.", ""),
    "pos": tok("pozice (Vec2).", "position (Vec2).", ""),
    "print": tok("vypiš hodnotu do herní konzole. Herní API – ve skutečném C++ se píše std::cout << x;", "print to the game console (game API; real C++ uses std::cout).", "print"),
    "wait": tok("počkej zadaný počet sekund (herní API).", "wait for seconds (game API).", "game_vs_cpp"),
    "rand": tok("náhodné celé číslo v rozsahu (herní API; v C++ <random>).", "random integer in a range (game API).", "game_vs_cpp"),
    "level": tok("tvoje úroveň (herní API pro build()).", "your level (game API for build()).", "build"),
    "cast": tok("jméno funkce kouzla. Hra ji zavolá, když kouzlo sešleš.", "the spell function name; the game calls it when you cast.", "functions_basics"),
    "build": tok("funkce, která určuje vlastnosti mága (Oltář Sebe).", "the function that defines your stats.", "build"),
    "Element": tok("výčet elementů (enum class): Element::Fire, Element::Ice…", "the element enum (enum class).", "elements"),
    "Element::*": tok("jedna hodnota výčtu Element. :: znamená „patří do“.", "one Element value; :: means 'belongs to'.", "elements"),
    "Element::Fire": tok("oheň – zapálí a pálí ještě chvíli po zásahu.", "fire – burns for a while.", "elements"),
    "Element::Ice": tok("led – zpomalí zasaženého.", "ice – slows the target.", "elements"),
    "Element::Lightning": tok("blesk – přeskočí na dalšího nepřítele.", "lightning – jumps to the next enemy.", "elements"),
    "Element::Earth": tok("země – odhodí nepřítele.", "earth – knocks the enemy back.", "elements"),
    "Element::Arcane": tok("arkánní – čistá magie bez zvláštního účinku.", "arcane – pure magic.", "elements"),
    "std": tok("std:: = věci ze standardní knihovny C++ (std::abs, std::max…).", "std:: = the C++ standard library.", ""),
    "sila": tok("jméno krabičky (proměnné). Jméno vymýšlíš ty.", "a variable name – you choose it.", "variables"),
    # symboly
    ";": tok("středník = konec příkazu. Každý příkaz v C++ končí středníkem.", "semicolon = end of a statement.", "semicolon"),
    "{": tok("začátek bloku – příkazy, které patří k sobě (tělo funkce, if, cyklu).", "start of a block.", "blocks"),
    "}": tok("konec bloku.", "end of a block.", "blocks"),
    "(": tok("závorka: argumenty funkce, podmínka nebo pořadí výpočtu.", "parenthesis: arguments, condition or grouping.", ""),
    ")": tok("konec závorky.", "closing parenthesis.", ""),
    "=": tok("přiřazení: ulož hodnotu vpravo do krabičky vlevo. (Porovnání je ==.)", "assignment (comparison is ==).", "variables"),
    "==": tok("porovnání „rovná se?“ – výsledek je true nebo false.", "comparison 'equals?'.", "comparison"),
    "!=": tok("porovnání „nerovná se?“", "comparison 'not equal?'.", "comparison"),
    "<": tok("menší než", "less than", "comparison"), ">": tok("větší než", "greater than", "comparison"),
    "<=": tok("menší nebo rovno", "less or equal", "comparison"), ">=": tok("větší nebo rovno", "greater or equal", "comparison"),
    "+": tok("sčítání", "addition", "expressions"), "-": tok("odčítání (nebo záporné číslo)", "subtraction", "expressions"),
    "*": tok("násobení", "multiplication", "expressions"),
    "/": tok("dělení. Dvě celá čísla dají celé číslo: 7 / 2 je 3!", "division; 7 / 2 is 3 for integers!", "integer_division"),
    "%": tok("zbytek po dělení: 7 % 3 je 1.", "remainder: 7 % 3 is 1.", "modulo"),
    "+=": tok("přičti k proměnné: x += 2 je totéž jako x = x + 2.", "add to: x += 2 means x = x + 2.", "compound_ops"),
    "-=": tok("odečti od proměnné: x -= 2.", "subtract from: x -= 2.", "compound_ops"),
    "*=": tok("vynásob proměnnou: x *= 2.", "multiply: x *= 2.", "compound_ops"),
    "/=": tok("vyděl proměnnou: x /= 2.", "divide: x /= 2.", "compound_ops"),
    "%=": tok("ulož zbytek po dělení: x %= 2.", "remainder-assign.", "compound_ops"),
    "++": tok("zvětši o 1: x++ je totéž jako x = x + 1.", "increment by 1.", "compound_ops"),
    "--": tok("zmenši o 1.", "decrement by 1.", "compound_ops"),
    "&&": tok("a zároveň (obě podmínky musí platit).", "and (both must hold).", "bool"),
    "||": tok("nebo (stačí jedna podmínka).", "or (one is enough).", "bool"),
    "!": tok("ne (obrátí true/false).", "not.", "bool"),
    ".": tok("tečka: použij část nebo schopnost objektu – me.shoot, v.x.", "dot: member access.", "functions_basics"),
    "->": tok("šipka: totéž co tečka, ale přes ukazatel – e->hp().", "arrow: member access through a pointer.", ""),
    "::": tok("„patří do“: Element::Fire je Fire z výčtu Element.", "'belongs to': Element::Fire.", "elements"),
    ",": tok("čárka odděluje argumenty funkce.", "comma separates arguments.", ""),
    "&": tok("reference: Mage& me = pracuješ přímo s původním objektem, ne s kopií.", "reference: work with the original.", ""),
    "?": tok("podmíněný výraz: podminka ? a : b.", "conditional: cond ? a : b.", "conditions"),
    "//": tok("komentář – poznámka pro lidi, počítač ji přeskočí.", "comment – ignored by the computer.", ""),
    "#number": tok("číslo (literál). Bez tečky je to int, s tečkou double.", "a number literal.", "types"),
    "#string": tok("text v uvozovkách (řetězec).", "text in quotes (a string).", "print"),
}


# ---------------------------------------------------------------- přátelské chyby (§5)

def mis(title_cs: str, how_cs: str, codex: str, title_en: str = "", how_en: str = "") -> dict:
    return {"title_cs": title_cs, "how_cs": how_cs, "codex": codex, "title_en": title_en or title_cs, "how_en": how_en or how_cs}


MISTAKES = {
    "missing_semicolon": mis("Chybí středník", "Přidej ; na konec příkazu, například int sila = 5;. Pokud je podtržené }, zkontroluj příkaz nad ním.", "semicolon",
                             "Missing semicolon", "Add ; at the end of the statement."),
    "expected_token": mis("Něco chybí nebo přebývá", "Zkontroluj závorky ( ) { } a čárky – ke každé otevírací patří zavírací.", "blocks"),
    "expected_expression": mis("Tady čekám hodnotu", "Za = nebo do závorky patří hodnota: číslo, proměnná nebo výpočet.", "expressions"),
    "expected_identifier": mis("Tady čekám jméno", "Napiš jméno proměnné nebo funkce (písmena, číslice, _, nezačíná číslicí).", "variables"),
    "expected_declaration": mis("Tady čekám funkci nebo proměnnou", "Mimo funkci smí být jen definice funkcí a proměnných. Nemáš navíc } nebo chybějící {?", "blocks"),
    "expected_type": mis("Tady čekám typ", "Napiš typ, např. int nebo double.", "types"),
    "else_without_if": mis("else bez if", "else musí být hned za tělem if. Nemáš za if (…) navíc středník?", "conditions"),
    "undeclared": mis("Neznámé jméno", "Porovnej podtržené jméno s tím, kde je vytvořené. C++ rozlišuje i velká a malá písmena. Pokud proměnná ještě neexistuje, vytvoř ji před použitím, například int sila = 5;.", "variables",
                      "Unknown name", "Typo? Or declare the variable first."),
    "redeclared": mis("Dvakrát stejná krabička", "Proměnná už existuje – pro změnu hodnoty napiš jen jmeno = …; bez typu.", "variables"),
    "type_mismatch": mis("Nesedí typ", "Porovnej druh hodnoty s tím, co se má uložit nebo vrátit. int je celé číslo, double desetinné číslo a bool jen true nebo false. Číslo v uvozovkách je text.", "types"),
    "arg_count": mis("Špatný počet argumentů", "Podívej se do nápovědy API, kolik hodnot funkce čeká (oddělují se čárkou).", "functions_basics"),
    "arg_type": mis("Argument má jiný typ", "Funkce čeká jiný typ hodnoty – podívej se na tooltip funkce.", "types"),
    "uninitialized": mis("Krabička bez hodnoty", "Dej proměnné počáteční hodnotu, např. = 0. Čtení prázdné krabičky je v C++ nedefinované chování.", "uninitialized"),
    "unsequenced": mis("Nedefinované pořadí", "Neměň a nečti stejnou proměnnou v jednom výrazu. Rozděl to do dvou příkazů.", "ub"),
    "integer_division": mis("Celočíselné dělení", "Chceš desetinný výsledek? Aspoň jedno číslo musí být double: 7 / 2.0 nebo static_cast<double>(x) / 2.", "integer_division"),
    "narrowing": mis("Ztráta desetinné části", "Převod double na int zahodí desetinnou část. Pokud to chceš, napiš static_cast<int>(…).", "static_cast"),
    "narrowing_braces": mis("Ztráta přesnosti ve {…}", "Složené závorky nedovolí převod, který může změnit hodnotu (např. double na int). Použij hodnotu správného typu, nebo napiš static_cast<…>(…).", "static_cast",
                            "Narrowing inside {…}", "Braces forbid conversions that may change the value (e.g. double to int). Use a value of the right type or write static_cast<…>(…)."),
    "deleted_assignment": mis("Objekt s const členem nejde přiřadit", "Const člen se po vytvoření nesmí změnit, proto ani celý objekt nejde přepsat pomocí =. Vytvoř nový objekt.", "classes",
                              "An object with a const member cannot be assigned", "A const member cannot change after creation, so the whole object cannot be overwritten with =."),
    "const_member_uninit": mis("Const člen potřebuje hodnotu", "Objekt s const členem bez výchozí hodnoty musí vzniknout s hodnotami, např. Bod b{1, 2};", "classes",
                               "A const member needs a value", "An object with a const member without a default must be created with values, e.g. Point p{1, 2};"),
    "member_paren_init": mis("Výchozí hodnota členu v závorkách", "Výchozí hodnotu členu napiš za = nebo do složených závorek: int x = 5; nebo int x{5};", "classes",
                             "Default member value in parentheses", "Write a default member value after = or in braces: int x = 5; or int x{5};"),
    "return_ref_needs_lvalue": mis("Referenci jde vrátit jen na proměnnou", "Funkce vrací referenci (&), takže musí vrátit něco s adresou – proměnnou nebo člen, ne výpočet. Jinak vrať hodnotu bez &.", "const_pointers",
                                   "A reference can only refer to a variable", "The function returns a reference (&), so return something with an address, not a computed value."),
    "return_local_ref": mis("Reference na lokální proměnnou", "Lokální proměnná po návratu z funkce zanikne – vracej hodnotu (bez &).", "const_pointers",
                            "Reference to a local variable", "A local variable dies when the function returns – return by value (without &)."),
    "no_member_decl": mis("Metoda není ve třídě deklarovaná", "Definice Typ::metoda(…) mimo třídu musí mít ve třídě deklaraci se stejnými parametry i const.", "encapsulation",
                          "The method is not declared in the class", "A definition Type::method(…) outside the class needs a declaration in the class with the same parameters and const."),
    "undefined_function": mis("Metoda nemá tělo", "Metoda je jen deklarovaná. Doplň tělo { … } ve třídě nebo definici mimo třídu.", "encapsulation",
                              "The method has no body", "The method is only declared. Add a body { … } in the class or a definition outside it."),
    "default_arg_redefined": mis("Výchozí hodnota parametru dvakrát", "Výchozí hodnoty parametrů napiš jen do deklarace ve třídě, ne do definice mimo ni.", "encapsulation",
                                 "Default argument repeated", "Write default arguments only in the declaration in the class."),
    "no_default_ctor": mis("Chybí výchozí konstruktor", "Třída má konstruktor s parametry, takže objekt bez argumentů nejde vytvořit. Předej argumenty, nebo přidej konstruktor bez parametrů (i = default).", "constructors",
                           "No default constructor", "The class has a constructor with parameters, so an object without arguments cannot be made. Pass arguments or add a parameterless constructor."),
    "no_matching_constructor": mis("Žádný konstruktor nesedí", "Počet a typy argumentů musí odpovídat některému konstruktoru třídy.", "constructors",
                                   "No matching constructor", "The number and types of arguments must match one of the class constructors."),
    "explicit_ctor": mis("Konstruktor je explicit", "explicit konstruktor se nepoužije pro skrytý převod (S s = 3;). Napiš typ výslovně: S s(3); nebo S{3}.", "constructors",
                         "The constructor is explicit", "An explicit constructor is not used for hidden conversions. Write the type: S s(3); or S{3}."),
    "deleted_function": mis("Smazaná funkce", "Funkce nebo konstruktor je označený = delete – autor třídy ho zakázal.", "constructors",
                            "Deleted function", "The function or constructor is marked = delete – the class author forbade it."),
    "init_order": mis("Jiné pořadí inicializace", "Členy se inicializují v pořadí, v jakém jsou deklarované ve třídě, ne podle pořadí v seznamu za dvojtečkou.", "constructors",
                      "Different initialization order", "Members are initialized in declaration order, not in the order of the initializer list."),
    "duplicate_init": mis("Člen inicializovaný dvakrát", "Každý člen smí být v inicializačním seznamu jen jednou.", "constructors",
                          "Member initialized twice", "Each member may appear in the initializer list only once."),
    "delegating_with_others": mis("Delegace a členy najednou", "Konstruktor, který volá jiný konstruktor (S() : S(0)), už nesmí inicializovat členy.", "constructors",
                                  "Delegation plus members", "A constructor that delegates (S() : S(0)) cannot also initialize members."),
    "bad_destructor": mis("Destruktor s parametry", "Destruktor ~Typ() nemá parametry ani návratový typ – volá se sám, když objekt zaniká.", "rule_of_three",
                          "Destructor with parameters", "A destructor ~Type() has no parameters or return type – it runs by itself when the object dies."),
    "bad_copy_ctor": mis("Kopírovací konstruktor bez reference", "Parametr kopírovacího konstruktoru musí být reference: Typ(const Typ& o). Bez & by se kopie volala donekonečna.", "rule_of_three",
                         "Copy constructor without a reference", "The copy constructor parameter must be a reference: Type(const Type& o)."),
    "rvalue_ref_needs_rvalue": mis("&& chce dočasnou hodnotu", "Parametr typu T&& přijme jen dočasnou hodnotu nebo std::move(proměnná). Proměnnou předej přes std::move, pokud ji už nepotřebuješ.", "rule_of_three",
                                   "&& needs a temporary", "A T&& parameter only takes a temporary or std::move(variable)."),
    "abstract_class": mis("Abstraktní třída", "Třída s metodou = 0 je jen „šablona“ pro potomky – objekt z ní nevytvoříš. Vytvoř potomka, který všechny = 0 metody implementuje.", "inheritance",
                          "Abstract class", "A class with a = 0 method is only a blueprint – create a derived class that implements them all."),
    "override_nothing": mis("override nic nepřepisuje", "Metoda s override musí přesně odpovídat virtuální metodě předka – jméno, parametry i const.", "inheritance",
                            "override overrides nothing", "A method marked override must exactly match a virtual base method – name, parameters and const."),
    "base_member_init": mis("Člen předka v seznamu potomka", "Členy předka nastavuje konstruktor předka: Potomek(…) : Predek(…), vlastniClen(…) {}", "inheritance",
                            "Base member in the derived list", "Base members are set by the base constructor: Derived(…) : Base(…), member(…) {}"),
    "pure_not_virtual": mis("= 0 bez virtual", "Čistě virtuální metoda musí být virtual: virtual void f() = 0;", "inheritance",
                            "= 0 without virtual", "A pure virtual method must be virtual: virtual void f() = 0;"),
    "bad_operator": mis("Špatný počet parametrů operátoru", "Členský operátor má o jeden parametr méně – levým operandem je objekt sám. Operátor se dvěma parametry napiš jako volnou funkci.", "operators",
                        "Wrong number of operator parameters", "A member operator has one parameter fewer – the left operand is the object itself."),
    "template_args": mis("Šabloně chybí typ", "Šablona sama není typ – dosaď typy do špičatých závorek: Zasobnik<int> z;", "templates",
                         "Template without a type", "A template alone is not a type – fill in the types in angle brackets: Stack<int> s;"),
    "template_deduction": mis("Typ šablony nejde odvodit", "Všechny argumenty pro stejné T musí mít stejný typ. Napiš typ výslovně (vetsi<double>(1, 2.5)) nebo argument převeď.", "templates",
                              "Template type cannot be deduced", "All arguments for the same T must have the same type. Spell the type (max<double>(1, 2.5)) or convert the argument."),
    "template_instance": mis("Šablonu nejde vytvořit", "Po dosazení typu nedává kód šablony smysl. Zkontroluj, co šablona s typem dělá.", "templates",
                             "Template cannot be instantiated", "With the type filled in, the template code does not make sense."),
    "template_instance_note": mis("Chyba uvnitř šablony", "Chyba je v těle šablony, ale způsobil ji typ z tohoto volání – typ nemá vše, co šablona používá (operátor, metodu…).", "templates",
                                  "Error inside a template", "The error is in the template body, caused by the type from this call – it lacks something the template uses."),
    "lambda_capture": mis("Lambda nezachytila proměnnou", "Lambda vidí jen to, co je v [ ]: [x] kopie, [&x] reference, [=] nebo [&] všechno použité.", "lambdas",
                          "Variable not captured", "A lambda only sees what is in [ ]: [x] copy, [&x] reference, [=] or [&] everything used."),
    "lambda_capture_const": mis("Změna zachycené kopie", "[x] zachytí kopii jen pro čtení. Chceš-li měnit původní proměnnou, napiš [&x].", "lambdas",
                                "Changing a captured copy", "[x] captures a read-only copy. To change the original, write [&x]."),
    "lambda_capture_global": mis("Zbytečné zachycení", "Globální proměnnou lambda vidí i bez zachycení – smaž ji z [ ].", "lambdas",
                                 "Needless capture", "A lambda sees globals without capturing – remove it from [ ]."),
    "algo_iterators": mis("Špatný rozsah", "Algoritmy berou rozsah [začátek, konec) z jednoho kontejneru: std::sort(v.begin(), v.end()).", "stl_algorithms",
                          "Wrong range", "Algorithms take a range [first, last) from one container: std::sort(v.begin(), v.end())."),
    "algo_callable": mis("Špatná funkce pro algoritmus", "Lambda musí brát tolik parametrů, kolik algoritmus předává (řazení 2 prvky, podmínka 1), a vracet správný typ.", "stl_algorithms",
                         "Wrong function for the algorithm", "The lambda must take as many parameters as the algorithm passes (sorting 2, a condition 1) and return the right type."),
    "algo_args": mis("Špatné argumenty algoritmu", "Algoritmu předej iterátory a hodnoty, ne {…}.", "stl_algorithms",
                     "Wrong algorithm arguments", "Pass iterators and values to the algorithm, not {…}."),
    "catch_all_last": mis("catch (...) není poslední", "catch (...) zachytí všechno, takže za ním už žádný catch nepřijde na řadu – dej ho na konec.", "exceptions",
                          "catch (...) is not last", "catch (...) catches everything, so put it last."),
    "catch_by_value": mis("Výjimka chycená hodnotou", "Chytej referencí: catch (const std::exception& e) – kopie by z potomka nechala jen předka.", "exceptions",
                          "Exception caught by value", "Catch by reference: catch (const std::exception& e) – a copy would slice a derived exception."),
    "bad_throw": mis("Tohle nejde vyhodit", "throw potřebuje hodnotu: throw std::runtime_error(\"…\"); nebo vlastní objekt.", "exceptions",
                     "Cannot throw this", "throw needs a value: throw std::runtime_error(\"…\"); or your own object."),
    "structured_binding": mis("Špatný počet jmen v [ ]", "auto [a, b] = x; rozbalí členy x do jmen – jmen musí být přesně tolik, kolik má typ členů.", "containers",
                              "Wrong number of names in [ ]", "auto [a, b] = x; unpacks the members of x – there must be exactly as many names as members."),
    "assign_in_condition": mis("= místo ==", "Jedno = ukládá hodnotu, porovnání jsou dvě: ==.", "comparison"),
    "empty_if": mis("Středník za if", "Smaž středník hned za if (…) – jinak podmínka neovládá nic.", "conditions"),
    "empty_loop": mis("Středník za cyklem", "Smaž středník hned za hlavičkou cyklu.", "blocks"),
    "missing_braces": mis("Chybí složené závorky", "K if/for/while bez { } patří jen první příkaz. Obal příkazy do { … }.", "blocks"),
    "missing_return": mis("Chybí return", "Funkce slíbila vrátit hodnotu. Na konec každé cesty napiš return …;", "return"),
    "return_missing_value": mis("return bez hodnoty", "Napiš za return hodnotu správného typu.", "return"),
    "return_value_in_void": mis("void nic nevrací", "Funkce typu void nemá vracet hodnotu – napiš jen return; nebo změň typ funkce.", "functions_basics"),
    "assign_const": mis("Konstanta se nemění", "Hodnota označená const je pevná. Použij jinou proměnnou, nebo smaž const.", "const"),
    "scroll_locked": mis("Svitek ještě nemáš", "Tuhle funkci herního API odemkne až svitek z dalších regionů.", "game_vs_cpp"),
    "feature_locked": mis("Tohle se naučíš později", "Tuhle část jazyka hra odemkne v dalším regionu. Zkus to zatím bez ní.", ""),
    "unscoped_enum": mis("Starý enum", "Funguje, ale ve vlastním kódu piš enum class – hodnoty pak potřebují předponu a nepletou se s čísly.", "enum_class"),
    "missing_entry": mis("Chybí hlavní funkce", "Kouzlo potřebuje funkci se správným jménem (např. void cast(Mage& me, World& world)).", "functions_basics"),
    "missing_cast": mis("Chybí funkce cast", "Kouzlo musí být funkce void cast(Mage& me, World& world) { … }.", "functions_basics"),
    "unknown_enum_value": mis("Neznámý element", "Vyber z nabídky: Element::Fire, Ice, Lightning, Earth nebo Arcane.", "elements"),
    "unknown_member": mis("Tohle objekt neumí", "Za tečkou je jméno, které objekt nemá. Napiš tečku a podívej se do nabídky.", "functions_basics"),
    "not_lvalue": mis("Sem nejde ukládat", "Vlevo od = musí být proměnná (krabička), ne výpočet ani číslo.", "variables"),
    "default": mis("Chyba v kódu", "Podívej se na podtržené místo. Chyba je normální – oprav ji a zkus to znovu.", "semicolon"),
}


# ---------------------------------------------------------------- prolog (§3)

ADA = (13.5, 6.5)
DUMMY = (13.5, 11.5)
ALTAR = (20.5, 8.5)
FIRE_POS = (13.5, 8.6)     # odkud se střílí na terč (dívat se na jih)


def t(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


SPELL_HEAD = "void cast(Mage& me, World& world) {\n"

STEPS = [
    {"id": "wake", "title": t("Probuzení ve věži", "Waking up in the tower"),
     "ada": t("Konečně ses probral, učni! Já jsem Ada a naučím tě Jazyk Stvoření. Pojď ke mně před dveře věže – chodíš klávesami {key:move_up} {key:move_left} {key:move_down} {key:move_right}.",
              "Finally awake, apprentice! I am Ada and I will teach you the Language of Creation. Come to me in front of the tower door – walk with {key:move_up} {key:move_left} {key:move_down} {key:move_right}."),
     "goal": t("Dojdi k mistryni Adě ({key:move_up} {key:move_left} {key:move_down} {key:move_right}).", "Walk to mistress Ada ({key:move_up} {key:move_left} {key:move_down} {key:move_right})."),
     "help": t("Ada stojí přímo před dveřmi věže, pod zlatým světlem. Drž {key:move_down} a pak {key:move_right}.", "Ada stands right in front of the tower door, under the golden light."),
     "done": t("Dobře. Chůze ti jde.", "Good. You can walk."),
     "marker": list(ADA), "trigger": {"type": "reach", "pos": list(ADA), "radius": 2.0},
     "solution": {"walk_to": [ADA[0], ADA[1] + 1.2]}},
    {"id": "first_scroll", "title": t("První svitek", "The first scroll"),
     "ada": t("Tohle je kouzlo. Je to jen text – návod, co má magie udělat. Postav se na zlatou značku čelem k terči a stiskni {key:cast_1}.",
              "This is a spell. It is just text – instructions for the magic. Stand on the golden mark facing the target and press {key:cast_1}."),
     "goal": t("Zasáhni terč kouzlem (klávesa {key:cast_1}).", "Hit the target with the spell (key {key:cast_1})."),
     "help": t("Stoupni si na zlatou značku a dívej se dolů na terč (klávesa {key:move_down}). Pak stiskni {key:cast_1}.", "Stand on the golden mark, face the target ({key:move_down}), press {key:cast_1}."),
     "done": t("Zásah! Kouzlo udělalo přesně to, co je v něm napsané.", "A hit! The spell did exactly what it says."),
     "spell": {"name": "Ohnivá střela", "code": SPELL_HEAD + "    me.shoot(Element::Fire, me.facing(), 3);\n}\n"},
     "marker": list(FIRE_POS), "codex": ["functions_basics"], "concepts": ["functions_basics"],
     "trigger": {"type": "hit", "kind": "dummy"},
     "solution": {"stand": list(FIRE_POS), "face": [0, 1], "cast": 0, "wait": 1.6}},
    {"id": "number", "title": t("Co když změníš číslo?", "What if you change the number?"),
     "ada": t("Otevři grimoár ({key:open_editor}). Číslo 3 je síla kouzla – v zlatém okénku ho přepiš na 10. Pak ulož (Ctrl+S), zavři (Esc) a sešli.",
              "Open your grimoire ({key:open_editor}). The number 3 is the power – change it to 10 in the golden box. Save (Ctrl+S), close (Esc) and cast."),
     "goal": t("Sešli kouzlo se silou aspoň 8.", "Cast the spell with power at least 8."),
     "help": t("V grimoáru jde upravit jen číslo v zlatém rámečku. Smaž 3, napiš 10, Ctrl+S, Esc, pak {key:cast_1}.", "Only the number in the golden box can be edited."),
     "show": t("Řádek má vypadat takhle: me.shoot(Element::Fire, me.facing(), 10);", "The line should read: me.shoot(Element::Fire, me.facing(), 10);"),
     "done": t("Vidíš tu kouli? Větší číslo, větší kouzlo. Čísla mění chování.", "See that bolt? Bigger number, bigger spell."),
     "template": SPELL_HEAD + "    me.shoot(Element::Fire, me.facing(), [[3]]);\n}\n",
     "marker": list(FIRE_POS), "concepts": ["expressions"],
     "trigger": {"type": "cast", "min_power": 8},
     "solution": {"holes": ["10"], "save": True, "stand": list(FIRE_POS), "face": [0, 1], "cast": 0, "wait": 0.5}},
    {"id": "element", "title": t("Jiný element", "Another element"),
     "ada": t("Slova v kouzle mají význam. Přepiš Fire na Ice – po napsání Element:: ti editor nabídne všechny elementy (Ctrl+Mezerník).",
              "Words have meaning. Change Fire to Ice – after Element:: the editor offers all elements (Ctrl+Space)."),
     "goal": t("Sešli ledovou kouli (Element::Ice).", "Cast an ice bolt (Element::Ice)."),
     "help": t("Najeď myší na Fire – uvidíš, co znamená. Přepiš ho na Ice, ulož a sešli.", "Hover over Fire to see what it means. Replace it with Ice."),
     "show": t("me.shoot(Element::Ice, me.facing(), 10);", "me.shoot(Element::Ice, me.facing(), 10);"),
     "done": t("Led! Zasažený nepřítel bude pomalejší.", "Ice! The target will be slower."),
     "template": SPELL_HEAD + "    me.shoot(Element::[[Fire]], me.facing(), 10);\n}\n",
     "marker": list(FIRE_POS), "codex": ["elements"], "concepts": ["elements"],
     "trigger": {"type": "cast", "element": 2},
     "solution": {"holes": ["Ice"], "save": True, "stand": list(FIRE_POS), "face": [0, 1], "cast": 0, "wait": 0.5}},
    {"id": "first_error", "title": t("První chyba (záměrná)", "The first (deliberate) error"),
     "ada": t("Teď něco rozbij – naschvál. Smaž středník ; na konci řádku a podívej se, co ti editor řekne. Nic se nestane, slibuju.",
              "Now break something – on purpose. Delete the semicolon ; at the end of the line and see what the editor says."),
     "goal": t("Smaž středník, přečti si chybu a pak ho zase dopiš.", "Delete the semicolon, read the error, then add it back."),
     "on_error": t("Vidíš? Editor ukáže, kde chyba je a jak ji opravit. Středník = konec příkazu. Teď ho zase dopiš.",
                   "See? The editor shows where the error is and how to fix it. Now add the semicolon back."),
     "help": t("Středník je poslední znak v zlatém okénku. Smaž ho (Backspace), počkej na hlášku, pak napiš ; zpátky.", "The semicolon is in the golden box."),
     "done": t("Chyby jsou normální. Každý mág je dělá – důležité je umět je přečíst.", "Errors are normal. Every mage makes them."),
     "template": SPELL_HEAD + "    me.shoot(Element::Ice, me.facing(), 10)[[;]]\n}\n",
     "codex": ["semicolon"], "concepts": ["semicolon"],
     "trigger": {"type": "error_fixed", "code": "missing_semicolon"},
     "solution": {"holes_sequence": [[""], [";"]], "save": True}},
    {"id": "predict", "title": t("Předpověz", "Predict"),
     "ada": t("Mág nejdřív čte, pak sesílá. Které z těchto dvou kouzel bude silnější?", "A mage reads before casting. Which of these two spells is stronger?"),
     "goal": t("Vyber, které kouzlo je silnější.", "Choose the stronger spell."),
     "help": t("Počítač nejdřív spočítá výraz v závorce: kolik je 4 + 4 a kolik 3 * 2?", "The computer evaluates the expression first."),
     "predict": {"options": [
         {"label": "A", "code": "me.shoot(Element::Fire, me.facing(), 4 + 4);"},
         {"label": "B", "code": "me.shoot(Element::Fire, me.facing(), 3 * 2);"},
         {"label": t("stejně silná", "equally strong"), "code": ""}],
         "correct": 0,
         "right": t("Správně! 4 + 4 je 8, 3 * 2 je jen 6. Počítač nejdřív spočítá výraz a pak ho použije.", "Right! 4 + 4 is 8, 3 * 2 is only 6."),
         "wrong": t("Těsně vedle – a to je v pořádku. 4 + 4 je 8, 3 * 2 je 6, takže A je silnější. Počítač nejdřív spočítá výraz.",
                    "Close – and that's fine. 4 + 4 is 8, 3 * 2 is 6, so A is stronger.")},
     "concepts": ["expressions"], "trigger": {"type": "answered"}, "solution": {"answer": 0}},
    {"id": "boxes", "title": t("Krabičky (proměnné)", "Boxes (variables)"),
     "ada": t("V mé dílně jsou krabičky se štítky. V kódu je to proměnná: int sila = 5; je krabička „sila“ s číslem 5. Napiš do shoot místo čísla 10 jméno krabičky.",
              "My workshop is full of labelled boxes. In code it is a variable: int sila = 5; is a box 'sila' holding 5. In shoot, write the box name instead of 10."),
     "goal": t("Použij krabičku sila v kouzle a sešli ho.", "Use the box sila in the spell and cast it."),
     "help": t("Dole v grimoáru vidíš panel krabiček. Změň 5 na jiné číslo – krabička se změní. Pak v druhém okénku přepiš 10 na sila.",
               "See the boxes panel at the bottom. Change 5 – the box changes. Then replace 10 with sila."),
     "show": t("int sila = 7;\nme.shoot(Element::Ice, me.facing(), sila);", "int sila = 7;\nme.shoot(Element::Ice, me.facing(), sila);"),
     "done": t("Výborně. Proměnná je krabička s hodnotou – a jméno krabičky můžeš použít všude, kde bys napsal číslo.",
               "Great. A variable is a box with a value – use its name anywhere you'd write a number."),
     "template": SPELL_HEAD + "    int sila = [[5]];\n    me.shoot(Element::Ice, me.facing(), [[10]]);\n}\n",
     "variables": True, "marker": list(FIRE_POS), "codex": ["variables"], "concepts": ["variables", "types"],
     "trigger": {"type": "cast", "code_regex": "shoot\\([^;]*\\bsila\\b"},
     "solution": {"holes": ["7", "sila"], "save": True, "stand": list(FIRE_POS), "face": [0, 1], "cast": 0, "wait": 0.5}},
    {"id": "own_line", "title": t("První vlastní řádek", "Your first own line"),
     "ada": t("Teď to napíšeš sám, od nuly. Do prázdného okénka napiš výstřel – začni „me.“ a editor ti nabídne, co kouzelník umí.",
              "Now write it yourself, from scratch. In the empty box type a shot – start with 'me.' and the editor will offer what a mage can do."),
     "goal": t("Napiš řádek me.shoot(…); tak, aby se kód přeložil.", "Write me.shoot(…); so that the code compiles."),
     "help": t("Napiš me. a vyber shoot. Doplň element, směr me.facing() a sílu. Na konec středník.", "Type me. and choose shoot."),
     "show": t("me.shoot(Element::Fire, me.facing(), 8);", "me.shoot(Element::Fire, me.facing(), 8);"),
     "done": t("Tvůj první vlastní řádek kódu. Zapiš si ho do paměti – a do grimoáru.", "Your first own line of code."),
     "template": SPELL_HEAD + "    [[]]\n}\n", "concepts": ["functions_basics"],
     "trigger": {"type": "compiled", "code_regex": "me\\.shoot\\(.+\\);"},
     "solution": {"holes": ["me.shoot(Element::Fire, me.facing(), 8);"], "save": True}},
    {"id": "parsons", "title": t("Skládačka", "The puzzle"),
     "ada": t("Vítr mi rozfoukal svitek. Seřaď řádky funkce cast myší – klikni na řádek v zásobě a táhni ho na správné místo. Pozor, dva řádky jsou falešné.",
              "The wind scattered my scroll. Put the lines of cast in order with the mouse. Careful, two lines are fake."),
     "goal": t("Seřaď řádky tak, aby funkce fungovala.", "Order the lines so the function works."),
     "help": t("Funkce začíná hlavičkou void cast(…) {, končí }. Krabička se musí vytvořit dřív, než ji použiješ. Falešné řádky nemají středník.",
               "The function starts with its header and ends with }. Declare before use. Fake lines lack a semicolon."),
     "show": t("void cast(…) {  →  int sila = 6;  →  me.shoot(…, sila);  →  }", "header → int sila = 6; → me.shoot(…, sila); → }"),
     "done": t("Svitek je celý. Tohle je struktura každé funkce: hlavička, tělo ve složených závorkách, příkazy se středníky.",
               "The scroll is whole: header, body in braces, statements with semicolons."),
     "parsons": {"lines": ["void cast(Mage& me, World& world) {", "int sila = 6;", "me.shoot(Element::Ice, me.facing(), sila);", "}"],
                 "distractors": ["int sila = 6", "me.shoot(Element::Ice, me.facing(), sila)"], "entry": "cast",
                 "spell_name": "Ledová střela"},
     "codex": ["blocks"], "concepts": ["functions_basics", "blocks"],
     "trigger": {"type": "parsons"}, "solution": {"order": [0, 1, 2, 3]}},
    {"id": "fight", "title": t("První boj", "The first fight"),
     "ada": t("U potoka se objevili tři slizové! Tvoje kouzlo z dílny je ve slotu 1. Mluvíš Jazykem Stvoření – použij ho.",
              "Three slimes appeared by the stream! Your spell is in slot 1. Use it."),
     "goal": t("Poraz tři slizy u potoka (klávesa {key:cast_1}).", "Defeat the three slimes by the stream (key {key:cast_1})."),
     "help": t("Otoč se ke slizovi a stiskni {key:cast_1}. Kouzlo letí tam, kam se díváš. Když dojde mana, chvíli počkej.",
               "Face a slime and press {key:cast_1}. Wait for mana if you run out."),
     "done": t("Vyhrál jsi svůj první souboj. Kód, který jsi napsal, tě ochránil.", "You won your first fight."),
     "spawn": [{"kind": "slime", "pos": [6.5, 13.5]}, {"kind": "slime", "pos": [10.5, 13.5]}, {"kind": "slime", "pos": [19.5, 13.5]}],
     "marker": [13.5, 13.0], "concepts": [], "trigger": {"type": "kill_spawned"}, "solution": {"fight": True}},
    {"id": "hack", "title": t("První hack (bez stresu)", "The first hack (no stress)"),
     "ada": t("Teď na tebe pošlu cvičné kouzlo. Čas se úplně zastaví a ty si můžeš přečíst můj kód. Uprav jediný povolený řádek tak, aby tě kouzlo nezranilo.",
              "Now I'll send a training spell at you. Time will stop completely and you can read my code. Change the single editable line so it can't hurt you."),
     "goal": t("Hackni Adino kouzlo, aby tě nezranilo.", "Hack Ada's spell so it doesn't hurt you."),
     "help": t("Kouzlo dává poškození podle s.damage. Kolik poškození tě nezraní?", "The spell deals s.damage. How much damage won't hurt you?"),
     "show": t("Přepiš řádek na: s.damage = 0;", "Change the line to: s.damage = 0;"),
     "on_fail": t("Au! To bolelo. Zkus menší číslo – nejlíp 0. Pošlu ho znovu.", "Ouch! Try a smaller number – 0 is best. Again."),
     "done": t("Kouzlo se rozpadlo. Cizí kouzla jsou jen kód – a kód umíš číst.", "The spell fell apart. Foreign spells are just code."),
     "hack": "p_ada_cvicne", "codex": ["hacking"], "concepts": ["hacking"],
     "trigger": {"type": "hack_safe"}, "solution": {"hack_replace": ["s.damage = 10;", "s.damage = 0;"]}},
    {"id": "build", "title": t("Postava", "Your character"),
     "ada": t("U Oltáře Sebe určíš, jaký mág budeš. Rozděl prvních 10 bodů – jen do krabiček přiřadíš čísla. Vpravo hned vidíš výsledek.",
              "At the Altar of Self you decide what kind of mage you'll be. Split your first 10 points – just assign numbers."),
     "goal": t("U Oltáře Sebe ({key:interact}) ulož svůj build.", "Save your build at the Altar of Self ({key:interact})."),
     "help": t("Oltář je vpravo od věže, svítí fialově. Změň čísla u s.hp, s.speed… a klikni „Vtělit build“.", "The altar glows purple east of the tower."),
     "done": t("Teď jsi opravdový mág. Vlastnosti můžeš kdykoli změnit tlačítkem Statistiky nebo u oltáře.", "You can change your stats any time with the Stats button or at the altar."),
     "marker": list(ALTAR), "codex": ["build"], "concepts": ["variables"],
     "trigger": {"type": "build"}, "solution": {"build": True}},
    {"id": "leave", "title": t("Odchod do vesnice", "Off to the village"),
     "ada": t("Tady máš svůj grimoár – patří ti. Stařešina ve vesnici potřebuje pomoc s kouzly. Jdi po cestě na jih.",
              "Here is your grimoire – it's yours. The village elder needs help with spells. Follow the road south."),
     "goal": t("Jdi po cestě na jih do Vesnice Proměnných.", "Follow the road south to the Village of Variables."),
     "help": t("Cesta vede přes most dolů k bráně. Stiskni {key:interact} u brány.", "The road leads over the bridge to the gate. Press {key:interact}."),
     "done": t("Hodně štěstí, učni.", "Good luck, apprentice."),
     "marker": [13.5, 19.5], "trigger": {"type": "leave"}, "solution": {"leave": True}},
]

SKIP_TEST = [
    {"q": t("Co udělá řádek  int sila = 5; ?", "What does  int sila = 5;  do?"),
     "options": [t("Vytvoří proměnnou sila typu int s hodnotou 5", "Creates an int variable sila holding 5"),
                 t("Porovná sila s číslem 5", "Compares sila with 5"), t("Vypíše číslo 5", "Prints 5")], "correct": 0},
    {"q": t("Kolik je v C++  7 / 2  (obě čísla jsou int)?", "In C++, what is  7 / 2  (both ints)?"),
     "options": [t("3.5", "3.5"), t("3", "3"), t("4", "4")], "correct": 1},
    {"q": t("Který řádek je správně?", "Which line is correct?"),
     "options": [t("int x = 5", "int x = 5"), t("int x = 5;", "int x = 5;"), t("int x == 5;", "int x == 5;")], "correct": 1},
]

PROLOGUE = {
    "scene": "res://scenes/main/prologue.tscn",
    "village_scene": "res://scenes/main/village.tscn",
    "village_spawn": [20.5, 0, 29.5],
    "help_after": 90,
    "ada": list(ADA),
    "steps": STEPS,
    "skip_test": SKIP_TEST,
    "skip_unlocks": {"codex": ["functions_basics", "elements", "semicolon", "variables", "blocks", "hacking", "build"],
                     "concepts": ["functions_basics", "expressions", "elements", "semicolon", "variables", "types", "blocks", "hacking"]},
    "final_spell": {"name": "Ohnivá střela", "name_en": "Fire Bolt",
                    "code": SPELL_HEAD + "    int sila = 5;\n    me.shoot(Element::Fire, me.facing(), sila);\n}\n"},
}


# ---------------------------------------------------------------- obtížnost (§6)

DIFFICULTY = {
    "default": "ucen",
    "order": ["ucen", "kouzelnik", "arcimag"],
    "modes": {
        "ucen": {"name": t("Učeň", "Apprentice"), "desc": t("Doporučeno pro začátečníky: hackování ti ukáže, které řádky upravit, nápovědy 1 a 2 zdarma, Ada pomůže po 90 s.",
                                                            "Recommended for beginners: hacking shows which lines to edit, hints 1–2 free, help after 90 s."),
                 "hack_guide": True, "hack_points_bonus": 0, "free_hint_levels": 2, "max_hint_level": 3,
                 "hidden_test_categories": True, "help_after": 90},
        "kouzelnik": {"name": t("Kouzelník", "Mage"), "desc": t("Standard: místo k úpravě si při hackování najdeš sám, nápověda 1 zdarma, další za runy.", "Standard: find the lines to hack yourself, hint 1 free, more for runes."),
                      "hack_guide": False, "hack_points_bonus": 0, "free_hint_levels": 1, "max_hint_level": 3,
                      "hidden_test_categories": True, "help_after": 0},
        "arcimag": {"name": t("Arcimág", "Archmage"), "desc": t("Pro zkušené: hackování bez rady, o 1 Hack Point méně, jen 1. nápověda, skryté testy bez kategorie.",
                                                               "For experts: hacking without help, fewer Hack Points, only hint 1."),
                    "hack_guide": False, "hack_points_bonus": -1, "free_hint_levels": 1, "max_hint_level": 1,
                    "hidden_test_categories": False, "help_after": 0},
    },
    "adaptive": {"offer_hint_after_failures": 3, "offer_example_after_failures": 5},
}


# ---------------------------------------------------------------- Strom Znalostí (§7, §14)

def c(cid: str, cs: str, en: str, region, act: int = 1, main: bool = False, requires: list | None = None) -> dict:
    return {"id": cid, "name": t(cs, en), "region": str(region), "act": act, "main": main, "requires": requires or []}


CONCEPTS = [
    # Region 1 – Vesnice Proměnných
    c("functions_basics", "Svitek = funkce", "Scroll = function", 1),
    c("semicolon", "Středník a chyby", "Semicolon and errors", 1),
    c("variables", "Proměnné", "Variables", 1, main=True),
    c("types", "Typy int, double, bool", "Types", 1, requires=["variables"]),
    c("expressions", "Výrazy a operátory", "Expressions", 1, main=True),
    c("integer_division", "Celočíselné dělení", "Integer division", 1, main=True, requires=["expressions"]),
    c("modulo", "Zbytek %", "Modulo %", 1, requires=["expressions"]),
    c("compound_ops", "+= ++ --", "+= ++ --", 1, requires=["expressions"]),
    c("return", "return", "return", 1, requires=["functions_basics"]),
    c("comparison", "Porovnání", "Comparison", 1, requires=["expressions"]),
    c("bool", "bool a logika", "bool and logic", 1, requires=["comparison"]),
    c("const", "const", "const", 1, requires=["variables"]),
    c("char", "char – znaky", "char", 1, requires=["types"]),
    c("auto", "auto", "auto", 1, requires=["types"]),
    c("static_cast", "static_cast", "static_cast", 1, requires=["integer_division"]),
    c("elements", "Výčet Element", "The Element enum", 1),
    c("blocks", "Bloky { }", "Blocks { }", 1),
    c("hacking", "Čtení cizího kódu", "Reading others' code", 1),
    c("ub", "Nedefinované chování", "Undefined behaviour", 1, requires=["integer_division"]),
    # Region 2–8 a Jádro (1. dějství)
    c("conditions", "if / else", "if / else", 2, main=True, requires=["bool"]),
    c("switch", "switch", "switch", 2, requires=["conditions"]),
    c("enum_class", "enum class", "enum class", 2, requires=["elements"]),
    c("short_circuit", "Zkratové vyhodnocení", "Short-circuit", 2, requires=["bool"]),
    c("loops", "Cykly for / while", "Loops", 3, main=True, requires=["conditions"]),
    c("do_while", "do-while", "do-while", 3, requires=["loops"]),
    c("nested_loops", "Vnořené cykly", "Nested loops", 3, requires=["loops"]),
    c("algorithms_basic", "Součet, maximum, počítání", "Sum, max, count", 3, requires=["loops"]),
    c("functions", "Vlastní funkce", "Own functions", 4, main=True, requires=["return"]),
    c("references", "Hodnota vs. reference (const&)", "Value vs reference", 4, requires=["functions"]),
    c("default_params", "Výchozí parametry", "Default parameters", 4, requires=["functions"]),
    c("overloading", "Přetěžování", "Overloading", 4, requires=["functions"]),
    c("scope", "Rozsah platnosti", "Scope", 4, requires=["functions"]),
    c("namespace", "namespace", "namespace", 4, requires=["scope"]),
    c("recursion", "Rekurze", "Recursion", 4, requires=["functions"]),
    c("main_cout", "main() a std::cout", "main() and std::cout", 4, requires=["functions"]),
    c("arrays", "Pole a std::array", "Arrays", 5, main=True, requires=["loops"]),
    c("vector", "std::vector", "std::vector", 5, main=True, requires=["arrays"]),
    c("string", "std::string", "std::string", 5, requires=["arrays"]),
    c("iterators", "Iterátory begin/end", "Iterators", 5, requires=["vector"]),
    c("arrays_2d", "2D pole", "2D arrays", 5, requires=["arrays"]),
    c("pointers", "Ukazatele", "Pointers", 6, main=True, requires=["references"]),
    c("nullptr", "nullptr", "nullptr", 6, requires=["pointers"]),
    c("heap", "new / delete, životnost", "new / delete, lifetime", 6, requires=["pointers"]),
    c("raii", "RAII", "RAII", 6, requires=["heap"]),
    c("smart_pointers", "unique_ptr, shared_ptr", "unique_ptr, shared_ptr", 6, main=True, requires=["raii"]),
    c("classes", "Třídy a objekty", "Classes", 7, main=True, requires=["functions"]),
    c("constructors", "Konstruktory, destruktory", "Constructors", 7, requires=["classes"]),
    c("encapsulation", "Zapouzdření", "Encapsulation", 7, requires=["classes"]),
    c("inheritance", "Dědičnost", "Inheritance", 7, requires=["classes"]),
    c("virtual", "virtual, override, abstraktní třídy", "virtual, override", 7, main=True, requires=["inheritance"]),
    c("rule_of_five", "Pravidlo 0/3/5", "Rule of 0/3/5", 7, requires=["constructors", "heap"]),
    c("operator_overloading", "Přetěžování operátorů", "Operator overloading", 7, requires=["classes"]),
    c("templates", "Šablony", "Templates", 8, main=True, requires=["functions"]),
    c("lambdas", "Lambdy", "Lambdas", 8, main=True, requires=["functions"]),
    c("containers", "map, set, unordered_map", "map, set, unordered_map", 8, requires=["vector"]),
    c("stl_algorithms", "sort, find_if, transform, accumulate", "STL algorithms", 8, requires=["lambdas", "vector"]),
    c("optional", "std::optional", "std::optional", 8, requires=["templates"]),
    c("exceptions", "Výjimky try/catch/throw", "Exceptions", "jadro", main=True, requires=["functions"]),
    # 2. dějství – skutečný kompilátor (§14.3)
    c("compiler", "Překlad a spuštění", "Compiling and running", "9", act=2, main=True, requires=["main_cout"]),
    c("compiler_errors", "Chyby kompilátoru vs. linkeru", "Compiler vs linker errors", "9", act=2, requires=["compiler"]),
    c("cin", "std::cin – vstup", "std::cin – input", "9", act=2, requires=["compiler"]),
    c("multi_file", "Více souborů, .h/.cpp", "Multiple files", "10", act=2, main=True, requires=["compiler"]),
    c("include_guards", "Include guards, #pragma once", "Include guards", "10", act=2, requires=["multi_file"]),
    c("linking", "Deklarace vs. definice, linkování", "Declarations and linking", "10", act=2, requires=["multi_file"]),
    c("complexity", "Složitost (Big-O)", "Complexity", "11", act=2, requires=["containers"]),
    c("container_choice", "Výběr kontejneru", "Choosing a container", "11", act=2, main=True, requires=["complexity"]),
    c("move", "Move sémantika, std::move", "Move semantics", "12", act=2, main=True, requires=["rule_of_five"]),
    c("sanitizers", "Sanitizery, úniky paměti", "Sanitizers", "12", act=2, requires=["move"]),
    c("error_handling", "Chybové stavy, noexcept, expected", "Error handling", "13", act=2, main=True, requires=["exceptions", "optional"]),
    c("debugger", "Debugger", "Debugger", "14", act=2, main=True, requires=["compiler"]),
    c("cmake", "CMake", "CMake", "14", act=2, main=True, requires=["multi_file"]),
    c("unit_tests", "Unit testy", "Unit tests", "14", act=2, main=True, requires=["cmake"]),
    c("warnings", "Kompilační flagy a varování", "Flags and warnings", "14", act=2, requires=["compiler"]),
    c("constexpr", "constexpr", "constexpr", "15", act=2, requires=["templates"]),
    c("structured_bindings", "Structured bindings", "Structured bindings", "15", act=2, requires=["containers"]),
    c("string_view_span", "string_view, span", "string_view, span", "15", act=2, requires=["string"]),
    c("ranges", "Ranges (základ)", "Ranges", "15", act=2, requires=["stl_algorithms"]),
    c("masterwork", "Mistrovské dílo", "Masterwork", "finale2", act=2, main=True, requires=["unit_tests", "move", "virtual"]),
]

REGION_NAMES = {"1": t("Vesnice Proměnných", "Village of Variables"), "2": t("Les Podmínek", "Forest of Conditions"),
                "3": t("Smyčkové hory", "Loop Mountains"), "4": t("Město Funkcí", "City of Functions"),
                "5": t("Bažina Polí", "Swamp of Arrays"), "6": t("Propast Ukazatelů", "Abyss of Pointers"),
                "7": t("Citadela Tříd", "Citadel of Classes"), "8": t("Věž Šablon", "Tower of Templates"),
                "jadro": t("Jádro", "The Core"), "9": t("Brána Překladače", "Compiler Gate"), "10": t("Město Hlaviček", "City of Headers"),
                "11": t("Sklady STL", "STL Warehouses"), "12": t("Kovárna Paměti", "Memory Forge"), "13": t("Soud Výjimek", "Court of Exceptions"),
                "14": t("Dílna Nástrojů", "Tool Workshop"), "15": t("Akademie Moderního C++", "Academy of Modern C++"),
                "finale2": t("Finále 2: Mistrovské dílo", "Finale 2: Masterwork")}
REGION_ORDER = ["1", "2", "3", "4", "5", "6", "7", "8", "jadro", "9", "10", "11", "12", "13", "14", "15", "finale2"]

KNOWLEDGE = {
    "mastery_quests": 3,
    "regions": REGION_NAMES,
    "region_order": REGION_ORDER,
    "boss_requires": {"r1_boss": ["variables", "expressions", "integer_division"],
                      "r2_boss": ["conditions", "short_circuit", "switch"],
                      "r3_boss": ["loops", "nested_loops", "algorithms_basic"],
                      "r4_boss": ["functions", "references", "recursion"],
                      "r5_boss": ["arrays", "vector", "string"],
                      "r6_boss": ["pointers", "heap", "smart_pointers"],
                      "r7_boss": ["classes", "inheritance", "virtual"],
                      "r8_boss": ["templates", "lambdas", "stl_algorithms"],
                      "r9_boss": ["exceptions"],
                      "r10_boss": ["compiler", "cin"],
                      "r11_boss": ["multi_file", "linking", "include_guards"],
                      "r12_boss": ["complexity", "container_choice"],
                      "r13_boss": ["move", "sanitizers"],
                      "r14_boss": ["error_handling"],
                      "r15_boss": ["debugger", "cmake"],
                      "r16_boss": ["ranges"],
                      "r17_boss": ["unit_tests", "smart_pointers", "virtual"]},
    "concepts": CONCEPTS,
}


# ---------------------------------------------------------------- nástěnka: šablony výzev (§7)

from cpp_board import CHALLENGES


GOLEM_WORKSHOP = [
    {
        "title": t("Adin golem · Přepiš číslo", "Ada's golem · Edit a number"),
        "story": t("Adin golem má vykročit o 10 kroků. Místo toho pořád dělá jen tři. Oprav číslo, které funkce vrací.",
                   "Ada's golem should take 10 steps. It keeps taking three. Fix the number the function returns."),
        "phase": 1, "entry": "kroky", "template": "int kroky() {\n    return 3;\n}\n",
        "tests": [{"args": [], "expect": 10}],
        "hints": [
            t("Podívej se na řádek s return.", "Look at the line with return."),
            t("Funkce vrátí číslo za return. Tím řekne golemovi, kolik kroků má udělat.", "The function returns the number after return. That tells the golem how many steps to take."),
            t("Řádek může vypadat takhle: return 10;", "The line can look like this: return 10;"),
        ],
    },
    {
        "title": t("Adin golem · Oprav podmínku", "Ada's golem · Fix a condition"),
        "story": t("Při méně než 30 HP má golem zapnout štít. Při 30 HP nebo více má střelit. Doplň hranici v podmínce.",
                   "Below 30 HP, the golem must raise its shield. At 30 HP or more, it must shoot. Fill in the threshold."),
        "phase": 2, "entry": "stit",
        "template": "bool stit(int hp) {\n    if (hp < 0) { return true; }\n    return false;\n}\n",
        "tests": [{"args": [8], "expect": True}, {"args": [30], "expect": False},
                  {"args": [29], "expect": True, "visible": False, "category": "hranice"}],
        "hints": [
            t("Začni u porovnání hp < 0.", "Start with the comparison hp < 0."),
            t("Znak < znamená méně než. Samotná hranice se do podmínky nepočítá.", "The < sign means strictly below. The threshold itself is excluded."),
            t("Zkus porovnání if (hp < 30).", "Try the comparison if (hp < 30)."),
        ],
    },
    {
        "title": t("Adin golem · Navrhni vlastní opravu", "Ada's golem · Write your own repair"),
        "story": t("Napiš reaguj(hp, mana). Bez alespoň 6 many golem čeká (0). Jinak se při méně než 30 HP kryje (1), při vyšších HP střílí (2).",
                   "Write reaguj(hp, mana). With less than 6 mana the golem waits (0). Otherwise it shields below 30 HP (1) and shoots at higher health (2)."),
        "phase": 2, "entry": "reaguj",
        "template": "int reaguj(int hp, int mana) {\n    // Vypiš pravidla vlastními příkazy.\n    return 0;\n}\n",
        "tests": [{"args": [8, 6], "expect": 1}, {"args": [30, 6], "expect": 2},
                  {"args": [5, 5], "expect": 0}, {"args": [100, 8], "expect": 2, "visible": False, "category": "střelba"},
                  {"args": [100, 1], "expect": 0, "visible": False, "category": "málo many"}],
        "hints": [
            t("Začni pravidlem, které platí, i když má golem dost HP.", "Start with the rule that applies even when the golem has enough HP."),
            t("Jakmile funkce vykoná return, už se další řádky v ní neprovedou.", "When the function runs return, it does not execute the later lines."),
            t("První pravidlo může být if (mana < 6) { return 0; }.", "The first rule could be if (mana < 6) { return 0; }."),
        ],
    },
]



def t2(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


# ---------------------------------------------------------------- porouchané věci (D-149)
BROKEN_THINGS = {
    "bell": {
        "title": t2("Porouchaný zvon · Nekonečný cyklus", "Broken bell · Endless loop"),
        "story": t2("Zvon na tržišti bije pořád dokola – jeho cyklus nikdy neskončí. Má udeřit tolikrát, kolik je hodin, a pak přestat. "
                    "Funkce vrací počet úderů.",
                    "The market bell keeps ringing – its loop never ends. It should strike as many times as the hour and then stop. "
                    "The function returns the number of strikes."),
        "phase": 3, "entry": "uderu",
        "template": "int uderu(int hodina) {\n    int pocet = 0;\n    while (true) {\n        pocet++;\n    }\n    return pocet;\n}\n",
        "tests": [{"args": [3], "expect": 3}, {"args": [12], "expect": 12}, {"args": [1], "expect": 1, "visible": False, "category": "hranice"}],
        "hints": [t2("Podívej se na podmínku cyklu while.", "Look at the while condition."),
                  t2("while (true) nikdy neskončí. Cyklus má běžet jen, dokud je pocet menší než hodina.",
                     "while (true) never ends. The loop should run only while pocet is less than hodina."),
                  t2("Zkus while (pocet < hodina).", "Try while (pocet < hodina).")],
        "reward": {"gold": 30, "xp": 20},
        "done": t2("Zvon odbil a utichl. Trhovci ti dali 30 zlatých a 20 XP.", "The bell struck and fell silent. The traders give you 30 gold and 20 XP."),
        "locked": t2("Zvon bije pořád dokola. Opravíš ho, až se naučíš cykly (Smyčkové hory).",
                     "The bell keeps ringing. You can fix it once you learn loops (Loop Mountains)."),
        "prompt": t2("Opravit porouchaný zvon", "Repair the broken bell"),
    },
    "bridge": {
        "title": t2("Porouchaný most · O prkno míň", "Broken bridge · One plank short"),
        "story": t2("Kouzelný most přes potok pokládá prkna cyklem, ale jedno pořád chybí. Funkce má vrátit, kolik prken položí pro danou délku – "
                    "musí jich být přesně tolik, kolik je délka.",
                    "The magic bridge lays planks with a loop, but one is always missing. The function returns how many planks it lays – "
                    "it must be exactly the length."),
        "phase": 3, "entry": "prkna",
        "template": "int prkna(int delka) {\n    int polozeno = 0;\n    for (int i = 1; i < delka; i++) {\n        polozeno++;\n    }\n    return polozeno;\n}\n",
        "tests": [{"args": [5], "expect": 5}, {"args": [8], "expect": 8}, {"args": [1], "expect": 1, "visible": False, "category": "hranice"}],
        "hints": [t2("Spočítej, kolikrát cyklus proběhne pro delka = 5.", "Count how many times the loop runs for delka = 5."),
                  t2("Cyklus začíná na 1 a končí před delka – to je o jedno prkno méně. Začni na 0, nebo porovnávej <=.",
                     "The loop starts at 1 and stops before delka – one plank short. Start at 0, or compare with <=."),
                  t2("Zkus for (int i = 0; i < delka; i++).", "Try for (int i = 0; i < delka; i++).")],
        "reward": {"gold": 25, "materials": 2},
        "done": t2("Most je celý – zkratka přes potok je otevřená. Pod prknem jsi našel 25 zlatých a 2 rudy.",
                   "The bridge is whole – the shortcut across the stream is open. Under a plank you find 25 gold and 2 ore."),
        "locked": t2("Mostu chybí prkno. Opravíš ho, až se naučíš cykly (Smyčkové hory).",
                     "The bridge is missing a plank. You can fix it once you learn loops (Loop Mountains)."),
        "prompt": t2("Opravit porouchaný most", "Repair the broken bridge"),
    },
    "guard_golem": {
        "title": t2("Zmatený strážný golem · Přítel, nebo nepřítel?", "Confused guard golem · Friend or foe?"),
        "story": t2("Strážný golem si plete přítele s nepřítelem – jiskří po poutnících a vlky nechá být. Má útočit jen na cíl, který "
                    "NENÍ přítel a ještě žije (hp > 0).",
                    "The guard golem mixes up friend and foe – it zaps travellers and ignores wolves. It should attack only a target that "
                    "is NOT a friend and is still alive (hp > 0)."),
        "phase": 2, "entry": "utocit",
        "template": "bool utocit(bool pritel, int hp) {\n    if (pritel) {\n        return true;\n    }\n    return false;\n}\n",
        "tests": [{"args": [False, 10], "expect": True}, {"args": [True, 10], "expect": False},
                  {"args": [False, 0], "expect": False, "visible": False, "category": "hranice"}],
        "hints": [t2("Golem teď útočí přesně na ty, na které nemá.", "Right now the golem attacks exactly the wrong targets."),
                  t2("Má útočit, když cíl NENÍ přítel a zároveň žije. Negace je !, „a zároveň“ je &&.",
                     "It should attack when the target is NOT a friend and is alive. Negation is !, 'and' is &&."),
                  t2("Zkus: return !pritel && hp > 0;", "Try: return !pritel && hp > 0;")],
        "reward": {"xp": 20, "item": "gloves"},
        "done": t2("Golem pozná přítele. Na znamení díků ti dal rukavice a dostáváš 20 XP.", "The golem knows its friends now. It gives you gloves and you earn 20 XP."),
        "locked": t2("Golem jiskří po každém, kdo jde kolem. Opravíš ho, až se naučíš podmínky (Les Podmínek).",
                     "The golem zaps everyone who passes. You can fix it once you learn conditions (Forest of Conditions)."),
        "prompt": t2("Opravit zmateného golema", "Repair the confused golem"),
    },
}

def main() -> None:
    write("data/codex/tokens.json", {"tokens": TOKENS})
    write("data/codex/mistakes.json", {"mistakes": MISTAKES})
    write("data/tutorial/prologue.json", PROLOGUE)
    write("data/tutorial/forest_golem.json", GOLEM_WORKSHOP)
    write("data/tutorial/broken_things.json", BROKEN_THINGS)
    write("data/balance/difficulty.json", DIFFICULTY)
    write("data/knowledge/concepts.json", KNOWLEDGE)
    write("data/knowledge/challenges.json", {"challenges": CHALLENGES})
    print(len(TOKENS), "tooltipů,", len(MISTAKES), "chyb,", len(STEPS), "kroků prologu,", len(CONCEPTS), "pojmů,",
          len(CHALLENGES), "výzev")


if __name__ == "__main__":
    import sys as _sys
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows
    main()
