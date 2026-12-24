"""Python curriculum for the remaining campaign, keyed by the original quest IDs."""
import ast
import contextlib
import io


def supplemental(defs, function, trial):
    variants = {}

    def add(id, args, body, cs, en, cases, starter=None):
        original = defs[id]
        entry = original.get("entry", "reseni")
        q = trial(entry, args, body, cs, en, cases)
        q["prerequisites"] = original.get("prerequisites", [])
        kind = original["type"]
        if starter is not None:
            q["starter_code"] = function(entry, args, starter)
        if kind in {"modify", "fix_bug", "fill_blanks", "parsons"}:
            q["type"] = kind
        if kind == "parsons":
            q["lines"] = q["solution"].strip("\n").split("\n")
            q["distractors"] = ["return -1", "    return None"]
        variants[id] = q

    def show(id, body, cs, en):
        original = defs[id]
        entry = original["entry"]
        source = function(entry, "", body)
        namespace = {}
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(compile(ast.parse(source), "<curriculum>", "exec"), namespace)
            namespace[entry]()
        variants[id] = {"code_language": "python", "code": source, "starter_code": source,
                        "own_story": {"cs": cs, "en": en},
                        "solution": source if original["type"] == "demo" else output.getvalue().strip()}

    show("r2_d1", "vlci = 4\nif vlci >= 3:\n    print('brod')\nelse:\n    print('stezka')",
         "Spusť ukázku a pak zkus změnit počet vlků. Všimni si dvojtečky a odsazení.", "Run the demo and change the wolf count. Notice the colon and indentation.")
    show("r2_q01", "hloubka = 4\nif hloubka > 3:\n    print('vlk')\nelse:\n    print('zajic')", "Čí bude stopa v blátě?", "Whose track is in the mud?")
    show("r2_q08", "vlci = 0\nif vlci > 0 and 12 // vlci > 2:\n    print('dost')\nelse:\n    print('klid')", "Vyhodnotí se pravá strana and? Napiš výstup zvěda.", "Will the right side of and run? Predict the scout's output.")
    show("r2_s1", "bylina = 'm'\nif bylina == 'h':\n    print(2)\nelif bylina == 'm':\n    print(3)\nelse:\n    print(0)", "Spusť větvení if, elif, else. Pak zkus bylinu 'p'.", "Run the if, elif, else branches. Then try herb 'p'.")
    show("r2_s2", "den = 2\nif den == 1:\n    print('dest')\nelif den == 2:\n    print('slunce')\nelse:\n    print('mlha')", "Jaké počasí kouzlo vypíše?", "What weather does the spell print?")
    add("r2_q05", "bylina", "if bylina == 'h':\n    return 2\nif bylina == 'm':\n    return 3\nreturn 0", "Seřaď ceník. Heřmánek h stojí 2, máta m stojí 3, ostatní 0.", "Order the price list. Chamomile h costs 2, mint m costs 3, everything else 0.", [(["h"],2),(["m"],3),(["x"],0)])

    show("r3_d1", "soucet = 0\nfor i in range(1, 4):\n    soucet += i\nprint(soucet)", "Krokuj sčítání v range. Horní mez 4 se do cyklu nepočítá.", "Step through range. Its upper bound 4 is excluded.")
    show("r3_q01", "vyska = 0\nfor i in range(4):\n    vyska += 2\nprint(vyska)", "Jak vysoko dojdeš po čtyřech krocích?", "How high do you get after four steps?")
    show("r3_q08", "hlidky = 0\nfor vez in range(3):\n    for straz in range(2):\n        hlidky += 1\nprint(hlidky)", "Kolik stráží je na třech věžích?", "How many guards are on the three towers?")
    show("r3_q11", "pokusy = 0\nwhile pokusy > 5:\n    pokusy += 1\nprint(pokusy)", "While kontroluje podmínku před tělem. Co se vypíše?", "While checks the condition before its body. What prints?")
    add("r3_q06", "limit", "most = 0\nfor prkno in range(1, limit + 1):\n    if most + prkno > limit:\n        break\n    most += prkno\nreturn most", "Přidávej prkna délek 1, 2, 3… dokud se vejdou. Vrať celkovou délku.", "Add planks of lengths 1, 2, 3… until the next would exceed the limit. Return total length.", [([20],15),([6],6),([0],0)])

    show("r4_d1", "print(dvoj(3))\nprint(dvoj(5))\n\ndef dvoj(x):\n    return x * 2", "Krokuj dvě volání funkce dvoj a sleduj hodnotu x.", "Step through two calls to dvoj and watch x.")
    show("r4_q01", "zlato = 5\nprint(pridej(zlato))\nprint(zlato)\n\ndef pridej(x):\n    x += 2\n    return x", "Změní přiřazení do parametru proměnnou volajícího?", "Does assigning to a parameter change the caller's variable?")
    show("r4_q04", "inkoust = 3\nif inkoust > 0:\n    inkoust = 7\nprint(inkoust)", "Je přiřazení uvnitř if ve stejné funkci vidět i po něm?", "Is assignment inside if visible after the block in the same function?")
    show("r4_q08", "print(int(3.9))\nprint(int(-3.9))", "Při převodu int() se desetinná část zahodí. Napiš oba řádky výstupu.", "int() drops the fractional part. Write both output lines.")
    add("r4_q03","a, b","return [b, a]","Vrať stránky v opačném pořadí jako seznam.","Return the pages in reverse order as a list.",[([1,4],[4,1]),([2,0],[0,2]),([3,3],[3,3])],"return [a, b]")
    add("r4_q05","archiv, sklad","return archiv + sklad","Sečti svazky v archivu a ve skladu.","Add the books in the archive and store.",[([4,7],11),([0,5],5),([8,3],11)],"return archiv + ____")
    add("r4_q06","kusy, sleva","if sleva is None:\n    sleva = 0\nreturn kusy * 10 - sleva","Když sleva chybí (None), dosaď 0. Jinak ji odečti od ceny 10 za kus.","Use 0 for an absent discount (None). Subtract the discount from a price of 10 per unit.",[([3,None],30),([2,5],15),([1,0],10)],"if sleva is None:\n    sleva = ____\nreturn kusy * 10 - sleva")
    add("r4_q07","tvar, a, b","if tvar == 'banka':\n    return 3 * a * a\nreturn a * b","Pro tvar 'banka' vrať 3 × a × a, pro lahev a × b.","Return 3 × a × a for 'banka', otherwise a × b.",[(["banka",2,4],12),(["lahev",3,5],15),(["lahev",1,9],9)])
    add("r4_q12","cihly, spotreba","return max(0, cihly - spotreba)","Odečti spotřebu cihel. Záporný sklad nahraď nulou.","Subtract brick use. Clamp negative stock to zero.",[([10,4],6),([2,9],0),([8,0],8)],"return cihly")

    show("r5_d1", "vahy = [2, 5]\nvahy.append(7)\nfor vaha in vahy:\n    print(vaha)", "Přidej prvek na konec seznamu pomocí append.", "Append an element to the end of the list.")
    show("r5_q01", "lahvicky = [4, 9, 2, 7]\nprint(lahvicky[0])\nprint(lahvicky[-1])", "Které lahvičky vyberou indexy 0 a −1?", "Which bottles do indices 0 and −1 select?")
    show("r5_q06", "runa = 'kos'\nruna += 't'\nprint(runa)", "Co se vypíše po připojení posledního písmene?", "What prints after appending the last letter?")
    show("r5_q13", "mapa = [[2, 6], [7, 3]]\nprint(mapa[1][0])", "Vyber řádek a pak sloupec. Jaká hodnota se vypíše?", "Select a row, then a column. What value prints?")
    add("r5_q09","hloubky, prah","pocet = 0\nfor radek in hloubky:\n    for misto in radek:\n        if misto > prah:\n            pocet += 1\nreturn pocet","Seřaď vnořené cykly a spočítej místa hlubší než práh.","Arrange the nested loops and count cells deeper than the threshold.",[([[[2,4],[5,1]],3],2),([[[3],[3]],3],0),([[],0],0)])

    show("r6_d1","truhla = [5]\ndruha = truhla\ndruha[0] = 9\nprint(truhla[0])","Dvě jména mohou odkazovat na stejný seznam. Změň druhý a sleduj první.","Two names can refer to the same list. Change through the second and watch the first.")
    show("r6_q01","lano = [3]\nakce = lano\nakce = [7]\nprint(lano[0])","Změní přiřazení nového seznamu proměnnou lano?","Does assigning a new list change lano?")
    show("r6_q06","ingot = [4]\nkopie = [ingot[0]]\nkopie[0] += 3\nprint(ingot[0])\nprint(kopie[0])","Dva různé seznamy mohou začít stejnou hodnotou. Co se vypíše po změně kopie?","Two distinct lists can start with the same value. What prints after changing the copy?")
    show("r6_q10","poklad = {'zlato': 9}\ntruhla = poklad\npoklad = None\nprint(truhla['zlato'])","Co zůstane v truhle, když původní jméno dostane None?","What stays in the chest when the original name is assigned None?")
    add("r6_q03","lano","kotva = lano\nkotva[0] = 9\nreturn lano[0]","Přiřaď seznam lano proměnné kotva a přes ni změň první hodnotu na 9.","Assign lano to kotva and change its first value to 9 through kotva.",[([[2]],9),([[0]],9),([[7,8]],9)],"kotva = ____\nkotva[0] = ____\nreturn lano[0]")
    add("r6_q05","plamen","if plamen is None:\n    return 0\nreturn plamen * 2","Zhaslá lampa má None a jas 0. Jinak vrať dvojnásobek plamene.","An unlit lamp has None and brightness 0. Otherwise double the flame.",[([None],0),([4],8),([0],0)])
    add("r6_q07","ingot","if ingot is None:\n    return 0\nreturn ingot + 2","Oprav kovárnu. Pokud ingot chybí, vrať 0, jinak přičti 2.","Repair the forge. Return 0 for a missing ingot, otherwise add 2.",[([None],0),([4],6),([0],2)],"return ingot + 2")
    add("r6_q09","bedny, limit","prijate = []\nfor bedna in bedny:\n    if bedna <= limit:\n        prijate.append(bedna)\nreturn prijate","Vrať seznam přijatých beden v pořadí. Těžší než limit vynech.","Return accepted crates in order. Exclude crates heavier than the limit.",[([[1,9,3],4],[1,3]),([[],1],[]),([[5,5],5],[5,5])],"return bedny")
    add("r6_q11","mapa","sdilena = mapa\nsdilena['cil'] = 'vez'\nreturn mapa['cil']","Druhé jméno má odkazovat na stejný slovník. Uprav cíl na 'vez'.","Make the other name refer to the same dictionary. Change the destination to 'vez'.",[([{"cil":"ves"}],"vez"),([{}],"vez"),([{"cil":"most"}],"vez")],"sdilena = ____\nsdilena['cil'] = ____\nreturn mapa['cil']")

    show("r7_d1","rytiri = [{'sila': 3}, {'sila': 7}]\nfor rytir in rytiri:\n    print(rytir['sila'])","Slovník seskupí údaje jedné postavy. Projdi dva záznamy.","A dictionary groups the details of a character. Visit two records.")
    show("r7_familiar","sova = {'kroky': 0}\nfor i in range(3):\n    sova['kroky'] += 1\nprint(sova['kroky'])","Sova používá stejný záznam při každé aktualizaci. Jaký bude počet kroků?","The owl keeps the same record across updates. What is the step count?")
    show("r7_q01","hnedka = {'krok': 4}\nvranik = {'krok': hnedka['krok']}\nvranik['krok'] += 2\nprint(hnedka['krok'])\nprint(vranik['krok'])","Vraník má vlastní slovník. Co se vypíše po zrychlení?","Vranik has a separate dictionary. What prints after the speed increase?")
    show("r7_q05","pochodne = [1, 2, 3]\nfor cislo in pochodne:\n    print(cislo)\nfor i in range(2, -1, -1):\n    print(-pochodne[i])","Pochodně zhasni v opačném pořadí. Napiš výstup obou cyklů.","Extinguish torches in reverse order. Write the output of both loops.")
    show("r7_q07","bojovnik = {'sila': 5}\nlucistnik = {'sila': bojovnik['sila'], 'dostrel': 9}\nprint(lucistnik['sila'])\nprint(lucistnik['dostrel'])","Jaké dvě hodnoty má záznam lučištníka?","What two values does the archer's record contain?")
    add("r7_q02","stit, uder","return max(0, uder - stit['odolnost'])","Odečti od úderu odolnost štítu. Výsledek nesmí klesnout pod nulu.","Subtract shield durability from the hit. Clamp to zero.",[([{"odolnost":3},7],4),([{"odolnost":7},3],0),([{"odolnost":0},2],2)])
    add("r7_q04","pokladna, vklad","if vklad > 0:\n    pokladna['zlato'] += vklad\nreturn pokladna['zlato']","Přijmi pouze kladný vklad. Vrať nový stav pokladny.","Accept only positive deposits. Return the new balance.",[([{"zlato":10},5],15),([{"zlato":10},-3],10),([{"zlato":0},1],1)],"if ____:\n    pokladna['zlato'] += vklad\nreturn pokladna['zlato']")
    add("r7_q06","mesec, cena","if cena <= mesec['zlato']:\n    return mesec['zlato'] - cena\nreturn mesec['zlato']","Vrať zůstatek po nákupu. Pokud zlato nestačí, vrať původní stav.","Return the balance after buying. If gold is insufficient, keep the old balance.",[([{"zlato":10},3],7),([{"zlato":4},6],4),([{"zlato":5},5],0)])
    add("r7_q08","jednotka","return jednotka.get('utok', 1)","Přečti útok konkrétní jednotky, při chybějícím klíči použij 1.","Read the specific unit's attack, defaulting to 1.",[([{"utok":8}],8),([{}],1),([{"utok":3}],3)],"return 1")
    add("r7_q09","kouzlo","return kouzlo['sila']","Vrať sílu přímo ze záznamu kouzla.","Return power directly from the spell record.",[([{"sila":5}],5),([{"sila":0}],0),([{"sila":12}],12)])
    add("r7_q10","a, b","celkem = a['mince'] + b['mince']\nreturn {'mince': celkem}","Sečti mince ze dvou záznamů a vrať nový záznam.","Add coins from two records and return a new record.",[([{"mince":2},{"mince":3}],{"mince":5}),([{"mince":0},{"mince":7}],{"mince":7}),([{"mince":0},{"mince":0}],{"mince":0})])

    show("r8_d1","print(zdvoj(3))\nprint(zdvoj('led'))\n\ndef zdvoj(x):\n    return x + x","Stejná funkce sečte čísla nebo spojí dva řetězce.","One function adds numbers or joins strings.")
    show("r8_q01","print(2 + 2)\nprint('2' + '2')","Porovnej součet čísla a spojení textu.","Compare numeric addition with string concatenation.")
    show("r8_q04","nasobek = 3\nprint(sila(2, nasobek))\nnasobek = 5\nprint(sila(2, nasobek))\n\ndef sila(x, faktor):\n    return x * faktor","Funkce dostane hodnotu faktoru při každém volání zvlášť. Co vypíše?","The function receives the factor separately on every call. What prints?")
    show("r8_q07","sklad = {'kamen': 4}\nsklad['kamen'] += 2\nprint(sklad.get('kamen', 0))\nprint(sklad.get('zlato', 0))","Co vrátí get pro známý a chybějící klíč?","What does get return for present and missing keys?")
    add("r8_q03","objem","return objem / 2","Vrať přesnou polovinu objemu.","Return the exact half of the volume.",[([3],1.5),([10],5.0),([1],0.5)],"return objem // 2")
    add("r8_q05","kouzla, prah","pocet = 0\nfor sila in kouzla:\n    if sila > prah:\n        pocet += 1\nreturn pocet","Počítej síly ostře větší než práh.","Count strengths strictly greater than the threshold.",[([[1,5,7],5],1),([[],0],0),([[3,4,8],2],3)])
    add("r8_q06","kouzla","serazene = sorted(kouzla)\nvysledek = []\nfor i in range(len(serazene) - 1, -1, -1):\n    vysledek.append(serazene[i])\nreturn vysledek","Doplň krok zpětného průchodu, aby nejsilnější kouzlo bylo první.","Fill in the reverse traversal step so the strongest spell comes first.",[([[4,8,2]],[8,4,2]),([[]],[]),([[2,1,2]],[2,2,1])],"serazene = sorted(kouzla)\nvysledek = []\nfor i in range(len(serazene) - 1, -1, ____):\n    vysledek.append(serazene[i])\nreturn vysledek")
    add("r8_q08","runy","cetnosti = {}\nnej = 0\nfor runa in runy:\n    pocet = cetnosti.get(runa, 0) + 1\n    cetnosti[runa] = pocet\n    nej = max(nej, pocet)\nreturn nej","Spočítej četnost nejběžnější runy. Pro prázdný seznam vrať 0.","Return the largest rune frequency, or 0 for an empty list.",[([["led","ohen","led"]],2),([[]],0),([["a","b","a","a"]],3)])
    add("r8_q10","vize, hledana","for i in range(len(vize)):\n    if vize[i] == hledana:\n        return i\nreturn None","Při chybějící vizi vrať None. Nula je platný index.","Return None when the vision is absent. Zero is a valid index.",[([["a","b"],"a"],0),([["a","b"],"b"],1),([["a"],"x"],None)],"for i in range(len(vize)):\n    if vize[i] == hledana:\n        return i\nreturn 0")

    show("r9_d1","try:\n    print(6 // 0)\nexcept ZeroDivisionError:\n    print('bez poutniku')","Python při dělení nulou vyvolá ZeroDivisionError. Sleduj, kam přejde běh programu.","Python raises ZeroDivisionError for division by zero. Follow where execution resumes.")
    show("r9_q01","try:\n    print(1)\n    raise ValueError('neplatna runa')\n    print(2)\nexcept ValueError:\n    print(3)\nprint(4)","Které řádky se vypíšou při vyvolání a zachycení chyby?","Which lines print when the error is raised and caught?")
    show("r9_q06","try:\n    print('svicka')\n    raise ValueError('pruvan')\nexcept ValueError:\n    print('pruvan')\nfinally:\n    print('zhasnuto')","Kdy se provede úklid ve finally? Napiš výstup.","When does finally run? Write the output.")
    add("r9_q02","zasoby, poutnici","try:\n    return zasoby // poutnici\nexcept ZeroDivisionError:\n    return 0","Rozděl zásoby. Zachyť ZeroDivisionError a v tom případě vrať 0.","Divide supplies. Catch ZeroDivisionError and return 0 in that case.",[([12,3],4),([12,0],0),([8,3],2)])
    add("r9_q03","vek","try:\n    if vek < 0:\n        raise ValueError('vek')\n    return vek\nexcept ValueError:\n    return None","Záporný věk odmítni pomocí ValueError a v obsluze vrať None. Jinak vrať věk.","Reject negative ages with ValueError and return None in the handler. Otherwise return the age.",[([-1],None),([12],12),([0],0)])
    add("r9_q07","runa","try:\n    if runa == '':\n        raise ValueError('prazdna runa')\n    return runa\nexcept ValueError:\n    return 'chyba'","Doplň vyvolání a zachycení ValueError pro prázdnou runu.","Fill in how to raise and catch ValueError for an empty rune.",[([""],"chyba"),(["led"],"led"),(["o"],"o")],"try:\n    if runa == '':\n        ____ ValueError('prazdna runa')\n    return runa\nexcept ____:\n    return 'chyba'")
    add("r9_q08","pruvan","stavy = ['zapnuto']\ntry:\n    if pruvan:\n        raise ValueError('pruvan')\n    stavy.append('obrad')\nexcept ValueError:\n    stavy.append('pruvan')\nfinally:\n    stavy.append('zhasnuto')\nreturn stavy","Přidej finally se zhasnutím svíce při úspěchu i při průvanu.","Add a finally block extinguishing the candle on success and in a draft.",[([True],["zapnuto","pruvan","zhasnuto"]),([False],["zapnuto","obrad","zhasnuto"])],"stavy = ['zapnuto']\ntry:\n    if pruvan:\n        raise ValueError('pruvan')\n    stavy.append('obrad')\nexcept ValueError:\n    stavy.append('pruvan')\nreturn stavy")
    add("r9_q10","kroky","if not kroky:\n    return None\ncelkem = 0\nfor krok in kroky:\n    celkem += krok\nreturn celkem / len(kroky)","Vrať přesný průměr kroků, při prázdném seznamu vrať None.","Return the exact average step count, or None for an empty list.",[([[3,4]],3.5),([[]],None),([[8]],8.0)])

    def hack(id, body, line, fixed, cs, en):
        q = defs[id]
        tail = '\nreturn {"hit": hit, "damage": damage, "target": t}'
        source = function(q["entry"], "t, ucitel", body.replace(line, line + "  # [EDIT]") + tail)
        variants[id] = {"code_language": "python", "starter_code": source,
            "solution": source.replace(line + "  # [EDIT]", fixed + "  # [EDIT]"),
            "own_story": {"cs": cs, "en": en}}

    hack("r2_q11","vzdalenost = 6\nvidi = True\nhit = vidi or vzdalenost < 4\ndamage = 15","hit = vidi or vzdalenost < 4","hit = vidi and vzdalenost < 4","Změň operátor tak, aby osten minul i při viditelnosti na šest sáhů.","Change the operator so the spike misses at six paces even with visibility.")
    hack("r3_q12","hit = True\ndamage = 0\nfor i in range(4):\n    damage += 5","for i in range(4):","for i in range(0):","Uprav range tak, aby se smyčka neprovedla.","Change range so the loop never runs.")
    hack("r4_q13","hit = True\ndamage = knihy(4)","damage = knihy(4)","damage = knihy(0)","Změň počet padajících pater v argumentu funkce.","Change the number of falling shelves in the function argument.")
    variants["r4_q13"]["starter_code"] += "\ndef knihy(patra):\n    return patra * 5\n"
    variants["r4_q13"]["solution"] += "\ndef knihy(patra):\n    return patra * 5\n"
    hack("r5_q12","hit = True\ndamage = 0\nkomari = [3, 5, 6]\nfor i in range(3):\n    damage += komari[i]","for i in range(3):","for i in range(0):","Uprav počet průchodů tak, aby žádný komár nekousl.","Change the number of iterations so no mosquito bites.")
    hack("r6_q12","hit = True\nhloubky = {'propad': 24, 'stezka': 0}\ncesta = 'propad'\ndamage = hloubky[cesta]","cesta = 'propad'","cesta = 'stezka'","Přesměruj kouzlo na bezpečnou stezku.","Redirect the spell to the safe path.")
    hack("r7_q12","hit = True\nzbrane = {'kopi': 20, 'cvicna': 0}\nvybrana = 'kopi'\ndamage = zbrane[vybrana]","vybrana = 'kopi'","vybrana = 'cvicna'","Vyber cvičnou zbraň místo kopí.","Select the training weapon instead of the spear.")
    hack("r8_q12","hit = True\nnasobek = 4\ndamage = 6 * nasobek","nasobek = 4","nasobek = 0","Změň jediný token v násobku, aby kouzlo neublížilo.","Change one token in the multiplier so the spell cannot hurt you.")
    hack("r9_q11","hit = True\ntry:\n    past = False\n    if past:\n        raise ValueError('past')\n    damage = 30\nexcept ValueError:\n    damage = 0","past = False","past = True","Spusť past. Zachycená výjimka odkloní běh od poškození.","Trigger the trap. The caught exception skips the damage.")

    advanced(defs, variants, add, function)
    for id, (cs, en) in TITLES.items():
        variants[id]["own_title"] = {"cs":cs,"en":en}
    return variants

