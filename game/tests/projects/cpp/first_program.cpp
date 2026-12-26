#include <iostream>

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

int main() {
    int pocet = 0;
    std::cin >> pocet;
    int celkem = 0;
    for (int i = 1; i <= pocet; i++) {
        int kusy = 0;
        int za_kus = 0;
        std::cin >> kusy >> za_kus;
        int castka = konecna_cena(kusy, za_kus);
        std::cout << "Polozka " << i << ": " << castka << '\n';
        celkem += castka;
    }
    std::cout << "Celkem: " << celkem << '\n';
    return 0;
}
