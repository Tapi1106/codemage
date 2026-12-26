int konecna_cena(int kusy, int za_kus) {
    if (kusy <= 0) return 0;
    int castka = kusy * za_kus + 3;
    if (castka >= 500) return castka * 80 / 100;
    if (castka >= 100) return castka * 90 / 100;
    return castka;
}
