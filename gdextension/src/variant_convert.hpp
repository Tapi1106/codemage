#pragma once

// Převody mezi hodnotami interpretu (cpplite::Value) a Godot Variant.
//
//   int/double/bool/String  <->  int/float/bool/String
//   Vec2                    <->  Vector2
//   Element/Event (enum)     ->  int (pořadí)
//   Mage/Enemy*/Target       ->  int (ID herního objektu, 0 = nullptr)
//   Spell/Damage (struct)   <->  Dictionary { "_type": "Spell", "hit": true, ... }
//   std::vector              ->  Array

#include <cpplite/cpplite.hpp>

#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/variant.hpp>

#include <string>

namespace codemage {

godot::Variant toVariant(const cpplite::Value& value);
cpplite::Value fromVariant(const godot::Variant& variant);
godot::Dictionary diagnosticToDictionary(const cpplite::Diagnostic& diagnostic);

inline std::string toStd(const godot::String& s) { return std::string(s.utf8().get_data()); }
inline godot::String toGodot(const std::string& s) { return godot::String::utf8(s.c_str(), static_cast<int64_t>(s.size())); }

} // namespace codemage
