extends "res://scripts/systems/lang/lang_runtime.gd"

const Parser := preload("res://scripts/systems/lang/c_parser.gd")
const Lower := preload("res://scripts/systems/lang/c_lower.gd")
const Execution := preload("res://scripts/systems/lang/c_execution.gd")
var program: Parser


func _compile(code: String) -> void:
	program = Parser.new()
	program.parse(code,self)
	if not has_errors():
		program.code = Lower.new()
		program.code.program(program)


func _arity(name: String) -> int:
	if program and program.functions.has(name) and program.functions[name].has("body"):
		return program.functions[name].args.size()
	return -1


func count_statements(fn := "") -> int:
	return program.counts.get(_entry_name(fn),0) if fn and program else _statements


func _entry_name(entry: String) -> String:
	return entry.to_snake_case() if entry in GEAR_MAGE_ARGUMENT else entry


func _api_label(api: String) -> String:
	return Parser.api_label(api)


func _new_familiar_state() -> Variant:
	return [0,0,0,0,0,0,0,0]


func _copy_program(other: RefCounted) -> void:
	program = other.program
	_statements = other._statements


func _call(name: String, args: Array, _opts: Dictionary) -> Variant:
	var execution := Execution.new()
	return execution.run(program,self,name,args)
