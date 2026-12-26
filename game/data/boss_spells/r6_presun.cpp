// Stín Dangling – Vlastněný úder
Spell presun(Target& t, Target& strazce) {
    Spell s;
    std::unique_ptr<int> uder = std::make_unique<int>(25);
    std::unique_ptr<int> zbytek = std::make_unique<int>(0);
    s.hit = true;
    s.damage = *uder;       // [EDIT]
    std::unique_ptr<int> tvuj = std::move(zbytek);   // [EDIT] úder má dostat nového vlastníka
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud úder vlastní Stín, vrací se na tebe
    while (s.target.isBoss() && uder != nullptr) s.target = t;
    return s;
}
