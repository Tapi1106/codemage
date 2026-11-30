extends GutTest
## M10 (D-072): CompilerBackend – detekce kompilátoru, překlad, spuštění s limitem, testy stdin → stdout.
## Integrační testy běží, jen když je v počítači (nebo v CI) kompilátor; jinak jsou „pending“.

var _compiler := {}
var _all: Array = []


func before_all() -> void:
	_all = CompilerBackend.detect()
	for c in _all:
		gut.p("kompilátor: %s – %s (%s)" % [c.id, c.path, c.version])
	if not _all.is_empty():
		_compiler = _all[0]


func test_distro_family_from_os_release() -> void:
	assert_eq(CompilerBackend.distro_family("NAME=\"Ubuntu\"\nID=ubuntu\nID_LIKE=debian\n"), "apt")
	assert_eq(CompilerBackend.distro_family("NAME=\"CachyOS Linux\"\nID=cachyos\nID_LIKE=\"arch\"\n"), "pacman")
	assert_eq(CompilerBackend.distro_family("ID=fedora\n"), "dnf")
	assert_eq(CompilerBackend.distro_family("ID=\"opensuse-tumbleweed\"\nID_LIKE=\"opensuse suse\"\n"), "zypper")
	assert_eq(CompilerBackend.distro_family("ID=nixos\n"), "")
	assert_eq(CompilerBackend.install_command("pacman"), "sudo pacman -S gcc")
	assert_string_contains(CompilerBackend.install_command("windows"), "winget")


func test_compile_args() -> void:
	var gnu := CompilerBackend.compile_args({"kind": "gnu"}, ["/p/main.cpp"], "/p/build/program")
	assert_eq(gnu, ["-std=c++20", "-Wall", "-Wextra", "-O0", "-g", "/p/main.cpp", "-o", "/p/build/program"])
	var msvc := CompilerBackend.compile_args({"kind": "msvc"}, ["C:/p/main.cpp"], "C:/p/build/program.exe")
	assert_true("/std:c++20" in msvc and "/W4" in msvc and "/utf-8" in msvc)
	assert_eq(msvc.back(), "/Fe:C:/p/build/program.exe")


func test_normalize_output() -> void:
	assert_eq(CompilerBackend.normalize_output("1 \r\n2\n\n"), "1\n2")


func test_compile_and_run_with_stdin() -> void:
	if _compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var files := {"main.cpp": "#include <iostream>\n#include <string>\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::string jmeno;\n    std::cin >> jmeno;\n    std::cout << a + b << \" \" << jmeno << \"\\n\";\n    return a > b ? 3 : 0;\n}\n"}
	for c in _all:   # každý nalezený kompilátor (CI: g++ a clang++ na Linuxu, MinGW a MSVC na Windows)
		var r := CompilerBackend.run_tests(c, "test_m10_sum_" + str(c.id), files, [
			{"stdin": "2 3 Ada\n", "expect_stdout": "5 Ada"},
			{"stdin": "7 1 Řehoř\n", "expect_stdout": "8 Řehoř", "expect_exit": 3}])
		assert_true(r.compiled, str(c.id) + ": " + r.compile_output)
		assert_true(r.passed, str(c.id) + ": " + str(r.results))


func test_program_reading_until_eof_gets_eof() -> void:
	if _compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var files := {"main.cpp": "#include <iostream>\nint main() {\n    int x, s = 0;\n    while (std::cin >> x) s += x;\n    std::cout << s << \"\\n\";\n}\n"}
	var r := CompilerBackend.run_tests(_compiler, "test_m10_eof", files, [{"stdin": "1 2 3 4\n", "expect_stdout": "10"}])
	assert_true(r.passed, str(r))


func test_multi_file_project_links() -> void:
	if _compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var files := {"main.cpp": "#include <iostream>\n#include \"kouzla.h\"\nint main() { std::cout << dvakrat(21) << \"\\n\"; }\n",
		"kouzla.h": "#pragma once\nint dvakrat(int x);\n", "kouzla.cpp": "#include \"kouzla.h\"\nint dvakrat(int x) { return x * 2; }\n"}
	var r := CompilerBackend.run_tests(_compiler, "test_m10_multi", files, [{"expect_stdout": "42"}])
	assert_true(r.passed, str(r))


func test_compile_error_is_reported() -> void:
	if _compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := CompilerBackend.run_tests(_compiler, "test_m10_error", {"main.cpp": "int main() {\n    int x = 1\n    return x;\n}\n"}, [{}])
	assert_false(r.compiled)
	assert_string_contains(r.compile_output.to_lower(), "error")


func test_infinite_loop_times_out_and_output_is_limited() -> void:
	if _compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var files := {"main.cpp": "#include <iostream>\nint main() {\n    while (true) std::cout << \"kouzlo bez konce\\n\";\n}\n"}
	var sources := CompilerBackend.write_project("test_m10_loop", files)
	var comp := CompilerBackend.compile(_compiler, sources, CompilerBackend.exe_path("test_m10_loop"))
	assert_true(comp.ok, comp.output)
	var t0 := Time.get_ticks_msec()
	var r := CompilerBackend.run(comp.exe, "", 1000, 4096)
	assert_true(r.timed_out, "nekonečný cyklus se ukončí")
	assert_true(r.truncated)
	assert_true(r.stdout.length() <= 4096)
	assert_lt(Time.get_ticks_msec() - t0, 5000)


## CI na Windows: cl.exe po sobě nechá běžet pomocné procesy (vctip.exe – telemetrie VS, mspdbsrv.exe), které drží
## zděděný výstup kroku a krok pak čeká desítky minut. Hra sama je nezabíjí (mohly by patřit hráčovu Visual Studiu).
func after_all() -> void:
	CompilerBackend.ci_cleanup()

