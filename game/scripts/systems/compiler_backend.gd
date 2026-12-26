class_name CompilerBackend
extends RefCounted
## 2. dějství (M10, D-034, D-072): skutečný kompilátor v počítači hráče.
## Jediné místo ve hře s platformním kódem: detekce g++ / clang++ / MinGW / MSVC, překlad a spuštění programu
## s časovým limitem a omezeným výstupem. Spouští se jen kód, který hráč sám napsal, na jeho počítači.

const GNU_FLAGS := ["-std=c++20", "-Wall", "-Wextra", "-O0", "-g"]
const MSVC_FLAGS := ["/nologo", "/std:c++20", "/W4", "/EHsc", "/utf-8"]
const COMPILE_TIMEOUT_MS := 60000
const RUN_TIMEOUT_MS := 3000
const MAX_OUTPUT := 65536
## Kovárna Paměti: kontrola úniků a chyb paměti (AddressSanitizer + LeakSanitizer + UBSan), jen kde je k dispozici.
const SANITIZE_FLAGS := ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]
const SANITIZER_EXIT := 86

static var _sanitizer_cache := {}

## Kandidáti na Windows mimo PATH (MSYS2, WinLibs v obvyklých složkách).
const WINDOWS_GNU_PATHS := ["C:/msys64/ucrt64/bin/g++.exe", "C:/msys64/mingw64/bin/g++.exe", "C:/msys64/clang64/bin/clang++.exe",
	"C:/mingw64/bin/g++.exe", "C:/winlibs/mingw64/bin/g++.exe", "C:/ProgramData/mingw64/mingw64/bin/g++.exe"]
const VSWHERE := "C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe"


static func is_windows() -> bool:
	return OS.get_name() == "Windows"


## Jen pro CI na Windows: cl.exe nechá běžet pomocné procesy (vctip.exe, mspdbsrv.exe), které drží zděděný výstup
## kroku. Ve hře se nevolá – procesy mohou patřit hráčovu Visual Studiu.
static func ci_cleanup() -> void:
	if is_windows() and OS.has_environment("CI"):
		for exe in ["vctip.exe", "mspdbsrv.exe"]:
			OS.execute("taskkill", ["/F", "/IM", exe], [], true)


# ---------------------------------------------------------------- detekce

## Najde nainstalované kompilátory. Každý: {id, kind ("gnu"/"msvc"), path, version, vcvars (jen MSVC)}.
static func detect() -> Array:
	var found: Array = []
	var seen := {}
	var add := func(id: String, kind: String, path: String, extra := {}) -> void:
		var key := path.to_lower().replace("\\", "/")
		if path == "" or seen.has(key):
			return
		seen[key] = true
		var c := {"id": id, "kind": kind, "path": path, "version": ""}
		c.merge(extra)
		c.version = _version_of(c)
		# clang++ na Windows používá hlavičky MSVC – starší clang s novým Visual Studiem nepřeloží ani <iostream>
		if c.version != "" and (not (is_windows() and id == "clang") or probe(c)):
			found.append(c)
	if is_windows():
		for name in ["g++", "clang++"]:
			for p in _where(name):
				add.call("mingw" if name == "g++" else "clang", "gnu", p)
		for p in WINDOWS_GNU_PATHS:
			if FileAccess.file_exists(p):
				add.call("mingw" if p.ends_with("g++.exe") else "clang", "gnu", p)
		var vc := _find_vcvars()
		if vc != "":
			add.call("msvc", "msvc", "cl.exe", {"vcvars": vc})
	else:
		for name in ["g++", "clang++"]:
			var p := _which(name)
			if p != "":
				add.call("gpp" if name == "g++" else "clang", "gnu", p)
	return found


static func _which(name: String) -> String:
	var out: Array = []
	if OS.execute("/bin/sh", ["-c", "command -v " + name], out, true) != 0 or out.is_empty():
		return ""
	return str(out[0]).strip_edges()


## Překladač čerstvě nainstalovaný přes winget: běžící hra má PATH z doby svého spuštění a bez restartu by ho neviděla.
static func winget_dirs() -> Array:
	var packages := OS.get_environment("LOCALAPPDATA").replace("\\", "/").path_join("Microsoft/WinGet/Packages")
	if not packages.is_absolute_path() or not DirAccess.dir_exists_absolute(packages):
		return []
	return Array(DirAccess.get_directories_at(packages)).filter(func(name): return name.begins_with("BrechtSanders.WinLibs")) \
		.map(func(name): return packages.path_join(name).path_join("mingw64/bin"))


