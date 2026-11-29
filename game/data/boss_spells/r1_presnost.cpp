// Strážce Typů – Přesná rána
Spell presnost(Target& t) {
    Spell s;
    double vzdalenost = 3.5;
    s.hit = vzdalenost < 5;     // [EDIT]
    s.damage = 18;
    s.element = Element::Lightning;
    s.target = t;
    return s;
}
