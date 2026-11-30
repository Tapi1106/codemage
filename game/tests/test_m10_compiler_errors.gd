extends GutTest
## M10 (D-073): rozbor hlášek g++ / clang++ / MSVC a česká vysvětlení. Ukázky jsou skutečné výstupy kompilátorů.

const GPP := """a.cpp: In function 'int main()':
a.cpp:7:5: error: expected ',' or ';' before 'std'
    7 |     std::cout << y << std::endl;
      |     ^~~
a.cpp:9:10: error: 'vector' is not a member of 'std'
a.cpp:2:1: note: 'std::vector' is defined in header '<vector>'; did you forget to '#include <vector>'?
a.cpp:10:25: error: 'v' was not declared in this scope
a.cpp:5:9: warning: unused variable 'nepouzita' [-Wunused-variable]
a.cpp:3:33: warning: control reaches end of non-void function [-Wreturn-type]
"""
const GPP_LINK := """/usr/bin/ld: /tmp/cckGa6d0.o: in function `main':
c.cpp:(.text+0xe): undefined reference to `dvakrat(int)'
collect2: error: ld returned 1 exit status
"""
const CLANG := """a.cpp:6:14: error: expected ';' at end of declaration
a.cpp:9:10: error: no member named 'vector' in namespace 'std'
d.cpp:2:13: error: use of undeclared identifier 'cout'; did you mean 'std::cout'?
b.cpp:1:10: fatal error: 'nic.h' file not found
"""
const MSVC := """main.cpp
C:\\Users\\Ada\\projekt\\main.cpp(6): error C2143: syntax error: missing ';' before 'std::cout'
C:\\Users\\Ada\\projekt\\main.cpp(10,25): error C2065: 'v': undeclared identifier
C:\\Users\\Ada\\projekt\\main.cpp(5): warning C4101: 'nepouzita': unreferenced local variable
main.obj : error LNK2019: unresolved external symbol "int __cdecl dvakrat(int)" (?dvakrat@@YAHH@Z) referenced in function main
program.exe : fatal error LNK1120: 1 unresolved externals
"""


func test_gpp_errors_and_warnings() -> void:
	var d := CompilerErrors.parse(GPP)
	assert_eq(d.size(), 5)
	assert_eq([d[0].line, d[0].col, d[0].severity, d[0].rule], [7, 5, "error", "missing_semicolon"])
	assert_eq(d[1].rule, "missing_std_header")
	assert_string_contains(d[1].explanation_cs, "std::vector")
	assert_eq(d[1].notes.size(), 1, "poznámka patří k předchozí chybě")
	assert_eq(d[2].rule, "undeclared")
	assert_string_contains(d[2].explanation_cs, "v tady neexistuje")
	assert_eq([d[3].severity, d[3].rule], ["warning", "unused_variable"])
	assert_string_contains(d[3].explanation_cs, "nepouzita")
	assert_eq(d[4].rule, "no_return")
	assert_eq(CompilerErrors.summary(d), {"errors": 3, "warnings": 2, "linker": false})


func test_gpp_linker_error() -> void:
	var d := CompilerErrors.parse(GPP_LINK)
	assert_eq(d[0].rule, "undefined_reference")
	assert_eq(d[0].stage, "linker")
	assert_string_contains(d[0].explanation_cs, "dvakrat(int)")
	assert_true(CompilerErrors.summary(d).linker, "jen chyby linkeru")


func test_clang_errors() -> void:
	var d := CompilerErrors.parse(CLANG)
	assert_eq(d.map(func(x): return x.rule), ["missing_semicolon", "missing_std_header", "missing_std_prefix", "missing_include_file"])
	assert_string_contains(d[2].explanation_cs, "std::cout")


func test_msvc_errors() -> void:
	var d := CompilerErrors.parse(MSVC)
	assert_eq(d.map(func(x): return x.rule), ["missing_semicolon", "undeclared", "unused_variable", "undefined_reference", "linker_failed"])
	assert_eq([d[1].file, d[1].line, d[1].col], ["main.cpp", 10, 25])
	assert_eq(d[3].stage, "linker")
	assert_string_contains(d[3].explanation_cs, "dvakrat")


func test_real_compiler_output_is_explained() -> void:
	var all := CompilerBackend.detect()
	if all.is_empty():
		pending("v počítači není kompilátor C++")
		return
	for c in all:
		var r := CompilerBackend.run_tests(c, "test_m10_err_" + str(c.id), {"main.cpp": "#include <iostream>\nint main() {\n    int x = 1\n    std::cout << x;\n}\n"}, [{}])
		var d := CompilerErrors.parse(r.compile_output)
		assert_false(d.is_empty(), str(c.id) + ": " + r.compile_output)
		assert_true(d.any(func(x): return x.rule == "missing_semicolon"), str(c.id) + ": " + str(d))
		r = CompilerBackend.run_tests(c, "test_m10_link_" + str(c.id), {"main.cpp": "int dvakrat(int x);\nint main() { return dvakrat(2); }\n"}, [{}])
		d = CompilerErrors.parse(r.compile_output)
		assert_true(CompilerErrors.summary(d).linker, str(c.id) + ": " + r.compile_output)


## CI na Windows: cl.exe po sobě nechá běžet pomocné procesy (vctip.exe – telemetrie VS, mspdbsrv.exe), které drží
## zděděný výstup kroku a krok pak čeká desítky minut. Hra sama je nezabíjí (mohly by patřit hráčovu Visual Studiu).
func after_all() -> void:
	CompilerBackend.ci_cleanup()



func test_typographic_quotes_from_utf8_locale() -> void:
	var d := CompilerErrors.parse("main.cpp:4:5: error: expected ‘,’ or ‘;’ before ‘std’\nmain.cpp:9:10: error: ‘vector’ is not a member of ‘std’\n")
	assert_eq(d.map(func(x): return x.rule), ["missing_semicolon", "missing_std_header"])
	assert_string_contains(d[1].explanation_cs, "std::vector")
