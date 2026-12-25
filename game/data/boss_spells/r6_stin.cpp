// Stín Dangling – Rána přes adresu
Spell stin(Target& t, Target& strazce) {
    int rana = 18;
    int* p = &rana;   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = *p;
    s.element = Element::Arcane;
    s.target = t;   // [EDIT]
    return s;
}
