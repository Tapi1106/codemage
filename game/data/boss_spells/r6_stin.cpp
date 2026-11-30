// Stín Dangling – Rána přes adresu
Spell stin(Target& t) {
    int rana = 18;
    int* p = &rana;   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = *p;
    s.element = Element::Arcane;
    s.target = t;
    return s;
}
