#include <iostream>
#include <string>
#include <vector>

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

int main() {
    // Pozice zbo?? je spole?n? index ve v?ech t?ech vektorech.
    std::vector<std::string> nazvy;
    std::vector<int> zasoby;
    std::vector<int> ceny;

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
            int i = 0;
            while (i < nazvy.size() && nazvy[i] != nazev) i++;
            if (i == nazvy.size()) {
                nazvy.push_back(nazev);
                zasoby.push_back(kusy);
                ceny.push_back(cena);
            } else {
                zasoby[i] += kusy;
                ceny[i] = cena;
            }
            std::cout << "Pridano: " << nazev << ", " << zasoby[i] << " ks\n";
        } else if (prikaz == "odeber") {
            std::string nazev;
            int kusy = 0;
            std::cin >> nazev >> kusy;
            int i = 0;
            while (i < nazvy.size() && nazvy[i] != nazev) i++;
            if (i == nazvy.size()) {
                std::cout << "Neznam: " << nazev << '\n';
            } else if (zasoby[i] < kusy) {
                std::cout << "Nedostatek: " << nazev << ", zbyva " << zasoby[i] << " ks\n";
            } else {
                zasoby[i] -= kusy;
                std::cout << "Odebrano: " << nazev << ", " << kusy << " ks\n";
            }
        } else if (prikaz == "vypis") {
            if (nazvy.empty()) std::cout << "Sklad je prazdny.\n";
            for (int i = 0; i < nazvy.size(); i++) {
                std::cout << nazvy[i] << ": " << zasoby[i] << " ks po " << ceny[i] << '\n';
            }
        } else {
            std::cout << "Neznamy prikaz: " << prikaz << '\n';
        }
    }
}
