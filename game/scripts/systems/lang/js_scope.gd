extends RefCounted
## Platnost jmen při překladu. Parser hlásí deklarace a použití, resolve() pak každému použití najde proměnnou a přidělí jí
## místo, takže běh nehledá jména v textu. Blok dostane vlastní Scope jen tehdy, když jeho proměnnou drží uzávěra, jinak
## používá místa funkce okolo.

const V := preload("res://scripts/systems/lang/js_values.gd")


## Co z rozsahu platnosti potřebuje běh.
class ScopeData extends RefCounted:
	var fresh := false              ## vlastní Scope pro každý vstup
	var template: Array = []        ## počáteční hodnoty míst
	var reset: Array[int] = []      ## místa, která před vstupem do bloku čekají na deklaraci
	var functions: Array = []       ## funkce dostupné od začátku bloku

	func enter(rt, scope: V.Scope) -> V.Scope:
		if fresh:
			scope = V.Scope.new(template.duplicate(), scope)
		for slot in reset:
			scope.vars[slot] = V.TDZ
		for node in functions:
			scope.vars[node.slot] = rt.make_function(node, scope)
		return scope


class Binding extends RefCounted:
	var name: String
	var kind: String                ## let, const, var, param, function, class, catch nebo hidden (this a pomocná jména)
	var line: int
	var ready_at := 0               ## od kolikátého tokenu má proměnná hodnotu
	var slot := -1
	var captured := false
	var waits := false              ## běh musí hlídat použití před deklarací
	var used := false
	var node: RefCounted            ## FunctionNode příkazu function, má hodnotu od začátku bloku
	var function: RefCounted        ## FunctionNode, kterou jméno drží


class NameScope extends RefCounted:
	var parent: NameScope
	var is_function: bool
	var is_switch := false
	var bindings := {}
	var data := ScopeData.new()
	var host: NameScope             ## nejbližší rozsah s vlastním Scope

	func _init(outer: NameScope, function: bool) -> void:
		parent = outer
		is_function = function


var root: NameScope
var current: NameScope
var found := {}                     ## uzel -> Binding
var _scopes: Array[NameScope] = []
var _references: Array = []         ## [uzel, rozsah, kolikátý token]


func enter(is_function: bool) -> NameScope:
	current = NameScope.new(current, is_function)
	_scopes.append(current)
	if root == null:
		root = current
	return current


func leave() -> void:
	current = current.parent


## Vrátí null, když jméno v rozsahu už je.
func declare(name: String, kind: String, line: int, ready_at: int) -> Binding:
	if current.bindings.has(name):
		return null
	var binding := Binding.new()
	binding.name = name
	binding.kind = kind
	binding.line = line
	binding.ready_at = ready_at
	current.bindings[name] = binding
	return binding


## Deklarace mimo právě čtený blok; jméno má hodnotu od začátku.
func declare_in(scope: NameScope, name: String, kind: String, line: int) -> void:
	var before := current
	current = scope
	scope.bindings.erase(name)
	declare(name, kind, line, 0)
	current = before


func refer(node: RefCounted, at: int) -> void:
	_references.append([node, current, at])


## Přidělí místa. Vrátí použití, která žádnou proměnnou nenašla; ta patří vestavěným jménům.
func resolve() -> Array:
	var unknown := []
	var placed := []
	for reference in _references:
		var scope: NameScope = reference[1]
		var binding: Binding = null
		var crossed := false
		while scope != null:
			binding = scope.bindings.get(reference[0].name)
			if binding != null:
				break
			crossed = crossed or scope.is_function
			scope = scope.parent
		if binding == null:
			unknown.append(reference)
			continue
		binding.used = true
		binding.captured = binding.captured or crossed
		if binding.kind in ["let", "const", "class"] and (crossed or scope.is_switch or reference[2] < binding.ready_at):
			binding.waits = true
			reference[0].check = true
		found[reference[0]] = binding
		placed.append([reference[0], reference[1], scope, binding])
	for scope in _scopes:
		var own := scope.is_function or scope.bindings.values().any(func(b): return b.captured)
		scope.data.fresh = own
		scope.host = scope if own else scope.parent.host
		for binding in scope.bindings.values():
			binding.slot = scope.host.data.template.size()
			scope.host.data.template.append(V.TDZ if binding.waits else null)
			if binding.waits and not own:
				scope.data.reset.append(binding.slot)
			if binding.node != null:
				binding.node.slot = binding.slot
				scope.data.functions.append(binding.node)
	for item in placed:
		var from: NameScope = item[1].host
		var target: NameScope = item[2].host
		var hops := 0
		while from != target:
			from = from.parent.host
			hops += 1
		item[0].place(hops, item[3].slot, item[3].kind)
	for scope in _scopes:
		scope.host = null  # rozsah bývá hostitelem sám sobě a neuvolnil by se
	return unknown


func visible_from(scope: NameScope) -> Array:
	var names := []
	while scope != null:
		names.append_array(scope.bindings.keys().filter(func(name): return scope.bindings[name].kind != "hidden"))
		scope = scope.parent
	return names
