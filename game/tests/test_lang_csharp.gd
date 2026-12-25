extends GutTest

const Runtime = preload("res://scripts/systems/lang/csharp_runtime.gd")


func test_smoke() -> void:
	var r := Runtime.new()
	var result := r.compile("int sum(int n) { int s = 0; for (int i=1; i<=n; ++i) s += i; return s; }")
	assert_true(result.ok,str(result))
	var value := r.run("sum",[5])
	assert_eq(value.value,15,str(value))


func test_compiler_examples() -> void:
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/csharp/programs.json"))
	assert_gte(cases.programs.size(),40)
	for example in cases.programs:
		var r := Runtime.new()
		var result := r.compile(example.code)
		var label: String = "csharp/" + example.name
		assert_true(result.ok,label + " " + str(result.diagnostics))
		if result.ok:
			var run := r.run("main",[])
			assert_true(run.ok,label + " " + str(run.errors))
			assert_eq(run.output,example.output,label)


func test_compile_errors() -> void:
	var r := Runtime.new()
	for body in ["int x = 2.5;", "int x; return x;", "if (n) return 2;", "if (n = 1) return 2;",
			"if(n==0) return 1;", "return f();", "return f(true);",
			"return n.missing();", "int x = 2\nreturn x;", "if(n > 0 {return 1;}", "const int x=4; x++;",
			"return " + "(".repeat(500) + "0" + ")".repeat(500) + ";", "return " + "9".repeat(200) + ";"]:
		var compiled := r.compile("int f(int n) {\n" + body + "\n}")
		assert_false(compiled.ok,body.left(50))
		if not compiled.ok:
			var diag: Dictionary = compiled.diagnostics[0]
			assert_gt(diag.col,0)
			assert_gt(diag.line,0)
			assert_ne(diag.hint,"")
	# kód za return C# jen ohlásí, Java ho odmítne
	for body in ["return 3; n++;", "return 3; n++; n--; return 4;", "while (true) { } n++;", "return 3; int x; if (n > 0) { x = 1; }", "return 3; while (n > 0) { n--; }", "switch (n) { case 1: return 5; break; default: return 3; break; }", "while (true) { return 3; break; }"]:
		var late := r.compile("int f(int n) {\n" + body + "\n}")
		assert_true(late.ok, body + str(late.diagnostics))
		assert_gt(late.diagnostics.size(), 0, body)
	assert_true(r.compile("int f(int n) { while (n > 0) { n--; continue; n++; } return n; n = 7; }").ok)
	assert_eq(r.run("f", [3]).value, 0)
	assert_false(r.compile("int f(int n) { while (true) { if (n > 1) break; return 3; break; } }").ok, "sem se program dostane a return chybí")
	var typo := r.compile("int f(int count) {\nreturn coutn;\n}",{},"en")
	assert_false(typo.ok)
	assert_eq(typo.diagnostics[0].line,2)
	assert_eq(typo.diagnostics[0].col,8)
	assert_string_contains(typo.diagnostics[0].hint,"count")
	assert_string_contains(typo.diagnostics[0].message,"Unknown")
	assert_eq(r.run("f",[2]).error_kind,"compile")


func test_input_output_trace() -> void:
	var r := Runtime.new()
	var result := r.compile("int n=int.Parse(Console.ReadLine()); n=(n+1)*2; Console.WriteLine(n);")
	assert_true(result.ok,str(result))
	var log := []
	r.set_host(func(api,args): log.append([api,args]))
	var run := r.run("main",[],{"input":"7\r\n","trace":true,"trace_statements":true})
	assert_true(run.ok,str(run))
	assert_eq(run.output,"16\n")
	assert_eq(log,[["print",["16"]]])
	assert_true(run.trace.any(func(t): return t.get("name") == "n" and t.declaration))
	assert_true(run.trace.any(func(t): return t.get("name") == "n" and t.value == "16" and not t.declaration))
	assert_true(run.trace.any(func(t): return t.get("statement",false)))
	assert_eq(r.count_statements(),3)


