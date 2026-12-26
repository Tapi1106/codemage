extends RefCounted
## Instrukce, do kterých py_compiler.gd překládá program a které provádí py_machine.gd. Operandy jsou čísla registrů:
## d výsledek, a, b, c hodnoty, k konstanta se jménem, to místo skoku, n počet. Příznak MARK u instrukce znamená, že tu
## začíná příkaz nebo průchod cyklem, a stojí tedy krok.

const MARK := 256

# Časté instrukce; hlavní smyčka je hledá půlením, pořadí je proto podstatné.
const MOVE := 0         ## d a
const FOR := 1          ## d it to; it jsou tři registry (viz ITER), hned za ní stojí FORDONE
const JF := 2           ## a to
const JT := 3           ## a to
const JUMP := 4         ## to
const GLOAD := 5        ## d k
const GSTORE := 6       ## k a
const CHECK := 7        ## a k: má místní proměnná hodnotu?
const CLOAD := 8        ## d a k: hodnota z buňky sdílené s vnitřní funkcí
const CSTORE := 9       ## a b
const JNLT := 10        ## a b to: skočí, když neplatí a < b
const JNLE := 11
const JNGT := 12
const JNGE := 13
const JNEQ := 14
const JNNE := 15
const ADD := 16         ## d a b
const SUB := 17
const MUL := 18
const IADD := 19        ## d a b: a += b
const ISUB := 20
const IMUL := 21
const MOD := 22
const FDIV := 23
const DIV := 24
const LT := 25          ## d a b
const LE := 26
const GT := 27
const GE := 28
const EQ := 29
const NE := 30
const BINARY := 31      ## d a b w: operátor NAMES[w]
const INPLACE := 32     ## d a b w
const INDEX := 33       ## d a b
const SETINDEX := 34    ## a b c: a[b] = c
const ATTR := 35        ## d a k
const SETATTR := 36     ## a k b
const CALL := 37        ## d a s n: zavolá a s n hodnotami od registru s
const CALLM := 38       ## d a k s n: a.k(…)
const RETURN := 39      ## a
const APPEND := 40      ## a b: přidá na konec seznamu z comprehension
const APPENDM := 41     ## d a k s n: jako CALLM, jméno je append a hodnota jedna
const LIST := 42        ## d s n
const TUPLE := 43       ## d s n
const IS := 44          ## d a b
const ISNOT := 45
const IN := 46          ## d a b
const NOTIN := 47
const NOT := 48         ## d a
const YIELD := 49       ## d a: d dostane hodnotu ze send()
const FORDONE := 50     ## d to: sem se vrací iterátor napsaný v Pythonu; když skončil, vrátí se rovnou na to
const JOIN := 51        ## d n a…: spojí texty f-stringu

