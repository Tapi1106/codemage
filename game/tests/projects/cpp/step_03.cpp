int vydrzi(int zasoba, int spotreba, int dodavka) {
    int dny = 0;
    while (dny < 365 && zasoba + dodavka >= spotreba) {
        zasoba += dodavka - spotreba;
        dny++;
    }
    return dny;
}
