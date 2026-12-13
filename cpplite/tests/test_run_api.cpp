// Herní API: Mage, World, Enemy*, Vec2, Spell, Damage, wait, rand.
#include "helpers.hpp"

using namespace test;

TEST_SUITE("run: game api") {

TEST_CASE("plan example: loop shoots 5 times at nearest enemy") {
    const char* src = R"(
        void cast(Mage& me, World& world) {
            for (int i = 0; i < 5; i++) {
                Enemy* e = world.nearestEnemy();
                if (e == nullptr) return;
                me.shoot(e->weakness(), e->pos() - me.pos(), 8);
                wait(0.15);
            }
        })";
    MockHost host;
    Program p = compileOk(src, FeatureFlags::forPhase(3));
    auto r = run(p, "cast", {mage(), world()}, host);
    CHECK(r.ok());
    REQUIRE(host.count("Mage.shoot") == 5);
    const auto* first = &host.calls[0];
    for (const auto& c : host.calls)
        if (c.fn == "Mage.shoot") {
            first = &c;
            break;
        }
    CHECK(first->args[0].handle() == 1);                 // me
    CHECK(first->args[1].enumOrdinal() == 2);            // Element::Ice
    CHECK(first->args[2].field("x").asDouble() == doctest::Approx(3));   // (4,5) - (1,1)
    CHECK(first->args[2].field("y").asDouble() == doctest::Approx(4));
    CHECK(first->args[3].asInt() == 8);
    CHECK(host.time == doctest::Approx(0.75));
}

TEST_CASE("shoot accepts an optional range without changing the original call") {
    const char* source = R"(
        void cast(Mage& me, World& world) {
            me.shoot(Element::Fire, me.facing(), 8);
            me.shoot(Element::Fire, me.facing(), 8, 12.5);
        })";
    MockHost host;
    auto program = compileOk(source, FeatureFlags::forPhase(1));
    CHECK(run(program, "cast", {mage(), world()}, host).ok());
    REQUIRE(host.calls.size() == 4);
    CHECK(host.calls[1].args.size() == 4);
    REQUIRE(host.calls[3].args.size() == 5);
    CHECK(host.calls[3].args[4].asDouble() == doctest::Approx(12.5));
}

TEST_CASE("early return when no enemy is left") {
    const char* src = R"(
        void cast(Mage& me, World& world) {
            for (int i = 0; i < 5; i++) {
                Enemy* e = world.nearestEnemy();
                if (e == nullptr) return;
                me.shoot(Element::Fire, e->pos(), 1);
            }
        })";
    MockHost host;
    host.shotsToKill = 2;
    auto r = runOk(src, "cast", {mage(), world()}, &host);
    CHECK(host.count("Mage.shoot") == 2);
}

TEST_CASE("dereferencing a null enemy pointer is a segfault") {
    MockHost host;
    host.enemyCount = 0;
    auto r = runAny("void cast(Mage& me, World& world) {\n  Enemy* e = world.nearestEnemy();\n  me.shoot(Element::Fire, e->pos(), 5);\n}",
                    "cast", {mage(), world()}, &host);
    CHECK(r.error == RuntimeErrorKind::Segfault);
    REQUIRE(!r.errors.empty());
    CHECK(r.errors[0].line == 3);
    CHECK(host.count("Mage.shoot") == 0);
}

TEST_CASE("host pointer converts to bool") {
    MockHost host;
    auto r = runOk("bool cast(World& world) { Enemy* e = world.nearestEnemy(); if (e) return true; return false; }",
                   "cast", {world()}, &host);
    CHECK(r.returnValue.asBool());
}

TEST_CASE("mage queries go to the host") {
    MockHost host;
    host.mageHp = 25;
    auto r = runOk("int cast(Mage& me) { if (me.hp() < 30) me.heal(20); return me.mana(); }", "cast", {mage()}, &host);
    CHECK(r.returnValue.asInt() == 50);
    CHECK(host.count("Mage.heal") == 1);
}

TEST_CASE("host errors become runtime errors") {
    MockHost host;
    host.failOnHeal = true;
    auto r = runAny("void cast(Mage& me) { me.heal(5); }", "cast", {mage()}, &host);
    CHECK(r.error == RuntimeErrorKind::HostFailure);
}

