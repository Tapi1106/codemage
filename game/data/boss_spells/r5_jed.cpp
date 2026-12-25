// Hydra – Jedovatý dech
Spell jed(Target& t, Target& strazce) {
    std::string dech = "sssss";   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = dech.size() * 5;
    s.element = Element::Earth;
    s.target = t;   // [EDIT]
    return s;
}
