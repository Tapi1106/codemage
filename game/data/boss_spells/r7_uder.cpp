// Rytíř Dědičnosti – Zděděný úder
class Utok {
public:
    virtual int sila() const { return 20; }
    bool poslusny() const { return false; }   // [EDIT] kopí ji má přepsat
    virtual ~Utok() = default;
};

class Kopi : public Utok {
public:
    bool poslusny() const { return true; }
};

Spell uder(Target& t, Target& strazce) {
    Spell s;
    Kopi kopi;
    const Utok& u = kopi;
    s.hit = true;
    s.damage = u.sila();
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    // pojistka: dokud zbraň neposlechne, vrací se úder na tebe
    while (s.target.isBoss() && !u.poslusny()) s.target = t;
    return s;
}
