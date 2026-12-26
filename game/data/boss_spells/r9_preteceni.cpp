// Undefined Behavior – Sáhnutí za okraj
Spell preteceni(Target& t, Target& strazce) {
    Spell s;
    int rany[3] = {5, 6, 7};
    s.hit = true;
    s.damage = rany[2] * 3;   // [EDIT]
    int nejvic = 0;
    for (int i = 0; i < 2; i++) {   // [EDIT] má projít všechny rány
        if (rany[i] > nejvic) nejvic = rany[i];
    }
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud se nenašla nejsilnější rána, vrací se na tebe
    while (s.target.isBoss() && nejvic < 7) s.target = t;
    return s;
}
