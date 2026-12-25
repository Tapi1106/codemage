// Hydra – Útok všech hlav
Spell hlavy(Target& t, Target& strazce) {
    int kousnuti[3] = {6, 8, 10};
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i < 3; i++) {   // [EDIT]
        s.damage += kousnuti[i];
    }
    s.element = Element::Ice;
    s.target = t;   // [EDIT]
    return s;
}
