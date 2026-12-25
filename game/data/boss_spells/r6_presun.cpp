// Stín Dangling – Vlastněný úder
Spell presun(Target& t, Target& strazce) {
    std::unique_ptr<int> uder = std::make_unique<int>(25);
    std::unique_ptr<int> zbytek = std::make_unique<int>(0);   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = *uder;
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    return s;
}
