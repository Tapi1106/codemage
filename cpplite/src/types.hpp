#pragma once

#include "cpplite/value.hpp"

#include <map>
#include <memory>
#include <string>
#include <vector>

namespace cpplite::detail {

struct Type;
using TypeRef = std::shared_ptr<const Type>;

struct StructInfo;
struct EnumInfo;
struct Expr;
struct FunctionDecl;
struct HostClassInfo;

// Statický typ výrazu / proměnné. Instance jsou kanonické (TypeTable), takže
// dva typy jsou stejné právě tehdy, když jsou stejné ukazatele.
struct Type {
    enum class Kind {
        Error,      // typ po chybě – potlačuje navazující chyby
        Void,
        Int,
        UInt,       // unsigned int
        LongLong,   // long long (64 bitů)
        Double,
        Bool,
        Char,
        String,     // std::string
        Enum,       // enum class
        Struct,     // struct/class (vestavěné i vlastní)
        HostClass,  // herní objekt (Mage, World, Enemy, Target)
        Pointer,    // T*
        Array,      // T[N]
        Vector,     // std::vector<T>
        Null,       // typ literálu nullptr
        Function,   // lambda / funkce
        TypeParam,  // parametr šablony (před instanciací)
        Stream,     // std::ostream / std::istream / manipulátor std::endl (M7a)
        Iterator,   // iterátor vectoru / std::array (elem = typ prvku); za běhu stejný jako ukazatel
        SmartPtr,   // std::unique_ptr<T> / std::shared_ptr<T> (elem = T, sharedPtr rozliší)
    };

    Kind kind = Kind::Error;
    std::string name;          // zobrazované jméno, např. "int", "Enemy*", "std::vector<int>"
    TypeRef elem;              // Pointer/Array/Vector: typ prvku
    int arraySize = 0;         // Array
    bool stdArray = false;     // Array: std::array<T, N> (má metody, kopíruje se hodnotou)
    bool pointeeConst = false; // Pointer: const T* (přes ukazatel nejde zapisovat)
    bool sharedPtr = false;    // SmartPtr: shared_ptr (jinak unique_ptr)
    const EnumInfo* enumInfo = nullptr;
    StructInfo* structInfo = nullptr;
    const HostClassInfo* hostInfo = nullptr;
    TypeRef ret;               // Function
    std::vector<TypeRef> params;
    std::vector<bool> paramRefs;   // Function: parametr je T& (předává se adresa)

    bool is(Kind k) const { return kind == k; }
    bool isError() const { return kind == Kind::Error; }
    bool isArithmetic() const {
        return kind == Kind::Int || kind == Kind::UInt || kind == Kind::LongLong || kind == Kind::Double || kind == Kind::Bool ||
               kind == Kind::Char;
    }
    bool isIntegral() const {
        return kind == Kind::Int || kind == Kind::UInt || kind == Kind::LongLong || kind == Kind::Bool || kind == Kind::Char;
    }
    bool isPointerLike() const { return kind == Kind::Pointer || kind == Kind::Null; }
    bool isHostPointer() const;   // Enemy*, Target* – neprůhledný handle herního objektu
    bool isScalar() const { return isArithmetic() || kind == Kind::Enum || isPointerLike(); }
};

struct EnumInfo {
    std::string name;
    std::vector<std::string> values;
    bool scoped = true;   // false = starý enum bez class (hodnoty bez předpony, převod na int)
    int find(const std::string& v) const {
        for (size_t i = 0; i < values.size(); ++i)
            if (values[i] == v) return static_cast<int>(i);
        return -1;
    }
};

struct FunctionDecl;

struct FieldInfo {
    std::string name;
    TypeRef type;
    bool isPublic = true;
    bool isProtected = false;
    const StructInfo* owner = nullptr;   // třída, která člen deklaruje (u zděděných předek)
    bool isConst = false;
    Value initialValue{};              // Void = v deklaraci není výchozí hodnota (nebo ji počítá initExpr)
    const Expr* initExpr = nullptr;    // výchozí inicializátor členu vyhodnocovaný pro každý objekt
    const FunctionDecl* initFn = nullptr;   // kontext (this, rámec) pro initExpr
};

// Nativní metoda vestavěné struktury (např. Vec2::length) nebo herního objektu.
struct NativeMethod {
    std::string name;
    TypeRef ret;
    std::vector<TypeRef> params;
    std::string hostName;     // "Mage.shoot" – volá se přes HostApi
    int nativeId = -1;        // >= 0: implementováno přímo v interpretu
};

struct StructInfo {
    std::string name;
    bool isClass = false;           // class (výchozí private) vs. struct
    bool builtin = false;
    std::vector<FieldInfo> fields;  // včetně zděděných (base první)
    std::vector<NativeMethod> nativeMethods;
    std::vector<FunctionDecl*> methods;       // uživatelské metody
    std::vector<FunctionDecl*> constructors;
    FunctionDecl* destructor = nullptr;
    StructInfo* base = nullptr;
    bool polymorphic = false;       // má virtuální metody
    bool runtimeInit = false;       // některý člen (i vnořený) má inicializátor počítaný za běhu
    bool hasConstMember = false;    // const člen (i vnořený) → přiřazení objektu je zakázané
    bool constNeedsInit = false;    // const člen bez výchozího inicializátoru → T x; nejde
    bool hasUserCtor = false;       // uživatelský (ne = default) nebo explicit konstruktor → není agregát (C++17)
    FunctionDecl* defaultCtor = nullptr;   // konstruktor volatelný bez argumentů
    bool noDefault = false;         // objekt nejde vytvořit bez argumentů (T x; / vector<T>(n))
    std::vector<TypeRef> convertingFrom;   // parametry ne-explicit konstruktorů s jedním argumentem
    // životní cyklus (pravidlo 0/3/5)
    FunctionDecl* copyCtor = nullptr;      // uživatelský S(const S&)
    FunctionDecl* moveCtor = nullptr;      // uživatelský S(S&&)
    FunctionDecl* copyAssign = nullptr;    // uživatelský operator=(const S&)
    FunctionDecl* moveAssign = nullptr;    // uživatelský operator=(S&&)
    bool copyDeleted = false;              // kopírování je smazané (= delete nebo kvůli přesunu)
    bool hasDefaultedCopy = false;         // S(const S&) = default
    bool copyAssignDeleted = false;
    bool needsDtor = false;                // objekt (nebo člen) má destruktor
    bool needsCopyCall = false;            // kopie volá uživatelský kód (konstruktor / operator= / destruktor členů)
    std::shared_ptr<const std::vector<std::string>> fieldNames;

