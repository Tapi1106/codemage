"""Jádro: výjimka jako zpráva o porušeném pravidle a zaručený úklid."""
from kit import code, rule
from java._pisarna import demo, exercise, field, hack, method, predict


def fill(lang):
    demo(lang, "r9_d1", "keeper", ("Zarovnaný spínač", "An aligned switch"),
         ("Strážce zkouší spínač, který při záporném nastavení vyhodí výjimku. `throw new IllegalArgumentException(...)` opustí běžný průběh programu. `catch` pro tento typ výjimky spustí náhradní větev.",
          "The keeper tests a switch that throws an exception for a negative setting. `throw new IllegalArgumentException(...)` leaves the normal path. `catch` runs the fallback for that type."),
         'try {\n    nastav(-1);\n    IO.println("hotovo");\n} catch (IllegalArgumentException chyba) {\n    IO.println("odmitnuto");\n}',
         "odmitnuto", prefix=method("void nastav(int poloha)", 'if (poloha < 0) { throw new IllegalArgumentException("poloha"); }') + "\n")

    predict(lang, "r9_q01", "debugger", ("Uvolněný západkový klíč", "Releasing the latch key"),
            ("Ladička zajišťuje, že klíč vrátí i při chybě. Které řádky se vypíší? `finally` proběhne i po zachycené výjimce.",
             "The debugger makes sure she returns the key even when something goes wrong. Which lines are printed? `finally` runs even after a caught exception."),
            'try {\n    IO.println("beru");\n    throw new IllegalStateException("zapadka");\n} catch (IllegalStateException chyba) {\n    IO.println("vazne");\n} finally {\n    IO.println("vracim");\n}',
            "beru\nvazne\nvracim", ("Projdi nejdřív try do místa výjimky. Pak najdi obsluhu a úklid.", "Follow try up to the exception, then find the handler and the clean-up."))

    exercise(lang.write, "r9_q02", "sentinel", ("Nouzová intenzita", "Emergency brightness"),
             ("Hlídka volá připravenou kalibraci lampy. Při platném nastavení vrať výsledek metody `kalibruj`. Když vyhodí IllegalArgumentException, vrať nouzovou intenzitu 3. Platná nastavení jsou od 0 do 10 včetně.",
              "The guard calls the lamp's calibration method. Return the result of `kalibruj` for a valid setting. If it throws IllegalArgumentException, return the emergency brightness of 3. Valid settings are 0 to 10 inclusive."),
             "int nouzoveSvetlo(int nastaveni)", "return 3;",
             "try {\n    return kalibruj(nastaveni);\n} catch (IllegalArgumentException chyba) {\n    return 3;\n}",
             [([7], 14), ([-3], 3), ([11], 3)], [([0], 0), ([10], 20)],
             ("Dej volání do try. Chybný stav už rozpoznává pomocná metoda.", "Put the call in try. The helper already recognises bad settings."),
             prefix=method("int kalibruj(int x)", 'if (x < 0 || x > 10) { throw new IllegalArgumentException("svetlo"); }\nreturn 2 * x;') + "\n")

    exercise(lang.write, "r9_q03", "chronicler", ("Podíl ze zbytků síry", "A share of the remaining sulphur"),
             ("Kronikář zapisuje celočíselný podíl zásoby síry mezi příjemce. Počet příjemců je nezáporný. Při dělení nulou zachyť ArithmeticException a vrať -1. Nulová zásoba s příjemci dá běžný podíl 0.",
              "The chronicler records the integer share of sulphur per recipient. The number of recipients is non-negative. Catch ArithmeticException for division by zero and return -1. Zero stock with recipients gives the normal share 0."),
             "int sira(int zasoba, int prijemci)", "return 0;",
             "try {\n    return zasoba / prijemci;\n} catch (ArithmeticException chyba) {\n    return -1;\n}",
             [([20, 3], 6), ([20, 0], -1)], [([0, 3], 0), ([0, 0], -1), ([8, 8], 1)],
             ("Náhradní hodnota patří jen k chybě, skutečné dělení může také dát nulu.", "The fallback belongs only to the error. A valid division can also produce zero."))

    exercise(lang.fix, "r9_q04", "pilgrim", ("Roztržená mapa poutnice", "The pilgrim's torn map"),
             ("Poutnice čte číslo políčka z řádku mapy. Při neplatném indexu chce vrátit -2. Oprav typ výjimky, aby zachytil čtení mimo pole. Platný index má stále vrátit hodnotu z mapy.",
              "The pilgrim reads a square number from a map row. For an invalid index she wants -2. Fix the exception type so it catches an array bounds error. A valid index still returns the map value."),
             "int mistoNaMape(int[] mapa, int index)",
             "try {\n    return mapa[index];\n} catch (ArithmeticException chyba) {\n    return -2;\n}",
             "try {\n    return mapa[index];\n} catch (ArrayIndexOutOfBoundsException chyba) {\n    return -2;\n}",
             [([[4, 8], 1], 8), ([[4, 8], 2], -2)], [([[], 0], -2), ([[7], -1], -2)],
             ("Čtení mimo pole má v Javě výjimku s názvem ArrayIndexOutOfBoundsException.", "Java names the array bounds exception ArrayIndexOutOfBoundsException."))

    exercise(lang.fix, "r9_q05", "keeper", ("Hlas z tlakového měchu", "A voice from the bellows"),
             ("Strážce nastaví tlak od 1 do 8 včetně. Metoda vrací dvojnásobek platného tlaku a 0 při odmítnutí. Oprav jednu hranici v podmínce, která omylem vyhazuje výjimku už při nejvyšším povoleném tlaku.",
              "The keeper sets a pressure from 1 to 8 inclusive. The method returns twice the valid pressure and 0 if rejected. Fix the bound that wrongly throws an exception at the highest allowed pressure."),
             "int silaMechu(int tlak)",
             'try {\n    if (tlak < 1 || tlak >= 8) { throw new IllegalArgumentException("tlak"); }\n    return tlak * 2;\n} catch (IllegalArgumentException chyba) {\n    return 0;\n}',
             'try {\n    if (tlak < 1 || tlak > 8) { throw new IllegalArgumentException("tlak"); }\n    return tlak * 2;\n} catch (IllegalArgumentException chyba) {\n    return 0;\n}',
             [([8], 16), ([5], 10), ([9], 0)], [([1], 2), ([0], 0), ([-1], 0)],
             ("Číslo 8 samo o sobě ještě nesmí skončit v catch.", "The value 8 itself must not reach catch."))

    predpis = code("""
        class Odmitnuto extends RuntimeException {
            Odmitnuto(String duvod) {
                super(duvod);
            }
        }
    """) + "\n"

    predict(lang, "r9_q06", "sentinel", ("Zapečetěná brána", "The sealed gate"),
            ("Hlídka má vlastní výjimku `Odmitnuto`, odvozenou od RuntimeException. Co vypíše blok `catch`, když otevírání přeruší tato výjimka s textem `pecet` (pečeť)?",
             "The guard has a custom `Odmitnuto` exception extending RuntimeException. What does the `catch` block print when opening is interrupted by this exception carrying `pecet` (seal)?"),
            'try {\n    throw new Odmitnuto("pecet");\n} catch (Odmitnuto chyba) {\n    IO.println(chyba.getMessage());\n}', "pecet",
            ("getMessage() čte text předaný konstruktoru výjimky.", "getMessage() reads the text passed to the exception constructor."), prefix=predpis)

    exercise(lang.write, "r9_q07", "debugger", ("Křída pro vadné záznamy", "Chalk for faulty entries"),
             ("Ladička čte čísla záznamů. Záporné číslo je vadné a vyřadí ho výjimkou `Odmitnuto` se zprávou `zruseno`. Metoda má vrátit tuhle zprávu, když záznam vyřadí, a jinak číslo za písmenem `K`, i pro nulu.",
              "The debugger reads record numbers. A negative number is faulty and she rejects it with the `Odmitnuto` exception carrying the message `zruseno`. Return that message when the record is rejected, otherwise the number after `K`, zero included."),
             "String cetba(int cislo)", 'return "";',
             'try {\n    if (cislo < 0) { throw new Odmitnuto("zruseno"); }\n    return "K" + cislo;\n} catch (Odmitnuto e) {\n    return e.getMessage();\n}',
             [([-10], "zruseno"), ([3], "K3")], [([0], "K0"), ([-1], "zruseno")],
             ("Vadný záznam vyvolej přes `throw` a zachyť ve stejné metodě.", "Raise the faulty record with `throw` and catch it in the same method."), prefix=predpis,
             uses=[rule(r"\bthrow\b", "Vadný záznam vyřaď výjimkou Odmitnuto.", "Reject the faulty record with an Odmitnuto exception.")])

    exercise(lang.modify, "r9_q08", "pilgrim", ("Poslední tah zámku", "The final stroke of the lock"),
             ("Poutnice si zatím za otevření zapíše `O` a za chybu `X`. Číslo `klic` musí být kladné. Zámek nakonec vždy zaklapne, proto za oba výsledky připiš `Z`. Použij `finally`.",
              "The pilgrim currently records `O` for opening and `X` for failure. The `klic` code has to be positive. Append `Z` in both cases because the lock always snaps shut at the end. Use finally."),
             "String zaklapnuti(int klic)",
             'String zapis = "";\ntry {\n    if (klic <= 0) { throw new IllegalStateException("klic"); }\n    zapis += "O";\n} catch (IllegalStateException e) {\n    zapis += "X";\n}\nreturn zapis;',
             'String zapis = "";\ntry {\n    if (klic <= 0) { throw new IllegalStateException("klic"); }\n    zapis += "O";\n} catch (IllegalStateException e) {\n    zapis += "X";\n} finally {\n    zapis += "Z";\n}\nreturn zapis;',
             [([3], "OZ"), ([-1], "XZ")], [([0], "XZ"), ([1], "OZ")],
             ("Úklid je společný oběma větvím, ale běží až po záznamu výsledku.", "Both branches share the clean-up, which runs after the result is recorded."))

    exercise(lang.fix, "r9_q09", "chronicler", ("Přehozené kódy v kronice", "Mixed-up codes in the chronicle"),
             ("Kronikář rozlišuje porušenou pečeť a záporné číslo štítku. Vrací kód 1 pro pečeť a 2 pro číslo. Oprav chybný kód v obsluze neplatného čísla. Platný zápis má kód 0.",
              "The chronicler distinguishes a broken seal from a negative tag number. Return code 1 for the seal and 2 for the number. Fix the code in the invalid-number handler. A valid entry has code 0."),
             "int stavZapisu(boolean pecet, int cislo)",
             'try {\n    if (!pecet) { throw new Odmitnuto("pecet"); }\n    if (cislo < 0) { throw new IllegalArgumentException("cislo"); }\n    return 0;\n} catch (Odmitnuto e) {\n    return 1;\n} catch (IllegalArgumentException e) {\n    return 1;\n}',
             'try {\n    if (!pecet) { throw new Odmitnuto("pecet"); }\n    if (cislo < 0) { throw new IllegalArgumentException("cislo"); }\n    return 0;\n} catch (Odmitnuto e) {\n    return 1;\n} catch (IllegalArgumentException e) {\n    return 2;\n}',
             [([False, 4], 1), ([True, -3], 2), ([True, 4], 0)], [([False, -1], 1, "nejdřív pečeť"), ([True, 0], 0)],
             ("Pro číslo se vyhazuje jiný typ než pro pečeť. Najdi příslušný catch.", "The number throws a different type from the seal. Find its matching catch."), prefix=predpis)

    exercise(lang.write, "r9_q10", "debugger", ("Součet z neúplných záznamů", "Total from incomplete records"),
             ("Ladička má seznam textů s celými čísly a občas chybným zápisem. Vrať součet těch, které jsou celým číslem, i záporným. Vadný text, třeba prázdný nebo `2.5`, se nepočítá a nesmí zastavit zbytek. Bez platných záznamů je to 0.",
              "The debugger has a list of integer strings with the occasional bad entry. Return the total of those that are whole numbers, negative ones included. A bad entry, such as an empty one or `2.5`, does not count and must not stop the rest. With no valid entry it is 0."),
             "int platnySoucet(List<String> radky)", "return 0;",
             "int soucet = 0;\nfor (String radek : radky) {\n    try {\n        soucet += Integer.parseInt(radek);\n    } catch (NumberFormatException chyba) {\n        continue;\n    }\n}\nreturn soucet;",
             [([["8", "vadny", "3"]], 11), ([["5", "-2", ""]], 3), ([["vadny", "9"]], 9)],
             [([[]], 0), ([["x", ""]], 0), ([["0"]], 0), ([["-4", "2.5", "-1"]], -5)],
             ("Jeden vadný řádek nesmí ukončit celý průchod. Obsluhu potřebuješ u převodu právě čtené hodnoty.",
              "A bad row must not stop the whole loop. Handle errors around the conversion of the current value."))

    hack(lang, "r9_q11", "sentinel", ("Odmítnutá tlaková střela", "Rejected pressure bolt"),
         ("Hlídka postavila cvičné kouzlo s pojistkou. Tlak pod 2 vyvolá v hlavní větvi výjimku a pojistka vrátí střelu bez poškození. Uprav řádek [EDIT], aby pojistka zasáhla.",
          "The guard built a practice spell with a safety catch. Pressure below 2 throws an exception on the normal path and the catch returns a harmless bolt. Edit [EDIT] so it triggers."),
         "tlakovaStrela", code("""
             Spell tlakovaStrela(Target hrac, Target hlidka) {
                 int tlak = 9; // [EDIT]
                 try {
                     if (tlak < 2) { throw new IllegalArgumentException("tlak"); }
                     return new Spell(true, tlak, Element.FIRE, hrac);
                 } catch (IllegalArgumentException chyba) {
                     return new Spell(true, 0, Element.FIRE, hrac);
                 }
             }
         """), "int tlak = 9;", "int tlak = 1;",
         ("Poškození nuluje až větev catch. Jak do ní dostaneš běh programu?", "The catch branch sets damage to zero. How can execution reach it?"))

    field(lang, 9, ("Vrať celočíselný podíl, při dělení nulou vrať 0.", "Return the integer quotient, or 0 on division by zero."),
          "int podilNeboNula(int a, int b)", "try { return a / b; } catch (ArithmeticException e) { return -1; }",
          "try { return a / b; } catch (ArithmeticException e) { return 0; }", [([9, 2], 4), ([8, 0], 0)], [([0, 0], 0), ([-5, 2], -2)])
    field(lang, 9, ("Přečti hodnotu na indexu a při čtení mimo pole vrať -1.",
                    "Read the value at the index, or return -1 for an array bounds error."),
          "int nactiPozici(int[] xs, int i)", "try { return xs[i]; } catch (ArithmeticException e) { return -1; }",
          "try { return xs[i]; } catch (ArrayIndexOutOfBoundsException e) { return -1; }",
          [([[3, 5], 0], 3), ([[8], 2], -1)], [([[], 0], -1)])
    field(lang, 9, ("Vrať celé číslo z textu, při vadném zápisu vrať -9.", "Read an integer from the string, or return -9 for malformed text."),
          "int znackaJadra(String text)", "try { return Integer.parseInt(text); } catch (NumberFormatException e) { return 0; }",
          "try { return Integer.parseInt(text); } catch (NumberFormatException e) { return -9; }",
          [(["8"], 8), (["vadny"], -9)], [([""], -9), (["0"], 0)])
    field(lang, 9, ("Po zachycené výjimce vrať její neprázdnou zprávu.", "After catching the exception, return its non-empty message."),
          "String duvod(String text)", "try { throw new Odmitnuto(text); } catch (Odmitnuto e) { return text + text; }",
          "try { throw new Odmitnuto(text); } catch (Odmitnuto e) { return e.getMessage(); }",
          [(["mimo"], "mimo"), (["uzamceno"], "uzamceno")], [(["0"], "0")], prefix=predpis)
    field(lang, 9, ("Blok `try` počet zdvojnásobí. Ve `finally` k němu přičti 2 a výsledek pak vrať.",
                    "The `try` block doubles the count. Add 2 to it in `finally`, then return the result."),
          "int uklid(int n)", "try { n *= 2; } finally { n -= 2; }\nreturn n;",
          "try { n *= 2; } finally { n += 2; }\nreturn n;", [([3], 8), ([7], 16)], [([0], 2)])
