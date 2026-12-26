"""Kouzla bossů v Javě včetně Adiny zkoušky. Značky [EDIT] označují řádky, které stojí za úpravu.

Každé kouzlo drží cíl na hráči pojistka (while na konci), dokud je v programu chyba z látky oblasti.
"""
from boss_hints import HINTS
from kit import code


def fill(lang):
    lang.boss_spell("p_ada_cvicne", "cvicne", code("""
        Spell cvicne(Target t) {
            int sila = 10; // [EDIT]
            return new Spell(true, sila, Element.ARCANE, t);
        }
    """), ("Sniž sílu cvičné střely.", "Reduce the practice bolt's power."))

    def spell(key, entry, element, body, damage, note, lock, *, hint=None, hit="true", helpers=""):
        """lock je podmínka pojistky, note ji vysvětlí hráči."""
        statements = "".join(f"    {line}\n" for line in code(body).splitlines())
        source = (f"Spell {entry}(Target t, Target strazce) {{\n{statements}"
                  "    Target cil = t; // [EDIT]\n"
                  f"    Spell s = new Spell({hit}, {damage}, Element.{element}, cil);\n"
                  f"    // pojistka: {note}\n"
                  f"    while (s.target == strazce && {lock}) s.target = t;\n"
                  "    return s;\n}\n")
        if helpers:
            source += "\n" + code(helpers)
        lang.boss_spell(key, entry, source, hint or HINTS[key])

    spell("r1_tlak", "tlak", "EARTH", """
        int stit = 3; // [EDIT]
        int sila = 100 / stit; // [EDIT]
    """, "sila", "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "100 % stit != 0")
    spell("r1_naboj", "naboj", "FIRE", """
        int levy = 10; // [EDIT]
        int pravy = 12; // [EDIT]
        int sila = 240 / Math.max(1, levy) + 240 / Math.max(1, pravy);
    """, "sila", "dokud je náboj přetížený (víc než 40), vrací se na tebe", "sila > 40")
    spell("r1_presnost", "presnost", "LIGHTNING", """
        double vzdalenost = 7 / 2; // [EDIT] má to být 3.5
        boolean zasah = vzdalenost < 5; // [EDIT]
    """, "18", "dokud je vzdálenost změřená nepřesně, vrací se rána na tebe", "vzdalenost < 3.5", hit="zasah")
    spell("r1_obr", "obr", "FIRE", """
        int zaklad = 2147483600;
        int rana = 25; // [EDIT]
        int sila = zaklad + rana - zaklad;
        int rezerva = Integer.MAX_VALUE - zaklad - rana; // kolik zbývá do největšího intu
    """, "sila", "dokud má Obr rezervu větší než 10, vrací se na tebe", "rezerva > 10")

    spell("r2_kousnuti", "kousnuti", "EARTH", """
        double vzdalenost = 6.0;
        int zivoty = 40;
        boolean zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
        boolean daleko = vzdalenost < 5; // [EDIT] stojíš dál než 5 sáhů?
    """, "20", "dokud nejsi daleko, vrací se kousnutí na tebe", "!daleko", hit="zasah")
    spell("r2_obe_hlavy", "skok", "LIGHTNING", """
        boolean stit = false;
        boolean blizko = true;
        boolean zasah = !(stit && blizko); // [EDIT]
        boolean volno = !stit && !blizko; // [EDIT] má znamenat totéž co !(stit && blizko)
    """, "25", "dokud není volno, vrací se skok na tebe", "!volno", hit="zasah")
    spell("r2_vyti", "vyti", "ICE", """
        int mesic = 2; // 0 nov, 1 čtvrť, 2 úplněk
        int sila = switch (mesic) {
            case 0 -> 5;
            case 1 -> 10;
            case 2 -> 35; // [EDIT]
            default -> 5;
        };
        boolean klid = switch (mesic) {
            case 0, 1 -> true; // [EDIT]
            default -> false;
        };
    """, "sila", "dokud měsíc nepřinese klid, vrací se vytí na tebe", "!klid",
          hint=("switch vybere větev podle hodnoty měsíce a jedna větev smí mít víc hodnot. Úplněk ve druhém switchi vlastní větev nemá, takže spadne do default.",
                "switch picks a branch by the moon's value, and one branch may list several values. The full moon has no branch of its own in the second switch, so it falls into default."))

    spell("r3_lavina", "lavina", "EARTH", """
        int sila = 0;
        for (int i = 0; i <= 4; i++) { // [EDIT] čtyři balvany po šesti
            sila += 6;
        }
    """, "sila", "balvan navíc strhne lavinu zpátky na tebe", "sila > 24")
    lang.boss_spell("r3_otresy", "otresy", code("""
        Spell otresy(Target t, Target strazce) {
            Target cil = t; // [EDIT]
            Spell s = new Spell(true, 0, Element.LIGHTNING, cil);
            for (int r = 0; r < 3; r++) {
                for (int k = 0; k < 3; k++) { // [EDIT]
                    s.damage += 3;
                    // pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
                    while (s.target == strazce && k == 2) s.target = t;
                }
            }
            return s;
        }
    """), HINTS["r3_otresy"])
    spell("r3_valouny", "valouny", "EARTH", """
        int sila = 0;
        int vyska = 10;
        while (vyska > 0) {
            sila += 4;
            vyska -= 2; // [EDIT]
        }
    """, "sila", "dokud valoun neskončí pod nulou, vrací se na tebe", "vyska >= 0")

    spell("r4_katalog", "katalog", "ARCANE", "int sila = svazky(6); // [EDIT]", "sila",
          "dokud je katalog silnější než 20, vrací se na tebe", "sila > 20", helpers="""
              int svazky(int police) {
                  if (police == 0) return 0;
                  return 4 + svazky(police - 1);
              }
          """)
    spell("r4_odkaz", "odkaz", "FIRE", "int sila = oslab(24);", "sila",
          "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20", helpers="""
              int oslab(int sila) {
                  int puvodni = sila;
                  sila = sila - 10;
                  return puvodni; // [EDIT]
              }
          """)
    spell("r4_pretizeni", "pretizeni", "LIGHTNING", "int sila = uder(10); // [EDIT]", "sila",
          "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20", helpers="""
              int uder(int sila) { return sila * 3; }
              int uder(double sila) { return 12; }
          """)

    spell("r5_hlavy", "hlavy", "ICE", """
        int[] kousnuti = {6, 8, 10};
        int sila = 0;
        for (int i = 0; i < 3; i++) { // [EDIT]
            sila += kousnuti[i];
        }
        int vudce = kousnuti[1]; // [EDIT] vede poslední hlava
    """, "sila", "dokud nevede hlava se silou 10, vrací se útok na tebe", "vudce < 10")
    spell("r5_jed", "jed", "EARTH", 'String dech = "sssss"; // [EDIT]', "dech.length() * 5",
          "dech se stejným prvním a posledním písmenem se vrací na tebe", "dech.charAt(0) == dech.charAt(dech.length() - 1)")
    spell("r5_utoky", "utoky", "LIGHTNING", """
        ArrayList<Integer> udery = new ArrayList<>();
        udery.add(7); // [EDIT]
        udery.add(9); // [EDIT]
    """, "udery.get(0) + udery.get(1)", "dokud je první úder slabší než druhý, vrací se na tebe", "udery.get(0) < udery.get(1)")

    spell("r6_halda", "halda", "FIRE", """
        int[] puvodni = {7, 7, 9};
        int[] kopie = puvodni.clone();
        int[] rany = puvodni; // [EDIT] originál má zůstat celý
        rany[0] = 5;
    """, "rany[0] + rany[1] + rany[2]", "dokud se s ranami změnil i originál, vrací se na tebe", "puvodni[0] != 7", hint=HINTS["r6_halda_kopie"])
    spell("r6_presun", "presun", "LIGHTNING", """
        String heslo = "úder";
        String opis = new String("úder");
        boolean stejnyObjekt = heslo == opis;
        boolean stejnyText = heslo.equals(opis);
        boolean odemceno = stejnyObjekt; // [EDIT] má rozhodovat obsah hesla
    """, "25", "dokud není odemčeno, vrací se úder na tebe", "!odemceno",
          hint=("Operátor == se u objektů ptá, jestli obě jména ukazují na tentýž objekt. Dva texty se stejnými písmeny přitom můžou být dva objekty. Které porovnání čte písmena?",
                "For objects, the == operator asks whether both names point to the very same object. Two texts with the same letters can still be two objects. Which comparison reads the letters?"))
    spell("r6_stin", "stin", "ARCANE", """
        int[] rana = {18};
        int[] zamek = {0};
        int[] odkaz = rana; // [EDIT] má ukazovat na zámek
        odkaz[0] = 18;
    """, "rana[0]", "dokud je v zámku nula, vrací se rána na tebe", "zamek[0] == 0")

    spell("r7_dedictvi", "dedictvi", "FIRE", "Predek rytir = new Dedic();", "rytir.rana()",
          "dokud dědic přeroste předka (6) víc než dvakrát, vrací se na tebe", "rytir.rana() > 12", helpers="""
              class Predek {
                  int rana() { return 6; }
              }

              class Dedic extends Predek {
                  @Override
                  int rana() {
                      return super.rana() * 3; // [EDIT]
                  }
              }
          """)
    spell("r7_pancir", "pancir", "EARTH", "Pancir p = new Pancir(9, false); // [EDIT]", "p.naraz()",
          "dokud je pancíř pevný, vrací se náraz na tebe", "p.jePevny()", helpers="""
              class Pancir {
                  private int platy;
                  private boolean pevny = true;

                  Pancir(int platy, boolean pevny) {
                      this.platy = platy;
                      pevny = pevny; // [EDIT] má změnit pancíř, ne parametr
                  }

                  int naraz() { return platy * 2; }
                  boolean jePevny() { return pevny; }
              }
          """)
    spell("r7_uder", "uder", "LIGHTNING", "Utok zbran = new Kopi();", "zbran.sila()",
          "dokud zbraň neposlechne, vrací se úder na tebe", "!zbran.poslusny()", helpers="""
              class Utok {
                  int sila() { return 20; }
                  boolean poslusny() { return false; }
              }

              class Kopi extends Utok {
                  boolean poslusna() { return true; } // [EDIT] má přepsat metodu předka
              }
          """)

    spell("r8_lambda", "lambda", "LIGHTNING", """
        int nasobek = 5; // [EDIT]
        Function<Integer, Integer> uder = x -> x * nasobek;
    """, "uder.apply(4)", "dokud lambda násobí víc než čtyřmi, vrací se úder na tebe", "uder.apply(1) > 4")
    spell("r8_mapa", "mapa", "FIRE", """
        List<Integer> runy = new ArrayList<>(List.of(9, 12));
        runy.sort(Comparator.naturalOrder()); // [EDIT] první má být nejsilnější
        int sila = runy.stream().mapToInt(x -> x).sum();
    """, "sila", "dokud nevede runa se silou 12, vrací se kouzlo na tebe", "runy.get(0) != 12")
    spell("r8_sablona", "sablona", "ARCANE", "double klic = predano(1) / 2; // [EDIT] má vyjít 0.5", "predano(19)",
          "dokud z klíče nic nezbylo, vrací se kouzlo na tebe", "klic == 0", helpers="<T> T predano(T sila) { return sila; }")

    spell("r9_nahoda", "nahoda", "ARCANE", """
        int sila = zdroj(14); // [EDIT]
        int klic = 0;
        try {
            klic = zdroj(-14); // [EDIT]
        } catch (IllegalArgumentException chyba) {
            klic = 0; // chyba se tiše ztratí
        }
    """, "sila", "dokud je klíč prázdný, vrací se rána na tebe", "klic == 0", helpers="""
              int zdroj(int x) {
                  if (x < 0) throw new IllegalArgumentException("záporná síla");
                  return x * 2;
              }
          """)
    spell("r9_preteceni", "preteceni", "LIGHTNING", """
        int[] rany = {5, 6, 7};
        int nejvic = 0;
        for (int i = 0; i < 2; i++) { // [EDIT] má projít všechny rány
            nejvic = Math.max(nejvic, rany[i]);
        }
    """, "rany[2] * 3", "dokud se nenašla nejsilnější rána, vrací se na tebe", "nejvic < 7")
    spell("r9_vyjimka", "vyjimka", "FIRE", """
        int sila = utok(9); // [EDIT]
        boolean zamek = true;
        try {
            utok(9); // [EDIT] pokusný útok má selhat
        } catch (IllegalArgumentException chyba) {
            zamek = false;
        }
    """, "sila", "dokud je zamčeno, vrací se útok na tebe", "zamek", helpers="""
              int utok(int x) {
                  if (x > 10) throw new IllegalArgumentException("příliš silné");
                  return x * 3;
              }
          """)
