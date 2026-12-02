#include "cpplite_runtime.hpp"

#include "variant_convert.hpp"

#include <godot_cpp/classes/ref.hpp>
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
    case K::Overflow: return "overflow";
    case K::Uninitialized: return "uninitialized";
    case K::UncaughtException: return "uncaught_exception";
    case K::MemoryLeak: return "memory_leak";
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
    if (d.has("api")) {
        Array api = d["api"];
        for (int64_t i = 0; i < api.size(); ++i) f.allowedApi.push_back(toStd(api[i]));
    }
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
    ClassDB::bind_method(D_METHOD("familiar_step", "host", "finish"), &CppLiteRuntime::familiar_step);
    ClassDB::bind_method(D_METHOD("compile", "source", "flags", "language"), &CppLiteRuntime::compile,
                         DEFVAL(Dictionary()), DEFVAL("cs"));
    ClassDB::bind_method(D_METHOD("run", "entry", "args", "limits"), &CppLiteRuntime::run, DEFVAL(Array()),
                         DEFVAL(Dictionary()));
    ClassDB::bind_method(D_METHOD("set_host", "host"), &CppLiteRuntime::set_host);
    ClassDB::bind_method(D_METHOD("get_host"), &CppLiteRuntime::get_host);
    ClassDB::bind_method(D_METHOD("is_compiled"), &CppLiteRuntime::is_compiled);
    ClassDB::bind_method(D_METHOD("has_function", "name"), &CppLiteRuntime::has_function);
    ClassDB::bind_method(D_METHOD("count_statements", "function"), &CppLiteRuntime::count_statements, DEFVAL(""));
    ClassDB::bind_method(D_METHOD("used_constructs"), &CppLiteRuntime::used_constructs);
    ClassDB::bind_method(D_METHOD("explain_line", "line"), &CppLiteRuntime::explain_line);
    ClassDB::bind_method(D_METHOD("run_tests", "entry", "tests", "constraints"), &CppLiteRuntime::run_tests, DEFVAL(Dictionary()));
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
    if (limits.has("trace")) lim.trace = limits["trace"];
    if (limits.has("trace_statements")) lim.traceStatements = limits["trace_statements"];
    if (limits.has("keep_familiar")) lim.keepFamiliar = limits["keep_familiar"];
    if (limits.has("max_trace")) lim.maxTrace = limits["max_trace"];
    if (limits.has("input")) lim.input = toStd(limits["input"]);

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
    if (r.familiar) {
        Ref<CppLiteRuntime> helper;
        helper.instantiate();
        helper->familiar_ = std::move(r.familiar);
        result["familiar"] = helper;
    }
    Dictionary stats;
    stats["actions"] = r.stats.actions;
    stats["loop_iterations"] = r.stats.maxProductiveIterations;
    stats["nested_loops"] = r.stats.nestedProductiveLoops;
    stats["recursion_depth"] = r.stats.maxRecursionDepth;
    stats["recursive_actions"] = r.stats.recursiveActions;
    result["stats"] = stats;
    if (lim.trace) {
        Array trace;
        for (const auto& t : r.trace) {
            Dictionary e;
            e["line"] = t.line;
            e["step"] = t.step;
            e["depth"] = t.depth;
            e["function"] = toGodot(t.function);
            e["name"] = toGodot(t.name);
            e["type"] = toGodot(t.type);
            e["value"] = toGodot(t.value);
            e["declaration"] = t.declaration;
            e["statement"] = t.statement;
            if (!t.condition.empty()) e["condition"] = String::utf8(t.condition.c_str());
            trace.push_back(e);
        }
        result["trace"] = trace;
        result["trace_truncated"] = r.traceTruncated;
    }
    return result;
}

Dictionary CppLiteRuntime::familiar_step(const Callable& callback, bool finish) {
    Dictionary result;
    if (!familiar_) {
        result["ok"] = false;
        result["errors"] = Array();
        return result;
    }
    CallableHost host(callback);
    auto run = finish ? familiar_->finish(host) : familiar_->update(host);
    if (finish || !run.ok()) familiar_.reset();
    Array errors;
    for (const auto& error : run.errors) errors.push_back(diagnosticToDictionary(error));
    result["ok"] = run.ok();
    result["errors"] = errors;
    return result;
}

