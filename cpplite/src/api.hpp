#pragma once

// Vestavěné herní API a „standardní knihovna“ interpretu:
// typy Mage, World, Enemy, Target, Vec2, Spell, Damage, Element, Event
// a funkce print, rand, wait, std::abs, std::min, ...

#include "types.hpp"

#include <set>
#include <string>
#include <vector>

namespace cpplite::detail {

enum class BuiltinId {
    Print,
    Rand,
    AbsInt, AbsDouble,
    MinInt, MinDouble, MaxInt, MaxDouble,
    ClampInt, ClampDouble,
    Sqrt, Pow, Floor, Ceil, Round, Sin, Cos, Atan2,
    ToString,       // std::to_string (fáze 5)
    Host,           // volá se přes HostApi (wait)
};

enum class NativeId {
    Vec2Length = 0,
    Vec2Normalized,
    Vec2Dot,
    Vec2Rotate,
    WorldDistance,
    WorldSummon,
};

struct BuiltinFunction {
    std::string name;           // plně kvalifikované: "print", "std::abs"
    TypeRef ret;
    std::vector<TypeRef> params;
    bool variadic = false;
    BuiltinId id = BuiltinId::Host;
    std::string hostName;       // pro BuiltinId::Host
    bool libraryOnly = false;
    bool needsStrings = false;  // std::to_string
};

struct StandardApi {
    std::vector<BuiltinFunction> functions;
    HostClassInfo* worldInfo = nullptr;
    TypeRef vec2, spell, damage, element, event, mage, world, enemy, target, stats;
};

// Zaregistruje vestavěné typy do tabulky typů a vrátí popis API.
StandardApi installStandardApi(TypeTable& types);
void installFamiliarApi(TypeTable& types, StandardApi& api, const TypeRef& familiar);

// Jména typů z API – parser je potřebuje, aby poznal deklarace.
const std::set<std::string>& standardTypeNames();

} // namespace cpplite::detail
