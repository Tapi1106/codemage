#include "api.hpp"

#include <memory>

namespace cpplite::detail {

const std::set<std::string>& standardTypeNames() {
    static const std::set<std::string> names = {"Vec2",  "Spell", "Damage", "Element", "Event", "Stats",
                                                "Mage",  "World", "Enemy",  "Target", "Familiar"};
    return names;
}

namespace {

std::shared_ptr<const std::vector<std::string>> namesOf(const StructInfo& s) {
    auto v = std::make_shared<std::vector<std::string>>();
    for (const auto& f : s.fields) v->push_back(f.name);
    return v;
}

} // namespace

StandardApi installStandardApi(TypeTable& t) {
    StandardApi api;

    // --- výčty
    {
        auto e = std::make_unique<EnumInfo>();
        e->name = "Element";
        e->values = {"Arcane", "Fire", "Ice", "Lightning", "Earth", "Poison", "Wind", "Light", "Shadow"};   // DESIGN 3.3 + D-122
        api.element = t.addEnum(std::move(e));
    }
    {
        auto e = std::make_unique<EnumInfo>();
        e->name = "Event";
        e->values = {"LowHp", "EnemyKilled", "ManaEmpty", "Hit", "Cast", "Dash", "LevelUp", "ShieldBlock", "PreciseHit"};
        api.event = t.addEnum(std::move(e));
    }

    // --- herní objekty (neprůhledné handly, metody volá hostitel)
    auto hostClass = [&](const std::string& name) {
        auto h = std::make_unique<HostClassInfo>();
        h->name = name;
        return h;
    };
    auto mage = hostClass("Mage");
    auto world = hostClass("World");
    auto enemy = hostClass("Enemy");
    auto target = hostClass("Target");
    HostClassInfo* mageInfo = mage.get();
    HostClassInfo* worldInfo = world.get();
    api.worldInfo = worldInfo;
    HostClassInfo* enemyInfo = enemy.get();
    HostClassInfo* targetInfo = target.get();
    api.mage = t.addHostClass(std::move(mage));
    api.world = t.addHostClass(std::move(world));
    api.enemy = t.addHostClass(std::move(enemy));
    api.target = t.addHostClass(std::move(target));

    // --- Vec2
    {
        auto s = std::make_unique<StructInfo>();
        s->name = "Vec2";
        s->builtin = true;
        s->fields = {{"x", t.doubleType()}, {"y", t.doubleType()}};
        s->fieldNames = namesOf(*s);
        StructInfo* raw = s.get();
        api.vec2 = t.addStruct(std::move(s));
        raw->nativeMethods = {
            {"length", t.doubleType(), {}, "", static_cast<int>(NativeId::Vec2Length)},
            {"normalized", api.vec2, {}, "", static_cast<int>(NativeId::Vec2Normalized)},
            {"dot", t.doubleType(), {api.vec2}, "", static_cast<int>(NativeId::Vec2Dot)},
            {"rotate", api.vec2, {t.doubleType()}, "", static_cast<int>(NativeId::Vec2Rotate)},
        };
    }
    // --- Spell: kouzlo (bossovo i hráčovo)
    {
        auto s = std::make_unique<StructInfo>();
        s->name = "Spell";
        s->builtin = true;
        s->fields = {{"hit", t.boolType()},       {"damage", t.intType()},  {"element", api.element},
                     {"target", api.target},      {"speed", t.doubleType()}, {"count", t.intType()}};
        s->fieldNames = namesOf(*s);
        api.spell = t.addStruct(std::move(s));
    }
    // --- Damage: zásah (brnění onHit)
    {
        auto s = std::make_unique<StructInfo>();
        s->name = "Damage";
        s->builtin = true;
        s->fields = {{"amount", t.intType()},
                     {"element", api.element},
                     {"critical", t.boolType()},
                     {"pierce", t.intType()}};
        s->fieldNames = namesOf(*s);
        api.damage = t.addStruct(std::move(s));
    }

    // --- Stats: programovatelná postava (DESIGN 3.8) – body do vlastností
    {
        auto s = std::make_unique<StructInfo>();
        s->name = "Stats";
        s->builtin = true;
        s->fields = {{"hp", t.intType()}, {"speed", t.intType()}, {"magic", t.intType()},
                     {"mana", t.intType()}, {"regen", t.intType()}};
        s->fieldNames = namesOf(*s);
        api.stats = t.addStruct(std::move(s));
    }

    TypeRef enemyPtr = t.pointerTo(api.enemy);
    auto host = [](std::string name, TypeRef ret, std::vector<TypeRef> params, std::string hostName) {
        return NativeMethod{std::move(name), std::move(ret), std::move(params), std::move(hostName), -1};
    };

    mageInfo->methods = {
        host("shoot", t.voidType(), {api.element, api.vec2, t.intType()}, "Mage.shoot"),
        host("shoot", t.voidType(), {api.element, api.vec2, t.intType(), t.doubleType()}, "Mage.shoot"),
        host("heal", t.voidType(), {t.intType()}, "Mage.heal"),
        host("shield", t.voidType(), {t.intType(), t.doubleType()}, "Mage.shield"),
        host("dash", t.voidType(), {api.vec2}, "Mage.dash"),
        host("hp", t.intType(), {}, "Mage.hp"),
        host("maxHp", t.intType(), {}, "Mage.maxHp"),
        host("mana", t.intType(), {}, "Mage.mana"),
        host("recoverMana", t.voidType(), {t.intType()}, "Mage.recoverMana"),
        host("maxMana", t.intType(), {}, "Mage.maxMana"),
        host("pos", api.vec2, {}, "Mage.pos"),
        host("facing", api.vec2, {}, "Mage.facing"),
    };
    worldInfo->methods = {
        host("enemies", t.vectorOf(enemyPtr), {}, "World.enemies"),
        host("nearestEnemy", enemyPtr, {}, "World.nearestEnemy"),
        host("time", t.doubleType(), {}, "World.time"),
        NativeMethod{"distance", t.doubleType(), {api.vec2, api.vec2}, "", static_cast<int>(NativeId::WorldDistance)},
    };
    enemyInfo->methods = {
        host("hp", t.intType(), {}, "Enemy.hp"),
        host("maxHp", t.intType(), {}, "Enemy.maxHp"),
        host("pos", api.vec2, {}, "Enemy.pos"),
        host("weakness", api.element, {}, "Enemy.weakness"),
        host("isBoss", t.boolType(), {}, "Enemy.isBoss"),
    };
    targetInfo->methods = {
        host("pos", api.vec2, {}, "Target.pos"),
        host("hp", t.intType(), {}, "Target.hp"),
        host("isBoss", t.boolType(), {}, "Target.isBoss"),
    };

    // --- volné funkce
    TypeRef i = t.intType(), d = t.doubleType();
    auto fn = [&](std::string name, TypeRef ret, std::vector<TypeRef> params, BuiltinId id) {
        BuiltinFunction f;
        f.name = std::move(name);
        f.ret = std::move(ret);
        f.params = std::move(params);
        f.id = id;
        api.functions.push_back(std::move(f));
    };
    {
        BuiltinFunction p;
        p.name = "print";
        p.ret = t.voidType();
        p.variadic = true;
        p.id = BuiltinId::Print;
        api.functions.push_back(p);
    }
    {
        BuiltinFunction w;
        w.name = "wait";
        w.ret = t.voidType();
        w.params = {d};
        w.id = BuiltinId::Host;
        w.hostName = "wait";
        api.functions.push_back(w);
    }
    fn("rand", i, {i, i}, BuiltinId::Rand);
    {
        BuiltinFunction lv;
        lv.name = "level";
        lv.ret = i;
        lv.id = BuiltinId::Host;
        lv.hostName = "level";
        api.functions.push_back(lv);
    }
    fn("std::abs", i, {i}, BuiltinId::AbsInt);
    fn("std::abs", d, {d}, BuiltinId::AbsDouble);
    fn("std::min", i, {i, i}, BuiltinId::MinInt);
    fn("std::min", d, {d, d}, BuiltinId::MinDouble);
    fn("std::max", i, {i, i}, BuiltinId::MaxInt);
    fn("std::max", d, {d, d}, BuiltinId::MaxDouble);
    fn("std::clamp", i, {i, i, i}, BuiltinId::ClampInt);
    fn("std::clamp", d, {d, d, d}, BuiltinId::ClampDouble);
    fn("std::sqrt", d, {d}, BuiltinId::Sqrt);
    fn("std::pow", d, {d, d}, BuiltinId::Pow);
    fn("std::floor", d, {d}, BuiltinId::Floor);
    fn("std::ceil", d, {d}, BuiltinId::Ceil);
    fn("std::round", d, {d}, BuiltinId::Round);
    fn("std::sin", d, {d}, BuiltinId::Sin);
    fn("std::cos", d, {d}, BuiltinId::Cos);
    fn("std::atan2", d, {d, d}, BuiltinId::Atan2);
    {
        BuiltinFunction ts;
        ts.name = "std::to_string";
        ts.ret = t.stringType();
        ts.params = {d};
        ts.id = BuiltinId::ToString;
        ts.needsStrings = true;
        api.functions.push_back(ts);
        ts.params = {i};
        api.functions.push_back(ts);
    }
    return api;
}

void installFamiliarApi(TypeTable& types, StandardApi& api, const TypeRef& familiar) {
    api.worldInfo->methods.push_back(NativeMethod{"summon", types.voidType(), {types.pointerTo(familiar)},
                                         "World.summon", static_cast<int>(NativeId::WorldSummon)});
    BuiltinFunction pos;
    pos.name = "__codemage_familiar_pos";
    pos.ret = api.vec2;
    pos.hostName = "Familiar.pos";
    pos.libraryOnly = true;
    api.functions.push_back(std::move(pos));
    BuiltinFunction shoot;
    shoot.name = "__codemage_familiar_shoot";
    shoot.ret = types.voidType();
    shoot.params = {api.element, api.vec2, types.intType()};
    shoot.hostName = "Familiar.shoot";
    shoot.libraryOnly = true;
    api.functions.push_back(std::move(shoot));
}

} // namespace cpplite::detail