func test_runtime_errors_and_limits() -> void:
	var r := Runtime.new()
	var result := r.compile("int f(int n){\nreturn 8/n;\n}\nint g(int[] a){\nreturn a[1];\n}")
	assert_true(result.ok,str(result))
	var run := r.run("f",[0])
	assert_eq(run.exception,"DivideByZeroException")
	assert_eq(run.errors[0].line,2)
	run = r.run("g",[[1]])
	assert_eq(run.exception,"IndexOutOfRangeException")
	assert_eq(run.errors[0].line,5)
	assert_eq(r.run("g",[null]).exception,"NullReferenceException")
	assert_true(r.compile("void spin(){while(true){}}").ok)
	var start := Time.get_ticks_usec()
	run = r.run("spin",[],{"max_steps":10000})
	print("10 000 csharp: ",Time.get_ticks_usec()-start," us")
	assert_eq(run.steps,10000)
	assert_eq(run.error_kind,"step_limit")
	assert_true(r.compile("int bad(){return bad();}").ok)
	assert_false(r.run("bad",[]).ok)
	assert_true(r.compile("int[] large(){return new int[2147483647];}").ok)
	assert_false(r.run("large",[]).ok)
	assert_true(r.compile("class Link { public Link next; } Link cycle(){Link a=new Link(); a.next=a; return a;}").ok)
	assert_false(r.run("cycle",[]).ok)


func test_values_and_refs() -> void:
	var r := Runtime.new()
	var result := r.compile("int[] change(int[] a, char c, bool b, double x){ if(b) a[0]=c+(int)x; return a; }\nDictionary<string,int> bump(Dictionary<string,int> m){m[\"x\"]++; return m;}\nchar echo(char c){return c;}")
	assert_true(result.ok,str(result))
	var original := [2,3]
	var run := r.run("change",[original,"A",true,1.5])
	assert_eq(run.value,[66,3])
	assert_eq(run.ref_args,[[66,3],"A",true,1.5])
	assert_eq(original,[2,3])
	assert_eq(r.run("echo",["Z"]).value,"Z")
	assert_eq(r.run("bump",[{"x":3}]).value,{"x":4})


func test_cast_stats_and_api() -> void:
	var r := Runtime.new()
	var code := """
void rec(Mage m,int n){if(n==0)return; m.Heal(1); rec(m,n-1);}
void Cast(Mage m, World w) {
    for(int i=0;i<2;i++){
        for(int j=0;j<2;j++) m.Shoot(Element.Arcane,m.Facing(),5);
    }
    rec(m,3);
    Enemy e=w.NearestEnemy();
    if(e!=null && e.IsBoss()) m.Dash(e.Pos().Sub(m.Pos()).Normalized());
    Wait(0.25);
}"""
	var result := r.compile(code)
	assert_true(result.ok,str(result))
	var calls := []
	r.set_host(func(api,args):
		calls.append([api,args])
		match api:
			"Mage.facing": return Vector2.RIGHT
			"World.nearestEnemy": return 7
			"Enemy.isBoss": return true
			"Enemy.pos": return Vector2(0,5)
			"Mage.pos": return Vector2.ZERO
		return null)
	var run := r.run("cast",[3,5])
	assert_true(run.ok,str(run.errors))
	assert_eq(run.stats.actions,8)
	assert_eq(run.stats.loop_iterations,6)
	assert_true(run.stats.nested_loops)
	assert_eq(run.stats.recursion_depth,4)
	assert_eq(run.stats.recursive_actions,2)
	assert_has(calls,["Mage.shoot",[3,0,Vector2.RIGHT,5]])
	assert_has(calls,["Mage.dash",[3,Vector2.DOWN]])
	assert_has(calls,["wait",[0.25]])
	assert_false(r.compile(code,{"api":["Mage.heal"]}).ok)


