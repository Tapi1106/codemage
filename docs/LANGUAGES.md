# Programovací jazyky průchodu

Hráč si v nové hře vybere jazyk: C++, Python, JavaScript, C#, Java, C nebo SQL. Svět, souboje a odměny jsou společné. Podle jazyka se mění úkoly, jejich zadavatelé a místa, prolog, Kodex, příručka, kouzla bossů i háčky výbavy (D-268).

## Kde co je

| Část | Soubor |
|---|---|
| Popis jazyka (název, startovní kód, háčky, klíčová slova) | `game/scripts/systems/lang/profile_<id>.gd`, čte ho `CodeLanguage` |
| Obsah jazyka | `game/data/languages/<id>/*.json`, generuje `tools/data/languages/`. Jazyk se v menu nabídne, až když existuje jeho `quests.json` |
| Interprety | `game/scripts/systems/lang/`: `js_*.gd`, `typed_*.gd` s `csharp_runtime.gd` a `java_runtime.gd`, `c_*.gd`, `sql_*.gd` |
| Společný základ interpretů (limity, hlášky, volání hry) | `game/scripts/systems/lang/lang_runtime.gd` |
| Porovnání interpretů se skutečnými překladači | `game/tests/lang/<id>/` |
| Ověření obsahu skutečnými překladači | `tools/data/languages/verify.py` |
| C++ | `cpplite` (GDExtension), data v `game/data/quests` a dalších původních souborech |
| Python | `game/scripts/systems/python_runtime.gd` a `game/scripts/systems/lang/py_*.gd` |

Kód hry se neptá na konkrétní jazyk. Ptá se `CodeLanguage.of(id)` nebo pracuje s úkolem, který nese klíč `code_language`.

## Rozhraní interpretu

Všechny interprety mají stejné metody jako `python_runtime.gd` a dědí je z `lang_runtime.gd`. Nikdy nespouštějí proces, soubory ani kód Godotu.

- `compile(code, flags := {}, language := "cs") -> {ok, diagnostics, statements}`. Diagnostika: `{line, col, length, severity, code, message, hint}`, řádky a sloupce od 1, text v jazyce `language` (`cs` nebo `en`). Zpráva řekne, co je špatně, `hint` jak to opravit. `flags.api` je seznam povolených volání hry, prázdný znamená všechna.
- `has_function(name)`, `is_compiled()`, `count_statements(fn := "") -> int`, `explain_line(line) -> String`, `set_host(callable)`.
- `run(entry, args, opts) -> {ok, steps, errors, error_kind, value, return_value, exception, stats, output, trace, ref_args}`. `opts`: `max_steps` (nejvýš 20 000, pro Python 200 000), `seed`, `input`, `trace`, `trace_statements`, `max_trace`, `gear_hook`, `keep_familiar`. `error_kind` je prázdný, `compile`, `runtime` nebo `step_limit`.
- `stats`: `actions`, `loop_iterations` (průchody cyklem, které něco seslaly), `nested_loops`, `recursion_depth`, `recursive_actions`. Podle nich hra pozná druh kouzla.
- `trace`: `{line, name, type, value, declaration, depth, function}` pro každé přiřazení, s `trace_statements` i `{line, statement: true}` pro každý příkaz.
- `run("cast", [mág, svět])` dostane čísla a předá kódu objekty. Volání hry jde přes `host.call(api, args)`, jména a pořadí argumentů jako v `python_runtime.gd` (`Mage.shoot`, `World.nearestEnemy`, …).
- `familiar_step(host, finish)`: pomocník vyvolaný přes `summon` volá `update(owl, world, state)` a na konci `on_finish(state)`. Paměť `state` je na začátku prázdná: v JavaScriptu objekt, v C# `Dictionary<string, int>`, v Javě `Map<String, Integer>`, v C `int state[8]` samých nul.
- Argumenty úkolů přijdou jako hodnoty hry (celá a desetinná čísla, text, `bool`, pole, slovníky, `null`) a převedou se podle parametrů funkce. Návratová hodnota jde stejnou cestou zpět: celé číslo zůstane celé i v JavaScriptu, seznam, pole a množina je `Array`, mapa, objekt a struktura `Dictionary`, znak text. `ref_args` jsou argumenty po doběhnutí, takže úkol může zkontrolovat pole změněné na místě.
- Vrácené struktury (Damage, Spell, Stats) jsou `Dictionary` s klíči `amount, element, critical, pierce`, `hit, damage, element, target, speed, count` a `hp, speed, magic, mana, regen`, ať se v jazyce jmenují jakkoli. `element` je celé číslo 0 až 8, `target` číslo cíle.

**Limit kroků musí platit všude.** Hráč smí napsat cokoli a hra nesmí zamrznout. Každá knihovní operace proto odečte kroky podle skutečné práce (délka textu, počet prvků, porovnávání při řazení, růst výsledku), stejně tak příprava statických hodnot a rozbalování maker, pohledů nebo aliasů při překladu. Hloubka vnoření má mez a končí hláškou. Žádný běh s výchozím limitem nemá trvat déle než půl sekundy. Dělení nejmenšího 64bitového čísla −1 shodí i samotný Godot, vždy ho ošetři předem.

## Python 3.12

Interpret se drží CPythonu 3.12: stejný výpis, stejné `repr`, stejné anglické texty výjimek v `str(e)`. Hláška pro hráče mimo program má tvar `Typ: původní zpráva. Vysvětlení v jazyce hry` a v `hint` radu.

