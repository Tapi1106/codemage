// Archivář – Nekonečný katalog
int svazky(int police) {
    if (police == 0) return 0;
    return 4 + svazky(police - 1);
}

Spell katalog(Target& t) {
    Spell s;
    s.hit = true;
    s.damage = svazky(6);   // [EDIT]
    s.element = Element::Arcane;
    s.target = t;
    return s;
}
