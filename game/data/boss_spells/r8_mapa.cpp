// Generický Mág – Runy z mapy
Spell mapa(Target& t, Target& strazce) {
    std::map<std::string, int> runy = {{"ohen", 12}, {"led", 9}};
    Spell s;
    s.hit = true;
    s.damage = runy.at("ohen") + runy.at("led");   // [EDIT]
    s.element = Element::Fire;
    s.target = t;   // [EDIT]
    return s;
}
