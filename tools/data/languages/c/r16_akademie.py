"""Akademie: násobné příznaky, výběr a skládání polí bitů."""
from kit import code
from c._ulohy import funkce, pole, pripady


def fill(c):
    c.predict("r16_q01", "student", ("Tři mřížky v jedné pečeti", "Three gates in one seal"),
        ("Studentka označí každou otevřenou mřížku jedním bitem. Zápis 1u vytvoří hodnotu 1 typu unsigned int a 1u << 2 ji posune o dvě místa doleva. Operátor | nastaví bity z obou hodnot a & ponechá bity nastavené v obou hodnotách. Co se vytiskne?",
         "The student marks each open gate with one bit. The literal 1u is an unsigned int with value 1, and 1u << 2 shifts it two places to the left. The | operator sets bits present in either value, and & keeps bits set in both. What is printed?"),
        code(r"""
            #include <stdio.h>
            int main(void) {
                unsigned pecet = (1u << 1) | (1u << 3);
                printf("%u\n", pecet & (1u << 3));
                return 0;
            }
        """), "8", hints=[("Po posunech mají bity váhy 1, 2, 4, 8 a tak dál.", "After shifting, the bit weights are 1, 2, 4, 8 and so on.")])

    podpis = "unsigned zhasni(unsigned maska, int i)"
    c.fix("r16_q02", "examiner", ("Zhasni jedinou lampu", "Put out just one lamp"),
        ("Zkoušející chce zhasnout lampu i (0 až 7). Vrať masku s tímto bitem nastaveným na 0 a ostatními beze změny. Operátor ~ převrátí všechny bity masky. Současný přepínač umí lampu i rozsvítit.",
         "The examiner wants lamp i (0 to 7) extinguished. Return the mask with that bit cleared and all others preserved. The ~ operator inverts all bits of a mask. The current toggle can turn a lamp on."),
        "zhasni", funkce(podpis, "return maska ^ (1u << i);"), funkce(podpis, "return maska & ~(1u << i);"),
        pripady(([11, 1], 9), ([8, 1], 8), ([0, 7], 0), ([255, 7], 127)),
        hints=[("Zhasnutá lampa musí po příkazu zůstat zhasnutá.", "A lamp that is already dark must stay dark.")])

    podpis = "int pristup(unsigned prukaz, unsigned nutne)"
    c.modify("r16_q03", "lecturer", ("Vstup do všech studoven", "Access to every study room"),
        ("Staré pravidlo přijímalo průkaz, když měl aspoň jeden požadovaný bit. Nově musí mít všechny požadované bity. Nadbytečné jsou dovolené. Pokud se nepožaduje žádný, přijmi každý průkaz. Vrať 1 při přijetí, jinak 0.",
         "The old rule accepted a pass with at least one required bit. Now it must have all required bits. Extra bits are allowed. If no bits are required, accept any pass. Return 1 for acceptance and 0 otherwise."),
        "pristup", funkce(podpis, "return (prukaz & nutne) != 0;"), funkce(podpis, "return (prukaz & nutne) == nutne;"),
        pripady(([3, 10], 0), ([11, 10], 1), ([0, 0], 1), ([0, 128], 0)),
        hints=[("Co by mělo zbýt po výběru požadovaných bitů?", "What should remain after selecting the required bits?")])

    podpis = "unsigned hodnost(unsigned pecet)"
    c.blanks("r16_q04", "examiner", ("Hodnost pod povrchem", "Rank beneath the surface"),
        ("U pečeti je hodnost uložená v bitech 3 až 5, počítáno od bitu 0. Doplň dva údaje tak, aby funkce vrátila hodnost 0 až 7 bez okolních příznaků. >> posouvá doprava.",
         "A seal stores its rank in bits 3 to 5, counted from bit 0. Fill in the two values so the function returns a rank from 0 to 7 without neighbouring flags. >> shifts right."),
        "hodnost", funkce(podpis, "return (pecet >> ____) & ____;"),
        funkce(podpis, "return (pecet >> 3) & 7u;"),
        pripady(([48], 6), ([135], 0), ([255], 7), ([8], 1)),
        hints=[("Přesuň hodnost k pravému okraji a zakryj zbytek.", "Move the rank to the right edge and mask off the rest.")])

    podpis = "int odznaky(const unsigned *svitky, int n, unsigned povinne)"
    c.write("r16_q05", "student", ("Společné odznaky sbírky", "Shared badges in the collection"),
        ("Studentka chce na obal sbírky přenést jen ty povinné odznaky, které má každý svitek. Funkce dostane masky svitků a masku povinne. Vrať masku společných povinných odznaků. Bez svitků vrať 0.",
         "The student wants to put only the required badges found on every scroll on the cover. The function receives the scroll masks and the required mask povinne. Return the mask of shared required badges. If there are no scrolls, return 0."),
        "odznaky", funkce(podpis, "(void)svitky;\n(void)n;\n(void)povinne;\nreturn 0;"),
        funkce(podpis, """
            if (n == 0) return 0;
            unsigned spolecne = povinne;
            for (int i = 0; i < n; i++) {
                spolecne &= svitky[i];
            }
            return (int)spolecne;
        """), pripady(([[7, 3, 11], 3, 6], 2), ([[7, 13], 2, 15], 5),
            ([[], 0, 15], 0), ([[7, 15], 2, 0], 0), ([[2, 4], 2, 7], 0), ([[13], 1, 7], 5)),
        hints=[("Začni povinnými odznaky. Po každém svitku vyřaď ty, které na něm chybějí.",
                "Start with the required badges. After each scroll, discard any badges it lacks.")])

    podpis = "unsigned vloz(unsigned zapis, unsigned hodnota, int posun)"
    c.write("r16_q06", "lecturer", ("Přepiš dva bity", "Rewrite two bits"),
        ("Dvoubitový údaj v zápisu začíná na pozici posun (0 až 6). Vrať zápis s tímto údajem nahrazeným hodnotou 0 až 3. Ostatní bity zachovej, i když původní údaj měl víc jedniček než nový.",
         "A two-bit field begins at position posun (0 to 6) in a record. Return the record with this field replaced by a value from 0 to 3. Preserve the other bits even when the previous field had more set bits."),
        "vloz", funkce(podpis, "(void)hodnota;\n(void)posun;\nreturn zapis;"),
        funkce(podpis, "unsigned maska = 3u << posun;\nreturn (zapis & ~maska) | (hodnota << posun);"),
        pripady(([255, 0, 2], 243), ([0, 2, 5], 64), ([5, 2, 0], 6), ([0, 3, 6], 192)),
        hints=[("Nejprve vyčisti jen místo vyhrazené novému údaji.", "First clear only the space reserved for the new field.")])

    podpis = "unsigned rozhlas(const unsigned *peceti, int n, unsigned vstup)"
    c.write("r16_boss", "dean", ("Zkouška: akademický rozhlas", "Trial: the academy broadcast"),
        ("Každá pečeť má v dolních čtyřech bitech potřebná oprávnění a v následujících čtyřech kanály, na které smí vysílat. Vyber pečeti, pro které vstup obsahuje všechna potřebná oprávnění. Vrať společnou masku jejich kanálů v dolních čtyřech bitech. Kanál stačí povolit jednou. Není-li žádný povolený, vrať 0.",
         "Each seal stores required permissions in its low four bits and broadcast channels in the next four. Select seals whose required permissions are all present in vstup. Return the union of their channels in the low four bits. A channel need only be permitted once. Return 0 if no channels are allowed."),
        "rozhlas", funkce(podpis, "(void)peceti;\n(void)n;\n(void)vstup;\nreturn 0;"),
        funkce(podpis, """
            unsigned kanaly = 0;
            for (int i = 0; i < n; i++) {
                unsigned nutne = peceti[i] & 15u;
                if ((vstup & nutne) == nutne) {
                    kanaly |= (peceti[i] >> 4) & 15u;
                }
            }
            return kanaly;
        """), pripady(([[33, 66, 131], 3, 1], 2), ([[48, 34, 66], 3, 2], 7),
            ([[], 0, 15], 0), ([[16, 33], 2, 0], 1), ([[257, 129], 2, 1], 8)),
        hints=[("Každou pečeť čti jako dvě samostatné masky.", "Read each seal as two separate masks."),
               ("Kanály z různých pečetí se spojí, duplicitní kanál se nezapočítá dvakrát.", "Merge channels from different seals without counting duplicates twice.")])

    pole(c, 16, ("Vrať 1, pokud je nastaven bit 0, jinak 0.", "Return 1 if bit 0 is set, otherwise 0."),
        "int prvni_bit(unsigned x)", "return (x & 2u) != 0;", "return (x & 1u) != 0;",
        pripady(([7], 1), ([2], 0), ([1], 1)))
    pole(c, 16, ("Nastav bit i (0 až 7), další bity zachovej.", "Set bit i (0 to 7) and preserve the other bits."),
        "unsigned rozsvit(unsigned x, int i)", "return x ^ (1u << i);", "return x | (1u << i);",
        pripady(([8, 3], 8), ([2, 0], 3), ([0, 7], 128)))
    pole(c, 16, ("Přečti dva nejnižší bity čísla.", "Read the two lowest bits of the number."),
        "unsigned dva_bity(unsigned x)", "return x & 2u;", "return x & 3u;",
        pripady(([7], 3), ([8], 0), ([1], 1)))
    pole(c, 16, ("Přečti jediný bit na pozici i (0 až 7) jako 0 nebo 1.",
                 "Read the single bit at position i (0 to 7) as 0 or 1."),
        "unsigned bit(unsigned x, int i)", "return x >> i;", "return (x >> i) & 1u;",
        pripady(([12, 2], 1), ([8, 2], 0), ([128, 7], 1)))
    pole(c, 16, ("Vrať masku bitů nastavených právě v jednom ze dvou vstupů.",
                 "Return a mask of the bits set in exactly one of the inputs."),
        "unsigned ruzne(unsigned a, unsigned b)", "return a | b;", "return a ^ b;",
        pripady(([3, 6], 5), ([4, 4], 0), ([0, 8], 8)))
