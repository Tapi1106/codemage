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