func test_build_hooks_and_target() -> void:
	var r := Runtime.new()
	var result := r.compile("""
Stats Build(){return new Stats {Hp=1,Speed=2,Magic=3,Mana=4,Regen=5};}
Damage OnHit(Damage d,Mage m){d.Amount/=2;return d;}
Spell OnCast(Spell s,Mage m){s.Damage+=3;return s;}
Spell OnSpellIncoming(Spell s,Mage m){s.Damage--;return s;}
void OnDash(Mage m){m.Heal(1);}
void OnTick(Mage m,double dt){m.Shield(2,dt);}
void OnEvent(Event e,Mage m){if(e==Event.ShieldBlock)m.RecoverMana(1);}
Spell boss(Target t){return new Spell {Hit=true,Damage=10,Element=Element.Fire,Target=t};}
""")
	assert_true(result.ok,str(result))
	assert_eq(r.run("build",[]).value,{"hp":1,"speed":2,"magic":3,"mana":4,"regen":5})
	var opts := {"gear_hook":true}
	assert_eq(r.run("onHit",[{"amount":7},5],opts).value.amount,3)
	assert_eq(r.run("onCast",[{"damage":2},5],opts).value.damage,5)
	assert_eq(r.run("onSpellIncoming",[{"damage":4},5],opts).value.damage,3)
	var boss := r.run("boss",[8])
	assert_eq(boss.value.target,8)
	assert_eq(boss.value.element,1)
	var calls := []
	r.set_host(func(api,args): calls.append([api,args]))
	assert_true(r.run("onDash",[5],opts).ok)
	assert_true(r.run("onTick",[5,0.5],opts).ok)
	assert_true(r.run("onEvent",[7,5],opts).ok)
	assert_eq(calls,[["Mage.heal",[5,1]],["Mage.shield",[5,2,0.5]],["Mage.recoverMana",[5,1]]])


func test_familiar() -> void:
	var r := Runtime.new()
	var result := r.compile("""
void Cast(Mage m,World w){w.Summon();}
void Update(Familiar owl,World w,Dictionary<string,int> m){m.TryGetValue("n",out int n); m["n"]=n+1;}
void OnFinish(Dictionary<string,int> m){Console.WriteLine(m["n"]);}
""")
	assert_true(result.ok,str(result))
	var calls := []
	var host := func(api,args): calls.append([api,args])
	r.set_host(host)
	var run := r.run("cast",[1,2],{"keep_familiar":true})
	assert_true(run.has("familiar"),str(run))
	if not run.has("familiar"):
		return
	r.compile("")
	for i in 2:
		var step: Dictionary = run.familiar.familiar_step(host,false)
		assert_true(step.ok,str(step.errors))
	assert_true(run.familiar.familiar_step(host,true).ok)
	assert_has(calls,["print",["2"]])


func test_damaged_programs() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 147
	var r := Runtime.new()
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/csharp/programs.json"))
	var chars := "(){}[]+-*/%&|.;,$<>:?=0129 abc\n\"'"
	for i in 420:
		var source: String = cases.programs[rng.randi_range(0,cases.programs.size()-1)].code
		for j in rng.randi_range(1,4):
			var at := rng.randi_range(0,source.length()-1)
			source = source.left(at) + chars[rng.randi_range(0,chars.length()-1)] + source.substr(at+1)
		var result := r.compile(source)
		if result.ok:
			r.run("main",[],{"max_steps":200})
		else:
			assert_gt(result.diagnostics.size(),0)


