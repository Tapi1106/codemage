#pragma once

#include "cpplite/cpplite.hpp"
#include "doctest.h"

#include <string>
#include <utility>
#include <vector>

namespace test {

using namespace cpplite;

// Falešný herní svět pro testy: zaznamenává volání a vrací pevné hodnoty.
struct MockHost : HostApi {
    struct Call {
        std::string fn;
        std::vector<Value> args;
        double time;
    };
    std::vector<Call> calls;
    double time = 0.0;
    int mageHp = 100;
    int mana = 50;
    int enemyCount = 1;      // nearestEnemy vrací handle 1, dokud enemyCount > 0
    int shotsToKill = -1;    // po tolika výstřelech nepřítel zmizí (-1 = nikdy)
    bool failOnHeal = false;

    Value call(const std::string& fn, const std::vector<Value>& args) override {
        calls.push_back({fn, args, time});
        if (fn == "wait") {
            time += args.at(0).asDouble();
            return {};
        }
        if (fn == "Mage.hp") return Value::fromInt(mageHp);
        if (fn == "Mage.maxHp") return Value::fromInt(100);
        if (fn == "Mage.mana") return Value::fromInt(mana);
        if (fn == "Mage.maxMana") return Value::fromInt(100);
        if (fn == "Mage.pos") return Value::vec2(1, 1);
        if (fn == "Mage.facing") return Value::vec2(1, 0);
        if (fn == "Mage.heal" && failOnHeal) throw HostError("heal failed");
        if (fn == "Mage.shoot") {
            if (shotsToKill > 0 && --shotsToKill == 0) enemyCount = 0;
            return {};
        }
        if (fn == "World.nearestEnemy") return Value::object("Enemy", enemyCount > 0 ? 1 : 0);
        if (fn == "World.time") return Value::fromDouble(time);
        if (fn == "Enemy.hp") return Value::fromInt(30);
        if (fn == "Enemy.maxHp") return Value::fromInt(30);
        if (fn == "Enemy.pos") return Value::vec2(4, 5);
        if (fn == "Enemy.weakness") return Value::enumValue("Element", 2);  // Water
        if (fn == "Enemy.isBoss") return Value::fromBool(false);
        if (fn == "Target.pos") return Value::vec2(0, 0);
        if (fn == "Target.hp") return Value::fromInt(500);
        if (fn == "Target.isBoss") return Value::fromBool(args.at(0).handle() == 99);
        return {};
    }

    int count(const std::string& fn) const {
        int n = 0;
        for (const auto& c : calls) n += c.fn == fn;
        return n;
    }
};

inline Program compileOk(const std::string& src, FeatureFlags flags = FeatureFlags::all()) {
    std::vector<Diagnostic> diags;
    Program p = Program::compile(src, flags, diags);
    for (const auto& d : diags)
        if (d.severity == Severity::Error)
            FAIL_CHECK("unexpected error: line " << d.line << ":" << d.col << " " << d.message);
    REQUIRE(p.ok());
    return p;
}

inline std::vector<Diagnostic> compileErrors(const std::string& src,
                                             FeatureFlags flags = FeatureFlags::all(),
                                             Language lang = Language::Czech) {
    std::vector<Diagnostic> diags;
    Program p = Program::compile(src, flags, diags, lang);
    std::vector<Diagnostic> errors;
    for (const auto& d : diags)
        if (d.severity == Severity::Error) errors.push_back(d);
    CHECK_FALSE(p.ok());
    return errors;
}

inline std::vector<Diagnostic> compileWarnings(const std::string& src, FeatureFlags flags = FeatureFlags::all()) {
    std::vector<Diagnostic> diags;
    Program p = Program::compile(src, flags, diags);
    CHECK(p.ok());
    std::vector<Diagnostic> warnings;
    for (const auto& d : diags)
        if (d.severity == Severity::Warning) warnings.push_back(d);
    return warnings;
}

inline RunResult runOk(const std::string& src, const std::string& entry = "test", std::vector<Value> args = {},
                       HostApi* host = nullptr, RunLimits limits = {}) {
    MockHost local;
    Program p = compileOk(src);
    RunResult r = run(p, entry, std::move(args), host ? *host : local, limits);
    for (const auto& e : r.errors) FAIL_CHECK("runtime error: line " << e.line << " " << e.message);
    return r;
}

inline RunResult runAny(const std::string& src, const std::string& entry = "test", std::vector<Value> args = {},
                        HostApi* host = nullptr, RunLimits limits = {}) {
    MockHost local;
    Program p = compileOk(src);
    return run(p, entry, std::move(args), host ? *host : local, limits);
}

inline int evalInt(const std::string& expr) {
    return runOk("int test() { return " + expr + "; }").returnValue.asInt();
}

inline double evalDouble(const std::string& expr) {
    return runOk("double test() { return " + expr + "; }").returnValue.asDouble();
}

inline bool evalBool(const std::string& expr) {
    return runOk("bool test() { return " + expr + "; }").returnValue.asBool();
}

inline bool hasCode(const std::vector<Diagnostic>& ds, const std::string& code) {
    for (const auto& d : ds)
        if (d.code == code) return true;
    return false;
}

inline Value mage() { return Value::object("Mage", 1); }
inline Value world() { return Value::object("World", 1); }

} // namespace test
