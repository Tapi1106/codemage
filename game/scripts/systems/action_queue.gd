class_name ActionQueue
extends Node
## Přehrává akce kouzla v reálném čase podle časové osy z SpellHost.

signal finished

var _pending: Array = []
var _elapsed := 0.0
var executor: Object   ## objekt s metodou perform_action(action: Dictionary)


func start(actions: Array) -> void:
	_pending = actions.duplicate()
	_pending.sort_custom(func(a, b): return a.t < b.t)
	_elapsed = 0.0
	_flush()


func is_running() -> bool:
	return not _pending.is_empty()


func cancel() -> void:
	_pending.clear()


func _process(delta: float) -> void:
	if _pending.is_empty():
		return
	_elapsed += delta
	_flush()


func _flush() -> void:
	while not _pending.is_empty() and _pending[0].t <= _elapsed + 0.0001:
		var a: Dictionary = _pending.pop_front()
		if executor and is_instance_valid(executor):
			executor.perform_action(a)
	if _pending.is_empty():
		finished.emit()