TITLES = {
    "r2_s1":("Ukázka: větvení elif","Demo: branching with elif"),
    "r3_q11":("Předpověz: branka while","Predict: the while gate"),
    "r4_q01":("Předpověz: místní proměnná","Predict: a local variable"),
    "r4_q08":("Předpověz: převod na celé číslo","Predict: integer conversion"),
    "r6_d1":("Ukázka: sdílený seznam","Demo: a shared list"),
    "r6_q01":("Předpověz: dvě jména seznamu","Predict: two names for a list"),
    "r7_d1":("Ukázka: záznamy ve slovníku","Demo: dictionary records"),
    "r7_q07":("Předpověz: záznam lučištníka","Predict: the archer's record"),
    "r7_q09":("Napiš: síla zaklínadla","Write: spell power"),
    "r8_q04":("Předpověz: dva násobky","Predict: two multipliers"),
    "r9_q07":("Doplň: neplatná runa","Complete: invalid rune"),
    "r10_q05":("Oprav: chyby syntaxe Pythonu","Fix: Python syntax errors"),
    "r10_q06":("Oprav: chybné jméno funkce","Fix: the wrong function name"),
    "r11_q02":("Oprav: brána započítaná dvakrát","Fix: a gate counted twice"),
    "r13_q03":("Uprav: nezávislá kopie ingotů","Modify: an independent ingot list"),
    "r13_q04":("Napiš: nový záznam meče","Write: a fresh sword record"),
    "r14_q05":("Uprav: platné názvy spisů","Modify: valid record names"),
    "r15_q03":("Oprav: měřič ztracené energie","Fix: the missing energy total"),
    "r16_q03":("Uprav: značka z řádku","Modify: the label from a line"),
}


