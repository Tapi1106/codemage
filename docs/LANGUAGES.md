# Programovací jazyky průchodu

Hráč si v nové hře vybere jazyk: C++, Python, JavaScript, C#, Java, C nebo SQL. Svět, souboje a odměny jsou společné. Podle jazyka se mění úkoly, jejich zadavatelé a místa, prolog, Kodex, příručka, kouzla bossů i háčky výbavy (D-268).

## Kde co je

| Část | Soubor |
|---|---|
| Popis jazyka (název, startovní kód, háčky, cesty k datům) | `game/data/languages/<id>/language.json`, čte ho `CodeLanguage` |
| Obsah jazyka | `game/data/languages/<id>/*.json`, generuje `tools/data/languages/` |
| Interprety | `game/scripts/systems/lang/`: `js_runtime.gd`, `typed_runtime.gd` (C# a Java), `c_runtime.gd`, `sql_runtime.gd` |
| Společný základ interpretů (limity, hlášky, volání hry) | `game/scripts/systems/lang/lang_runtime.gd` |
| Porovnání se skutečnými překladači | `game/tests/lang/<id>/` |
| C++ | `cpplite` (GDExtension), data v `game/data/quests` a dalších původních souborech |
| Python | `python_runtime.gd` |

Kód hry se neptá na konkrétní jazyk. Ptá se `CodeLanguage.of(id)` nebo pracuje s úkolem, který nese klíč `code_language`.

## Rozhraní interpretu

Všechny interprety mají stejné metody jako `python_runtime.gd` a dědí je z `lang_runtime.gd`. Nikdy nespouštějí proces, soubory ani kód Godotu.

- `compile(code, flags := {}, language := "cs") -> {ok, diagnostics, statements}`. Diagnostika: `{line, col, length, severity, code, message, hint}`, řádky a sloupce od 1, text v jazyce `language` (`cs` nebo `en`). Zpráva řekne, co je špatně, `hint` jak to opravit. `flags.api` je seznam povolených volání hry, prázdný znamená všechna.
- `has_function(name)`, `is_compiled()`, `count_statements(fn := "") -> int`, `explain_line(line) -> String`, `set_host(callable)`.
- `run(entry, args, opts) -> {ok, steps, errors, error_kind, value, return_value, exception, stats, output, trace, ref_args}`. `opts`: `max_steps` (nejvýš 20 000), `seed`, `input`, `trace`, `trace_statements`, `max_trace`, `gear_hook`, `keep_familiar`. `error_kind` je prázdný, `compile`, `runtime` nebo `step_limit`.
- `stats`: `actions`, `loop_iterations` (průchody cyklem, které něco seslaly), `nested_loops`, `recursion_depth`, `recursive_actions`. Podle nich hra pozná druh kouzla.
- `trace`: `{line, name, type, value, declaration, depth, function}` pro každé přiřazení, s `trace_statements` i `{line, statement: true}` pro každý příkaz.
- `run("cast", [mág, svět])` dostane čísla a předá kódu objekty. Volání hry jde přes `host.call(api, args)`, jména a pořadí argumentů jako v `python_runtime.gd` (`Mage.shoot`, `World.nearestEnemy`, …).
- `familiar_step(host, finish)`: pomocník vyvolaný přes `summon` volá `update(owl, world, state)` a na konci `on_finish(state)`. Paměť `state` je na začátku prázdná: v JavaScriptu objekt, v C# `Dictionary<string, int>`, v Javě `Map<String, Integer>`, v C `int state[8]` samých nul.
- Argumenty úkolů přijdou jako hodnoty hry (celá a desetinná čísla, text, `bool`, pole, slovníky, `null`) a převedou se podle parametrů funkce. Návratová hodnota jde stejnou cestou zpět: celé číslo zůstane celé i v JavaScriptu, seznam, pole a množina je `Array`, mapa, objekt a struktura `Dictionary`, znak text. `ref_args` jsou argumenty po doběhnutí, takže úkol může zkontrolovat pole změněné na místě.
- Vrácené struktury (Damage, Spell, Stats) jsou `Dictionary` s klíči `amount, element, critical, pierce`, `hit, damage, element, target, speed, count` a `hp, speed, magic, mana, regen`, ať se v jazyce jmenují jakkoli. `element` je celé číslo 0 až 8, `target` číslo cíle.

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

`#include` v C, `using` v C# a `import` v Javě se přijmou a nic nenačítají. Neznámá hlavička je chyba.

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

- Dotazy: `SELECT`, výrazy a `AS`, `DISTINCT`, `WHERE`, `AND`, `OR`, `NOT`, `IN`, `BETWEEN`, `LIKE`, `IS NULL`, `ORDER BY`, `LIMIT`, `OFFSET`, `GROUP BY`, `HAVING`, `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP_CONCAT`, `JOIN`, `LEFT JOIN`, `CROSS JOIN`, `USING`, vnořené dotazy, `EXISTS`, `CASE`, `COALESCE`, `NULLIF`, `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`, `WITH` i `WITH RECURSIVE`, okna `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `SUM(…) OVER (PARTITION BY … ORDER BY …)`.
- Změny: `INSERT INTO … VALUES`, `INSERT INTO … SELECT`, `UPDATE … SET … WHERE`, `DELETE FROM`, `CREATE TABLE` s `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `DEFAULT`, `CHECK`, `REFERENCES`, `DROP TABLE`, `CREATE VIEW`, `CREATE INDEX`, `CREATE TRIGGER … AFTER INSERT`, `BEGIN`, `COMMIT`, `ROLLBACK`.
- Funkce: `ABS`, `ROUND`, `MIN`, `MAX` se dvěma hodnotami, `LENGTH`, `UPPER`, `LOWER`, `SUBSTR`, `TRIM`, `REPLACE`, `INSTR`, `||`, `CAST`, `RANDOM_BETWEEN(a, b)` jen ve hře.
- Celá čísla se dělí celočíselně a `NULL` se chová jako v SQLite. Bez `ORDER BY` se zachová pořadí vložení, úkol ho ale nesmí vyžadovat.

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

`game/data/languages/<id>/` obsahuje `quests.json`, `curriculum.json`, `dialogue.json`, `guidebook.json`, `prologue.json`, `repairs.json`, `boss_spells.json`, `field_lessons.json` a `master.json` ve stejném tvaru jako data Pythonu. Úkol má navíc `giver` (jiný zadavatel) a u SQL testy:

```json
{"tables": {"zasoby": {"columns": ["nazev", "kusy"], "rows": [["chleba", 4]]}}, "expect": [["chleba", 4]], "ordered": false, "check": "", "visible": true}
```

`check` je dotaz, kterým se po úkolu s `INSERT`, `UPDATE` nebo `CREATE` přečte výsledek. Prázdný znamená výsledek posledního `SELECT`.

Pravidla obsahu:

- Čeština i angličtina, tykání, konkrétní zadání, které řekne vstup, výstup a hraniční případ. Zadání nesmí prozradit řešení.
- Učí to, co je pro jazyk typické. Pozdní oblasti nejsou přepis C++.
- Vzorové řešení projde všemi testy ve hře i ve skutečném překladači (`tools/data/languages/verify.py`), šablona neprojde.
- Vidět jsou aspoň dva testy, skryté pokrývají hranice.
