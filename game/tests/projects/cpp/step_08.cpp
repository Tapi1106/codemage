#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

struct Zbozi {
    std::string nazev;
    int kusy;
    int cena;
    int minimum;
};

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

int vydrzi(int zasoba, int spotreba, int dodavka) {
    int dny = 0;
    while (dny < 365 && zasoba + dodavka >= spotreba) {
        zasoba += dodavka - spotreba;
        dny++;
    }
    return dny;
}

int najdi(const std::vector<Zbozi>& sklad, const std::string& nazev) {
    for (int i = 0; i < sklad.size(); ++i) {
        if (sklad[i].nazev == nazev) return i;
    }
    return -1;
}

void vypis(const Zbozi& z) {
    std::cout << z.nazev << ": " << z.kusy << " ks po " << z.cena << '\n';
}

int main() {
    std::vector<Zbozi> sklad;
    while (true) {
        std::string prikaz;
        std::cin >> prikaz;
        if (prikaz.empty()) return 0;
        if (prikaz == "konec") {
            std::cout << "Konec.\n";
            return 0;
        }
        if (prikaz == "pridej") {
            std::string nazev;
            int kusy = 0;
            int cena = 0;
            std::cin >> nazev >> kusy >> cena;
            int i = najdi(sklad, nazev);
            if (i < 0) {
                i = sklad.size();
                Zbozi nove{nazev, kusy, cena, 0};
                sklad.push_back(nove);
            } else {
                sklad[i].kusy += kusy;
                sklad[i].cena = cena;
            }
            std::cout << "Pridano: " << nazev << ", " << sklad[i].kusy << " ks\n";
        } else if (prikaz == "odeber" || prikaz == "minimum" || prikaz == "vydrzi") {
            std::string nazev;
            int kusy = 0;
            std::cin >> nazev >> kusy;
            int i = najdi(sklad, nazev);
            if (i < 0) {
                std::cout << "Neznam: " << nazev << '\n';
            } else if (prikaz == "minimum") {
                sklad[i].minimum = kusy;
                std::cout << "Hlidam: " << nazev << ", minimum " << kusy << " ks\n";
            } else if (prikaz == "vydrzi") {
                std::cout << nazev << " vydrzi " << vydrzi(sklad[i].kusy, kusy, 0) << " dni\n";
            } else if (sklad[i].kusy < kusy) {
                std::cout << "Nedostatek: " << nazev << ", zbyva " << sklad[i].kusy << " ks\n";
            } else {
                sklad[i].kusy -= kusy;
                std::cout << "Odebrano: " << nazev << ", " << kusy << " ks\n";
            }
        } else if (prikaz == "vypis") {
            if (sklad.empty()) std::cout << "Sklad je prazdny.\n";
            for (int i = 0; i < sklad.size(); ++i) vypis(sklad[i]);
        } else if (prikaz == "hodnota") {
            int hodnota = 0;
            for (int i = 0; i < sklad.size(); ++i) hodnota += sklad[i].kusy * sklad[i].cena;
            std::cout << "Hodnota skladu: " << hodnota << '\n';
        } else if (prikaz == "dokup") {
            bool chybi = false;
            for (int i = 0; i < sklad.size(); ++i) {
                const Zbozi& z = sklad[i];
                if (z.kusy < z.minimum) {
                    chybi = true;
                    std::cout << z.nazev << ": chybi " << z.minimum - z.kusy << " ks\n";
                }
            }
            if (!chybi) std::cout << "Neni co dokoupit.\n";
        } else if (prikaz == "serad") {
            std::string podle;
            std::cin >> podle;
            if (podle == "nazev") {
                std::stable_sort(sklad.begin(), sklad.end(), [](const Zbozi& a, const Zbozi& b) {
                    return a.nazev < b.nazev;
                });
            } else if (podle == "kusy") {
                std::stable_sort(sklad.begin(), sklad.end(), [](const Zbozi& a, const Zbozi& b) {
                    return a.kusy > b.kusy;
                });
            } else if (podle == "cena") {
                std::stable_sort(sklad.begin(), sklad.end(), [](const Zbozi& a, const Zbozi& b) {
                    return a.cena > b.cena;
                });
            } else {
                std::cout << "Chyba: neznam razeni " << podle << '\n';
                continue;
            }
            std::cout << "Serazeno: " << podle << '\n';
        } else if (prikaz == "hledej") {
            std::string text;
            std::cin >> text;
            bool nalezeno = false;
            for (int i = 0; i < sklad.size(); ++i) {
                if (sklad[i].nazev.find(text) != std::string::npos) {
                    vypis(sklad[i]);
                    nalezeno = true;
                }
            }
            if (!nalezeno) std::cout << "Nic nenalezeno.\n";
        } else {
            std::cout << "Neznamy prikaz: " << prikaz << '\n';
        }
    }
}