## Windows: projde PATH. Příkaz where píše v jiném kódování a cestu s háčkem (winget instaluje do profilu) zkomolí.
static func _where(name: String) -> Array:
	return (Array(OS.get_environment("PATH").split(";", false)) + winget_dirs()) \
		.map(func(dir): return dir.strip_edges().trim_prefix("\"").trim_suffix("\"").path_join(name + ".exe").replace("/", "\\")) \
		.filter(func(path): return path.is_absolute_path() and FileAccess.file_exists(path))


static func _find_vcvars() -> String:
	if not FileAccess.file_exists(VSWHERE):
		return ""
	var out: Array = []
	var args := ["-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"]
	if OS.execute(VSWHERE, args, out, true) != 0 or out.is_empty():
		return ""
	var root := str(out[0]).strip_edges()
	var bat := root.path_join("VC/Auxiliary/Build/vcvars64.bat")
	return bat if root != "" and FileAccess.file_exists(bat) else ""


static func _version_of(c: Dictionary) -> String:
	if c.kind == "msvc":
		var r := _run_script(_tmp_dir(), "@call \"%s\" >nul\r\n@cl.exe 2>&1\r\n" % c.vcvars.replace("/", "\\"), 30000, 4096)
		var first := str(r.stdout).strip_edges().split("\n")[0] if r.stdout != "" else ""
		return first.strip_edges() if first.contains("Microsoft") else ""
	var out: Array = []
	if OS.execute(c.path, ["--version"], out, true) != 0 or out.is_empty():
		return ""
	return str(out[0]).strip_edges().split("\n")[0].strip_edges()   # Windows: konec řádku \r\n


## Zkušební překlad programu s <iostream>: kompilátor opravdu funguje včetně standardní knihovny.
static func probe(c: Dictionary) -> bool:
	var dir := _tmp_dir().path_join("probe_" + str(c.id))
	DirAccess.make_dir_recursive_absolute(dir)
	var src := dir.path_join("probe.cpp")
	var f := FileAccess.open(src, FileAccess.WRITE)
	f.store_string("#include <iostream>\n#include <string>\nint main() { std::string s = \"ok\"; std::cout << s << \"\\n\"; }\n")
	f.close()
	return compile(c, [src], dir.path_join("probe" + (".exe" if is_windows() else ""))).ok


# ---------------------------------------------------------------- nápověda k instalaci

## Rozpozná distribuci Linuxu z obsahu /etc/os-release (čistá funkce – testuje se s textem).
static func distro_family(os_release: String) -> String:
	var ids: Array = []
	for line in os_release.split("\n"):
		var kv := line.strip_edges().split("=", true, 1)
		if kv.size() == 2 and kv[0] in ["ID", "ID_LIKE"]:
			for word in kv[1].replace("\"", "").split(" ", false):
				ids.append(word.to_lower())
	for pair in [["arch", "pacman"], ["debian", "apt"], ["ubuntu", "apt"], ["fedora", "dnf"], ["rhel", "dnf"],
			["suse", "zypper"], ["opensuse", "zypper"]]:
		if pair[0] in ids:
			return pair[1]
	return ""


## Příkaz, kterým si hráč nainstaluje kompilátor (Linux podle balíčkovače, Windows MinGW-w64 přes winget).
static func install_command(family: String) -> String:
	match family:
		"apt": return "sudo apt install g++"
		"dnf": return "sudo dnf install gcc-c++"
		"pacman": return "sudo pacman -S gcc"
		"zypper": return "sudo zypper install gcc-c++"
		"windows": return "winget install BrechtSanders.WinLibs.POSIX.UCRT"
	return ""


static func local_install_command() -> String:
	if is_windows():
		return install_command("windows")
	return install_command(distro_family(FileAccess.get_file_as_string("/etc/os-release")))


# ---------------------------------------------------------------- překlad

