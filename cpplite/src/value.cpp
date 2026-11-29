#include "cpplite/value.hpp"

#include <cmath>
#include <cstdio>
#include <stdexcept>

namespace cpplite {

Value Value::fromInt(std::int32_t v) {
    Value r;
    r.kind_ = Kind::Int;
    r.integer_ = v;
    return r;
}

Value Value::fromUInt(std::uint32_t v) {
    Value r;
    r.kind_ = Kind::UInt;
    r.integer_ = v;
    return r;
}

Value Value::fromInt64(std::int64_t v) {
    Value r;
    r.kind_ = Kind::Int64;
    r.integer_ = v;
    return r;
}

std::int64_t Value::asInt64() const {
    switch (kind_) {
    case Kind::Double: {
        double d = real_;
        if (std::isnan(d)) return 0;
        if (d >= 9.2233720368547758e18) return INT64_MAX;
        if (d <= -9.2233720368547758e18) return INT64_MIN;
        return static_cast<std::int64_t>(d);
    }
    case Kind::UInt: return static_cast<std::int64_t>(static_cast<std::uint32_t>(integer_));
    case Kind::Int64:
    case Kind::Enum:
    case Kind::Int:
    case Kind::Bool:
    case Kind::Char: return integer_;
    default: return 0;
    }
}

std::uint32_t Value::asUInt() const {
    if (kind_ == Kind::Double) {
        if (std::isnan(real_) || real_ <= 0.0) return 0;
        if (real_ >= 4294967295.0) return 4294967295u;
        return static_cast<std::uint32_t>(real_);
    }
    return static_cast<std::uint32_t>(static_cast<std::uint64_t>(integer_));
}

Value Value::fromDouble(double v) {
    Value r;
    r.kind_ = Kind::Double;
    r.real_ = v;
    return r;
}

Value Value::fromBool(bool v) {
    Value r;
    r.kind_ = Kind::Bool;
    r.integer_ = v ? 1 : 0;
    return r;
}

Value Value::fromChar(char v) {
    Value r;
    r.kind_ = Kind::Char;
    r.integer_ = static_cast<unsigned char>(v);
    return r;
}

Value Value::fromString(std::string v) {
    Value r;
    r.kind_ = Kind::String;
    r.text_ = std::move(v);
    return r;
}

Value Value::enumValue(std::string type, int ordinal) {
    Value r;
    r.kind_ = Kind::Enum;
    r.typeName_ = std::move(type);
    r.integer_ = ordinal;
    return r;
}

Value Value::object(std::string type, std::int64_t handle) {
    Value r;
    r.kind_ = Kind::Object;
    r.typeName_ = std::move(type);
    r.integer_ = handle;
    return r;
}

Value Value::smartPointer(Address address, std::string pointeeType, std::uint8_t kind) {
    Value v = pointer(std::move(address), std::move(pointeeType));
    v.smart_ = kind;
    return v;
}

Value Value::pointer(Address address, std::string pointeeType) {
    Value r;
    r.kind_ = Kind::Pointer;
    r.address_ = std::move(address);
    r.typeName_ = std::move(pointeeType);
    return r;
}

Value Value::null() { return pointer(Address{}); }

Value Value::aggregate(std::string type, std::vector<Value> elements,
                       std::shared_ptr<const std::vector<std::string>> fieldNames) {
    Value r;
    r.kind_ = Kind::Aggregate;
    r.typeName_ = std::move(type);
    r.elements_ = std::move(elements);
    r.fieldNames_ = std::move(fieldNames);
    return r;
}

Value Value::vec2(double x, double y) {
    static const auto names = std::make_shared<const std::vector<std::string>>(
        std::vector<std::string>{"x", "y"});
    return aggregate("Vec2", {fromDouble(x), fromDouble(y)}, names);
}

Value Value::function(int id, std::shared_ptr<const std::vector<Value>> captures) {
    Value r;
    r.kind_ = Kind::Function;
    r.integer_ = id;
    r.captures_ = std::move(captures);
    return r;
}

bool Value::isNumeric() const {
    return kind_ == Kind::Int || kind_ == Kind::UInt || kind_ == Kind::Int64 || kind_ == Kind::Double || kind_ == Kind::Bool ||
           kind_ == Kind::Char;
}

std::int32_t Value::asInt() const {
    switch (kind_) {
    case Kind::Double: {
        double d = real_;
        if (std::isnan(d)) return 0;
        if (d >= 2147483647.0) return 2147483647;
        if (d <= -2147483648.0) return -2147483647 - 1;
        return static_cast<std::int32_t>(d);
    }
    case Kind::UInt: return static_cast<std::int32_t>(static_cast<std::uint32_t>(integer_));
    case Kind::Int64: return static_cast<std::int32_t>(static_cast<std::uint32_t>(static_cast<std::uint64_t>(integer_)));
    case Kind::Enum:
    case Kind::Int:
    case Kind::Bool:
    case Kind::Char: return static_cast<std::int32_t>(integer_);
    default: return 0;
    }
}

double Value::asDouble() const {
    if (kind_ == Kind::Double) return real_;
    if (kind_ == Kind::UInt) return static_cast<double>(static_cast<std::uint32_t>(integer_));
    if (kind_ == Kind::Int64) return static_cast<double>(integer_);
    return static_cast<double>(asInt());
}

bool Value::asBool() const {
    switch (kind_) {
    case Kind::Double: return real_ != 0.0;
    case Kind::Pointer: return !address_.isNull();
    case Kind::Object: return integer_ != 0;
    case Kind::String: return true;
    default: return integer_ != 0;
    }
}

char Value::asChar() const { return static_cast<char>(asInt()); }

bool Value::hasField(const std::string& name) const {
    if (!fieldNames_) return false;
    for (const auto& n : *fieldNames_)
        if (n == name) return true;
    return false;
}

const Value& Value::field(const std::string& name) const {
    if (fieldNames_) {
        for (size_t i = 0; i < fieldNames_->size(); ++i)
            if ((*fieldNames_)[i] == name) return elements_.at(i);
    }
    throw std::out_of_range("no field '" + name + "' in " + typeName_);
}

Value& Value::field(const std::string& name) {
    return const_cast<Value&>(static_cast<const Value&>(*this).field(name));
}

namespace {
std::string formatDouble(double d) {
    if (std::isnan(d)) return "nan";
    if (std::isinf(d)) return d > 0 ? "inf" : "-inf";
    // Stejně jako std::cout s výchozí přesností 6 platných číslic.
    char buf[64];
    std::snprintf(buf, sizeof buf, "%g", d);
    return buf;
}
} // namespace

std::string Value::toString() const {
    switch (kind_) {
    case Kind::Void: return "void";
    case Kind::Int: return std::to_string(integer_);
    case Kind::UInt: return std::to_string(static_cast<std::uint32_t>(integer_));
    case Kind::Int64: return std::to_string(integer_);
    case Kind::Double: return formatDouble(real_);
    case Kind::Bool: return integer_ ? "true" : "false";
    case Kind::Char: return std::string(1, static_cast<char>(integer_));
    case Kind::String: return text_;
    case Kind::Enum: return typeName_ + "#" + std::to_string(integer_);
    case Kind::Object: return integer_ == 0 ? "nullptr" : typeName_ + "@" + std::to_string(integer_);
    case Kind::Pointer:
        return address_.isNull() ? "nullptr" : "0x" + std::to_string(1000 + address_.block * 16);
    case Kind::Function: return "<funkce>";
    case Kind::Aggregate: {
        std::string s = typeName_ == "Vec2" ? "(" : "{";
        for (size_t i = 0; i < elements_.size(); ++i) {
            if (i) s += ", ";
            s += elements_[i].toString();
        }
        s += typeName_ == "Vec2" ? ")" : "}";
        return s;
    }
    }
    return "?";
}

bool Value::operator==(const Value& o) const {
    if (kind_ != o.kind_) {
        if (isNumeric() && o.isNumeric()) {
            if (kind_ != Kind::Double && o.kind_ != Kind::Double) return asInt64() == o.asInt64();
            return asDouble() == o.asDouble();
        }
        return false;
    }
    switch (kind_) {
    case Kind::Void: return true;
    case Kind::Double: return real_ == o.real_;
    case Kind::String: return text_ == o.text_;
    case Kind::Enum:
    case Kind::Object: return typeName_ == o.typeName_ && integer_ == o.integer_;
    case Kind::Pointer: return address_ == o.address_;
    case Kind::Aggregate: return typeName_ == o.typeName_ && elements_ == o.elements_;
    default: return integer_ == o.integer_;
    }
}

} // namespace cpplite