    int findField(const std::string& n) const {
        for (size_t i = fields.size(); i-- > 0;)   // člen potomka zakryje stejnojmenný člen předka
            if (fields[i].name == n) return static_cast<int>(i);
        return -1;
    }
    size_t baseFieldCount = 0;      // prvních N členů patří předkovi
    bool isAbstract = false;        // má neimplementovanou čistě virtuální metodu
    bool virtualDtor = false;
    bool derivesFrom(const StructInfo* other) const {
        for (const StructInfo* s = this; s; s = s->base)
            if (s == other) return true;
        return false;
    }
};

struct HostClassInfo {
    std::string name;
    std::vector<NativeMethod> methods;
};

class TypeTable {
public:
    TypeTable();

    TypeRef error() const { return error_; }
    TypeRef voidType() const { return void_; }
    TypeRef intType() const { return int_; }
    TypeRef uintType() const { return uint_; }
    TypeRef longLongType() const { return llong_; }
    TypeRef ostreamType() const { return ostream_; }
    TypeRef istreamType() const { return istream_; }
    TypeRef endlType() const { return endl_; }
    TypeRef doubleType() const { return double_; }
    TypeRef boolType() const { return bool_; }
    TypeRef charType() const { return char_; }
    TypeRef stringType() const { return string_; }
    TypeRef nullType() const { return null_; }

    TypeRef pointerTo(const TypeRef& elem, bool pointeeConst = false);
    TypeRef arrayOf(const TypeRef& elem, int size);
    TypeRef vectorOf(const TypeRef& elem);
    TypeRef stdArrayOf(const TypeRef& elem, int size);
    TypeRef iteratorOf(const TypeRef& elem);
    TypeRef smartOf(const TypeRef& elem, bool shared);
    TypeRef functionType(const TypeRef& ret, const std::vector<TypeRef>& params, const std::vector<bool>& refs = {});
    TypeRef typeParam(const std::string& name);

    TypeRef addEnum(std::unique_ptr<EnumInfo> info);
    TypeRef addStruct(std::unique_ptr<StructInfo> info);
    TypeRef addHostClass(std::unique_ptr<HostClassInfo> info);

    // Pojmenovaný typ (enum/struct/herní třída) nebo nullptr.
    TypeRef findNamed(const std::string& name) const;

private:
    TypeRef make(Type::Kind kind, std::string name);
    TypeRef intern(Type t);

    TypeRef error_, void_, int_, uint_, llong_, double_, bool_, char_, string_, null_, ostream_, istream_, endl_;
    std::map<std::string, TypeRef> derived_;   // klíč = zobrazované jméno
    std::map<std::string, TypeRef> named_;
    std::vector<std::unique_ptr<EnumInfo>> enums_;
    std::vector<std::unique_ptr<StructInfo>> structs_;
    std::vector<std::unique_ptr<HostClassInfo>> hostClasses_;
};

// Jde hodnotu typu `from` implicitně převést na `to`? (C++ pravidla zjednodušená)
bool isImplicitlyConvertible(const TypeRef& from, const TypeRef& to);
// Cena konverze pro výběr přetížení: 0 = přesná shoda, 1 = povýšení, 2 = konverze, -1 = nelze.
int conversionCost(const TypeRef& from, const TypeRef& to);

} // namespace cpplite::detail
