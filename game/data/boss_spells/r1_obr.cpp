// Strážce Typů – Obr (síla je na samé hraně intu)
Spell obr(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    int obr = 2147483600;
    int rana = 25;              // [EDIT]
    s.damage = obr + rana - 2147483600;
    s.element = Element::Fire;
    s.target = t;               // [EDIT]
    return s;
}
