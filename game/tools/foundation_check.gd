extends SceneTree
## Kontrola základů všech staveb světa (mezery, mělké a odkryté základy, dveře, voda, brány).
## godot --headless --path game -s tools/foundation_check.gd -- [výstupní.txt] [řádků na kategorii, 0 = vše]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var started := Time.get_ticks_msec()
	var survey: RefCounted = load("res://tests/foundation_survey.gd").new()
	survey.run()
	var text: String = survey.report(int(args[1]) if args.size() > 1 else 0)
	text += "\nDoba běhu: %.1f s\n" % ((Time.get_ticks_msec() - started) / 1000.0)
	text += "Stavba bloků hrou %.1f s, vlastní kontrola v blocích %.1f s\n" % [(survey.build_ms - survey.check_ms) / 1000.0, survey.check_ms / 1000.0]
	if args.is_empty():
		print(text)
	else:
		var file := FileAccess.open(args[0], FileAccess.WRITE)
		if file == null:
			push_error("Nejde zapsat %s" % args[0])
			quit(1)
			return
		file.store_string(text)
		file.close()
		print(text.substr(0, text.find("\n\n(")))
		print("Zapsáno do %s, doba %.1f s" % [args[0], (Time.get_ticks_msec() - started) / 1000.0])
	quit(0)
