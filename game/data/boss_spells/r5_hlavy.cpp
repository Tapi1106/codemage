// Hydra – Útok všech hlav
Spell hlavy(Target& t) {
    int kousnuti[3] = {6, 8, 10};
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i < 3; i++) {   // [EDIT]
        s.damage += kousnuti[i];
    }
    s.element = Element::Ice;
    s.target = t;
    return s;
}