## Argumenty pro překlad (čistá funkce). files a exe jsou absolutní cesty, extra = přepínače navíc (sanitizer).
static func compile_args(c: Dictionary, files: Array, exe: String, extra: Array = []) -> Array:
	if c.kind == "msvc":
		return MSVC_FLAGS + extra + files + ["/Fe:" + exe]
	return GNU_FLAGS + extra + files + ["-o", exe]


## Umí kompilátor AddressSanitizer? Linux g++/clang++ s runtime knihovnou ano; MinGW ne; MSVC zatím nepoužíváme.
## Výsledek zkušebního překladu se pamatuje.
static func sanitizer_available(c: Dictionary) -> bool:
	if c.is_empty() or c.kind != "gnu" or is_windows():
		return false
	var key := str(c.path)
	if not _sanitizer_cache.has(key):
		var dir := _tmp_dir().path_join("probe_asan_" + str(c.id))
		DirAccess.make_dir_recursive_absolute(dir)
		var src := dir.path_join("probe.cpp")
		var f := FileAccess.open(src, FileAccess.WRITE)
		f.store_string("#include <vector>\nint main() { std::vector<int> v(3); return v[1]; }\n")
		f.close()
		var r := compile(c, [src], dir.path_join("probe"), SANITIZE_FLAGS)
		_sanitizer_cache[key] = r.ok and int(run(r.exe, "", 5000).exit_code) == 0
	return _sanitizer_cache[key]


## Shrnutí hlášky sanitizeru pro hráče (česky) z chybového výstupu programu.
static func sanitizer_message(stderr_text: String) -> String:
	var summary := ""
	for line in stderr_text.split("\n"):
		if line.begins_with("SUMMARY:"):
			summary = line.substr(8).strip_edges()
			break
	if stderr_text.contains("LeakSanitizer: detected memory leaks"):
		return "Únik paměti – něco z new se nikdy neuvolnilo (LeakSanitizer: %s)." % summary
	if stderr_text.contains("heap-use-after-free"):
		return "Použití uvolněné paměti – program sáhl na paměť po delete nebo po přesunutí vectoru (AddressSanitizer: %s)." % summary
	if stderr_text.contains("attempting double-free"):
		return "Dvojí uvolnění – stejná paměť smazaná dvakrát (AddressSanitizer: %s)." % summary
	if stderr_text.contains("heap-buffer-overflow") or stderr_text.contains("stack-buffer-overflow"):
		return "Zápis nebo čtení mimo pole (AddressSanitizer: %s)." % summary
	if stderr_text.contains("runtime error:"):
		var i := stderr_text.find("runtime error:")
		return "Nedefinované chování (UBSan): " + stderr_text.substr(i + 14, stderr_text.find("\n", i) - i - 14).strip_edges()
	return "Sanitizer našel chybu paměti: " + summary


## Přeloží soubory projektu. Vrátí {ok, exit_code, output, timed_out, exe}.
static func compile(c: Dictionary, files: Array, exe: String, extra: Array = []) -> Dictionary:
	if files.is_empty():
		return {"ok": false, "exit_code": -1, "output": "Projekt nemá bezpečné a zapisovatelné soubory C++." if Loc.language == "cs" else
			"The project has no safe, writable C++ sources.", "timed_out": false, "exe": ""}
	_english_messages()
	var dir := exe.get_base_dir()
	DirAccess.make_dir_recursive_absolute(dir)
	if FileAccess.file_exists(exe):
		DirAccess.remove_absolute(exe)
	var r: Dictionary
	if c.kind == "msvc":
		var args := " ".join(compile_args(c, files, exe, extra).map(func(a): return _msvc_arg(str(a))))
		# cesty v dávce jsou v UTF-8, bez chcp by jméno profilu s háčkem nenašla
		r = _run_script(dir, "@chcp 65001 >nul\r\n@call \"%s\" >nul\r\n@cd /d \"%s\"\r\n@cl.exe %s 2>&1\r\n@exit /b %%errorlevel%%\r\n" % [c.vcvars.replace("/", "\\"), dir.replace("/", "\\"), args],
			COMPILE_TIMEOUT_MS, MAX_OUTPUT)
	else:
		r = _run_process(c.path, compile_args(c, files, exe, extra), COMPILE_TIMEOUT_MS, MAX_OUTPUT)
	var output := (str(r.stdout) + str(r.stderr)).strip_edges()
	return {"ok": not r.timed_out and int(r.exit_code) == 0 and FileAccess.file_exists(exe), "exit_code": r.exit_code,
		"output": output, "timed_out": r.timed_out, "exe": exe}


