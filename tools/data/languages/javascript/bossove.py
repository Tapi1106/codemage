"""Kouzla bossů v JavaScriptu. Stačí měnit řádky s komentářem // [EDIT].

Každé kouzlo drží cíl na hráči pojistka (while na konci), dokud je v programu chyba z látky oblasti.
"""
from boss_hints import HINTS
from kit import code


def fill(c):
    c.boss_spell("p_ada_cvicne", "cvicne", code("""
        function cvicne(t) {
            const damage = 10; // [EDIT]
            return {
                hit: true,
                damage: damage,
                element: Element.ARCANE,
                target: t,
            };
        }
    """), ("Kouzlo zraní podle damage. Kolik poškození tě nezraní? Čas stojí, nikam nespěchej.",
                  "The spell hurts by its damage. How much damage won't hurt you? Time is stopped, no rush."))

    def spell(key, entry, element, body, damage, note, lock, *, hint=None, hit="true", helpers=""):
        """lock je podmínka pojistky, note ji vysvětlí hráči."""
        statements = "".join("    %s\n" % line for line in code(body).splitlines())
        source = ("function %s(t, strazce) {\n%s"
                  "    const s = {\n        hit: %s,\n        damage: %s,\n        element: Element.%s,\n        target: t, // [EDIT]\n    };\n"
                  "    // pojistka: %s\n    while (s.target === strazce && %s) s.target = t;\n    return s;\n}\n"
                  % (entry, statements, hit, damage, element, note, lock))
        if helpers:
            source = code(helpers) + "\n" + source
        c.boss_spell(key, entry, source, hint or HINTS[key])

    # Strážce Typů: proměnné a výpočty
    spell("r1_tlak", "tlak", "EARTH", """
        const stit = 3; // [EDIT]
        const damage = Math.trunc(100 / stit); // [EDIT]
    """, "damage", "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "100 % stit !== 0")
    spell("r1_naboj", "naboj", "FIRE", """
        const levy = 10; // [EDIT]
        const pravy = 12; // [EDIT]
        const damage = Math.trunc(240 / Math.max(1, levy)) + Math.trunc(240 / Math.max(1, pravy));
    """, "damage", "dokud je náboj přetížený (víc než 40), vrací se na tebe", "damage > 40")
    spell("r1_presnost", "presnost", "LIGHTNING", """
        const vzdalenost = Math.floor(7 / 2); // [EDIT] nesmí vyjít méně než 3.5
        const zasah = vzdalenost < 5; // [EDIT]
    """, "18", "dokud je vzdálenost podměřená, vrací se rána na tebe", "vzdalenost < 3.5", hit="zasah",
          hint=("Math.floor zahodí desetinnou část a vzdálenost je pak menší než tři a půl. Podměřená rána se vrací na tebe. Které zaokrouhlení míří nahoru?",
                "Math.floor drops the fraction, so the distance ends up below three and a half. A strike measured too short returns to you. Which rounding goes up?"))
    spell("r1_obr", "obr", "FIRE", """
        const sila = "2" + 5; // [EDIT] číslo, nebo text?
    """, "Number(sila)", "dokud je síla jen slepený text, vrací se Obr na tebe", 'typeof sila === "string"',
          hint=("Když je jedna strana plusu text, JavaScript nesčítá, ale lepí: z dvojky a pětky je „25“. Pojistka povolí, až bude síla opravdové číslo. Co udělají uvozovky a co jiné znaménko?",
                "When one side of a plus is text, JavaScript glues instead of adding: two and five make \"25\". The safeguard lets go once the power is a real number. What do the quotes do, and what would another operator do?"))

    # Dvouhlavý Vlk: podmínky
    spell("r2_kousnuti", "kousnuti", "EARTH", """
        const vzdalenost = 6.0;
        const zivoty = 40;
        const zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
        const daleko = vzdalenost < 5; // [EDIT] stojíš dál než 5 sáhů?
    """, "20", "dokud nejsi daleko, vrací se kousnutí na tebe", "!daleko", hit="zasah")
    spell("r2_obe_hlavy", "skok", "LIGHTNING", """
        const stit = false;
        const blizko = true;
        const zasah = !(stit && blizko); // [EDIT]
        const volno = !stit && !blizko; // [EDIT] má znamenat totéž co !(stit && blizko)
    """, "25", "dokud není volno, vrací se skok na tebe", "!volno", hit="zasah")
    spell("r2_vyti", "vyti", "ICE", """
        const mesic = 2; // 0 nov, 1 čtvrť, 2 úplněk
        let damage = 0;
        switch (mesic) {
            case 0: damage = 5; break;
            case 1: damage = 10; break;
            case 2: damage = 30; // [EDIT]
            default: damage += 5;
        }
    """, "damage", "dokud je vytí silnější než 30, vrací se na tebe", "damage > 30")

    # Lavinový Golem: cykly
    spell("r3_lavina", "lavina", "EARTH", """
        let damage = 0;
        for (let i = 0; i <= 4; i++) { // [EDIT] čtyři balvany po šesti
            damage += 6;
        }
    """, "damage", "balvan navíc strhne lavinu zpátky na tebe", "damage > 24")
    c.boss_spell("r3_otresy", "otresy", code("""
        function otresy(t, strazce) {
            const s = {
                hit: true,
                damage: 0,
                element: Element.LIGHTNING,
                target: t, // [EDIT]
            };
            for (let r = 0; r < 3; r++) {
                for (let k = 0; k < 3; k++) { // [EDIT]
                    s.damage += 3;
                    // pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
                    while (s.target === strazce && k === 2) s.target = t;
                }
            }
            return s;
        }
    """), HINTS["r3_otresy"])
    spell("r3_valouny", "valouny", "EARTH", """
        let damage = 0;
        let vyska = 10;
        while (vyska > 0) {
            damage += 4;
            vyska -= 2; // [EDIT]
        }
    """, "damage", "dokud valoun neskončí pod nulou, vrací se na tebe", "vyska >= 0")

    # Archivář: funkce
    spell("r4_katalog", "katalog", "ARCANE", "const damage = svazky(6); // [EDIT]", "damage",
          "dokud je katalog silnější než 20, vrací se na tebe", "damage > 20", helpers="""
              function svazky(police) {
                  if (police === 0) return 0;
                  return 4 + svazky(police - 1);
              }
          """)
    spell("r4_odkaz", "odkaz", "FIRE", "const damage = oslab(24);", "damage",
          "dokud je kletba silnější než 20, vrací se na tebe", "damage > 20", helpers="""
              function oslab(sila) {
                  const puvodni = sila;
                  sila = sila - 10;
                  return puvodni; // [EDIT]
              }
          """)
    spell("r4_pretizeni", "pretizeni", "LIGHTNING", "const damage = uder(10); // [EDIT]", "damage",
          "dokud je kletba silnější než 20, vrací se na tebe", "damage > 20",
          hint=("Funkce má druhý parametr s výchozí hodnotou. Když ho volající vynechá, sílu ztrojnásobí a silná kletba se vrací na tebe. Kolik argumentů smíš předat?",
                "The function has a second parameter with a default value. When the caller leaves it out, the power triples, and a strong curse returns to you. How many arguments may you pass?"),
          helpers="""
              function uder(sila, nasobek = 3) {
                  return sila * nasobek;
              }
          """)

    # Hydra: pole a řetězce
    spell("r5_hlavy", "hlavy", "ICE", """
        const kousnuti = [6, 8, 10];
        let damage = 0;
        for (let i = 0; i < 3; i++) { // [EDIT]
            damage += kousnuti[i];
        }
        const vudce = kousnuti[1]; // [EDIT] vede poslední hlava
    """, "damage", "dokud nevede hlava se silou 10, vrací se útok na tebe", "vudce < 10")
    spell("r5_jed", "jed", "EARTH", 'const dech = "sssss"; // [EDIT]', "dech.length * 5",
          "dech se stejným prvním a posledním písmenem se vrací na tebe", "dech[0] === dech[dech.length - 1]")
    spell("r5_utoky", "utoky", "LIGHTNING", """
        const udery = [7];
        udery.push(9); // [EDIT]
    """, "udery[0] + udery[1]", "dokud je první úder slabší než druhý, vrací se na tebe", "udery[0] < udery[1]")

    # Stín Dangling: sdílené hodnoty, undefined a null
    spell("r6_halda", "halda", "FIRE", """
        const puvodni = [7, 7, 9];
        const kopie = [...puvodni];
        const rany = puvodni; // [EDIT] originál má zůstat celý
        rany[0] = 5;
    """, "rany[0] + rany[1] + rany[2]", "dokud se s ranami změnil i originál, vrací se na tebe", "puvodni[0] !== 7", hint=HINTS["r6_halda_kopie"])
    spell("r6_presun", "presun", "LIGHTNING", """
        const uder = { sila: 25, zamek: 0 };
        const zamek = uder.zamek || 3; // [EDIT] trojka má platit, jen když zámek chybí
    """, "uder.sila", "dokud zámek není nula, vrací se úder na tebe", "zamek !== 0",
          hint=("Operátor || sáhne po náhradě i u nuly, protože nula se počítá jako nepravda. Který operátor bere náhradu jen za null a undefined?",
                "The || operator takes the fallback for zero too, because zero counts as false. Which operator uses the fallback only for null and undefined?"))
    spell("r6_stin", "stin", "ARCANE", """
        const rana = { sila: 18 };
        const zamek = { sila: 0 };
        const p = rana; // [EDIT] má ukazovat na zámek
        p.sila = 18;
    """, "rana.sila", "dokud je v zámku nula, vrací se rána na tebe", "zamek.sila === 0")

    # Rytíř Dědičnosti: objekty a třídy
    spell("r7_dedictvi", "dedictvi", "FIRE", "const rytir = new Dedic();", "rytir.rana()",
          "dokud dědic přeroste předka (6) víc než dvakrát, vrací se na tebe", "rytir.rana() > 12", helpers="""
              class Predek {
                  rana() { return 6; }
              }

              class Dedic extends Predek {
                  rana() {
                      return super.rana() * 3; // [EDIT]
                  }
              }
          """)
    spell("r7_pancir", "pancir", "EARTH", "const p = new Pancir(9, false); // [EDIT]", "p.platy * 2",
          "dokud je pancíř pevný, vrací se náraz na tebe", "p.pevny", helpers="""
              class Pancir {
                  pevny = true;

                  constructor(platy, pevny) {
                      this.platy = platy;
                      pevny = pevny; // [EDIT] má změnit pancíř, ne parametr
                  }
              }
          """)
    spell("r7_uder", "uder", "LIGHTNING", "const u = new Kopi();", "u.sila()",
          "dokud zbraň neposlechne, vrací se úder na tebe", "!u.poslusny()", helpers="""
              class Utok {
                  sila() { return 20; }
                  poslusny() { return false; }
              }

              class Kopi extends Utok {
                  poslusna() { return true; } // [EDIT] má přepsat metodu předka
              }
          """)

    # Generický Mág: funkce jako hodnoty
    spell("r8_lambda", "pujcka", "LIGHTNING", """
        let nasobek = 4;
        const uder = (x) => x * nasobek;
        nasobek = 5; // [EDIT]
    """, "uder(4)", "dokud lambda násobí víc než čtyřmi, vrací se úder na tebe", "uder(1) > 4")
    spell("r8_mapa", "mapa", "FIRE", """
        const runy = [9, 12];
        runy.sort((a, b) => a - b); // [EDIT] první má být nejsilnější
    """, "runy.reduce((soucet, runa) => soucet + runa, 0)", "dokud nevede runa se silou 12, vrací se kouzlo na tebe", "runy[0] !== 12",
          hint=("Funkce v sort říká, kdo má jít první: záporný výsledek znamená, že první zůstane a. Teď se řadí od nejslabší runy. Jak se musí odečítat, aby vedla ta nejsilnější?",
                "The function in sort says who goes first: a negative result keeps a in front. Right now the weakest rune comes first. How must you subtract so that the strongest leads?"))
    spell("r8_sablona", "sablona", "ARCANE", """
        const zdvoj = (sila) => sila * 2;
        const [damage] = [9.5].map(zdvoj); // [EDIT]
        const silne = [4, 9.5].filter((sila) => sila > 10); // [EDIT] má najít aspoň jednu
    """, "damage", "dokud filtr nic nenajde, vrací se kouzlo na tebe", "silne.length === 0",
          hint=("filter nechá jen prvky, pro které funkce vrátí true. Teď neprojde žádný. Dosaď obě čísla do podmínky a zjisti, proč.",
                "filter keeps only the elements for which the function returns true. Right now none passes. Put both numbers into the condition and find out why."))

    # Undefined Behavior: chyby
    spell("r9_nahoda", "nahoda", "ARCANE", """
        const sila = zdroj(14); // [EDIT]
        let klic = 0;
        try {
            klic = zdroj(-14); // [EDIT]
        } catch (chyba) {
            klic = 0; // chyba se tiše ztratí
        }
    """, "sila", "dokud je klíč prázdný, vrací se rána na tebe", "klic === 0", helpers="""
              function zdroj(x) {
                  if (x < 0) throw new Error("záporná síla");
                  return x * 2;
              }
          """)
    spell("r9_preteceni", "preteceni", "LIGHTNING", """
        const rany = [5, 6, 7];
        let nejvic = 0;
        for (let i = 0; i < 2; i++) { // [EDIT] má projít všechny rány
            nejvic = Math.max(nejvic, rany[i]);
        }
    """, "rany[2] * 3", "dokud se nenašla nejsilnější rána, vrací se na tebe", "nejvic !== 7",
          hint=("Pojistka hledá nejsilnější ránu, ale cyklus skončí dřív, než projde celé pole. Pozor, za koncem pole je undefined a s ním vyjde jen NaN.",
                "The safeguard looks for the strongest blow, but the loop stops before it has visited the whole array. Careful, past the end there is undefined, and that only gives NaN."))
    spell("r9_vyjimka", "vyjimka", "FIRE", """
        const damage = utok(9); // [EDIT]
        let zamek = true;
        try {
            utok(9); // [EDIT] pokusný útok má selhat
        } catch (chyba) {
            zamek = false;
        }
    """, "damage", "dokud je zamčeno, vrací se útok na tebe", "zamek", helpers="""
              function utok(x) {
                  if (x > 10) throw new Error("příliš silné");
                  return x * 3;
              }
          """)
