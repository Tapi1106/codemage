#include "types.hpp"

namespace cpplite::detail {

bool Type::isHostPointer() const {
    return kind == Kind::Pointer && elem && elem->kind == Kind::HostClass;
}

TypeTable::TypeTable() {
    error_ = make(Type::Kind::Error, "<chyba>");
    void_ = make(Type::Kind::Void, "void");
    int_ = make(Type::Kind::Int, "int");
    uint_ = make(Type::Kind::UInt, "unsigned int");
    llong_ = make(Type::Kind::LongLong, "long long");
    double_ = make(Type::Kind::Double, "double");
    bool_ = make(Type::Kind::Bool, "bool");
    char_ = make(Type::Kind::Char, "char");
    string_ = make(Type::Kind::String, "std::string");
    null_ = make(Type::Kind::Null, "nullptr_t");
    ostream_ = make(Type::Kind::Stream, "std::ostream");
    istream_ = make(Type::Kind::Stream, "std::istream");
    endl_ = make(Type::Kind::Stream, "std::endl");
}

TypeRef TypeTable::make(Type::Kind kind, std::string name) {
    auto t = std::make_shared<Type>();
    t->kind = kind;
    t->name = std::move(name);
    return t;
}

TypeRef TypeTable::intern(Type t) {
    auto it = derived_.find(t.name);
    if (it != derived_.end()) return it->second;
    auto ref = std::make_shared<const Type>(std::move(t));
    derived_.emplace(ref->name, ref);
    return ref;
}

TypeRef TypeTable::pointerTo(const TypeRef& elem, bool pointeeConst) {
    Type t;
    t.kind = Type::Kind::Pointer;
    t.name = (pointeeConst ? "const " : "") + elem->name + "*";
    t.elem = elem;
    t.pointeeConst = pointeeConst;
    return intern(std::move(t));
}

TypeRef TypeTable::arrayOf(const TypeRef& elem, int size) {
    Type t;
    t.kind = Type::Kind::Array;
    t.name = elem->name + "[" + std::to_string(size) + "]";
    t.elem = elem;
    t.arraySize = size;
    return intern(std::move(t));
}

TypeRef TypeTable::stdArrayOf(const TypeRef& elem, int size) {
    Type t;
    t.kind = Type::Kind::Array;
    t.name = "std::array<" + elem->name + ", " + std::to_string(size) + ">";
    t.elem = elem;
    t.arraySize = size;
    t.stdArray = true;
    return intern(std::move(t));
}

TypeRef TypeTable::smartOf(const TypeRef& elem, bool shared) {
    Type t;
    t.kind = Type::Kind::SmartPtr;
    t.name = std::string(shared ? "std::shared_ptr<" : "std::unique_ptr<") + elem->name + ">";
    t.elem = elem;
    t.sharedPtr = shared;
    return intern(std::move(t));
}

TypeRef TypeTable::iteratorOf(const TypeRef& elem) {
    Type t;
    t.kind = Type::Kind::Iterator;
    t.name = "iterator<" + elem->name + ">";
    t.elem = elem;
    return intern(std::move(t));
}

TypeRef TypeTable::vectorOf(const TypeRef& elem) {
    Type t;
    t.kind = Type::Kind::Vector;
    t.name = "std::vector<" + elem->name + ">";
    t.elem = elem;
    return intern(std::move(t));
}

TypeRef TypeTable::functionType(const TypeRef& ret, const std::vector<TypeRef>& params, const std::vector<bool>& refs) {
    Type t;
    t.kind = Type::Kind::Function;
    t.name = "std::function<" + ret->name + "(";
    for (size_t i = 0; i < params.size(); ++i) {
        if (i) t.name += ", ";
        t.name += params[i]->name;
        if (i < refs.size() && refs[i]) t.name += "&";
    }
    t.name += ")>";
    t.ret = ret;
    t.params = params;
    t.paramRefs = refs;
    t.paramRefs.resize(params.size(), false);
    return intern(std::move(t));
}

TypeRef TypeTable::typeParam(const std::string& name) {
    Type t;
    t.kind = Type::Kind::TypeParam;
    t.name = "$" + name;
    return intern(std::move(t));
}

TypeRef TypeTable::addEnum(std::unique_ptr<EnumInfo> info) {
    auto t = std::make_shared<Type>();
    t->kind = Type::Kind::Enum;
    t->name = info->name;
    t->enumInfo = info.get();
    named_[info->name] = t;
    enums_.push_back(std::move(info));
    return t;
}

TypeRef TypeTable::addStruct(std::unique_ptr<StructInfo> info) {
    auto t = std::make_shared<Type>();
    t->kind = Type::Kind::Struct;
    t->name = info->name;
    t->structInfo = info.get();
    named_[info->name] = t;
    structs_.push_back(std::move(info));
    return t;
}

TypeRef TypeTable::addHostClass(std::unique_ptr<HostClassInfo> info) {
    auto t = std::make_shared<Type>();
    t->kind = Type::Kind::HostClass;
    t->name = info->name;
    t->hostInfo = info.get();
    named_[info->name] = t;
    hostClasses_.push_back(std::move(info));
    return t;
}

TypeRef TypeTable::findNamed(const std::string& name) const {
    auto it = named_.find(name);
    return it == named_.end() ? nullptr : it->second;
}

int conversionCost(const TypeRef& from, const TypeRef& to) {
    if (!from || !to) return -1;
    if (from == to) return 0;
    if (from->isError() || to->isError()) return 0;
    using K = Type::Kind;
    // starý enum (bez class) se implicitně převádí na celé číslo, opačně ne – jako v C++
    if (from->kind == K::Enum && from->enumInfo && !from->enumInfo->scoped && to->isArithmetic() && to->kind != K::Bool) return 2;
    if (from->isArithmetic() && to->isArithmetic()) {
        // char/bool -> int je integrální povýšení (C++ [conv.prom]) – vyhrává nad převodem na double: f('a') zavolá f(int)
        bool smallInt = from->kind == K::Char || from->kind == K::Bool;
        if (smallInt && to->kind == K::Int) return 1;
        // int -> double je „povýšení“, double -> int zužující konverze.
        if (from->kind == K::Double && to->kind != K::Double) return 3;
        if (to->kind == K::Double) return smallInt ? 2 : 1;
        return 2;
    }
    if (from->kind == K::Null && to->kind == K::Pointer) return 1;
    // pole se převede na ukazatel na svůj první prvek (int a[3]; int* p = a;)
    if (from->kind == K::Array && !from->stdArray && to->kind == K::Pointer && from->elem == to->elem) return 1;
    if (from->kind == K::Null && to->kind == K::SmartPtr) return 1;
    // unique_ptr<Potomek> -> unique_ptr<Predek> (stejně shared_ptr)
    if (from->kind == K::SmartPtr && to->kind == K::SmartPtr && from->sharedPtr == to->sharedPtr && from->elem->structInfo &&
        to->elem->structInfo && from->elem->structInfo->derivesFrom(to->elem->structInfo))
        return 2;
    if (from->kind == K::Pointer && to->kind == K::Bool) return 3;
    if (from->kind == K::Pointer && to->kind == K::Pointer) {
        // přes ukazatel na const nejde získat ukazatel, kterým by šlo zapisovat
        if (from->pointeeConst && !to->pointeeConst) return -1;
        if (from->elem == to->elem) return 1;   // T* -> const T*
        // ukazatel na potomka -> ukazatel na předka
        if (from->elem->structInfo && to->elem->structInfo &&
            from->elem->structInfo->derivesFrom(to->elem->structInfo))
            return 2;
        if (to->elem->kind == K::Void) return 2;
        return -1;
    }
    if (from->kind == K::Struct && to->kind == K::Struct && from->structInfo &&
        from->structInfo->derivesFrom(to->structInfo))
        return 2;
    // uživatelský převod konvertujícím konstruktorem (S s = 3;) – jen jeden, za ním standardní převody
    if (to->kind == K::Struct && to->structInfo && !to->structInfo->convertingFrom.empty()) {
        for (const TypeRef& p : to->structInfo->convertingFrom)
            if (p == from || (from->kind != K::Struct && p->kind != K::Struct && conversionCost(from, p) >= 0)) return 5;
    }
    // const char* literál -> std::string
    if (to->kind == K::String && from->kind == K::Pointer && from->elem->kind == K::Char) return 2;
    if (from->kind == K::Function && to->kind == K::Function) {
        if (from->params.size() != to->params.size()) return -1;
        return 2;
    }
    return -1;
}

bool isImplicitlyConvertible(const TypeRef& from, const TypeRef& to) {
    return conversionCost(from, to) >= 0;
}

} // namespace cpplite::detail