def advanced(defs, variants, add, function):
    def program(id, cs, en, body, cases, starter="pass"):
        variants[id] = {"type":"program", "code_language": "python", "entry":"main", "constraints":{},
            "starter_code":function("main", "", starter), "solution":function("main", "", body),
            "own_story":{"cs":cs,"en":en},
            "tests":[{"input":given,"expect_output":want + "\n","visible":i < 2}
                     for i,(given,want) in enumerate(cases)]}

    program("r4_program","Načti počet řádků a sloupců na dvou řádcích pomocí int(input()). Vypiš počet dlaždic.",
            "Read row and column counts from two lines with int(input()). Print the tile count.",
            "radky = int(input())\nsloupce = int(input())\nprint(radky * sloupce)",
            [("3\n4\n","12"),("1\n8\n","8"),("0\n4\n","0")])
    program("r10_q02","Načti dva číselné řádky. Vypiš součet a součin na samostatné řádky.",
            "Read two numeric lines. Print the sum and product on separate lines.",
            "a = int(input())\nb = int(input())\nprint(a + b)\nprint(a * b)",
            [("2\n3\n","5\n6"),("0\n9\n","9\n0"),("-2\n3\n","1\n-6")])
    program("r10_q03","Načti celé jméno pomocí input(). Vypiš 'Vitej, ' a celé jméno včetně vnitřních mezer.",
            "Read the full name with input(). Print 'Vitej, ' and the complete name including internal spaces.",
            "jmeno = input()\nprint('Vitej, ' + jmeno)",[("Ada Lovelace\n","Vitej, Ada Lovelace"),("Orm\n","Vitej, Orm"),("Petr z lesa\n","Vitej, Petr z lesa")])
    program("r10_q04","Sečti čísla z jednotlivých řádků až do konce vstupu. input() na konci vyvolá EOFError.",
            "Sum numbers one per line until input ends. At the end input() raises EOFError.",
            "celkem = 0\nwhile True:\n    try:\n        celkem += int(input())\n    except EOFError:\n        break\nprint(celkem)",[("2\n3\n","5"),("","0"),("-2\n0\n3\n","1")])
    program("r10_q05","Oprav chybějící dvojtečku a uzavření závorky. Program vypíše dvojnásobek kladného čísla, jinak 0.",
            "Fix the missing colon and closing parenthesis. Print double a positive input or 0 otherwise.",
            "n = int(input())\nif n > 0:\n    print(n * 2)\nelse:\n    print(0)",[("3\n","6"),("0\n","0"),("-7\n","0")],
            "n = int(input())\nif n > 0\n    print(n * 2\nelse:\n    print(0)")
    add("r10_q06","n","return uder(n)\n\ndef uder(n):\n    return n * 3",
        "Oprav jméno volané funkce. Existující pomocná funkce uder násobí třemi.",
        "Fix the called function name. The existing helper uder multiplies by three.",[([2],6),([0],0),([-4],-12)],
        "return utok(n)\n\ndef uder(n):\n    return n * 3")
    add("r10_q07","sila, many","return max(0, sila - many)",
        "Napiš samostatnou funkci bez herního API. Od síly odečti cenu many, nejméně však na 0.",
        "Write a standalone function without the game API. Subtract the mana cost from power, with a minimum of 0.",[([6,3],3),([2,5],0),([9,0],9)])
    program("r10_q08","Načti číslo. Pro neplatný text vypiš 'chyba', pro platný dvojnásobek.",
            "Read a number. Print 'chyba' for invalid text, or double the number.",
            "try:\n    print(int(input()) * 2)\nexcept ValueError:\n    print('chyba')",[("7\n","14"),("abc\n","chyba"),("-2\n","-4")])

    add("r11_q02","brany","videne = []\nfor brana in brany:\n    if brana not in videne:\n        videne.append(brana)\nreturn videne","Každou bránu ponech jen jednou, v pořadí prvního výskytu.","Keep each gate only once, in first-seen order.",[([["a","b","a"]],["a","b"]),([[]],[]),([["x","x"]],["x"])],"return brany")
    add("r11_q03","cena","return cena + clo(cena)\n\ndef clo(cena):\n    return cena // 10","Clo přičti právě jednou. Funkce clo počítá desetinu ceny zaokrouhlenou dolů.","Add the customs fee exactly once. The helper computes one tenth rounded down.",[([100],110),([25],27),([4],4)],"return cena + clo(cena) + clo(cena)\n\ndef clo(cena):\n    return cena // 10")
    add("r11_q04","sirka, delka","return sirka * delka","Doplň chybějící pomocný výpočet plochy mostovky.","Complete the missing deck area calculation.",[([3,5],15),([0,5],0),([4,7],28)])
    add("r11_q05","sever, jih","return dan_sever(sever) + dan_jih(jih)\n\ndef dan_sever(cena):\n    return cena // 10\n\ndef dan_jih(cena):\n    return cena // 5","Sever a jih mají různé sazby. Rozliš pomocné funkce a zavolej obě.","North and south have different rates. Distinguish the helpers and call both.",[([100,100],30),([13,15],4),([0,5],1)],"return dan(sever) + dan(jih)\n\ndef dan(cena):\n    return cena // 10\n\ndef dan(cena):\n    return cena // 5")
    add("r11_q06","pekar, kovar","return zaokrouhli(pekar, 5) + zaokrouhli(kovar, 10)\n\ndef zaokrouhli(x, krok):\n    return (x + krok - 1) // krok * krok","Použij jednu pomocnou funkci s parametrem. Pekař zaokrouhluje nahoru po 5, kovář po 10.","Use one parameterized helper. Bakers round up to multiples of 5, smiths to 10.",[([6,11],30),([5,10],15),([0,1],10)])
    add("r11_q07","sklad, polozka, pocet","sklad[polozka] = sklad.get(polozka, 0) + pocet\nreturn sklad","Přičti dodávku do slovníku skladu. Chybějící položka začíná na 0.","Add the delivery to the stock dictionary. Missing entries start at zero.",[([{},"mouka",5],{"mouka":5}),([{"led":2},"led",3],{"led":5}),([{"a":1},"b",2],{"a":1,"b":2})])

    add("r12_q02","zbozi","pocty = {}\nfor kus in zbozi:\n    pocty[kus] = pocty.get(kus, 0) + 1\nreturn pocty","Sečti výskyty podle názvu zboží a vrať slovník četností.","Count occurrences by item name and return the frequency dictionary.",[([["a","b","a"]],{"a":2,"b":1}),([[]],{}),([["c","c"]],{"c":2})])
    add("r12_q03","fronta, obslouzene","zbyva = []\nfor i in range(obslouzene, len(fronta)):\n    zbyva.append(fronta[i])\nreturn zbyva","Procházej frontu od indexu prvního neobslouženého člověka. Vrať zbývající pořadí.","Walk from the index of the first unserved customer. Return the remaining queue.",[([["a","b","c"],1],["b","c"]),([["a"],1],[]),([["a","b"],0],["a","b"])],"return fronta")
    add("r12_q04","kniha, dotazy","prefix = [0]\ncelkem = 0\nfor castka in kniha:\n    celkem += castka\n    prefix.append(celkem)\nvysledky = []\nfor dotaz in dotazy:\n    vysledky.append(prefix[dotaz[1] + 1] - prefix[dotaz[0]])\nreturn vysledky","Předpočítej prefixové součty. Pro každý dotaz [l, r] vrať součet včetně obou mezí.","Precompute prefix sums. For each [l, r], return the inclusive sum.",[([[2,5,9],[[0,1],[1,2]]],[7,14]),([[4],[[0,0]]],[4]),([[],[]],[])])
    add("r12_q05","ceny, limit","ceny = sorted(ceny)\nlo = 0\nhi = len(ceny)\nwhile lo < hi:\n    i = (lo + hi) // 2\n    if ceny[i] <= limit:\n        lo = i + 1\n    else:\n        hi = i\nreturn lo","Seřaď ceník a binárním hledáním najdi počet cen nejvýš limit.","Sort prices and use binary search to count items at or below the limit.",[([[4,1,7,4],4],3),([[],8],0),([[3,4],2],0)])
    add("r13_q02","ingoty, novy","ingoty.append(novy)\nreturn ingoty[0]","Přidej ingot a první kus čti podle indexu. V Pythonu název seznamu po append stále odkazuje na stejný seznam.","Append an ingot and read the first by index. In Python the list name still refers to the same list after append.",[([[8],5],8),([[],4],4),([[2,1],3],2)],"ingoty.append(novy)\nreturn ingoty[-1]")
    add("r13_q03","ingoty","kopie = []\nfor ingot in ingoty:\n    kopie.append(ingot)\nkopie.append(0)\nreturn kopie","Vytvoř nezávislý seznam a přidej do něj značku 0.","Create an independent list and append marker 0.",[([[1,2]],[1,2,0]),([[]],[0]),([[0]],[0,0])],"return ingoty")
    add("r13_q04","mec","return {'cepel': mec['cepel'], 'stav': mec['stav']}","Vrať nový slovník meče se stejnou čepelí a stavem.","Return a new sword dictionary with the same blade and condition.",[([{"cepel":"led","stav":5}],{"cepel":"led","stav":5}),([{"cepel":"ohen","stav":0}],{"cepel":"ohen","stav":0}),([{"cepel":"a","stav":1,"navic":3}],{"cepel":"a","stav":1})])
    add("r13_q05","truhla, ingot","truhla.append(ingot)\nreturn truhla","Vlož hmotnost ingotu na konec seznamu.","Append the ingot's weight to the list.",[([[1],3],[1,3]),([[],7],[7]),([[2,3],0],[2,3,0])])

    add("r14_q02","platna","try:\n    if not platna:\n        raise ValueError('neplatna zaloba')\n    return 'prijato'\nexcept ValueError:\n    return 'namitka'","Neplatnou žalobu odmítni vyvoláním ValueError a v obsluze vrať 'namitka'.","Raise ValueError for invalid claims and return 'namitka' in the handler.",[([True],"prijato"),([False],"namitka")])
    add("r14_q03","zapis","try:\n    return int(zapis)\nexcept ValueError:\n    return None","Převeď zápis na číslo. Pokud převod selže, vrať None.","Convert the record to an integer, or return None on invalid input.",[ (["-7"],-7), (["nic"],None), (["0"],0)],"return int(zapis)")
    add("r14_q04","chyba","stav = ['otevren']\ntry:\n    if chyba:\n        raise ValueError('spis')\n    stav.append('cteni')\nexcept ValueError:\n    stav.append('chyba')\nfinally:\n    stav.append('zavren')\nreturn stav","Přidej zavření spisu do finally, aby proběhlo vždy.","Close the record in finally so it always runs.",[([False],["otevren","cteni","zavren"]),([True],["otevren","chyba","zavren"])],"stav = ['otevren']\ntry:\n    if chyba:\n        raise ValueError('spis')\n    stav.append('cteni')\nexcept ValueError:\n    stav.append('chyba')\nreturn stav")
    add("r14_q05","nazvy","platne = []\nfor nazev in nazvy:\n    if nazev:\n        platne.append(nazev)\nreturn platne","Odlož prázdné názvy a zachovej pořadí platných spisů.","Omit empty names and preserve valid record order.",[([["a","","b"]],["a","b"]),([[]],[]),([[""]],[])],"return nazvy")

    add("r15_q02","rada, i","if 0 <= i < len(rada):\n    return rada[i]\nreturn None","Krokuj výpočet a oprav čtení mimo seznam. Vyžaduj nezáporný platný index.","Step the program and fix out-of-bounds reads. Require a valid nonnegative index.",[([[7],0],7),([[7],-1],None),([[],1],None)],"return rada[i]")
    add("r15_q03","energie","celkem = 0\nfor davka in energie:\n    celkem += davka\nreturn celkem","V kroku sleduj celkem. Oprav přepočet, aby se nesmazal součet předchozích dávek.","Watch celkem while stepping. Preserve the running energy total.",[([[2,5]],7),([[]],0),([[90000,80000]],170000)],"celkem = 0\nfor davka in energie:\n    celkem = davka\nreturn celkem")
    add("r15_q04","vaha","if vaha == 0:\n    return 'prazdne'\nif vaha > 0:\n    return 'platne'\nreturn 'chyba'","Rozliš nulu, kladnou váhu a zápornou chybu. Každá větev musí být dosažitelná.","Distinguish zero, positive weight, and a negative error. Every branch must be reachable.",[([0],"prazdne"),([8],"platne"),([-3],"chyba")],"if vaha >= 0:\n    return 'platne'\nif vaha == 0:\n    return 'prazdne'\nreturn 'chyba'")
    add("r15_q05","vstup, pomer","return prevod(vstup, pomer)\n\ndef prevod(vstup, pomer):\n    return vstup * pomer","Zapoj správnou pomocnou funkci převodovky.","Connect the correct gearbox helper.",[([2,4],8),([0,3],0),([7,2],14)],"return spojka(vstup, pomer)\n\ndef prevod(vstup, pomer):\n    return vstup * pomer")
    add("r15_q06","minuty","return minuty % 60","Prohlédni si hraniční testy. Vrať minutu právě běžící hodiny (0 až 59).","Inspect the boundary tests. Return the minute in the current hour (0 to 59).",[([60],0),([61],1),([59],59),([120],0)],"return minuty // 60")
    unit_trial(variants, "r15_q07", "zaokrouhli", "kg", [
        "return (kg + 4) // 5 * 5",
        "return kg // 5 * 5",
        "return (kg // 5 + 1) * 5",
    ], [("0", "0"), ("5", "5"), ("6", "10")],
        "Napiš tři assert pro váhu zaokrouhlující nahoru na 5 kg. Ověř 0, 5 a 6 kg. Herní zkoušečka pustí stejné testy na správné váze a na dvou rozbitých verzích.",
        "Write three asserts for the scale rounding up to multiples of 5 kg. Check 0, 5 and 6 kg. The game runs your tests against the correct scale and two faulty versions.", function)
    add("r16_q02","dvojice","jmeno = dvojice[0]\nbody = dvojice[1]\nreturn {'jmeno': jmeno, 'body': body}","Z dvojice jméno a body vytvoř pojmenovaný záznam.","Turn a name-score pair into a named record.",[([["Ada",3]],{"jmeno":"Ada","body":3}),([["Orm",0]],{"jmeno":"Orm","body":0}),([["Lexa",9]],{"jmeno":"Lexa","body":9})],"return dvojice")
    add("r16_q03","radek","znacka = ''\nfor i in range(min(4, len(radek))):\n    znacka += radek[i]\nreturn znacka","Vrať první nejvýš čtyři znaky textu.","Return at most the first four characters.",[ (["abcdef"],"abcd"),(["x"],"x"),([""],"")],"return radek")
    add("r16_q04","cisla","celkem = 0\nfor x in cisla:\n    celkem += x\nreturn celkem","Použij jeden průchod pro seznam jakékoli délky.","Use one pass for a list of any length.",[([[4,5,6]],15),([[]],0),([[-3,8]],5)],"return cisla[0] + cisla[1]")
    add("r16_q05","sily, minimum","vysledky = []\nfor sila in sily:\n    if sila >= minimum:\n        vysledky.append(sila * 2)\nreturn vysledky","Vyfiltruj síly menší než minimum a zbylé zdvojnásob.","Filter out strengths below the minimum, then double the rest.",[([[1,3,4],3],[6,8]),([[],3],[]),([[2,2],2],[4,4])],"return sily")
    add("r16_q06","polozky","limit = 100\ncelkem = 0\nfor polozka in polozky:\n    if polozka['cena'] <= limit:\n        celkem += polozka['cena']\nreturn celkem","Pojmenuj limit 100. Sečti ceny položek, které jej nepřekračují.","Name the limit 100. Sum prices of items that do not exceed it.",[([[{"cena":101},{"cena":100},{"cena":4}]],104),([[]],0),([[{"cena":0}]],0)],"return 0")
    unit_trial(variants, "r17_q02", "pocet", "sklad, polozka", [
        "return sklad.get(polozka, 0)",
        "return sklad.get(polozka, 1)",
        "if polozka in sklad:\n    return 1\nreturn 0",
    ], [("{}, 'led'", "0"), ("{'led': 2}, 'led'", "2"), ("{'ohen': 7}, 'led'", "0")],
        "Napiš assert pro inventář. Ověř prázdný sklad, existující položku s více kusy a chybějící klíč v neprázdném skladu.",
        "Write inventory asserts for empty stock, an existing entry with multiple items, and a missing key in nonempty stock.", function)


def unit_trial(variants, id, subject, args, implementations, cases, cs, en, function):
    variants[id] = {"type":"write_function","code_language": "python","entry":"testy","constraints":{},
        "own_story":{"cs":cs,"en":en},
        "starter_code":function("testy","","pass"),
        "solution":function("testy","","\n".join(f"assert {subject}({given}) == {expected}" for given,expected in cases)),
        "tests":[{"args":[],"fixture":function(subject,args,body),"expect_failure":i > 0,
                  "visible":True,"category":("správná verze" if i == 0 else f"rozbitá verze {i}")}
                 for i,body in enumerate(implementations)]}
