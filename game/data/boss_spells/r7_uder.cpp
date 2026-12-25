// Rytíř Dědičnosti – Zděděný úder
class Utok {
public:
    virtual int sila() const { return 0; }
    virtual ~Utok() = default;
};

class Kopi : public Utok {
public:
    int sila() const override { return 20; }
};

Spell uder(Target& t, Target& strazce) {
    Kopi kopi;
    const Utok& u = kopi;   // [EDIT]
    Spell s;
    s.hit = true;
    s.damage = u.sila();
    s.element = Element::Lightning;
    s.target = t;   // [EDIT]
    return s;
}
