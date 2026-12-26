// Dvouhlavý Vlk – levá hlava: Kousnutí
Spell kousnuti(Target& t, Target& strazce) {
    Spell s;
    double vzdalenost = 6.0;
    int zivoty = 40;
    s.hit = vzdalenost < 4 || zivoty < 50;   // [EDIT]
    bool daleko = vzdalenost < 5;            // [EDIT] stojíš dál než 5 sáhů?
    s.damage = 20;
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    // pojistka: dokud nejsi daleko, vrací se kousnutí na tebe
    while (s.target.isBoss() && !daleko) s.target = t;
    return s;
}
