// Strážce Typů – Obr (síla je na samé hraně intu)
Spell obr(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    int obr = 2147483600;
    int rana = 25;              // [EDIT]
    s.damage = obr + rana - 2147483600;
    int rezerva = 2147483647 - obr - rana;   // kolik zbývá do největšího intu
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    // pojistka: dokud má Obr rezervu větší než 10, vrací se na tebe
    while (s.target.isBoss() && rezerva > 10) s.target = t;
    return s;
}
