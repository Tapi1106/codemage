// Dvouhlavý Vlk – pravá hlava: Vytí za úplňku
Spell vyti(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    int mesic = 2;   // 0 nov, 1 čtvrť, 2 úplněk
    switch (mesic) {
        case 0: s.damage = 5; break;
        case 1: s.damage = 10; break;
        case 2: s.damage = 30;   // [EDIT]
        default: s.damage += 5;
    }
    s.element = Element::Ice;
    s.target = t;   // [EDIT]
    return s;
}
