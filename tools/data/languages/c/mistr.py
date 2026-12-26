"""Osm mistrovských úloh se stejnými vstupy jako v Pythonu."""
from c._ulohy import funkce
from kit import code, load

STDLIB = "#include <stdlib.h>\n"


def vyzva(c, id, podpis, telo, uvod="", starter=None, zadani=None):
    original = next(row for row in load("languages/python/master.json")["challenges"] if row["id"] == id)
    if starter is None:
        starter = "return 0;"
    if zadani is None:
        zadani = (original["story"]["cs"], original["story"]["en"])
    c.challenge(id, original["entry"], zadani,
                funkce(podpis, starter, uvod), funkce(podpis, telo, uvod), original["samples"])


MRIZKA = STDLIB + "#include <string.h>\n\n" + code("""
    static int zapln(char **mapa, int vyska, int sirka, char volna,
                     int zacatek, int *cekaji, int *vzdalenost) {
        const int dr[] = {1, -1, 0, 0};
        const int ds[] = {0, 0, 1, -1};
        int cela = vyska * sirka;
        int n = 1;
        cekaji[0] = zacatek;
        vzdalenost[zacatek] = 0;
        for (int i = 0; i < n; i++) {
            int klic = cekaji[i];
            for (int smer = 0; smer < 4; smer++) {
                int r = klic / sirka + dr[smer];
                int s = klic % sirka + ds[smer];
                if (r < 0 || r >= vyska || s < 0 || s >= sirka) continue;
                int vedle = r * sirka + s;
                if (vzdalenost[vedle] >= 0 || mapa[r][s] != volna) continue;
                vzdalenost[vedle] = vzdalenost[klic] + 1;
                cekaji[n++] = vedle;
            }
        }
        return vzdalenost[cela - 1];
    }
""") + "\n"

PRIPRAVA = """
    if (vyska == 0) return 0;
    int sirka = strlen(mapa[0]);
    if (sirka == 0) return 0;
    int cela = vyska * sirka;
    int *cekaji = malloc(cela * sizeof(int));
    int *vzdalenost = malloc(cela * sizeof(int));
    if (cekaji == NULL || vzdalenost == NULL) {
        free(cekaji);
        free(vzdalenost);
        return -1;
    }
    for (int i = 0; i < cela; i++) vzdalenost[i] = -1;
"""


def fill(c):
    vyzva(c, "m_primes", "int prvocisla(int a, int b)", """
        int pocet = 0;
        for (long long n = a < 2 ? 2 : a; n <= b; n++) {
            int prvni = 1;
            for (long long d = 2; d * d <= n; d++) {
                if (n % d == 0) {
                    prvni = 0;
                    break;
                }
            }
            pocet += prvni;
        }
        return pocet;
    """)
    vyzva(c, "m_run", "int usek(const int *cisla, int n)", """
        int nejdelsi = 0;
        int delka = 0;
        for (int i = 0; i < n; i++) {
            if (i > 0 && cisla[i] > cisla[i - 1]) delka++;
            else delka = 1;
            if (delka > nejdelsi) nejdelsi = delka;
        }
        return nejdelsi;
    """, zadani=("Vrať délku nejdelšího souvislého úseku, ve kterém je každé číslo větší než předchozí. Prázdné pole má délku úseku 0.",
                 "Return the length of the longest contiguous run in which each number is greater than the previous one. An empty array has a run length of 0."))
    vyzva(c, "m_brackets", "bool zavorky(const char *text)", """
        char *zasobnik = malloc(strlen(text) + 1);
        if (zasobnik == NULL) return false;
        int n = 0;
        bool dobre = true;
        for (int i = 0; text[i] != '\\0'; i++) {
            char znak = text[i];
            char par = '\\0';
            switch (znak) {
                case ')': par = '('; break;
                case ']': par = '['; break;
                case '}': par = '{'; break;
                default: zasobnik[n++] = znak; break;
            }
            if (par != '\\0' && (n == 0 || zasobnik[--n] != par)) {
                dobre = false;
                break;
            }
        }
        free(zasobnik);
        return dobre && n == 0;
    """, STDLIB + "#include <stdbool.h>\n#include <string.h>\n\n", starter="return false;")
    vyzva(c, "m_pairs", "int dvojice(const int *cisla, int n, int soucet)", """
        int pocet = 0;
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                if ((long long)cisla[i] + cisla[j] == soucet) pocet++;
            }
        }
        return pocet;
    """)
    vyzva(c, "m_islands", "int ostrovy(char **mapa, int vyska)", PRIPRAVA + """
        int pocet = 0;
        for (int i = 0; i < cela; i++) {
            if (mapa[i / sirka][i % sirka] == '1' && vzdalenost[i] < 0) {
                zapln(mapa, vyska, sirka, '1', i, cekaji, vzdalenost);
                pocet++;
            }
        }
        free(vzdalenost);
        free(cekaji);
        return pocet;
    """, MRIZKA)
    vyzva(c, "m_maze", "int cesta(char **mapa, int vyska)", """
        if (vyska == 0 || mapa[0][0] != '.') return -1;
    """ + PRIPRAVA + """
        int delka = zapln(mapa, vyska, sirka, '.', 0, cekaji, vzdalenost);
        free(vzdalenost);
        free(cekaji);
        return delka;
    """, MRIZKA, starter="return -1;",
        zadani=("Najdi nejkratší cestu z levého horního do pravého dolního rohu obdélníkové mapy. Vrať počet kroků mezi políčky. Pohybuj se vodorovně nebo svisle a vstupuj jen na políčka '.'. Pokud cesta neexistuje, vrať −1.",
                "Find the shortest path from the top left to the bottom right of the rectangular map. Return the number of moves between cells. Move horizontally or vertically, using only '.' cells. Return −1 if there is no path."))
    vyzva(c, "m_knapsack", "int batoh(const int *vahy, int n, const int *hodnoty, int m, int kapacita)", """
        if (n != m || kapacita < 0) return -1;
        int *nej = calloc(kapacita + 1, sizeof(int));
        if (nej == NULL) return -1;
        for (int i = 0; i < n; i++) {
            for (int k = kapacita; k >= vahy[i]; k--) {
                int nove = nej[k - vahy[i]] + hodnoty[i];
                if (nove > nej[k]) nej[k] = nove;
            }
        }
        int vysledek = nej[kapacita];
        free(nej);
        return vysledek;
    """, STDLIB,
        zadani=("Každý předmět má hmotnost a hodnotu na stejném indexu ve dvou polích. Vyber každý předmět nejvýš jednou. Vrať nejvyšší součet hodnot, kterého lze dosáhnout bez překročení celkové kapacity batohu. Prázdný batoh má hodnotu 0.",
                "An item's weight and value occupy the same index in the two arrays. Choose each item at most once. Return the greatest total value within the knapsack's weight capacity. An empty knapsack has value 0."))
    vyzva(c, "m_lis", "int podposloupnost(const int *cisla, int n)", """
        if (n == 0) return 0;
        int *delky = malloc(n * sizeof(int));
        if (delky == NULL) return -1;
        int nej = 0;
        for (int i = 0; i < n; i++) {
            int delka = 1;
            for (int j = 0; j < i; j++) {
                if (cisla[j] < cisla[i] && delky[j] + 1 > delka) delka = delky[j] + 1;
            }
            delky[i] = delka;
            if (delka > nej) nej = delka;
        }
        free(delky);
        return nej;
    """, STDLIB)
