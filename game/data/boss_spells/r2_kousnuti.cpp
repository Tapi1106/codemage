// Dvouhlavý Vlk – levá hlava: Kousnutí
Spell kousnuti(Target& t, Target& strazce) {
    Spell s;
    double vzdalenost = 6.0;
    int zivoty = 40;
    s.hit = vzdalenost < 4 || zivoty < 50;   // [EDIT]
    s.damage = 20;
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    return s;
}
