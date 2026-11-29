#pragma once

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace cpplite {

// Adresa místa v simulované paměti: blok + generace (kvůli detekci dangling ukazatelů)
// + cesta uvnitř agregátu (index pole / pole struktury).
struct Address {
    int block = -1;                 // -1 = nullptr
    std::uint32_t generation = 0;
    std::vector<int> path;

    bool isNull() const { return block < 0; }
    bool operator==(const Address& other) const {
        return block == other.block && generation == other.generation && path == other.path;
    }
};

// Hodnota za běhu interpretu. Má hodnotovou sémantiku (kopíruje se jako v C++).
class Value {
public:
    enum class Kind : std::uint8_t {
        Void,       // žádná hodnota
        Int,        // int (32 bitů)
        UInt,       // unsigned int (32 bitů, přetáčí se podle definice)
        Int64,      // long long (64 bitů)
        Double,     // double
        Bool,       // bool
        Char,       // char
        String,     // std::string
        Enum,       // enum class (typ + pořadí)
        Object,     // handle na herní objekt (Mage, Enemy, ...); handle 0 = nullptr
        Pointer,    // ukazatel do simulované paměti
        Aggregate,  // struct / pole / std::vector
        Function,   // lambda / ukazatel na funkci
    };

    Value() = default;

    static Value fromInt(std::int32_t v);
    static Value fromUInt(std::uint32_t v);
    static Value fromInt64(std::int64_t v);
    static Value fromDouble(double v);
    static Value fromBool(bool v);
    static Value fromChar(char v);
    static Value fromString(std::string v);
    static Value enumValue(std::string type, int ordinal);
    static Value object(std::string type, std::int64_t handle);
    static Value pointer(Address address, std::string pointeeType = {});
    // Chytrý ukazatel (M7a): 1 = std::unique_ptr, 2 = std::shared_ptr. Jinak se chová jako ukazatel.
    static Value smartPointer(Address address, std::string pointeeType, std::uint8_t kind);
    std::uint8_t smartKind() const { return smart_; }
    static Value null();
    static Value aggregate(std::string type, std::vector<Value> elements,
                           std::shared_ptr<const std::vector<std::string>> fieldNames = nullptr);
    static Value vec2(double x, double y);
    static Value function(int id, std::shared_ptr<const std::vector<Value>> captures = nullptr);

    Kind kind() const { return kind_; }
    bool isVoid() const { return kind_ == Kind::Void; }
    bool isNumeric() const;

    std::int32_t asInt() const;     // převede i z double/bool/char
    std::uint32_t asUInt() const;   // převod na unsigned (C++: modulo 2^32)
    std::int64_t asInt64() const;   // převod na long long
    double asDouble() const;        // převede i z int/bool/char
    bool asBool() const;            // převede čísla i ukazatele (C++ pravidla)
    char asChar() const;
    const std::string& asString() const { return text_; }
    std::string& asString() { return text_; }

    // Enum / Object / Aggregate: název typu.
    const std::string& typeName() const { return typeName_; }
    int enumOrdinal() const { return static_cast<int>(integer_); }
    std::int64_t handle() const { return integer_; }
    bool isNullObject() const { return kind_ == Kind::Object && integer_ == 0; }

    const Address& address() const { return address_; }
    int functionId() const { return static_cast<int>(integer_); }
    const std::vector<Value>* captures() const { return captures_.get(); }

    std::vector<Value>& elements() { return elements_; }
    const std::vector<Value>& elements() const { return elements_; }
    const std::vector<std::string>* fieldNames() const { return fieldNames_.get(); }
    std::shared_ptr<const std::vector<std::string>> sharedFieldNames() const { return fieldNames_; }

    // Přístup k poli struktury podle jména (pro hostitele a testy). Vyhodí std::out_of_range.
    const Value& field(const std::string& name) const;
    Value& field(const std::string& name);
    bool hasField(const std::string& name) const;

    // Textová podoba pro print() a ladění.
    std::string toString() const;

    bool operator==(const Value& other) const;
    bool operator!=(const Value& other) const { return !(*this == other); }

private:
    Kind kind_ = Kind::Void;
    std::int64_t integer_ = 0;   // int, bool, char, enum ordinal, handle, function id
    double real_ = 0.0;
    std::string text_;           // string
    std::string typeName_;       // enum/object/aggregate/pointer target type
    Address address_;
    std::vector<Value> elements_;
    std::shared_ptr<const std::vector<std::string>> fieldNames_;
    std::shared_ptr<const std::vector<Value>> captures_;
    std::uint8_t smart_ = 0;     // 0 = obyčejný ukazatel, 1 = unique_ptr, 2 = shared_ptr
};

} // namespace cpplite
