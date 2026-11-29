#pragma once

#include "program.hpp"

namespace cpplite::detail {

// Výchozí hodnota typu (C++: value-initialization) – čísla 0, struktury po složkách, ukazatele nullptr.
Value defaultValue(const TypeRef& type);

// Převod hodnoty na cílový typ (implicitní i explicitní konverze).
Value convertValue(const Value& v, const TypeRef& to);

RunResult execute(const CompiledProgram& program, const std::string& entry, std::vector<Value> args, HostApi& host,
                  const RunLimits& limits);

} // namespace cpplite::detail
