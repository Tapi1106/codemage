extends RefCounted

const ALIAS := {"String":"string","Integer":"int","Double":"double","Long":"long","Character":"char","Boolean":"bool","boolean":"bool","Object":"object"}
const NUM := ["char","int","long","double"]
const MAP := ["Map","HashMap","Dictionary"]
const LIST := ["List","ArrayList","HashSet","Set","Queue","Stack","Deque","ArrayDeque","Stream","Collection","IEnumerable"]
const GAME := {
	"Damage":{"amount":"int","element":"Element","critical":"bool","pierce":"int"},
	"Spell":{"hit":"bool","damage":"int","element":"Element","target":"Target","speed":"double","count":"int"},
	"Stats":{"hp":"int","speed":"int","magic":"int","mana":"int","regen":"int"}
}
const EXCEPTIONS := ["Exception","RuntimeException","IllegalArgumentException","IllegalStateException","NumberFormatException",
	"ArgumentException","InvalidOperationException","ArithmeticException","DivideByZeroException","OverflowException","FormatException",
	"IndexOutOfBoundsException","ArrayIndexOutOfBoundsException","StringIndexOutOfBoundsException","IndexOutOfRangeException",
	"ArgumentOutOfRangeException","NullPointerException","NullReferenceException","KeyNotFoundException","NoSuchElementException",
	"UnsupportedOperationException","NegativeArraySizeException"]
const FUNCTIONS := ["Func","Action","Function","Predicate","BiFunction","Supplier","Runnable","Consumer"]


static func root(t: String) -> String:
	return t.get_slice("<",0) if not t.ends_with("[]") else "[]"


static func params(t: String) -> Array:
	if t.ends_with("[]"):
		return [t.left(-2)]
	var parts := []
	var depth := 0
	var start := t.find("<") + 1
	if start and t.ends_with(">"):
		for i in range(start,t.length()):
			if depth == 0 and t[i] in [",",">"]:
				parts.append(t.substr(start,i-start))
				start = i + 1
			if t[i] == "<":
				depth += 1
			if t[i] == ">":
				depth -= 1
	return parts


static func first(t: String) -> String:
	var p := params(t)
	return p[0] if not p.is_empty() else ""


static func norm(t: String) -> String:
	if t.ends_with("[]"):
		return norm(t.left(-2)) + "[]"
	if not "<" in t:
		return ALIAS.get(t,t)
	var p := params(t)
	for i in p.size():
		p[i] = norm(p[i])
	return root(t) + "<" + ",".join(p) + ">"


static func upper(s: String) -> String:
	return s.left(1).to_upper() + s.substr(1)


static func lower(s: String) -> String:
	return s.left(1).to_lower() + s.substr(1)


static func promote(x: String, y: String) -> String:
	return NUM[maxi(1,maxi(NUM.find(x),NUM.find(y)))]


static func substitute(t: String, key: String, value: String) -> String:
	if key == "" or value == "" or not key in t:
		return t
	if t == key:
		return value
	if t.ends_with("[]"):
		return substitute(t.left(-2),key,value) + "[]"
	var parts := params(t)
	if parts.is_empty():
		return t
	for i in parts.size():
		parts[i] = substitute(parts[i],key,value)
	return root(t) + "<" + ",".join(parts) + ">"
