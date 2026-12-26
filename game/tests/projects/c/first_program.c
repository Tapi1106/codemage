#include <stdio.h>

int cena(int kusy, int za_kus) {
    return kusy * za_kus + 3;
}

int konecna_cena(int kusy, int za_kus) {
    if (kusy <= 0) return 0;
    int castka = cena(kusy, za_kus);
    if (castka >= 500) return castka * 80 / 100;
    if (castka >= 100) return castka * 90 / 100;
    return castka;
}

int main(void) {
    int pocet;
    if (scanf("%d", &pocet) != 1) return 1;
    int celkem = 0;
    for (int i = 1; i <= pocet; i++) {
        int kusy, za_kus;
        if (scanf("%d%d", &kusy, &za_kus) != 2) return 1;
        int castka = konecna_cena(kusy, za_kus);
        printf("Polozka %d: %d\n", i, castka);
        celkem += castka;
    }
    printf("Celkem: %d\n", celkem);
    return 0;
}