func test_exception_message_and_cleanup() -> void:
	var r := Runtime.new()
	var result := r.compile("""
try {
    using var x=new Resource();
    throw new Bad("x");
} catch(Bad e){Console.WriteLine(e.Message);}
finally{Console.WriteLine("end");}
class Bad : Exception { public Bad(string s):base("bad "+s){} }
class Resource : IDisposable {public void Dispose(){Console.WriteLine("closed");}}
""")
	assert_true(result.ok,str(result))
	assert_eq(r.run("main",[]).output,"closed\nbad x\nend\n")
	assert_true(r.compile("int? n=null; Console.WriteLine(n.Value);").ok)
	assert_eq(r.run("main",[]).exception,"InvalidOperationException")


func test_delegate_and_dialect_rules() -> void:
	var r := Runtime.new()
	assert_false(r.compile("boolean x=true;").ok)
	assert_false(r.compile("int F(){return 1;} int F(){return 2;}").ok)
	var result := r.compile("""
Func<int,int> twice=n=>2*n;
int[] values={1,2,3};
Console.WriteLine(values.Select(twice).Sum());
Console.WriteLine(Color.Green);
enum Color {Red,Green}
""")
	assert_true(result.ok,str(result))
	assert_eq(r.run("main",[]).output,"12\nGreen\n")


func test_round_trip_digits() -> void:
	var r := Runtime.new()
	assert_true(r.compile("Console.WriteLine(1.0/3); Console.WriteLine(0.1+0.2);").ok)
	assert_eq(r.run("main",[]).output,"0.3333333333333333\n0.30000000000000004\n")


func test_lazy_query_and_short_circuit() -> void:
	var r := Runtime.new()
	var result := r.compile("""
var xs = new List<int>{2,0};
int k=2;
var query=xs.Where(x=>x!=0).Select(x=>x*k);
xs.Add(3);
k=3;
Console.WriteLine(query.Sum());
Console.WriteLine(xs.Select(x=>12/x).First());
""")
	assert_true(result.ok,str(result))
	var run := r.run("main",[])
	assert_true(run.ok,str(run.errors))
	assert_eq(run.output,"15\n6\n")
	assert_false(r.compile("var a=new List<int>(); a.Push(1);").ok)
	assert_false(r.compile("Array.Sort(2);").ok)



func test_reference_programs() -> void:
	var examples = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/csharp/probe.json"))
	for example in examples:
		var r := Runtime.new()
		var result := r.compile(example.code)
		assert_true(result.ok,example.name + str(result.diagnostics))
		if result.ok:
			var run := r.run("main",[],{"max_steps":20000})
			assert_true(run.ok,example.name + str(run.errors))
			assert_eq(run.output,example.output,example.name)


## Programy z porovnání se skutečným překladačem: co odmítl on, musí odmítnout i hra, s radou a v obou jazycích.
func test_rejected_programs() -> void:
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/csharp/rejected.json"))
	assert_gte(cases.programs.size(),100)
	var r := Runtime.new()
	for example in cases.programs:
		for lang in ["cs","en"]:
			var result := r.compile(example.code,{},lang)
			assert_false(result.ok,example.name)
			if not result.ok:
				assert_eq(result.diagnostics[0].line,int(example.line),example.name)
				assert_ne(result.diagnostics[0].hint,"",example.name)