## Hlášky kompilátoru vždy anglicky a s obyčejnými apostrofy: g++ v českém/UTF-8 prostředí píše ‘…’ nebo překládá,
## MSVC s jazykovou sadou píše česky – rozbor chyb (CompilerErrors) a české vysvětlení počítají s angličtinou.
static func _english_messages() -> void:
	OS.set_environment("LC_ALL", "C")
	OS.set_environment("LANG", "C")
	if is_windows():
		OS.set_environment("VSLANG", "1033")


# ---------------------------------------------------------------- spuštění

## Spustí přeložený program se vstupem stdin_text. Vrátí {exit_code, stdout, stderr, timed_out, truncated}.
## stdin jde ze souboru (program, který čte do konce vstupu, se tak dočká EOF).
static func run(exe: String, stdin_text := "", timeout_ms := RUN_TIMEOUT_MS, max_output := MAX_OUTPUT) -> Dictionary:
	OS.set_environment("ASAN_OPTIONS", "exitcode=%d:detect_leaks=1" % SANITIZER_EXIT)
	OS.set_environment("UBSAN_OPTIONS", "halt_on_error=1:exitcode=%d:print_stacktrace=1" % SANITIZER_EXIT)
	var dir := exe.get_base_dir()
	var input := dir.path_join("stdin.txt")
	var f := FileAccess.open(input, FileAccess.WRITE)
	f.store_string(stdin_text)
	f.close()
	if is_windows():
		return _run_script(dir, "@\"%%~dp0%s\" < \"%%~dp0stdin.txt\"\r\n@exit /b %%errorlevel%%\r\n" % exe.get_file(), timeout_ms, max_output)
	return _run_process("/bin/sh", ["-c", "exec \"$0\" < \"$1\"", exe, input], timeout_ms, max_output)


## Argument pro cl.exe v dávce: přepínače (/W4, /Fe:cesta) zůstanou, cesty dostanou zpětná lomítka a uvozovky.
static func _msvc_arg(a: String) -> String:
	if a.begins_with("/Fe:"):
		return "/Fe:\"%s\"" % a.substr(4).replace("/", "\\")
	if a.begins_with("/"):
		return a
	return "\"%s\"" % a.replace("/", "\\")


static func _tmp_dir() -> String:
	var d := ProjectSettings.globalize_path(Settings.data_root() + "projects/_tmp")
	DirAccess.make_dir_recursive_absolute(d)
	return d


## Windows: příkazy v dávce (vcvars, přesměrování stdin).
static func _run_script(dir: String, script: String, timeout_ms: int, max_output: int) -> Dictionary:
	var bat := dir.path_join("codemage_run.bat")
	var f := FileAccess.open(bat, FileAccess.WRITE)
	f.store_string(script)
	f.close()
	return run_batch(bat, [], timeout_ms, max_output)


## Spustí dávku s argumenty. /s ubere jen krajní uvozovky, cesty s mezerou nebo & (jméno profilu, Program Files) zůstanou celé.
## Obyčejné přepínače jsou bez uvozovek, spouštěč py by "-3" nepoznal.
static func run_batch(bat: String, args: Array, timeout_ms: int, max_output: int) -> Dictionary:
	var plain := RegEx.create_from_string("^[A-Za-z0-9_.:\\\\-]+$")
	var line := " ".join(([bat.replace("/", "\\")] + args).map(func(part): return part if plain.search(part) else "\"%s\"" % part))
	return _run_process("cmd.exe", ["/d", "/v:off", "/s", "/c", line], timeout_ms, max_output)


