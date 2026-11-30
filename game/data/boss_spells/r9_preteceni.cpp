// Undefined Behavior – Sáhnutí za okraj
Spell preteceni(Target& t) {
    int rany[3] = {5, 6, 7};
    Spell s;
    s.hit = true;
    s.damage = rany[2] * 3;   // [EDIT]
    s.element = Element::Lightning;
    s.target = t;
    return s;
}
