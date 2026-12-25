// Undefined Behavior – Odražená výjimka
int utok(int x) {
    if (x > 10) throw std::out_of_range("příliš silné");
    return x * 3;
}

Spell vyjimka(Target& t, Target& strazce) {
    Spell s;
    s.hit = true;
    try {
        s.damage = utok(9);   // [EDIT]
    } catch (const std::exception& e) {
        s.damage = 0;
    }
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    return s;
}
