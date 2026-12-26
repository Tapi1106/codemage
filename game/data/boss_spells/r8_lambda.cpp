// Generický Mág – Půjčená síla
Spell lambda(Target& t, Target& strazce) {
    Spell s;
    int nasobek = 5;
    auto uder = [nasobek](int x) { return x * nasobek; };   // [EDIT]
    nasobek = 3;   // o tomhle zeslabení se lambda má dozvědět
    s.hit = true;
    s.damage = uder(4);   // [EDIT]
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud lambda násobí víc než čtyřmi, vrací se úder na tebe
    while (s.target.isBoss() && uder(1) > 4) s.target = t;
    return s;
}