## Časté chyby začátečníků: řádek, zpráva a rada česky i anglicky.
func test_beginner_messages() -> void:
	var r := Runtime.new()
	for case in [["int x = 5\nConsole.WriteLine(x);",1,"Chybí „;“","Missing"],
			["Console.WriteLine((1 + 2);",1,"Chybí „)“","Missing"],
			["int pocet = 3;\nConsole.WriteLine(Pocet);",2,"pocet","pocet"],
			["int x = \"5\";",1,"int.Parse","int.Parse"],
			["int F(int a)\n{\n if (a > 0) return 1;\n}\nConsole.WriteLine(F(1));",1,"všech cestách","return"],
			["int a = 1;\nif (a = 2) Console.WriteLine(a);",2,"==","=="],
			["console.WriteLine(1);",1,"Console","Console"],
			["int x;\nConsole.WriteLine(x);",2,"nemá hodnotu","value"],
			["var l = new List<int>();\nConsole.WriteLine(l.Length);",2,"Count","Count"],
			["string s = \"a\";\nConsole.WriteLine(s.length);",2,"Length","Length"],
			["string s = \"a\";\nConsole.WriteLine(s.Length());",2,"Length","Length"],
			["var a = new List<string>();\nvar b = a.Select(x => x.Leng).ToList();",2,"Leng. Nemyslíš Length?","Leng. Did you mean Length?"],
			["var a = new List<string>();\nvar b = a.OrderBy(x => y).ToList();",2,"Neznámé jméno y","Unknown name y"],
			["var a = new List<int>();\nvar b = a.Where(x => x + 1).ToList();",2,"Lambda tu má vracet bool, ale vrací int","must return bool here but returns int"],
			["Func<int, int> f = (a, b) => a;",1,"má mít 1 parametr.","needs 1 parameter here"],
			["Dictionary<string> d = null;",1,"Dictionary chce v <> 2 typy","Dictionary needs 2 types"],
			["var a = new List<string>();\nList<object> b = a;",2,"new List<object>(…)","new List<object>(…)"],
			["string x = \"b\";\nif (x > \"a\") { }",2,"string.Compare(a, b) > 0","string.Compare(a, b) > 0"],
			["int x = 5;\nif (x > \"a\") { }",2,"int.Parse","int.Parse"],
			["record Bod(int X) { void F() { this.X = 5; } }",1,"with { X = … }","with { X = … }"],
			["void F(int a) { }\nF(1, 2);",2,"F dostalo 2 hodnoty, ale chce 1","F got 2 values but needs 1"],
			["Console.WriteLine(1);\nclass Program { }",2,"partial class Program","partial class Program"]]:
		var cs := r.compile(case[0],{},"cs")
		var en := r.compile(case[0],{},"en")
		assert_false(cs.ok or en.ok,case[0])
		if not cs.ok and not en.ok:
			assert_eq(cs.diagnostics[0].line,case[1],case[0])
			assert_string_contains(cs.diagnostics[0].message + " " + cs.diagnostics[0].hint,case[2])
			assert_string_contains(en.diagnostics[0].message + " " + en.diagnostics[0].hint,case[3])


## Hluboké volání přes knihovnu, při řazení i z převodu na text hru neshodí, hluboko vnořený výraz se přeloží.
func test_deep_recursion() -> void:
	var r := Runtime.new()
	for code in ["int F(int n) => n == 0 ? 0 : 1 + new[] { n - 1 }.Select(x => F(x)).First();\nConsole.WriteLine(F(150));",
			"class U : IComparable<U> { public int N; public int CompareTo(U o) { if (N == 0) return 0; var l = new List<U> { new U { N = N - 1 }, new U { N = N - 1 } }; l.Sort(); return 0; } }\nvoid Main() { new U { N = 150 }.CompareTo(null); }",
			"class U { public U D; public override string ToString() => \"\" + string.Join(\",\", new List<U> { D }); }\nvoid Main() { U u = new U(); for (int i = 0; i < 150; i++) u = new U { D = u }; Console.WriteLine(u.ToString().Length); }"]:
		var result := r.compile(code)
		assert_true(result.ok,code.left(60) + str(result.diagnostics))
		var run := r.run("main",[],{"max_steps":20000})
		assert_true(run.ok or run.error_kind in ["runtime","step_limit","memory_limit"],str(run.errors))
	var nested := r.compile("int f(int n) { return %s; }" % ("(1 + ".repeat(60) + "n" + ")".repeat(60)))
	assert_true(nested.ok,str(nested.diagnostics))
	assert_eq(r.run("f",[1]).value,61)