## Spuštění procesu s rourami: výstup čtou vlákna (aby se roura nezaplnila), po limitu se proces ukončí.
static func _run_process(path: String, args: Array, timeout_ms: int, max_output: int) -> Dictionary:
	var res := {"exit_code": -1, "stdout": "", "stderr": "", "timed_out": false, "truncated": false}
	var p: Dictionary = OS.execute_with_pipe(path, PackedStringArray(args), false)
	if p.is_empty():
		res.stderr = "nepodařilo se spustit: " + path
		return res
	var state := {"deadline": 0}
	var out := {"data": PackedByteArray(), "truncated": false}
	var err := {"data": PackedByteArray(), "truncated": false}
	var t_out := Thread.new()
	var t_err := Thread.new()
	t_out.start(_drain.bind(p.stdio, out, state, max_output))
	t_err.start(_drain.bind(p.stderr, err, state, max_output))
	var start := Time.get_ticks_msec()
	while OS.is_process_running(p.pid) and Time.get_ticks_msec() - start < timeout_ms:
		OS.delay_msec(5)
	if OS.is_process_running(p.pid):
		res.timed_out = true
		if is_windows():
			OS.execute("taskkill", ["/F", "/T", "/PID", str(p.pid)], [], true)
		else:
			OS.kill(p.pid)
	else:
		res.exit_code = OS.get_process_exit_code(p.pid)
	state.deadline = Time.get_ticks_msec() + 120
	t_out.wait_to_finish()
	t_err.wait_to_finish()
	res.stdout = (out.data as PackedByteArray).get_string_from_utf8().replace("\r\n", "\n")
	res.stderr = (err.data as PackedByteArray).get_string_from_utf8().replace("\r\n", "\n")
	res.truncated = out.truncated or err.truncated
	return res


static func _drain(f: FileAccess, sink: Dictionary, state: Dictionary, max_output: int) -> void:
	var idle := 0
	while true:
		var deadline := int(state.deadline)
		if deadline > 0 and Time.get_ticks_msec() >= deadline:
			sink.truncated = true
			break
		var b := f.get_buffer(65536)
		if b.is_empty():
			if deadline > 0:
				idle += 1
				if idle > 3:
					break
			OS.delay_msec(2)
			continue
		idle = 0
		var room: int = max_output - (sink.data as PackedByteArray).size()
		if room <= 0:
			sink.truncated = true
		elif b.size() > room:
			sink.data.append_array(b.slice(0, room))
			sink.truncated = true
		else:
			sink.data.append_array(b)


# ---------------------------------------------------------------- projekty a testy

const FILE_MARK := "// ===== soubor: %s ====="


## Projekt jako jeden text (řešení questu se ukládá jako řetězec): soubory oddělené řádkem FILE_MARK.
## Text bez značek je jediný soubor main.cpp.
static func split_files(code: String) -> Dictionary:
	var files := {}
	var re := RegEx.create_from_string("(?m)^// ===== soubor: (.+?) =====$")
	var marks := re.search_all(code)
	if marks.is_empty():
		files["main.cpp"] = code
		return files
	for i in marks.size():
		var start: int = marks[i].get_end() + 1
		var end: int = marks[i + 1].get_start() if i + 1 < marks.size() else code.length()
		files[marks[i].get_string(1)] = code.substr(start, maxi(0, end - start))
	return files


static func join_files(files: Dictionary) -> String:
	if files.size() == 1 and files.has("main.cpp"):
		return str(files["main.cpp"])
	var parts: Array = []
	for name in files:
		var body := str(files[name])
		parts.append((FILE_MARK % name) + "\n" + body + ("" if body.ends_with("\n") or body == "" else "\n"))
	return "".join(parts)

## Složka projektu questu (normální složka – jde otevřít i ve VS Code).
static func project_dir(quest_id: String) -> String:
	var d := ProjectSettings.globalize_path(Settings.data_root() + "projects/" + quest_id)
	DirAccess.make_dir_recursive_absolute(d)
	return d


## Zapíše soubory projektu {jméno: obsah} a vrátí absolutní cesty .cpp souborů (ty se překládají).
static func project_file_allowed(name: String) -> bool:
	if name == "CMakeLists.txt":
		return true
	var pattern := RegEx.create_from_string("^[A-Za-z_][A-Za-z0-9_-]*\\.(cpp|h|hpp)$")
	var reserved := RegEx.create_from_string("^(con|prn|aux|nul|com[1-9]|lpt[1-9])\\.")
	return pattern.search(name) != null and reserved.search(name.to_lower()) == null