Cesta programu: `py_lexer.gd` a `py_parser.gd` (strom), `py_symbols.gd` (komu patří které jméno), `py_compiler.gd` (registrový bajtkód, instrukce popisuje `py_ops.gd`), `py_machine.gd` (smyčka, která ho provádí). Volání funkcí v Pythonu nezanořuje GDScript. Chování hodnot drží řetěz dědičnosti `py_core → py_equal → py_format → py_attributes → py_calls → py_operators → py_actions → py_machine → python_runtime`. Hodnoty jsou v `py_objects.gd`, velká čísla v `py_numbers.gd`, metody vestavěných typů v `py_type_*.gd`. Knihovna je napsaná převážně v Pythonu (`py_stdlib.gd`, `py_stdlib_types.gd`) a běží stejným interpretem, jen nativní části jsou v `py_modules.gd`, `py_json.gd` a `py_regex.gd`.

| Oblast | Co lze použít | Omezení proti CPythonu |
|---|---|---|
| Hodnoty | `int` libovolné velikosti, `float` včetně `inf` a `nan`, `bool`, `str`, `None`, seznamy, n-tice, množiny, `frozenset`, slovníky s živými pohledy, `range`, řezy, rozbalování, `:=` | Chybí `complex`, `bytes` a znak NUL. Pořadí množin a hodnoty `hash` a `id` se mohou lišit. |
| Text | Celý formátovací minijazyk včetně vnořené šířky, f-stringy podle 3.12, `str.format`, `%`, raw řetězce, escapy | Chybí `encode`. |
| Funkce | Poziční i jen pojmenované parametry, dekorátory, uzávěry, `global`, `nonlocal`, lambda, generátory se `send`, `throw`, `close` a `yield from`. Rekurze zhruba do 1000 úrovní, pak `RecursionError`. | Anotace se nekontrolují. Chybí `async`, vlákna a dynamické spouštění kódu. |
| Třídy | Násobné dědění (C3), `super()`, metatřídy, deskriptory, `property`, `__new__`, `__getattr__`, `__setattr__`, dědění od vestavěných typů, reflektované operátory, `class X[T]` | Chybí `__traceback__`. |
| Příkazy | Všechny příkazy 3.12 včetně `match` se všemi vzory, `raise from`, `finally` s `return` v cyklu, `type` | Bez skupin výjimek a `except*`. |
| Moduly | `abc`, `bisect`, `collections`, `collections.abc`, `contextlib`, `copy`, `csv`, `dataclasses`, `datetime`, `enum`, `fnmatch`, `functools`, `heapq`, `io`, `itertools`, `json`, `math`, `operator`, `os`, `os.path`, `pathlib`, `random`, `re`, `statistics`, `string`, `sys`, `textwrap`, `time`, `types`, `typing`, `unittest` | Z modulů je jen běžně používaná část. Náhodná čísla mají seed běhu a vlastní posloupnost. `date.today()` vrací 1. ledna 2000, `sleep` pouze posune virtuální čas. `unittest.main()` skončí při první chybě. `os.remove` chybí. |

**Kroky.** Jeden krok je přibližně jeden příkaz, osm průchodů vnitřní smyčky vestavěné funkce, nebo odpovídající práce knihovny. Sledování (`trace`) počet kroků nemění. Založení třídy dekorátorem `dataclass`, `namedtuple` nebo `Enum` stojí jeden příkaz. Program s 200 000 kroky běží podle druhu práce 0,1 až 1,2 s.

`run("", [], opts)` provede příkazy modulu. `run("main", [], opts)` navíc zavolá případnou funkci `main`, pokud ji modul již nezavolal. Kouzla, háčky a jiné pojmenované vstupy běží po inicializaci modulu. Jména metod hry přijímají oba zápisy, například `nearest_enemy()` i `nearestEnemy()`.

Více zdrojů odděl značkami `// ===== soubor: main.py =====` a `// ===== soubor: sklad.py =====` na samostatných řádcích podle `CompilerBackend.split_files`. Zdrojové moduly se načítají přes `import` jednou za běh. Diagnostika uvádí `file` a řádek v daném souboru, chyba uvnitř knihovny ukazuje na řádek hráčova volání. Celý vstup má nejvýš `LangRuntime.MAX_CODE` (60 000) znaků. Výchozí limit je 10 000 kroků.

`opts.files` je slovník názvů a textů. `open` v režimech `r`, `w`, `a` a `Path` pracují výhradně s kopií v paměti. Výsledek `run` ji vrací v `files`. Další běh začne znovu z předaného vstupu. Zdrojové moduly a tyto datové soubory jsou oddělené.

Referenční výpisy přepočítá `py -3.12 game/tests/lang/python/expected.py`, delší programy čte z `programs.txt` vedle sebe. Se skutečným Pythonem je porovnává `test_lang_python.gd`. Kroky, hloubku volání, hlášky a typy hodnot kontroluje `test_lang_python_core.gd`, mezní případy `test_lang_python_limits.gd`.

## JavaScript, C#, Java a C