## Práce knihovny ubírá kroky, takže žádný běh nezamrzne.
func test_library_costs_steps() -> void:
	var r := Runtime.new()
	for code in ["string s = \"ab\"; while (true) { s = s + s; }",
			"Console.WriteLine(Enumerable.Range(0, 2000000000).Where(x => x < 0).Count());",
			"IEnumerable<int> Bez() { int i = 0; while (true) yield return i++; }\nConsole.WriteLine(Bez().Max());",
			"var l = new List<string>(); for (int i = 0; i < 500; i++) l.Add(new string('a', 20000) + i); while (true) l.Sort();",
			"var b = System.Numerics.BigInteger.One; while (true) b = b * 1000003 * b;"]:
		var result := r.compile(code)
		assert_true(result.ok,code.left(60) + str(result.diagnostics))
		var start := Time.get_ticks_msec()
		var run := r.run("main",[])
		assert_false(run.ok,code.left(60))
		assert_lt(Time.get_ticks_msec() - start,3000,code.left(60))


## Po skončení programu nezůstanou objekty, které na sebe ukazují.
func test_objects_are_freed() -> void:
	var left := []
	for i in 6:
		var r := Runtime.new()
		var result := r.compile("class U { public U Dalsi; public Func<int> F; }\nvoid Main() { var a = new U(); var b = new U { Dalsi = a }; a.Dalsi = b; a.F = () => a.Dalsi == b ? 1 : 0; Console.WriteLine(a.F()); }")
		assert_true(result.ok,str(result.diagnostics))
		assert_true(r.run("main",[]).ok)
		r = null
		result = {}
		left.append(Performance.get_monitor(Performance.OBJECT_COUNT))
	assert_eq(left[5],left[2],str(left))


## Vnořená volání a lambdy se nepřekládají pro každou úroveň znovu. Výraz s příliš mnoha možnostmi se odmítne.
func test_nested_calls_compile_fast() -> void:
	var r := Runtime.new()
	var overloads := "int q = P.F(b => 1); class P { static int G() => @; public static int F(Func<int, int> f) => f(1); public static int F(Func<int, double> f) => 2; public static int F(Func<string, int> f) => 3; }"
	r.compile("int a = 1;")
	for case in [["z.Select(a# => @)",50,"a0","var z = new[] { 1, 2 }; var q = @;",true],
			["z.SelectMany(a# => @)",50,"new[] { a0 }","var z = new[] { 1, 2 }; var q = @;",true],
			["Math.Max(#, @)",100,"1","int q = @;",true],
			["Tuple.Create(@, #)",100,"1","var q = @;",true],
			["F(a# => @)",50,"a0 + 1",overloads,true],
			["F(a# => a# + @)",50,"a0",overloads,true]]:
		var code: String = case[2]
		for i in range(case[1] - 1,-1,-1):
			code = case[0].replace("#",str(i)).replace("@",code)
		code = case[3].replace("@",code)
		var start := Time.get_ticks_msec()
		var result := r.compile(code)
		assert_lt(Time.get_ticks_msec() - start,1500,case[0])      # cíl je 500 ms, zbytek je rezerva pro pomalý stroj
		assert_eq(result.ok,case[4],case[0] + str(result.diagnostics))
	var many := "a0"
	for i in range(1,20):
		many += " + a%d" % i
	for i in range(19,-1,-1):
		many = "F(a%d => %s)" % [i,many]
	var refused := r.compile(overloads.replace("@",many))
	assert_false(refused.ok)
	assert_string_contains(refused.diagnostics[0].message,"moc složitý")


## Zápis a čtení čísel s velkým exponentem je dlouhá práce, a tak stojí víc kroků.
func test_extreme_exponents_cost_steps() -> void:
	var r := Runtime.new()
	var steps := []
	for x in ["1.5","1.5e-300"]:
		assert_true(r.compile("double x = %s; int n = 0; for (int i = 0; i < 100; i++) n += (x * i).ToString().Length;" % x).ok)
		steps.append(r.run("main",[],{"max_steps": 20000}).steps)
	assert_gt(steps[1],steps[0] + 5000)
