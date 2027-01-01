extends GutTest
## Stažené filmy (FilmFiles, D-297): seznam, volba kvality, stav stahování. Nic se nestahuje.

const FOLDER := "user://film_files_test"
const LIST := "full\tintro\tfull-intro-11111111.ogv\t300\tabc\tfilms-1\nfull\tboss\tfull-boss-22222222.ogv\t700\tabc\tfilms-1\nsmall\tintro\tsmall-intro-33333333.ogv\t40\tabc\tfilms-1\n"

var files: FilmFiles
var _quality_before: String


func before_each() -> void:
	_quality_before = Settings.film_quality
	Settings.film_quality = ""
	DirAccess.make_dir_recursive_absolute(FOLDER)
	files = autofree(FilmFiles.new())
	files.files = FilmFiles.parse(LIST)
	files.folder = FOLDER


func after_each() -> void:
	Settings.film_quality = _quality_before
	for file in DirAccess.get_files_at(FOLDER):
		DirAccess.remove_absolute(FOLDER.path_join(file))
	DirAccess.remove_absolute(FOLDER)


func _downloaded(file: String) -> void:
	FileAccess.open(FOLDER.path_join(file), FileAccess.WRITE).store_string("video")


func test_list_is_parsed_and_bad_lines_are_skipped() -> void:
	var parsed := FilmFiles.parse(LIST + "\nfull\tx\t../x.ogv\t5\ta\tfilms-1\nhuge\tx\tx.ogv\t5\ta\tfilms-1\nfull\tx\tx.exe\t5\ta\tfilms-1\nfull\tx\n")
	assert_eq(parsed.keys(), ["full", "small"])
	assert_eq(parsed.full.keys(), ["intro", "boss"], "soubor mimo složku, cizí přípona ani neúplný řádek neprojdou")
	assert_eq(FilmFiles.parse(""), {})


func test_chosen_quality_wins_and_the_other_one_fills_in() -> void:
	assert_eq(files.path_of("intro"), "", "nestažený film nemá cestu")
	_downloaded("small-intro-33333333.ogv")
	assert_eq(files.path_of("intro"), FOLDER.path_join("small-intro-33333333.ogv"))
	_downloaded("full-intro-11111111.ogv")
	assert_eq(files.path_of("intro"), FOLDER.path_join("full-intro-11111111.ogv"))
	Settings.film_quality = FilmFiles.SMALL
	assert_eq(files.path_of("intro"), FOLDER.path_join("small-intro-33333333.ogv"))
	assert_eq(files.path_of("neznamy"), "")


func test_progress_counts_films_on_disk() -> void:
	assert_eq(files.bytes("full"), 1000)
	_downloaded("full-intro-11111111.ogv")
	assert_eq(files.progress("full"), {"films": 2, "ready": 1, "size": 1000, "done": 300})
	assert_false(files.complete("full"))
	_downloaded("full-boss-22222222.ogv")
	assert_true(files.complete("full"))
	assert_false(files.complete("small"))
	assert_false(files.complete("neznama"), "prázdná kvalita není hotová")


func test_tests_and_editor_never_download() -> void:
	assert_false(files.available())
	assert_false(files.should_ask())
	files.download("full")
	assert_false(files.downloading())
	assert_eq(Settings.film_quality, "")


func test_shipped_list_covers_every_film() -> void:
	var list := ProjectSettings.globalize_path("res://").path_join("../tools/install/films.tsv").simplify_path()
	if not FileAccess.file_exists(list):
		pending("seznam filmů je jen v repozitáři")
		return
	var shipped := FilmFiles.parse(FileAccess.get_file_as_string(list))
	for quality: String in [FilmFiles.FULL, FilmFiles.SMALL]:
		assert_eq(shipped.get(quality, {}).keys(), Cinematics.films.keys(), "každý film příběhu má video, úvod je první")
