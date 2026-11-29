#include "cpplite_runtime.hpp"

#include "variant_convert.hpp"

#include <godot_cpp/core/class_db.hpp>

using namespace godot;

namespace codemage {

namespace {

// HostApi, které volání herního API předává do GDScriptu přes Callable.
class CallableHost : public cpplite::HostApi {
public:
    explicit CallableHost(const Callable& callable) : callable_(callable) {}

    cpplite::Value call(const std::string& fn, const std::vector<cpplite::Value>& args) override {
        if (!callable_.is_valid()) {
            if (fn == "print") return {};
            throw cpplite::HostError("no game host is connected (call set_host first)");
        }
        Array gdArgs;
        for (const auto& a : args) gdArgs.push_back(toVariant(a));
        Array callArgs;
        callArgs.push_back(toGodot(fn));
        callArgs.push_back(gdArgs);
        Variant result = callable_.callv(callArgs);
        // Hostitel může ohlásit chybu vrácením { "_error": "zpráva" }.
        if (result.get_type() == Variant::DICTIONARY) {
            Dictionary d = result;
            if (d.has("_error")) throw cpplite::HostError(toStd(d["_error"]));
        }
        return fromVariant(result);
    }

private:
    Callable callable_;
};

const char* errorKindName(cpplite::RuntimeErrorKind k) {
    using K = cpplite::RuntimeErrorKind;
    switch (k) {
    case K::None: return "";
    case K::StepLimit: return "step_limit";
    case K::DepthLimit: return "depth_limit";
    case K::HeapLimit: return "heap_limit";
    case K::Segfault: return "segfault";
    case K::DivisionByZero: return "division_by_zero";
    case K::MissingReturn: return "missing_return";
    case K::HostFailure: return "host_failure";
    case K::BadEntry: return "bad_entry";
    case K::InvalidProgram: return "invalid_program";
    }
    return "unknown";
}

cpplite::FeatureFlags parseFlags(const Dictionary& d) {
    cpplite::FeatureFlags f = d.has("phase") ? cpplite::FeatureFlags::forPhase(static_cast<int>(d["phase"]))
                                             : cpplite::FeatureFlags::all();
    auto read = [&](const char* key, bool& field) {
        if (d.has(key)) field = d[key];
    };
    read("conditions", f.conditions);
    read("loops", f.loops);
    read("functions", f.functions);
    read("strings", f.strings);
    read("arrays", f.arrays);
    read("references", f.references);
    read("pointers", f.pointers);
    read("classes", f.classes);
    read("templates", f.templates);
    read("lambdas", f.lambdas);
    return f;
}

Dictionary flagsToDictionary(const cpplite::FeatureFlags& f) {
    Dictionary d;
    d["conditions"] = f.conditions;
    d["loops"] = f.loops;
    d["functions"] = f.functions;
    d["strings"] = f.strings;
    d["arrays"] = f.arrays;
    d["references"] = f.references;
    d["pointers"] = f.pointers;
    d["classes"] = f.classes;
    d["templates"] = f.templates;
    d["lambdas"] = f.lambdas;
    return d;
}

} // namespace

void CppLiteRuntime::_bind_methods() {
    ClassDB::bind_method(D_METHOD("compile", "source", "flags", "language"), &CppLiteRuntime::compile,
                         DEFVAL(Dictionary()), DEFVAL("cs"));
    ClassDB::bind_method(D_METHOD("run", "entry", "args", "limits"), &CppLiteRuntime::run, DEFVAL(Array()),
                         DEFVAL(Dictionary()));
    ClassDB::bind_method(D_METHOD("set_host", "host"), &CppLiteRuntime::set_host);
    ClassDB::bind_method(D_METHOD("get_host"), &CppLiteRuntime::get_host);
    ClassDB::bind_method(D_METHOD("is_compiled"), &CppLiteRuntime::is_compiled);
    ClassDB::bind_method(D_METHOD("has_function", "name"), &CppLiteRuntime::has_function);
    ClassDB::bind_method(D_METHOD("count_statements", "function"), &CppLiteRuntime::count_statements, DEFVAL(""));
    ClassDB::bind_static_method("CppLiteRuntime", D_METHOD("token_diff", "before", "after"), &CppLiteRuntime::token_diff);
    ClassDB::bind_static_method("CppLiteRuntime", D_METHOD("make_struct", "type"), &CppLiteRuntime::make_struct);
    ClassDB::bind_static_method("CppLiteRuntime", D_METHOD("flags_for_phase", "phase"), &CppLiteRuntime::flags_for_phase);
    ClassDB::bind_static_method("CppLiteRuntime", D_METHOD("version"), &CppLiteRuntime::version);
}

Dictionary CppLiteRuntime::compile(const String& source, const Dictionary& flags, const String& language) {
    std::vector<cpplite::Diagnostic> diags;
    cpplite::Language lang = language == "en" ? cpplite::Language::English : cpplite::Language::Czech;
    program_ = cpplite::Program::compile(toStd(source), parseFlags(flags), diags, lang);
    compiled_ = true;

    Dictionary result;
    Array list;
    for (const auto& d : diags) list.push_back(diagnosticToDictionary(d));
    result["ok"] = program_.ok();
    result["diagnostics"] = list;
    result["statements"] = cpplite::countStatements(program_);
    return result;
}

Dictionary CppLiteRuntime::run(const String& entry, const Array& args, const Dictionary& limits) {
    cpplite::RunLimits lim;
    if (limits.has("max_steps")) lim.maxSteps = limits["max_steps"];
    if (limits.has("max_depth")) lim.maxDepth = limits["max_depth"];
    if (limits.has("max_heap_blocks")) lim.maxHeapBlocks = limits["max_heap_blocks"];
    if (limits.has("seed")) lim.seed = static_cast<uint64_t>(static_cast<int64_t>(limits["seed"]));

    std::vector<cpplite::Value> values;
    for (int64_t i = 0; i < args.size(); ++i) values.push_back(fromVariant(args[i]));

    CallableHost host(host_);
    cpplite::RunResult r = cpplite::run(program_, toStd(entry), std::move(values), host, lim);

    Dictionary result;
    Array errors;
    for (const auto& d : r.errors) errors.push_back(diagnosticToDictionary(d));
    Array refs;
    for (const auto& v : r.refArgs) refs.push_back(toVariant(v));
    result["ok"] = r.ok();
    result["return_value"] = toVariant(r.returnValue);
    result["errors"] = errors;
    result["error_kind"] = errorKindName(r.error);
    result["steps"] = r.stepsUsed;
    result["output"] = toGodot(r.output);
    result["ref_args"] = refs;
    result["leaked_blocks"] = r.leakedBlocks;
    return result;
}

void CppLiteRuntime::set_host(const Callable& host) { host_ = host; }

bool CppLiteRuntime::has_function(const String& name) const { return compiled_ && program_.hasFunction(toStd(name)); }

int CppLiteRuntime::count_statements(const String& function) const {
    if (!compiled_) return 0;
    return function.is_empty() ? cpplite::countStatements(program_) : cpplite::countStatements(program_, toStd(function));
}

int CppLiteRuntime::token_diff(const String& before, const String& after) {
    return cpplite::tokenDiff(toStd(before), toStd(after));
}

Dictionary CppLiteRuntime::make_struct(const String& type) {
    Variant v = toVariant(cpplite::Program::makeStruct(toStd(type)));
    return v.get_type() == Variant::DICTIONARY ? Dictionary(v) : Dictionary();
}

Dictionary CppLiteRuntime::flags_for_phase(int phase) { return flagsToDictionary(cpplite::FeatureFlags::forPhase(phase)); }

String CppLiteRuntime::version() { return String(cpplite::version()); }

} // namespace codemage