static func write_project(quest_id: String, files: Dictionary) -> Array:
	var project_pattern := RegEx.create_from_string("^(?:_cache/)?[A-Za-z0-9_-]+$")
	if not project_pattern.search(quest_id):
		return []
	var seen := {}
	for name in files:
		var filename := str(name)
		var lower := filename.to_lower()
		if not project_file_allowed(filename) or seen.has(lower):
			return []
		seen[lower] = true
	DirAccess.make_dir_recursive_absolute(Settings.data_root())
	var root := DirAccess.open(Settings.data_root())
	for component in PackedStringArray(["projects"]) + quest_id.split("/"):
		if root.is_link(component):
			return []
		if not root.dir_exists(component) and root.make_dir(component) != OK:
			return []
		if root.change_dir(component) != OK:
			return []
	for name in files.keys() + ["build"]:
		if root.is_link(str(name)):
			return []
	var sources: Array = []
	for name in files:
		var path := ProjectSettings.globalize_path(root.get_current_dir()).path_join(str(name))
		var file := FileAccess.open(path, FileAccess.WRITE)
		if file == null:
			return []
		var written := file.store_string(str(files[name]))
		file.close()
		if not written:
			return []
		if str(name).ends_with(".cpp"):
			sources.append(path)
	sources.sort()
	return sources


## Přeloží zdroják jednou a výsledek si pamatuje podle obsahu (generátor vstupu, referenční řešení výkonových testů).
static func cached_build(c: Dictionary, files: Dictionary) -> Dictionary:
	var key := str(c.path).md5_text().left(8) + "_" + JSON.stringify(files).md5_text()
	var id := "_cache/" + key
	var exe := ProjectSettings.globalize_path(Settings.data_root() + "projects/" + id + "/build/program" + (".exe" if is_windows() else ""))
	if FileAccess.file_exists(exe):
		return {"ok": true, "exe": exe, "output": ""}
	return compile(c, write_project(id, files), exe)


static func exe_path(quest_id: String) -> String:
	return project_dir(quest_id).path_join("build").path_join("program" + (".exe" if is_windows() else ""))


## Porovnání výstupu: konce řádků a mezery na konci řádků nehrají roli.
static func normalize_output(s: String) -> String:
	var lines: Array = []
	for line in s.replace("\r\n", "\n").split("\n"):
		lines.append(line.strip_edges(false, true))
	while not lines.is_empty() and lines.back() == "":
		lines.pop_back()
	return "\n".join(lines)


## Přeloží projekt a spustí testy [{stdin, expect_stdout, expect_exit (výchozí 0), visible}].
## Vrátí {compiled, compile_output, passed, results: [{passed, stdin, expected, actual, exit_code, timed_out, visible}]}.
static func run_tests(c: Dictionary, quest_id: String, files: Dictionary, tests: Array, timeout_ms := RUN_TIMEOUT_MS, extra_flags: Array = []) -> Dictionary:
	var sources := write_project(quest_id, files)
	var comp := compile(c, sources, exe_path(quest_id) if not sources.is_empty() else "", extra_flags)
	var out := {"compiled": comp.ok, "compile_output": comp.output, "passed": false, "results": []}
	if not comp.ok:
		return out
	var all := true
	for t in tests:
		var r := run(comp.exe, str(t.get("stdin", "")), int(t.get("timeout_ms", timeout_ms)))
		var ok: bool = not r.timed_out and int(r.exit_code) == int(t.get("expect_exit", 0))
		if t.has("expect_stdout"):
			ok = ok and normalize_output(r.stdout) == normalize_output(str(t.expect_stdout))
		if t.get("expect_fail", false):   # test, který má selhat (podvržená chybná verze – hráčovy testy ji musí chytit)
			ok = not r.timed_out and int(r.exit_code) != 0
		if t.has("expect_pattern"):
			ok = ok and RegEx.create_from_string(str(t.expect_pattern)).search(normalize_output(r.stdout)) != null
		if t.has("expect_contains"):
			ok = ok and normalize_output(r.stdout).contains(normalize_output(str(t.expect_contains)).strip_edges())
		all = all and ok
		out.results.append({"passed": ok, "stdin": t.get("stdin", ""), "expected": t.get("expect_stdout", ""), "actual": r.stdout,
			"exit_code": r.exit_code, "stderr": r.stderr, "timed_out": r.timed_out, "truncated": r.truncated, "visible": t.get("visible", true)})
	out.passed = all
	return out