Podmnožina musí být platný kód skutečného jazyka (ES2023, C# 13, Java 25 s funkcemi mimo třídu, C17) a dávat stejný výsledek.

Společné: proměnné, `if`/`else`, `switch`, `?:`, `while`, `do`, `for`, `break`, `continue`, funkce, rekurze, `// …` a `/* … */`, řetězce s únikovými znaky, operátory včetně `++`, `+=`, `&&`, `||`, `!`, bitových a zkráceného vyhodnocení. Chyby mluví řečí daného jazyka: chybějící středník (C, C#, Java), neznámé jméno, špatný počet argumentů, nespárovaná závorka.

| | JavaScript | C# | Java | C |
|---|---|---|---|---|
| Typy | dynamické, `let`, `const`, `===`, `null`, `undefined`, pravdivost, čísla jen desetinná (celá se vypisují bez tečky) | statické, `int`, `long`, `double`, `bool`, `char`, `string`, `var`, `int?` | statické, `int`, `long`, `double`, `boolean`, `char`, `String`, `var`, `final` | statické, `int`, `long`, `double`, `char`, `bool`, ukazatele, `const` |
| Přetečení `int` | není | přeteče na 32 bitů | přeteče na 32 bitů | chyba běhu (nedefinované chování) |
| Celočíselné dělení | `/` desetinné, `Math.trunc`, `Math.floor` | dělí celočíselně | dělí celočíselně | dělí celočíselně |
| Pole a kolekce | `[…]`, `push`, `pop`, `length`, `map`, `filter`, `reduce`, `find`, `some`, `every`, `includes`, `indexOf`, `slice`, `join`, `sort`, `forEach`, `for…of`, rozklad, `...`, `Map`, `Set` | `int[]`, `List<T>`, `Dictionary<K,V>`, `HashSet<T>`, `Queue<T>`, `Stack<T>`, `foreach`, LINQ (`Where`, `Select`, `Sum`, `Count`, `Any`, `All`, `Max`, `Min`, `OrderBy`, `First`, `ToList`, `ToArray`) | `int[]`, `ArrayList`, `HashMap`, `HashSet`, `ArrayDeque`, `List.of`, for-each, `Arrays.sort`, `Collections.sort`, proudy (`stream`, `filter`, `map`, `mapToInt`, `sum`, `toList`) | pole pevné délky, ukazatelová aritmetika, `&`, `*`, `NULL`, `malloc`, `calloc`, `free`, `sizeof` |
| Objekty | objekty, `class`, `constructor`, metody, `this`, `extends`, funkce `=>`, uzávěry | `class`, `struct`, `record`, vlastnosti, konstruktory, `static`, `interface`, `override`, lambdy | `class`, `record`, `interface`, konstruktory, `static`, `extends`, `implements`, lambdy, `equals` | `struct`, `typedef`, `enum`, `->`, `.`, ukazatele na funkci |
| Chyby | `throw new Error("…")`, `try`, `catch`, `finally` | výjimky, `using`, `finally` | výjimky, `try` se zdrojem, `finally` | návratové kódy, `assert` |
| Text | `` `${x}` ``, `length`, `charAt`, `toUpperCase`, `split`, `slice`, `trim` | `$"{x}"`, `Length`, `Substring`, `Split`, `ToUpper`, `Trim`, `StringBuilder` | `length()`, `charAt`, `substring`, `split`, `toUpperCase`, `trim`, `StringBuilder`, `String.valueOf` | `char[]`, `strlen`, `strcmp`, `strcpy`, `strcat` |
| Vstup a výstup | `readline()`, `console.log`, `print` | `Console.ReadLine()`, `Console.WriteLine`, `int.Parse` | `IO.readln()`, `IO.println`, `System.out.println`, `Integer.parseInt` | `scanf` (`%d`, `%lf`, `%s`), `printf`, `puts` |
| Chyby běhu | `TypeError`, `ReferenceError`, `RangeError` | `IndexOutOfRangeException`, `NullReferenceException`, `DivideByZeroException` | `ArrayIndexOutOfBoundsException`, `NullPointerException`, `ArithmeticException` | čtení mimo pole, `NULL`, použití po `free`, dvojí `free`, neuvolněná paměť |

`using` v C# a `import` v Javě se přijmou a nic nenačítají.

## Projekt z více souborů

Program je jeden text, soubory v něm oddělují řádky `// ===== soubor: jméno =====`. Dělí ho `source_files.gd`: každý soubor se čte zvlášť a text před ním nahradí mezery, takže řádek v hlášce platí v celém textu. `ProjectFiles.join` dává hlavní soubor na konec, protože testy funkcí za program připisují vlastní kód.

- **JavaScript** (`js_modules.gd`): `import` a `export` i `require` a `module.exports`, hlavní je `main.js`. Každý soubor má vlastní jména. Import je kopie hodnoty, kruhová závislost je chyba, `export … from` chybí.
- **C#** (`Program.cs`) a **Java** (`Main.java`): `using`, `import`, `namespace` a `package` na začátku každého souboru, ostatní soubory obsahují jen třídy. Veřejná třída Javy se jmenuje jako soubor. `using` a `import` z jednoho souboru hra uznává i v dalších, skutečný překladač ne.
- **C** (`main.c`): `#include "vlastni.h"` vloží hlavičku projektu. Soubory `.c` se překládají za sebou jako jeden program, makra končí se souborem a stejně pojmenované `static` funkce se rozliší. Chybějící prototyp proto hra nemusí odhalit.
- **Python**: oddíl výše. **C++** od 10. oblasti překládá skutečný překladač.

C jde dál než tabulka: téměř celá C17 včetně preprocesoru (makra s parametry, `#if`, hlavičky), bitových polí, `union`, `goto`, `_Generic`, proměnného počtu parametrů, polí proměnné délky, ukazatelů na ukazatele a na funkce. Co je ve které hlavičce, je v `c_headers.gd`; funkce bez své hlavičky je chyba. Schválně chybí soubory a systémové funkce a skutečný `long double`. Přísnější než gcc: chybějící `return`, `scanf` bez `&`, `%d` s `double`, `sqrt(-1)`, neuvolněná paměť. `long` má 8 bajtů a argumenty se vyhodnocují zprava doleva jako v gcc. Program se před během převede na uzly (`c_lower.gd`, `c_nodes.gd`), díky tomu je rychlý.

C# a Java pokrývají jazyk téměř celý (třídy, rozhraní, generika, záznamy, vzory, lambdy, iterátory) a běžnou část knihovny: texty, kolekce, LINQ a proudy, `Math`, velká čísla, formátování.

- Vědomě chybí v obou: datum a čas, vlákna a `async`, soubory, `Regex` a `Pattern`, stejně pojmenované třídy v různých jmenných prostorech.
- V C# chybí `Span`, `StringReader`, `NumberStyles.HexNumber`, `ref return` a místní `ref`, vlastní `add` a `remove` u událostí, `goto` v iterátoru. Dva stejné texty složené za běhu jsou přes `(object)a == (object)b` stejné, v .NET jsou to dva objekty. `Math.Cbrt(27)` je 3 jako ve Windows, v Linuxu vyjde 3.0000000000000004.
- V Javě chybí `DecimalFormat`, `headMap`, `tailMap` a `reversed()` jsou kopie místo pohledů, zpráva `NullPointerException` je kratší. Hra přijme `groupingBy(f, maxBy(Comparator.naturalOrder()))`, který `javac` bez napsaných typů neodvodí.
- Překlad má strop: vejde se 50 lambd nebo 100 volání v sobě, hlubší kód hra odmítne. Výraz, u kterého by se muselo zkoušet příliš mnoho možností, se odmítne s radou uložit část do proměnné.

Program (`main`) je v JavaScriptu a C# řada příkazů mimo funkce (v C# i `static void Main()`), v Javě `void main()`, v C `int main(void)`. Příkazy mimo funkce se provedou na začátku každého běhu.

### Herní API

| | JavaScript, Java | C# | C |
|---|---|---|---|
| Kouzlo | `function cast(me, world)`, `void cast(Mage me, World world)` | `void Cast(Mage me, World world)` | `void cast(Mage *me, World *world)` |
| Střela | `me.shoot(Element.FIRE, me.facing(), 5)` | `me.Shoot(Element.Fire, me.Facing(), 5)` | `mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 5)` |
| Nejbližší nepřítel | `world.nearestEnemy()` nebo `null` | `world.NearestEnemy()` nebo `null` | `world_nearest_enemy(world)` nebo `NULL` |
| Všichni | `world.enemies()` (pole, v Javě `List<Enemy>`) | `world.Enemies()` (`List<Enemy>`) | `int world_enemies(World *world, Enemy *out[], int max)` |
| Ostatní metody | `heal`, `shield`, `dash`, `hp`, `maxHp`, `mana`, `maxMana`, `pos`, `recoverMana`, `isBoss`, `weakness`, `distance`, `time`, `summon` | totéž s velkým písmenem | `mage_…`, `world_…`, `enemy_…` malými písmeny s podtržítky |
| Směr | `new Vec2(x, y)`, `add`, `sub`, `scale`, `length`, `normalized`, `dot` | totéž s velkým písmenem, vlastnosti `X`, `Y` | `Vec2 v = {x, y}`, `vec2_add`, `vec2_sub`, `vec2_scale`, `vec2_length`, `vec2_normalized`, `vec2_dot` |
| Volné funkce | `wait(0.2)`, `rand(1, 6)`, `level()` | `Wait`, `Rand`, `Level` | `wait`, `rand_between(1, 6)`, `level()` |

Hra volá vstupní body jménem `cast`, `build`, `onHit`, `onSpellIncoming`, `onCast`, `onDash`, `onTick`, `onEvent`, `update`, `on_finish`. C# je hledá s velkým písmenem (`Cast`, `OnHit`, `OnFinish`), C malými písmeny s podtržítky (`on_hit`, `on_spell_incoming`), JavaScript a Java `onFinish`.

Struktury: JavaScript vrací objekt `{hit: true, damage: 10, element: Element.FIRE, target: t}`. Java a C# mají předem známé typy `Spell`, `Damage`, `Stats` a `Event`, Java `new Spell(true, 10, Element.FIRE, t)`, C# `new Spell { Hit = true, Damage = 10, Element = Element.Fire, Target = t }`. V C jsou to `struct` se stejnými poli malými písmeny a `(Spell){true, 10, ELEMENT_FIRE, t}`. Háčky helmy a rukavic vrací upravené kouzlo, háček brnění upravené poškození. Kouzlo bosse dostane cíl typu `Target` (v C `Target *`), se kterým jde jen zacházet jako s hodnotou.

| Háček | JavaScript | C# | Java | C |
|---|---|---|---|---|
| brnění | `onHit(incoming, me)` | `Damage OnHit(Damage incoming, Mage me)` | `Damage onHit(Damage incoming, Mage me)` | `Damage on_hit(Damage incoming, Mage *me)` |
| helma | `onSpellIncoming(spell, me)` | `Spell OnSpellIncoming(Spell spell, Mage me)` | `Spell onSpellIncoming(Spell spell, Mage me)` | `Spell on_spell_incoming(Spell spell, Mage *me)` |
| rukavice | `onCast(spell, me)` | `Spell OnCast(Spell spell, Mage me)` | `Spell onCast(Spell spell, Mage me)` | `Spell on_cast(Spell spell, Mage *me)` |
| boty | `onDash(me)` | `void OnDash(Mage me)` | `void onDash(Mage me)` | `void on_dash(Mage *me)` |
| amulet | `onTick(me, dt)` | `void OnTick(Mage me, double dt)` | `void onTick(Mage me, double dt)` | `void on_tick(Mage *me, double dt)` |
| prsten | `onEvent(event, me)` | `void OnEvent(Event e, Mage me)` | `void onEvent(Event event, Mage me)` | `void on_event(Event event, Mage *me)` |
| sestavení | `build()` | `Stats Build()` | `Stats build()` | `Stats build(void)` |
| pomocník | `update(owl, world, state)` | `void Update(Familiar owl, World world, Dictionary<string, int> state)` | `void update(Familiar owl, World world, Map<String, Integer> state)` | `void update(Familiar *owl, World *world, int state[8])` |

Pořadí hodnot: `Damage(amount, element, critical, pierce)`, `Spell(hit, damage, element, target)`, `Stats(hp, speed, magic, mana, regen)`.

## SQL

Podmnožina SQLite, tabulky jen v paměti. Skript je řada příkazů oddělených středníkem.

- Dotazy: `SELECT`, výrazy a `AS`, `DISTINCT`, `WHERE`, `AND`, `OR`, `NOT`, `IN`, `BETWEEN`, `LIKE`, `IS NULL`, `ORDER BY`, `LIMIT`, `OFFSET`, `GROUP BY`, `HAVING`, `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP_CONCAT`, `JOIN`, `LEFT JOIN`, `RIGHT JOIN`, `FULL JOIN`, `CROSS JOIN`, `NATURAL JOIN`, `USING`, vnořené dotazy, `EXISTS`, `CASE`, `COALESCE`, `NULLIF`, `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`, `WITH` i `WITH RECURSIVE`, okna `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `SUM(…) OVER (PARTITION BY … ORDER BY …)`, dvojice hodnot `(x, y) = (1, 2)` a `(x, y) IN (SELECT …)`, i v `CASE (x, y) WHEN (1, 2)`.
- Změny: `INSERT INTO … VALUES`, `INSERT INTO … SELECT`, `ON CONFLICT … DO NOTHING` a `DO UPDATE` i bez sloupce, `UPDATE … SET … WHERE`, `UPDATE … SET … FROM`, `SET (a, b) = …`, `RETURNING`, `DELETE FROM`, `CREATE TABLE` s `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `DEFAULT`, `CHECK`, `REFERENCES`, `DROP TABLE`, `CREATE VIEW`, `CREATE INDEX`, `CREATE TRIGGER … AFTER INSERT`, `BEGIN`, `COMMIT`, `ROLLBACK`.
- Funkce: `ABS`, `ROUND`, `MIN`, `MAX` se dvěma hodnotami, `LENGTH`, `UPPER`, `LOWER`, `SUBSTR`, `TRIM`, `REPLACE`, `INSTR`, `||`, `CAST`, `PRINTF`, `LOG`, `LN`, `POWER`, `SQRT`, `SIN`, `COS`, `TAN` a opačné, `DEGREES`, `RADIANS`, `CHANGES`, `LAST_INSERT_ROWID`, `RANDOM_BETWEEN(a, b)` jen ve hře. Úplný seznam je v `sql_functions.gd`.
- Celá čísla se dělí celočíselně a `NULL` se chová jako v SQLite. Bez `ORDER BY` se zachová pořadí vložení, úkol ho ale nesmí vyžadovat.
- Přezdívka z `SELECT` platí ve `WHERE`, `GROUP BY`, `HAVING`, `ON` a `ORDER BY`, ale ne vedle ve stejném `SELECT` a ne uvnitř `OVER (…)`. Je-li za ní okenní funkce, jde použít jen v `ORDER BY`; ostatní vede hláška k vnořenému dotazu nebo `WITH`.
- `HAVING` a `ORDER BY COUNT(*)` u dotazu bez skupin, `ORDER BY -1` a `VALUES … ORDER BY` jsou chyby jako v SQLite.
- Kroky odpovídají skutečné práci, i u dlouhých textů, řazení, spojování tabulek, pohledů a cizích klíčů. Kdo přidá funkci nebo cyklus nad daty, započítá cenu **předem** přes `Errors.charge`, přečtený text přes `Errors.weigh` (`sql_errors.gd`). Nejhorší skripty hlídá `test_heavy_scripts_stop_in_time`: dvacet tisíc kroků má trvat pod půl sekundy.
- Vědomě chybí: datum a čas, `GROUPS` a `EXCLUDE` v oknech, druhé `ON CONFLICT` v jednom příkazu, `WITH` uvnitř rekurze, víc databází, `PRAGMA`, příznak `#` u desetinných čísel v `PRINTF`, `ALTER TABLE` jiné než `ADD COLUMN` (`RENAME`, `DROP COLUMN`), `SAVEPOINT`, triggery `INSTEAD OF`, tabulky `WITHOUT ROWID` a `STRICT`, počítané sloupce, `RANGE` s počtem, index nad výrazem nebo s `WHERE`, závorka kolem `JOIN`, binární hodnoty `x'…'`, `TOTAL_CHANGES` a víc než 8 tabulek v jednom dotazu.
- Přísnější než SQLite: `AUTO_INCREMENT` v typu sloupce, okno pojmenované vyhrazeným slovem (`sum(x) OVER FROM t`) a `UPDATE OF` s neexistujícím sloupcem jsou chyby, protože jde skoro vždy o omyl.
- Schválně jinak než SQLite: `SELECT *` po `USING` následovaném `RIGHT` nebo `FULL JOIN` s tabulkou, která má stejný sloupec, tu funguje (SQLite hlásí nejednoznačný sloupec), a `GROUP BY` výrazem z pevných hodnot není číslo sloupce.
- Dvojice souborů v `game/tests/lang/sql/` porovnává výstup se skutečným `sqlite3`; očekávané výstupy vytvoří `expected.py`.

Kouzlo čte tabulky a akce vkládá do tabulky `actions`:

```sql
INSERT INTO actions (action, element, target, power)
SELECT 'shoot', 'fire', id, 8 FROM enemies ORDER BY distance LIMIT 1;
```

| Tabulka | Sloupce |
|---|---|
| `me` (1 řádek) | `hp, max_hp, mana, max_mana, x, y, face_x, face_y, level` |
| `enemies` | `id, hp, max_hp, x, y, distance, weakness, is_boss` |
| `world` (1 řádek) | `time` |
| `actions` | `action` (`shoot`, `heal`, `shield`, `dash`, `wait`, `print`, `summon`, `recover_mana`), `element`, `power`, `target` (id nepřítele), `dx`, `dy`, `seconds`, `reach`, `text` |

Vynechaný směr znamená kam se hráč dívá, vyplněný `target` míří na nepřítele. Víc řádků z jednoho `INSERT … SELECT` je cyklus, `WITH RECURSIVE` je rekurze, dva nezávislé zdroje řádků (`CROSS JOIN`) vnořený cyklus.

Výbava, sestavení a kouzla bossů upravují připravenou tabulku s jedním řádkem: `UPDATE incoming SET amount = amount * 8 / 10;`, `UPDATE spell SET damage = damage - 2;`, `UPDATE stats SET hp = 3, magic = 2;`. V kouzlu bosse je `target` text `'player'` nebo `'guardian'`. Prsten čte tabulku `event(name)`, například `shield_block`. Pomocník je `CREATE TRIGGER … AFTER INSERT ON ticks`, s tabulkou `owl(x, y)` a pamětí `state(key, value)`, konec hlásí `AFTER INSERT ON finish`.

`has_function(name)` platí pro neprázdný skript. Úkoly mají místo argumentů tabulky: `run("query", [], {"tables": …, "check": …})` vrátí řádky posledního `SELECT` (nebo dotazu `check`) jako pole polí a jména sloupců v `columns`. `output` obsahuje výpis každého `SELECT` jako `sqlite3` se zapnutým `.nullvalue NULL`: hodnoty oddělené `|`.

## Obsah jazyka

`game/data/languages/<id>/*.json` se needituje ručně. Píše se v `tools/data/languages/<id>/*.py`: každý modul má funkci `fill(lang)` a volá metody třídy `Language` z `kit.py` (popis je u nich). Pak:

```bash
py -3.12 tools/data/languages/build.py javascript    # sestaví JSON a vypíše, co chybí nebo nesedí
py -3.12 tools/data/languages/verify.py javascript   # řešení a výpisy spustí ve skutečném překladači (java: JDK 25+ v PATH nebo JAVA_HOME, jinak Docker)
```

Rozpracovaný obsah zkouší ve hře `godot --headless --path game -s res://tests/lang/check_content.gd -- c [r1 r2 repair topics]`, hotové jazyky celé `game/tests/test_languages.gd`.

Hráč nenapíše totéž co autor, proto `game/tests/lang/alternatives/<id>.txt` drží i jiná správná řešení (řádek `### id úkolu`, pod ním kód). Ve hře je zkouší `check_content.gd -- c alternatives` a `test_languages.gd`, skutečným překladačem `verify.py c --alternatives`. Když řešení projde překladačem a hrou ne, oprav úkol nebo interpret, ne seznam.

Když vydanému úkolu změníš zadání tak, že starý kód neplatí, přidej ho do `REVISED` v `kit.py` pod vyšší verzi a zvyš `Quests.ASSIGNMENTS` (D-293). Jazyk smí mít i vlastní mezikroky `rN_pM` (D-294, vzor `python/mezikroky.py`).

Vzor úkolů je `tools/data/languages/c/r01_vesnice.py`, pro SQL `tools/data/languages/sql/r01_vesnice.py`.

Jazyk má:

| Část | Volání | Počet |
|---|---|---|
| úkoly oblastí | `write`, `fix`, `modify`, `blanks`, `parsons`, `predict`, `demo`, `program`, `hack`, `puzzle` | 181, každý kódový úkol z `game/data/quests` |
| malé úlohy polních úkolů | `field` | aspoň 5 na oblast, rozdělí se jejím opravám a bednám |
| cech, polní zadavatelé a jejich úkoly | `guild`, `chain` a kroky z `errands.py` | 5 až 7 zadavatelů a 12 až 16 kroků na oblast |
| příběh hlavních úkolů a bossů | `main` | 27 |
| témata (Kodex, minilekce, Strom Znalostí, nástěnka) | `topic` | aspoň 23, každá oblast aspoň jedno |
| která témata úkol procvičuje (`pojmy.py`) | `concepts` | 1 až 4 na úkol, hlavní první, každé téma aspoň ve dvou úkolech |
| oblasti ve Stromu Znalostí | `region` | 17, kde se jméno liší |
| repliky | `say` | všude, kde původní replika mluví o C++ nebo o jiném tématu |
| rozbité věci ve vesnici a dílna golema | `repair` | 6 |
| kouzla bossů | `boss_spell` | 29 |
| Tabule Mistrů | `challenge` | 8 |
| příručka | `guide_section` | každý oddíl, který mluví o C++ nebo ukazuje kód |
| prolog | `prologue` | 1 |

### Pravidla

- Čeština i angličtina. Hráči se tyká. Zadání řekne vstup, výstup a hraniční případ, neprozradí řešení a nemluví o rozhraní hry.
- Úkol patří k postavě: pekař řeší pečivo, kartograf mapy. Zadavatele (`giver`) vybírej z postav oblasti. Aspoň 60 úkolů má jiného zadavatele než C++, žádná postava oblasti nezůstane bez práce.
- Úkol je vlastní, ne přepis z C++ ani z jiného jazyka: jiný název, jiný příběh a pokud to jde i jiné čísla a jiný problém. Oblast drží své téma z osnovy níže a obtížnost roste.
- Druh úkolu se smí proti C++ změnit. V každé oblasti zůstanou aspoň tři různé druhy.
- Učí to, co je pro jazyk typické. Začátečník v prvních oblastech nepotřebuje nic, co se ještě neučilo.
- Vzorové řešení projde ve hře i ve skutečném překladači, šablona neprojde. `fix` má v šabloně jednu skutečnou chybu, kterou hráč opravdu dělá.
- Dva a víc testů je vidět, skryté hlídají hranice (nula, prázdno, jeden prvek, rovnost, záporné číslo).
- `uses` a `avoid` jen tam, kde má hráč procvičit určitý zápis (`filter`, `JOIN`). Řešení jinou správnou cestou jinak musí projít.
- První nápověda řekne, na co se zaměřit, druhá pojmenuje princip. Poslední přidá hra sama: kostru řešení s mezerami (`hint_skeleton.gd`).
- Jména v kódu jsou česky bez háčků (`pocet`, `cenaHusy`) podle zvyku jazyka.

### Osnovy

| Oblast | JavaScript | C# | Java | C | SQL |
|---|---|---|---|---|---|
| 1 Vesnice | `let`, `const`, čísla, `/`, `Math.trunc`, `%`, `` `${x}` `` | `int`, `double`, `var`, dělení, `%`, `$"{x}"` | `int`, `double`, `final`, dělení, `%`, spojení textu | `int`, `double`, `char`, `const`, dělení, `%`, `printf` | `SELECT`, výrazy, `AS`, dělení, `%`, `\|\|` |
| 2 Les | `if`, `===`, pravdivost, `&&`, `\|\|`, `?:`, `switch` | `if`, `&&`, `\|\|`, `?:`, výraz `switch` | `if`, `&&`, `\|\|`, `?:`, `switch` se šipkou | `if`, nula je nepravda, `&&`, `\|\|`, `switch` s `break` | `WHERE`, `AND`, `OR`, `NOT`, `IN`, `BETWEEN`, `LIKE` |
| 3 Hory | `for`, `while`, `break`, vnořené cykly | `for`, `while`, `foreach`, vnořené cykly | `for`, `while`, for-each, vnořené cykly | `for`, `while`, `do`, vnořené cykly, `printf` v cyklu | `ORDER BY`, `LIMIT`, `OFFSET`, `DISTINCT`, `COUNT`, `SUM`, `MIN`, `MAX` |
| 4 Město | funkce, výchozí parametry, `=>`, uzávěry, rekurze | metody, výchozí a pojmenované parametry, `out`, `ref`, přetížení, rekurze | metody, přetížení, rozsah platnosti, rekurze | prototypy, předání hodnotou, `static`, rozsah platnosti, rekurze | `CASE`, `ROUND`, `ABS`, `LENGTH`, `SUBSTR`, `UPPER`, `REPLACE`, `CAST` |
| 5 Bažina | pole, `push`, `slice`, `for…of`, řetězce | `int[]`, `List<T>`, dvourozměrné pole, `string` | `int[]`, `ArrayList`, dvourozměrné pole, `String`, `StringBuilder` | pole s délkou, `char[]` a koncová nula, `strlen`, dvourozměrné pole | `GROUP BY`, `HAVING`, `AVG`, `GROUP_CONCAT` |
| 6 Propast | sdílené objekty, kopie `...`, `null`, `undefined`, `?.`, `??` | hodnotové a odkazové typy, `null`, `?.`, `??`, `int?` | odkazy, `null`, `==` proti `equals`, kopie | ukazatele, `&`, `*`, `NULL`, změna přes ukazatel, posun ukazatele | `JOIN`, `LEFT JOIN`, `NULL`, `IS NULL`, `COALESCE`, spojení tabulky se sebou |
| 7 Citadela | objekty, `class`, `this`, `extends`, metody | třídy, vlastnosti, `private`, dědičnost, `override`, `interface` | třídy, `private`, konstruktory, `extends`, `interface`, `@Override` | `struct`, `enum`, `typedef`, `->`, pole struktur | `CREATE TABLE`, `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `DEFAULT`, `CHECK` |
| 8 Věž | `map`, `filter`, `reduce`, `sort` s porovnáním, funkce vracející funkci | generika, lambdy, LINQ | generika, lambdy, proudy, `Comparator` | ukazatele na funkci, vlastní řazení, půlení intervalu | vnořené dotazy, `EXISTS`, `UNION`, `INTERSECT`, `EXCEPT` |
| 9 Jádro | `throw`, `try`, `catch`, `finally`, vlastní chyba | `throw`, `try`, `catch`, `finally`, vlastní výjimka | `throw`, `try`, `catch`, `finally`, vlastní výjimka | návratové kódy, výsledek přes ukazatel, kontrola mezí, `assert` | `INSERT`, `UPDATE`, `DELETE`, `INSERT … SELECT`, porušené pravidlo tabulky |
| 10 Brána | programy: `readline`, `Number`, `split`, výpis | programy: `Console.ReadLine`, `int.Parse`, `Split` | programy: `IO.readln`, `Integer.parseInt`, `split` | programy: `scanf`, `printf` a jejich formáty | skripty: založ tabulku, naplň ji, vypiš přehled |
| 11 Hlavičky | rozklad `{a, b}` a `[a, b]`, zbytek `...`, malé funkce s jasným rozhraním | `static` třídy, rozhraní jako dohoda, `record` | `static` metody, rozhraní jako dohoda, `record`, výčet | prototypy, `static` funkce a stav, rozhraní modulu | rozdělení dat do tabulek, `REFERENCES`, `CREATE VIEW` |
| 12 Sklady | `Map`, `Set`, `Object.entries`, kolik kroků to stojí | `Dictionary`, `HashSet`, `Queue`, `Stack` | `HashMap`, `HashSet`, `ArrayDeque` | zásobník, fronta, spojový seznam, tabulka četností | okna: `ROW_NUMBER`, `RANK`, `SUM(…) OVER`, `LAG` |
| 13 Kovárna | neměnnost, mělká a hluboká kopie, uzávěr jako paměť | `struct` proti `class`, `record` s `with`, kopie seznamu | obranné kopie, `List.of`, `record`, sdílený stav | `malloc`, `calloc`, `free`, kdo paměť vlastní | `BEGIN`, `COMMIT`, `ROLLBACK`, převod mezi účty |
| 14 Soud | kontrola vstupu, vlastní druh chyby, úklid ve `finally` | `using` a `IDisposable`, `Try…` vzor, `catch … when` | `try` se zdrojem, `Optional`, vlastní výjimka s údaji | úklid při chybě, chybové kódy, žádný únik | `CREATE TRIGGER`, `REFERENCES`, záznam o změnách |
| 15 Dílna | hledání chyby, testy s `throw new Error` | hledání chyby, testy s `Debug.Assert` | hledání chyby, testy s `assert` | hledání chyby, testy s `assert`, meze polí | kontrolní dotazy, které najdou špatná data |
| 16 Akademie | skládání funkcí, `flatMap`, `Object.fromEntries`, generické pomocníky, `async`, `await`, `Promise` | vzory v `switch`, `GroupBy`, `Zip`, výčty | `switch` se vzory a `record`, `Collectors.groupingBy`, `sealed` | bity: masky, posuny, příznaky, obecné funkce | `WITH`, `WITH RECURSIVE`, okna nad skupinami |
| 17 Dílo | evidence Rady: objekty, `Map`, kontrola, přehled | evidence Rady: záznamy, rozhraní, LINQ, výjimky | evidence Rady: `record`, rozhraní, proudy, výjimky | evidence Rady: struktury, paměť, chybové kódy | evidence Rady: návrh tabulek, triggery, přehledy |

Témata mají v první polovině stejná jména klíčů jako Python (`variables`, `integer_division`, `modulo`, `conditions`, `short_circuit`, `loops`, `functions`, `recursion`, `arrays`, `string`), protože na ně odkazují původní úkoly, a téma `familiar` (pomocník). Ostatní klíče začínají zkratkou jazyka: `js_`, `cs_`, `java_`, `c_`, `sql_`.

### Místa

Hlavní úkoly se stěhují s postavou: kdo úkol zadává, u toho stojí značka.

Polní úkoly má každý jazyk vlastní, C++ a Python společné (D-269). Příběhy popisuje [LANGUAGE_STORIES.md](LANGUAGE_STORIES.md), vzor je `tools/data/languages/c/pribeh_01.py`. Kde kdo stojí, vybere sestavení z míst v `field_quests.json`, v každém jazyce jinak. Oprava smí jen tam, kde je i původně, protože překážka nesmí zavřít cestu. Zkušenosti, zlato a předměty oblasti dají dohromady totéž co v C++.

| Krok | Co hráč dělá |
|---|---|
| `scout` | dojde na místo, prohlédne věc a vrátí se se zprávou |
| `delivery` | donese něco postavě, odměnu dostane od ní |
| `gather` | najde 3 až 6 věcí nebo stop kolem místa, každá stopa může mít vlastní zprávu |
| `riddle` | postava ukáže krátký program a ptá se, co vypíše |
| `repair` | opraví kód kouzla u překážky na cestě |
| `cache` | porazí stráže a kódem otevře bednu |
| `hunt` | porazí smečku, poslední může být pojmenovaný vůdce |
| `defend` | spustí obranu místa a odrazí 2 až 4 vlny |
| `trial` | zkušební runa, jen oblasti 2 a 3 |

Kroky jednoho zadavatele jdou za sebou. Kapitoly cechu jdou po sobě: další se otevře, až hráč dokončí předchozí. Kdo ji přeskočil, tomu člen cechu řekne, jak se zmeškaný krok jmenuje a ve které oblasti čeká. V oblasti 1 začíná cech po úkolu `r1_q02`, ostatní zadavatelé po Strážci Typů.
