// Dvouhlavý Vlk – obě hlavy: Dvojitý skok
Spell skok(Target& t, Target& strazce) {
    Spell s;
    bool stit = false;
    bool blizko = true;
    s.hit = !(stit && blizko);        // [EDIT]
    bool volno = !stit && !blizko;    // [EDIT] má znamenat totéž co !(stit && blizko)
    s.damage = 25;
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud není volno, vrací se skok na tebe
    while (s.target.isBoss() && !volno) s.target = t;
    return s;
}