# Vzácné instrukce, každá má svou funkci v py_actions.gd. První operand je vždy d.
const RARE := 52
const DICT := 52        ## d s n: n dvojic klíč, hodnota
const SET := 53         ## d s n
const SLICE := 54       ## d s: tři registry
const UNPACK := 55      ## d a s n w: rozdělí a do n registrů od s, w je pořadí proměnné s hvězdičkou nebo n
const FORMAT := 56      ## d a k b: převod k (r, s, a), formát b
const UNARY := 57       ## d a w: - + ~
const ITER := 58        ## d a: tři registry pro FOR
const GETITER := 59     ## d a: zdroj generátorového výrazu
const FUNC := 60        ## d k a b c: kód, výchozí hodnoty, výchozí pojmenované, anotace
const CLASS := 61       ## d a b c: tělo, předci, pojmenované argumenty
const IMPORT := 62      ## d k w: w = 1 vrátí první část jména s tečkou
const IMPORT_FROM := 63 ## d a k
const IMPORT_ALL := 64  ## d a
const RAISE := 65       ## d a b w: w = počet zadaných částí
const RERAISE := 66     ## d a b: pokračuje výjimka a, b předtím obsluhovaná
const MATCHES := 67     ## d a b: patří výjimka a do except b?
const HANDLING := 68    ## d a w: w = 0 uloží do d obsluhovanou výjimku, w = 1 nastaví ji na a
const WITH := 69        ## d a b: d hodnota z __enter__, b sem uloží __exit__
const EXIT := 70        ## d a b: zavolá __exit__ s výjimkou b
const UNSET := 71       ## d: smaže místní proměnnou
const CLEAR := 72       ## d a: smaže obsah buňky a
const GDELETE := 73     ## d k
const DELETE_ITEM := 74 ## d a b
const DELETE_ATTR := 75 ## d a k
const NLOAD := 76       ## d k: jméno v těle třídy
const NSTORE := 77      ## d k a
const NDELETE := 78     ## d k
const NCELL := 79       ## d k a: jméno v těle třídy, nebo buňka z okolní funkce
const ASSERT := 80      ## d a w: neplatný assert, w = 1 se zprávou
const EXTEND := 81      ## d a: seznam d rozšíří o prvky a
const SETADD := 82      ## d a
const SETEXTEND := 83   ## d a
const UPDATE := 84      ## d a b: slovník d doplní o a; b je volaná funkce, nebo None u {**a}
const TO_TUPLE := 85    ## d a
const CALLK := 86       ## d a s n k: posledních pár hodnot je pojmenovaných podle k
const CALLX := 87       ## d a b c: argumenty v seznamu b a slovníku c
const SEND := 88        ## d a b: další hodnota z iterátoru a, pošle mu b
const RESULT := 89      ## d a: výsledek yield from
const SEQUENCE := 90    ## d a n w: vzor [..], w = 1 s hvězdičkou; d seznam prvků nebo False
const PART := 91        ## d a k: prvek k ze seznamu
const PARTS := 92       ## d a k b: prvky od k, posledních b vynechá
const MAPPING := 93     ## d a b w: vzor {..} s klíči b; w = 1 přidá zbytek
const INSTANCE := 94    ## d a b n k: vzor Třída(..)
const ANNOTATE := 95    ## d k a
const SUPER := 96       ## d a b
const TRACE := 97       ## d k a: záznam proměnné
const TRACE_LINE := 98  ## d
const LOOP_MARK := 99   ## d: počet akcí na začátku průchodu
const LOOP_PASS := 100  ## d a w: konec průchodu, w hloubka cyklu
const NEW_CELL := 101   ## d a: buňka s hodnotou a
const DEFAULT := 102    ## d a: a.__iter__ pro yield from
const ABANDON := 103    ## d a b: konec cyklu přes break nebo return, a = jeho iterátor, b = zdroj

## Délka vzácných instrukcí od RARE.
const LENGTHS: Array[int] = [4, 4, 3, 6, 5, 4, 3, 3, 6, 5, 4, 4, 3, 5, 4, 4, 4, 4, 4, 2, 3, 3, 4, 4, 3, 4, 3, 4, 4,
	3, 3, 3, 4, 3, 6, 5, 4, 3, 5, 4, 5, 5, 6, 4, 4, 4, 2, 2, 4, 3, 3, 4]

## Operátory pro BINARY a INPLACE.
const NAMES: Array[String] = ["+", "-", "*", "%", "//", "/", "**", "<<", ">>", "&", "|", "^", "@"]
const DUNDERS: Array[String] = ["add", "sub", "mul", "mod", "floordiv", "truediv", "pow", "lshift", "rshift", "and", "or", "xor", "matmul"]
const BINARIES := {"+": ADD, "-": SUB, "*": MUL, "%": MOD, "//": FDIV, "/": DIV}
const INPLACES := {"+": IADD, "-": ISUB, "*": IMUL}
const COMPARES := {"<": LT, "<=": LE, ">": GT, ">=": GE, "==": EQ, "!=": NE, "is": IS, "is not": ISNOT, "in": IN, "not in": NOTIN}
const JUMPS := {"<": JNLT, "<=": JNLE, ">": JNGT, ">=": JNGE, "==": JNEQ, "!=": JNNE}
## Porovnání pro compare(): pořadí < <= > >= == !=
const ORDER: Array[String] = ["<", "<=", ">", ">=", "==", "!="]
const ORDER_DUNDERS: Array[String] = ["__lt__", "__le__", "__gt__", "__ge__", "__eq__", "__ne__"]
const ORDER_SWAPPED: Array[int] = [2, 3, 0, 1, 4, 5]