TEST_CASE("Vec2 construction, fields and arithmetic") {
    auto r = runOk("double test() { Vec2 a(1, 2); Vec2 b{3, 4}; Vec2 c = a + b * 2.0; return c.x * 100 + c.y; }");
    CHECK(r.returnValue.asDouble() == doctest::Approx(7 * 100 + 10));
}

TEST_CASE("Vec2 fields can be assigned") {
    auto r = runOk("double test() { Vec2 v; v.x = 3; v.y = 4; return v.length(); }");
    CHECK(r.returnValue.asDouble() == doctest::Approx(5));
}

TEST_CASE("Vec2 normalized, dot and negation") {
    CHECK(runOk("double test() { Vec2 v(0, 10); return v.normalized().y; }").returnValue.asDouble() == doctest::Approx(1));
    CHECK(runOk("double test() { return Vec2(1, 2).dot(Vec2(3, 4)); }").returnValue.asDouble() == doctest::Approx(11));
    CHECK(runOk("double test() { Vec2 v = -Vec2(1, 2); return v.x + v.y; }").returnValue.asDouble() == doctest::Approx(-3));
}

TEST_CASE("Vec2 returned from host is usable") {
    MockHost host;
    auto r = runOk("double cast(Mage& me) { return me.pos().x + me.facing().x; }", "cast", {mage()}, &host);
    CHECK(r.returnValue.asDouble() == doctest::Approx(2));
}

TEST_CASE("world.distance is computed natively") {
    MockHost host;
    auto r = runOk("double cast(World& world) { return world.distance(Vec2(0, 0), Vec2(3, 4)); }", "cast", {world()}, &host);
    CHECK(r.returnValue.asDouble() == doctest::Approx(5));
    CHECK(host.calls.empty());
}

TEST_CASE("boss spell: hit = false makes it miss") {
    const char* src = R"(
        Spell fireball(Target& target, Target& caster) {
            Spell s;
            s.hit = false;
            s.damage = 40;
            s.element = Element::Fire;
            s.target = target;
            return s;
        })";
    MockHost host;
    auto r = runOk(src, "fireball", {Value::object("Target", 1), Value::object("Target", 99)}, &host);
    CHECK(r.returnValue.field("hit").asBool() == false);
    CHECK(r.returnValue.field("damage").asInt() == 40);
    CHECK(r.returnValue.field("element").enumOrdinal() == 1);
    CHECK(r.returnValue.field("target").handle() == 1);
}

TEST_CASE("boss spell: retarget to caster") {
    const char* src = "Spell fireball(Target& target, Target& caster) { Spell s; s.hit = true; s.target = caster; return s; }";
    MockHost host;
    auto r = runOk(src, "fireball", {Value::object("Target", 1), Value::object("Target", 99)}, &host);
    CHECK(r.returnValue.field("target").handle() == 99);
}

TEST_CASE("Spell& parameter is returned through refArgs") {
    const char* src = "void onCast(Spell& mySpell, Mage& me) { mySpell.damage = mySpell.damage * 2; }";
    Value spell = Program::makeStruct("Spell");
    spell.field("damage") = Value::fromInt(7);
    MockHost host;
    auto r = runOk(src, "onCast", {spell, mage()}, &host);
    REQUIRE(r.refArgs.size() == 2);
    CHECK(r.refArgs[0].field("damage").asInt() == 14);
}

TEST_CASE("plan example: armor onHit halves fire damage and shields at low hp") {
    const char* src = R"(
        Damage onHit(Damage incoming, Mage& me) {
            if (incoming.element == Element::Fire)
                incoming.amount /= 2;
            if (me.hp() < 30)
                me.shield(10, 1.0);
            return incoming;
        })";
    Value dmg = Program::makeStruct("Damage");
    dmg.field("amount") = Value::fromInt(40);
    dmg.field("element") = Value::enumValue("Element", 1);
    MockHost host;
    host.mageHp = 20;
    auto r = runOk(src, "onHit", {dmg, mage()}, &host);
    CHECK(r.returnValue.field("amount").asInt() == 20);
    CHECK(host.count("Mage.shield") == 1);
}

TEST_CASE("makeStruct gives zeroed builtin structs") {
    Value s = Program::makeStruct("Spell");
    CHECK(s.field("hit").asBool() == false);
    CHECK(s.field("damage").asInt() == 0);
    CHECK(s.field("target").isNullObject());
    CHECK(Program::makeStruct("Vec2").field("x").asDouble() == 0);
}

