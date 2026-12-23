extends GutTest

const FILE: String = "CodeMage.sh"
const VERSION: String = "v0.0.1-test"
var root: String
var game: String
var source: String
var target: String
var marker: String
var temporary: String


func _write(path: String, contents: String) -> void:
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(contents)
	file.close()


func before_each() -> void:
	root = ProjectSettings.globalize_path("user://launcher-test-%d" % Time.get_ticks_usec())
	game = root.path_join(VERSION)
	source = game.path_join("launcher").path_join(FILE)
	target = root.path_join(FILE)
	marker = root.path_join("active.txt")
	temporary = target + ".tmp-" + str(OS.get_process_id())
	assert_eq(DirAccess.make_dir_recursive_absolute(source.get_base_dir()), OK)
	_write(source, "nový")
	_write(target, "původní")
	_write(marker, VERSION + "\n")


func after_each() -> void:
	for path: String in [temporary, target + ".bak", source, target, marker, source.get_base_dir(), game, root]:
		if FileAccess.file_exists(path) or DirAccess.dir_exists_absolute(path):
			assert_eq(DirAccess.remove_absolute(path), OK)


func test_replace_launcher() -> void:
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_sha256(target), FileAccess.get_sha256(source))
	assert_false(FileAccess.file_exists(temporary))
	if OS.get_name() == "Linux":
		assert_eq(FileAccess.get_unix_permissions(target), 0b111_101_101)  # 0755


func test_identical_launcher_needs_no_write() -> void:
	_write(target, "nový")
	assert_eq(DirAccess.make_dir_absolute(temporary), OK)
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_true(DirAccess.dir_exists_absolute(temporary))


func test_without_active_marker() -> void:
	DirAccess.remove_absolute(marker)
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "původní")


func test_other_version_is_active() -> void:
	_write(marker, "v0.0.2-test")
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "původní")


func test_no_launcher_in_root() -> void:
	DirAccess.remove_absolute(target)
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_false(FileAccess.file_exists(target))


func test_no_bundled_launcher() -> void:
	DirAccess.remove_absolute(source)
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "původní")


func test_failed_write_preserves_old_launcher() -> void:
	assert_eq(DirAccess.make_dir_absolute(temporary), OK)
	assert_ne(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "původní")


func test_recover_backup_before_retry() -> void:
	assert_eq(DirAccess.rename_absolute(target, target + ".bak"), OK)
	assert_eq(DirAccess.make_dir_absolute(temporary), OK)
	assert_ne(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "původní")
	assert_false(FileAccess.file_exists(target + ".bak"))
	DirAccess.remove_absolute(temporary)
	assert_eq(LauncherUpdate.refresh(game, FILE), OK)
	assert_eq(FileAccess.get_file_as_string(target), "nový")
