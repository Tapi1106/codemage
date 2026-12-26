int cena(int kusy, int zaKus) {
    return kusy * zaKus + 3;
}

int konecnaCena(int kusy, int zaKus) {
    if (kusy <= 0) return 0;
    int castka = cena(kusy, zaKus);
    if (castka >= 500) return castka * 80 / 100;
    if (castka >= 100) return castka * 90 / 100;
    return castka;
}

void main() {
    int pocet = Integer.parseInt(IO.readln());
    int celkem = 0;
    for (int i = 1; i <= pocet; i++) {
        int kusy = Integer.parseInt(IO.readln());
        int zaKus = Integer.parseInt(IO.readln());
        int castka = konecnaCena(kusy, zaKus);
        IO.println("Polozka " + i + ": " + castka);
        celkem += castka;
    }
    IO.println("Celkem: " + celkem);
}
