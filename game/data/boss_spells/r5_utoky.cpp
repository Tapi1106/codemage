// Hydra – Dvojitý úder
Spell utoky(Target& t) {
    std::vector<int> udery;
    udery.push_back(7);
    udery.push_back(9);   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = udery[0] + udery[1];
    s.element = Element::Lightning;
    s.target = t;
    return s;
}
