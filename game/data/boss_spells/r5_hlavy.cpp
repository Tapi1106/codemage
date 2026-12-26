// Hydra – Útok všech hlav
Spell hlavy(Target& t, Target& strazce) {
    Spell s;
    int kousnuti[3] = {6, 8, 10};
    s.hit = true;
    s.damage = 0;
    for (int i = 0; i < 3; i++) {   // [EDIT]
        s.damage += kousnuti[i];
    }
    int vudce = kousnuti[1];        // [EDIT] vede poslední hlava
    s.element = Element::Ice;
    s.target = t;   // [EDIT]
    // pojistka: dokud nevede hlava se silou 10, vrací se útok na tebe
    while (s.target.isBoss() && vudce < 10) s.target = t;
    return s;
}
