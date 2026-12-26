// Lavinový Golem – Otřesy
Spell otresy(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = 0;
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    for (int r = 0; r < 3; r++) {
        for (int k = 0; k < 3; k++) {   // [EDIT]
            s.damage += 3;
            // pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
            while (s.target.isBoss() && k == 2) s.target = t;
        }
    }
    return s;
}