TEST_CASE("rand is deterministic for a seed and stays in range") {
    const char* src = "int test() { int s = 0; for (int i = 0; i < 50; i++) { int r = rand(1, 6); if (r < 1 || r > 6) return -1; s = (s * 7 + r) % 1000003; } return s; }";
    RunLimits a;
    a.seed = 42;
    RunLimits b;
    b.seed = 43;
    auto r1 = runOk(src, "test", {}, nullptr, a);
    auto r2 = runOk(src, "test", {}, nullptr, a);
    auto r3 = runOk(src, "test", {}, nullptr, b);
    CHECK(r1.returnValue.asInt() != -1);
    CHECK(r1.returnValue == r2.returnValue);
    CHECK(r1.returnValue != r3.returnValue);
}

TEST_CASE("wait advances the host timeline") {
    MockHost host;
    runOk("void cast(Mage& me) { me.heal(1); wait(0.5); me.heal(1); }", "cast", {mage()}, &host);
    REQUIRE(host.calls.size() == 3);
    CHECK(host.calls[0].time == doctest::Approx(0));
    CHECK(host.calls[2].time == doctest::Approx(0.5));
}

TEST_CASE("enemy weakness used as element") {
    MockHost host;
    auto r = runOk("bool cast(World& world) { Enemy* e = world.nearestEnemy(); return e->weakness() == Element::Ice; }",
                   "cast", {world()}, &host);
    CHECK(r.returnValue.asBool());
}

TEST_CASE("shield block can request mana through the equipment host") {
    MockHost host;
    runOk("void onEvent(Event e, Mage& me) { if (e == Event::ShieldBlock) me.recoverMana(3); }",
          "onEvent", {Value::enumValue("Event", 7), mage()}, &host);
    REQUIRE(host.calls.size() == 1);
    CHECK(host.calls[0].fn == "Mage.recoverMana");
    CHECK(host.calls[0].args[1].asInt() == 3);
}

TEST_CASE("PreciseHit event exists for rings (D-154)") {
    CHECK(runOk("int onEvent(Event e) { if (e == Event::PreciseHit) return 8; return 0; }", "onEvent",
                {Value::enumValue("Event", 8)}).returnValue.asInt() == 8);
}

TEST_CASE("Event enum is available") {
    CHECK(runOk("int onEvent(Event e) { if (e == Event::LowHp) return 1; return 0; }", "onEvent",
                {Value::enumValue("Event", 0)})
              .returnValue.asInt() == 1);
}

} // TEST_SUITE

TEST_SUITE("run: host interop") {

TEST_CASE("host may pass game objects as integer ids") {
    MockHost host;
    auto r = runOk("int cast(Mage& me) { return me.hp(); }", "cast", {Value::fromInt(7)}, &host);
    REQUIRE(host.calls.size() == 1);
    CHECK(host.calls[0].args[0].kind() == Value::Kind::Object);
    CHECK(host.calls[0].args[0].handle() == 7);
}

TEST_CASE("host may return enemy pointers as integer ids") {
    struct IntHost : MockHost {
        Value call(const std::string& fn, const std::vector<Value>& args) override {
            if (fn == "World.nearestEnemy") return Value::fromInt(0);
            return MockHost::call(fn, args);
        }
    } host;
    auto r = runOk("bool cast(World& w) { Enemy* e = w.nearestEnemy(); return e == nullptr; }", "cast", {world()}, &host);
    CHECK(r.returnValue.asBool());
}

TEST_CASE("host may return enums as integers") {
    struct IntHost : MockHost {
        Value call(const std::string& fn, const std::vector<Value>& args) override {
            if (fn == "Enemy.weakness") return Value::fromInt(1);
            return MockHost::call(fn, args);
        }
    } host;
    auto r = runOk("bool cast(World& w) { return w.nearestEnemy()->weakness() == Element::Fire; }", "cast", {world()}, &host);
    CHECK(r.returnValue.asBool());
}

TEST_CASE("tokenDiff counts changed tokens") {
    CHECK(tokenDiff("s.hit = true;", "s.hit = true;") == 0);
    CHECK(tokenDiff("s.hit = true;", "s.hit = false;") == 1);
    CHECK(tokenDiff("s.damage = 40;", "s.damage = -40;") == 1);
    CHECK(tokenDiff("s.target = target;", "s.target = caster;") == 1);
    CHECK(tokenDiff("a = 1;", "a  =   1 ;  // komentář") == 0);
}

} // TEST_SUITE
