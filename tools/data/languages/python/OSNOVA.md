# Osnova kurzu Pythonu

Cíl: hráč po dohrání napíše sám velký program v Pythonu 3.12. Obsah píšou moduly v této složce přes `kit.py` stejně jako u ostatních
jazyků (vzor: `../javascript`). Příběh, postavy polních úkolů a hlavní úkoly jsou společné s C++, proto tu nejsou `chain`, `guild` ani `main`.

| Oblast | Témata (první je hlavní) | Co se hráč naučí |
|---|---|---|
| 1 | `variables`, `integer_division`, `modulo`, `py_fstrings` | hodnoty a jména, int a float, `/` `//` `%`, f-string, první funkce s return, volání funkce a print |
| 2 | `conditions`, `short_circuit`, `py_match` | if/elif/else, and/or/not, pravdivost, podmíněný výraz, match |
| 3 | `loops`, `py_while` | for, range, break, continue, vnořené cykly, while |
| 4 | `functions`, `recursion`, `py_arguments` | parametry, výchozí a pojmenované argumenty, vrácení více hodnot, docstring, místní jména, rekurze |
| 5 | `arrays`, `string`, `py_slices` | seznamy (append, insert, pop, filtr do nového seznamu), metody textu včetně replace, isalpha a isdigit, split a join, řezy |
| 6 | `py_aliases`, `py_tuples` | sdílené odkazy, kopie, None a `is`, n-tice, rozbalení |
| 7 | `py_records`, `py_classes`, `py_inheritance`, `py_dataclass`, `familiar` | slovník jako záznam, třída, `__init__`, metody, `__str__`, dědičnost, dataclass |
| 8 | `py_sorting`, `py_comprehensions`, `py_dicts` | sorted s key, lambda, tvorba kolekcí výrazem, dict a set |
| 9 | `exceptions`, `py_own_errors` | try/except/else/finally, raise, vlastní výjimky |
| 10 | `py_input`, `py_format`, `py_files` | program se vstupem až do konce, zarovnaný výpis i s šířkou z proměnné, čtení a zápis souboru |
| 11 | `py_helpers`, `py_modules`, `py_typing` | rozdělení programu, moduly a import, `if __name__ == "__main__"`, typové anotace |
| 12 | `py_algorithms`, `py_collections`, `py_complexity` | prefixové součty, Counter, defaultdict, deque, heapq, cena algoritmu |
| 13 | `py_mutability`, `py_closures` | měnitelnost, deepcopy, past výchozího argumentu, uzávěry, frozen dataclass |
| 14 | `py_cleanup`, `py_validation` | with a vlastní kontext jako třída s `__enter__` a `__exit__`, isinstance, regulární výrazy, ověření vstupu |
| 15 | `py_testing`, `py_debugging` | assert, unittest, hledání chyby z výpisu výjimky |
| 16 | `py_pipeline`, `py_generators`, `py_protocols`, `py_decorators` | generátory, itertools, functools, Protocol a ABC, dekorátory |
| 17 | `py_project`, `py_storage` | větší program z více modulů, json a csv, vlastní testy |

## Pravidla

- Id témat se nemění, visí na nich postup v uložených hrách. Každé téma má lekci a aspoň tři různě postavené úlohy (`topic` a dvakrát `practice`).
- Úkol smí použít jen látku své a dřívějších oblastí. Každé téma procvičují aspoň dva příběhové úkoly.
- Vedení mizí: oblasti 1 až 4 dávají hlavičku i kostru, 5 až 9 hlavičku, od 10 většinou jen popis chování a program si hráč navrhne sám.
- Do 60 % úkolů oblasti jsou psané (`write`, `program`), zbytek `fix`, `modify`, `parsons`, `predict`, `blanks`, `demo`. Doplňování mezer jen v oblastech 1 až 5.
- Každá oblast od 5 má aspoň jeden úkol s otevřeným návrhem: zadání popíše chování, ne postup, a testy zkoušejí i hraniční případy.
- Každý příkaz, funkci a metodu ze vzorového řešení hráč předtím vidí ve výkladu, v zadání, nebo nejpozději v první či druhé nápovědě. Podobný příklad přijde až po pěti neúspěších, proto nestačí.
- Celý program s `input()` a `print` je aspoň jednou v každé z oblastí 3 až 9, ať program od nuly v oblasti 10 není skok. Dokud to hráč nedělal často, zadání `input()` připomene.
- Druhá nápověda bosse oblastí 10 až 17 dává postup: rozdělení na funkce a pořadí kroků.
- Když zadání zakazuje pomalé řešení, jeden skrytý test má velký vstup a `max_steps` ho nepustí (ověřit ve hře).
- `uses` a `avoid` jen tehdy, když by šel úkol obejít bez látky, kterou učí.
- Kód je idiomatický Python (PEP 8, česká jména bez diakritiky), nikdy přepis z C++.
- Vzorová řešení ověří `verify.py python` skutečným Pythonem, chování ve hře `check_content.gd`.
