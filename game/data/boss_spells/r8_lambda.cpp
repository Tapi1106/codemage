// Generický Mág – Půjčená síla
Spell lambda(Target& t, Target& strazce) {
    int nasobek = 4;
    auto uder = [&nasobek](int x) { return x * nasobek; };
    nasobek = 5;   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = uder(4);
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    return s;
}
