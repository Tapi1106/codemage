// Undefined Behavior – Odražená výjimka
int utok(int x) {
    if (x > 10) throw std::out_of_range("příliš silné");
    return x * 3;
}

Spell vyjimka(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    s.damage = utok(9);   // [EDIT]
    s.element = Element::Fire;
    bool zamek = true;
    try {
        utok(9);          // [EDIT] pokusný útok má selhat
    } catch (const std::exception& e) {
        zamek = false;
    }
    s.target = t;   // [EDIT]
    // pojistka: dokud je zamčeno, vrací se útok na tebe
    while (s.target.isBoss() && zamek) s.target = t;
    return s;
}