String CppLiteRuntime::explain_line(int line) const {
    if (!compiled_) return String();
    return toGodot(cpplite::explainLine(program_, line));
}

void CppLiteRuntime::set_host(const Callable& host) { host_ = host; }

bool CppLiteRuntime::has_function(const String& name) const { return compiled_ && program_.hasFunction(toStd(name)); }

int CppLiteRuntime::count_statements(const String& function) const {
    if (!compiled_) return 0;
    return function.is_empty() ? cpplite::countStatements(program_) : cpplite::countStatements(program_, toStd(function));
}

Array CppLiteRuntime::used_constructs() const {
    Array out;
    if (!compiled_) return out;
    for (const auto& c : cpplite::usedConstructs(program_)) out.push_back(toGodot(c));
    return out;
}

// Testy úkolu. tests = [{args, expect?, expect_output?, visible?, category?}], constraints = {max_statements,
// max_steps, must_use, forbidden}. Očekávaná struktura (Dictionary) se porovná jen v uvedených polích.
Dictionary CppLiteRuntime::run_tests(const String& entry, const Array& tests, const Dictionary& constraints) {
    std::vector<cpplite::TestCase> cases;
    std::vector<Dictionary> partial(static_cast<size_t>(tests.size()));
    for (int64_t i = 0; i < tests.size(); ++i) {
        Dictionary t = tests[i];
        cpplite::TestCase tc;
        Array args = t.get("args", Array());
        for (int64_t k = 0; k < args.size(); ++k) tc.args.push_back(fromVariant(args[k]));
        if (t.has("expect")) {
            Variant e = t["expect"];
            if (e.get_type() == Variant::DICTIONARY) partial[static_cast<size_t>(i)] = e;
            else tc.expect = fromVariant(e);
        }
        if (t.has("expect_output")) tc.expectOutput = toStd(t["expect_output"]);
        tc.visible = t.get("visible", true);
        tc.category = toStd(t.get("category", ""));
        cases.push_back(std::move(tc));
    }
    cpplite::TestConstraints c;
    c.maxStatements = constraints.get("max_statements", -1);
    c.maxSteps = constraints.get("max_steps", 100000);
    Array must = constraints.get("must_use", Array());
    for (int64_t i = 0; i < must.size(); ++i) c.mustUse.push_back(toStd(must[i]));
    Array forb = constraints.get("forbidden", Array());
    for (int64_t i = 0; i < forb.size(); ++i) c.forbidden.push_back(toStd(forb[i]));
    c.noLeaks = constraints.get("no_leaks", false);

    CallableHost host(host_);
    cpplite::TestRunResult r = cpplite::runTests(program_, toStd(entry), cases, c, host);
    Dictionary out;
    Array results;
    bool all = r.constraintViolations.empty();
    for (size_t i = 0; i < r.results.size(); ++i) {
        const auto& tr = r.results[i];
        Dictionary d;
        bool passed = tr.passed;
        Variant actual = toVariant(tr.actual);
        if (!partial[i].is_empty()) {
            passed = tr.error == cpplite::RuntimeErrorKind::None && actual.get_type() == Variant::DICTIONARY;
            if (passed) {
                Dictionary a = actual;
                Array keys = partial[i].keys();
                for (int64_t k = 0; k < keys.size(); ++k)
                    if (keys[k] != Variant("_type") && String(a.get(keys[k], Variant())) != String(partial[i][keys[k]])) passed = false;
            }
        }
        all = all && passed;
        d["passed"] = passed;
        d["visible"] = tr.visible;
        d["category"] = toGodot(tr.category);
        d["actual"] = actual;
        d["actual_output"] = toGodot(tr.actualOutput);
        d["error_kind"] = errorKindName(tr.error);
        d["message"] = toGodot(tr.message);
        results.push_back(d);
    }
    Array violations;
    for (const auto& v : r.constraintViolations) violations.push_back(toGodot(v));
    out["passed"] = all;
    out["results"] = results;
    out["violations"] = violations;
    out["statements"] = r.statements;
    return out;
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
