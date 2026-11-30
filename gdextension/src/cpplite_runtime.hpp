#pragma once

#include <cpplite/cpplite.hpp>

#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/callable.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/string.hpp>

namespace codemage {

// Most mezi GDScriptem a interpretem cpplite.
//
//   var rt := CppLiteRuntime.new()
//   rt.set_host(_on_host_call)            # func _on_host_call(fn: String, args: Array) -> Variant
//   var c := rt.compile(source, {"phase": 3}, "cs")
//   if c.ok: var r := rt.run("cast", [mage_id, world_id])
class CppLiteRuntime : public godot::RefCounted {
    GDCLASS(CppLiteRuntime, godot::RefCounted)

public:
    godot::Dictionary compile(const godot::String& source, const godot::Dictionary& flags, const godot::String& language);
    godot::Dictionary run(const godot::String& entry, const godot::Array& args, const godot::Dictionary& limits);
    godot::Dictionary familiar_step(const godot::Callable& host, bool finish);
    void set_host(const godot::Callable& host);
    godot::Callable get_host() const { return host_; }

    bool is_compiled() const { return compiled_ && program_.ok(); }
    bool has_function(const godot::String& name) const;
    int count_statements(const godot::String& function) const;
    godot::Array used_constructs() const;
    godot::String explain_line(int line) const;
    godot::Dictionary run_tests(const godot::String& entry, const godot::Array& tests, const godot::Dictionary& constraints);

    static int token_diff(const godot::String& before, const godot::String& after);
    static godot::Dictionary make_struct(const godot::String& type);
    static godot::Dictionary flags_for_phase(int phase);
    static godot::String version();

protected:
    static void _bind_methods();

private:
    cpplite::Program program_;
    std::shared_ptr<cpplite::FamiliarSession> familiar_;
    bool compiled_ = false;
    godot::Callable host_;
};

} // namespace codemage
