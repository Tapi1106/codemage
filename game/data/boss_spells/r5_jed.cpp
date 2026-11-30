// Hydra – Jedovatý dech
Spell jed(Target& t) {
    std::string dech = "sssss";   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = dech.size() * 5;
    s.element = Element::Earth;
    s.target = t;
    return s;
}
