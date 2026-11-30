// Dvouhlavý Vlk – obě hlavy: Dvojitý skok
Spell skok(Target& t) {
    Spell s;
    bool stit = false;
    bool blizko = true;
    s.hit = !(stit && blizko);   // [EDIT]
    s.damage = 25;
    s.element = Element::Lightning;
    s.target = t;
    return s;
}
