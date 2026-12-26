using System;

int pocet = int.Parse(Console.ReadLine());
int celkem = 0;
for (int i = 1; i <= pocet; i++) {
    int kusy = int.Parse(Console.ReadLine());
    int zaKus = int.Parse(Console.ReadLine());
    int castka = KonecnaCena(kusy, zaKus);
    Console.WriteLine("Polozka " + i + ": " + castka);
    celkem += castka;
}
Console.WriteLine("Celkem: " + celkem);

int Cena(int kusy, int zaKus) {
    return kusy * zaKus + 3;
}

int KonecnaCena(int kusy, int zaKus) {
    if (kusy <= 0) return 0;
    int castka = Cena(kusy, zaKus);
    if (castka >= 500) return castka * 80 / 100;
    if (castka >= 100) return castka * 90 / 100;
    return castka;
}
