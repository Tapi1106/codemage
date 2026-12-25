// Lavinový Golem – Otřesy
Spell otresy(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 0;
    for (int r = 0; r < 3; r++) {
        for (int k = 0; k < 3; k++) {   // [EDIT]
            s.damage += 3;
        }
    }
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    return s;
}
