#include "variant_convert.hpp"

#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/vector2.hpp>
#include <godot_cpp/variant/vector2i.hpp>

#include <limits>

using namespace godot;

namespace codemage {

Variant toVariant(const cpplite::Value& v) {
    using K = cpplite::Value::Kind;
    switch (v.kind()) {
    case K::Void: return Variant();
    case K::Int: return static_cast<int64_t>(v.asInt());
    case K::UInt: return static_cast<int64_t>(v.asUInt());
    case K::Int64: return static_cast<int64_t>(v.asInt64());
    case K::Double: return v.asDouble();
    case K::Bool: return v.asBool();
    case K::Char: return toGodot(std::string(1, v.asChar()));
    case K::String: return toGodot(v.asString());
    case K::Enum: return static_cast<int64_t>(v.enumOrdinal());
    case K::Object: return static_cast<int64_t>(v.handle());
    case K::Pointer: return v.address().isNull() ? Variant() : Variant(static_cast<int64_t>(v.address().block));
    case K::Function: return Variant();
    case K::Aggregate: {
        if (v.typeName() == "Vec2" && v.elements().size() == 2)
            return Vector2(static_cast<real_t>(v.elements()[0].asDouble()), static_cast<real_t>(v.elements()[1].asDouble()));
        if (const auto* names = v.fieldNames()) {
            Dictionary d;
            d["_type"] = toGodot(v.typeName());
            for (size_t i = 0; i < names->size() && i < v.elements().size(); ++i)
                d[toGodot((*names)[i])] = toVariant(v.elements()[i]);
            return d;
        }
        Array a;
        for (const auto& e : v.elements()) a.push_back(toVariant(e));
        return a;
    }
    }
    return Variant();
}

cpplite::Value fromVariant(const Variant& variant) {
    switch (variant.get_type()) {
    case Variant::NIL: return cpplite::Value();
    case Variant::BOOL: return cpplite::Value::fromBool(variant);
    case Variant::INT: {
        int64_t i = variant;
        if (i > std::numeric_limits<int32_t>::max()) i = std::numeric_limits<int32_t>::max();
        if (i < std::numeric_limits<int32_t>::min()) i = std::numeric_limits<int32_t>::min();
        return cpplite::Value::fromInt(static_cast<int32_t>(i));
    }
    case Variant::FLOAT: return cpplite::Value::fromDouble(variant);
    case Variant::STRING:
    case Variant::STRING_NAME: return cpplite::Value::fromString(toStd(variant));
    case Variant::VECTOR2: {
        Vector2 vec = variant;
        return cpplite::Value::vec2(vec.x, vec.y);
    }
    case Variant::VECTOR2I: {
        Vector2i vec = variant;
        return cpplite::Value::vec2(vec.x, vec.y);
    }
    case Variant::DICTIONARY: {
        Dictionary d = variant;
        if (!d.has("_type")) return cpplite::Value();
        cpplite::Value s = cpplite::Program::makeStruct(toStd(d["_type"]));
        if (const auto* names = s.fieldNames()) {
            for (size_t i = 0; i < names->size(); ++i) {
                String key = toGodot((*names)[i]);
                if (!d.has(key)) continue;
                cpplite::Value field = fromVariant(d[key]);
                cpplite::Value& slot = s.elements()[i];
                // zachovej typ pole (např. enum Element dostane z GDScriptu int)
                if (slot.kind() == cpplite::Value::Kind::Enum && field.isNumeric())
                    field = cpplite::Value::enumValue(slot.typeName(), field.asInt());
                else if (slot.kind() == cpplite::Value::Kind::Object && field.isNumeric())
                    field = cpplite::Value::object(slot.typeName(), field.asInt());
                else if (slot.kind() == cpplite::Value::Kind::Double && field.isNumeric())
                    field = cpplite::Value::fromDouble(field.asDouble());
                else if (slot.kind() == cpplite::Value::Kind::Int && field.isNumeric())
                    field = cpplite::Value::fromInt(field.asInt());
                slot = field;
            }
        }
        return s;
    }
    case Variant::ARRAY: {
        Array a = variant;
        std::vector<cpplite::Value> elems;
        elems.reserve(static_cast<size_t>(a.size()));
        for (int64_t i = 0; i < a.size(); ++i) elems.push_back(fromVariant(a[i]));
        return cpplite::Value::aggregate("array", std::move(elems));
    }
    default: return cpplite::Value();
    }
}

Dictionary diagnosticToDictionary(const cpplite::Diagnostic& d) {
    Dictionary r;
    r["line"] = d.line;
    r["col"] = d.col;
    r["length"] = d.length;
    r["message"] = toGodot(d.message);
    r["hint"] = toGodot(d.hint);
    r["code"] = toGodot(d.code);
    r["severity"] = d.severity == cpplite::Severity::Error ? "error" : (d.severity == cpplite::Severity::Warning ? "warning" : "note");
    return r;
}

} // namespace codemage
