extends GutTest

const Runtime = preload("res://scripts/systems/lang/java_runtime.gd")


func test_smoke() -> void:
	var r := Runtime.new()
	var result := r.compile("int sum(int n) { int s = 0; for (int i=1; i<=n; ++i) s += i; return s; }")
	assert_true(result.ok,str(result))
	var value := r.run("sum",[5])
	assert_eq(value.value,15,str(value))


func test_compiler_examples() -> void:
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/java/programs.json"))
	assert_gte(cases.programs.size(),40)
	for example in cases.programs:
		var r := Runtime.new()
		var result := r.compile(example.code)
		var label: String = "java/" + example.name
		assert_true(result.ok,label + " " + str(result.diagnostics))
		if result.ok:
			var run := r.run("main",[])
			assert_true(run.ok,label + " " + str(run.errors))
			assert_eq(run.output,example.output,label)


func test_compile_errors() -> void:
	var r := Runtime.new()
	for body in ["int x = 2.5;", "int x; return x;", "if (n) return 2;", "if (n = 1) return 2;",
			"if(n==0) return 1;", "return 3; n++;", "return f();", "return f(true);",
			"return n.missing();", "int x = 2\nreturn x;", "if(n > 0 {return 1;}", "final int x=4; x++;",
			"return " + "(".repeat(500) + "0" + ")".repeat(500) + ";", "return " + "9".repeat(200) + ";"]:
		var compiled := r.compile("int f(int n) {\n" + body + "\n}")
		assert_false(compiled.ok,body.left(50))
		if not compiled.ok:
			var diag: Dictionary = compiled.diagnostics[0]
			assert_gt(diag.col,0)
			assert_gt(diag.line,0)
			assert_ne(diag.hint,"")
	var typo := r.compile("int f(int count) {\nreturn coutn;\n}",{},"en")
	assert_false(typo.ok)
	assert_eq(typo.diagnostics[0].line,2)
	assert_eq(typo.diagnostics[0].col,8)
	assert_string_contains(typo.diagnostics[0].hint,"count")
	assert_string_contains(typo.diagnostics[0].message,"Unknown")
	assert_eq(r.run("f",[2]).error_kind,"compile")


func test_input_output_trace() -> void:
	var r := Runtime.new()
	var result := r.compile("void main(){int n=Integer.parseInt(IO.readln()); n=(n+1)*2; IO.println(n);}")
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
	assert_eq(run.exception,"ArithmeticException")
	assert_eq(run.errors[0].line,2)
	run = r.run("g",[[1]])
	assert_eq(run.exception,"ArrayIndexOutOfBoundsException")
	assert_eq(run.errors[0].line,5)
	assert_eq(r.run("g",[null]).exception,"NullPointerException")
	assert_true(r.compile("void spin(){while(true){}}").ok)
	var start := Time.get_ticks_usec()
	run = r.run("spin",[],{"max_steps":10000})
	print("10 000 java: ",Time.get_ticks_usec()-start," us")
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
	var result := r.compile("int[] change(int[] a, char c, boolean b, double x){ if(b) a[0]=c+(int)x; return a; }\nMap<String,Integer> bump(Map<String,Integer> m){m.put(\"x\",m.get(\"x\")+1); return m;}\nchar echo(char c){return c;}")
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
void rec(Mage m,int n){if(n==0)return; m.heal(1); rec(m,n-1);}
void cast(Mage m, World w) {
    for(int i=0;i<2;i++){
        for(int j=0;j<2;j++) m.shoot(Element.ARCANE,m.facing(),5);
    }
    rec(m,3);
    Enemy e=w.nearestEnemy();
    if(e!=null && e.isBoss()) m.dash(e.pos().sub(m.pos()).normalized());
    wait(0.25);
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
Stats build(){return new Stats(1,2,3,4,5);}
Damage onHit(Damage d,Mage m){d.amount/=2;return d;}
Spell onCast(Spell s,Mage m){s.damage+=3;return s;}
Spell onSpellIncoming(Spell s,Mage m){s.damage--;return s;}
void onDash(Mage m){m.heal(1);}
void onTick(Mage m,double dt){m.shield(2,dt);}
void onEvent(Event e,Mage m){if(e==Event.SHIELD_BLOCK)m.recoverMana(1);}
Spell boss(Target t){return new Spell(true,10,Element.FIRE,t);}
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
void cast(Mage m,World w){w.summon();}
void update(Familiar owl,World w,Map<String,Integer> m){m.put("n",m.getOrDefault("n",0)+1);}
void onFinish(Map<String,Integer> m){IO.println(m.get("n"));}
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
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/java/programs.json"))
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
class Bad extends RuntimeException { Bad(String s){super("bad "+s);} }
class Resource implements AutoCloseable {public void close(){IO.println("closed");}}
void main(){
    try(var x=new Resource()){throw new Bad("x");}
    catch(Bad e){IO.println(e.getMessage());}
    finally{IO.println("end");}
}""")
	assert_true(result.ok,str(result))
	assert_eq(r.run("main",[]).output,"closed\nbad x\nend\n")


func test_capture_and_dialect_rules() -> void:
	var r := Runtime.new()
	assert_false(r.compile("void main(){int x=3; Supplier<Integer> s=()->x; x++;}").ok)
	assert_false(r.compile("void main(){int x=2; x++; Runnable f=()->IO.println(x);}").ok)
	assert_false(r.compile("void main(){bool x=true;}").ok)
	assert_false(r.compile("int f(){return 1;} int f(){return 2;}").ok)
	var result := r.compile("""
enum Color {RED,GREEN}
void main(){
    final String s="a";
    IO.println(s+"b"=="ab");
    IO.println(Color.GREEN);
    Optional<String> value=Optional.ofNullable(null);
    IO.println(value.orElse("empty"));
    var items=new ArrayList<>(List.of(1,2));
    IO.println(items.get(0)+1);
}""")
	assert_true(result.ok,str(result))
	assert_eq(r.run("main",[]).output,"true\nGREEN\nempty\n2\n")


func test_round_trip_digits() -> void:
	var r := Runtime.new()
	assert_true(r.compile("void main(){IO.println(1.0/3); IO.println(0.1+0.2);}").ok)
	assert_eq(r.run("main",[]).output,"0.3333333333333333\n0.30000000000000004\n")


func test_lazy_stream_and_identity() -> void:
	var r := Runtime.new()
	var result := r.compile("""
void main(){
    List<Integer> xs=new ArrayList<>();
    xs.add(1);
    var query=xs.stream().mapToInt(x->x*2);
    xs.add(4);
    IO.println(query.sum());
    try { IO.println(query.sum()); } catch(IllegalStateException e){IO.println("used");}
    String x="ok";
    IO.println(x=="ok");
}""")
	assert_true(result.ok,str(result))
	assert_eq(result.diagnostics[0].severity,"warning")
	var run := r.run("main",[])
	assert_true(run.ok,str(run.errors))
	assert_eq(run.output,"10\nused\ntrue\n")
	assert_false(r.compile("void main(){var xs=List.of(1,2); xs.push(3);}").ok)
	assert_false(r.compile("void main(){Arrays.sort(2);}").ok)



func test_reference_programs() -> void:
	var examples = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/java/probe.json"))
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
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/java/rejected.json"))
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
	for case in [["void main() {\n int x = 5\n IO.println(x);\n}",2,"Chybí „;“","Missing"],
			["void main() {\n IO.println((1 + 2);\n}",2,"Chybí „)“","Missing"],
			["void main() {\n int pocet = 3;\n IO.println(Pocet);\n}",3,"pocet","pocet"],
			["void main() {\n String s = 5;\n}",2,"String.valueOf","String.valueOf"],
			["int f(int a) {\n if (a > 0) return 1;\n}",3,"všech cestách","return"],
			["void main() {\n int a = 1;\n if (a = 2) IO.println(a);\n}",3,"==","=="],
			["void main() {\n string s = \"a\";\n}",2,"String","String"],
			["void main() {\n system.out.println(1);\n}",2,"System","System"],
			["void main() {\n int x;\n IO.println(x);\n}",3,"nemá hodnotu","value"],
			["void main() {\n String s = \"a\";\n IO.println(s.length);\n}",3,"length()","length()"],
			["void main() {\n int[] p = {1};\n IO.println(p.length());\n}",3,"length","length"],
			["void main() {\n var a = List.of(\"a\").stream().map(String::lenght).toList(); }",2,"lenght. Nemyslíš length?","lenght. Did you mean length?"],
			["void main() {\n var a = List.of(\"a\").stream().map(x -> x.lenght()).toList(); }",2,"lenght. Nemyslíš length?","lenght. Did you mean length?"],
			["void main() {\n var a = List.of(\"a\").stream().filter(x -> x.length()).toList(); }",2,"Lambda tu má vracet boolean, ale vrací int","must return boolean here but returns int"],
			["void main() { var a = List.of(1);\n foreach (int x : a) { } }",2,"Java slovo foreach nemá","Java has no foreach"],
			["void main() {\n String s = List.of(\"a\").stream().findFirst(); }",2,"orElse","orElse"],
			["record Bod(int x) { void f() {\n this.x = 5; } }\nvoid main() { }",2,"new Bod(…)","new Bod(…)"],
			["interface I { void f(); }\nclass A implements I {\n void f() { } }\nvoid main() { }",3,"musí být public","must be public"],
			["void main() { List<String> a = null;\n List<Object> b = a; }",2,"new ArrayList<>(…)","new ArrayList<>(…)"],
			["void main() { Function<Integer, Integer> f = (a, b) -> a; }",1,"má mít 1 parametr.","needs 1 parameter here"]]:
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
	for code in ["int f(int n) { return n == 0 ? 0 : 1 + Stream.of(n - 1).map(x -> f(x)).findFirst().get(); }\nvoid main() { IO.println(f(150)); }",
			"class U implements Comparable<U> { int n; U(int n) { this.n = n; } public int compareTo(U o) { if (n == 0) return 0; List<U> l = new ArrayList<>(); l.add(new U(n - 1)); l.add(new U(n - 1)); Collections.sort(l); return 0; } }\nvoid main() { new U(150).compareTo(null); }",
			"class U { U d; U(U d) { this.d = d; } public String toString() { return \"\" + List.of(d == null ? \"\" : d); } }\nvoid main() { U u = null; for (int i = 0; i < 150; i++) u = new U(u); IO.println(u.toString().length()); }"]:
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
	for code in ["void main() { String s = \"ab\"; while (true) { s = s + s; } }",
			"void main() { IO.println(Stream.iterate(1, x -> x + 1).filter(x -> x < 0).count()); }",
			"void main() { IO.println(IntStream.range(0, 2000000000).filter(x -> x < 0).count()); }",
			"void main() { List<String> l = new ArrayList<>(); for (int i = 0; i < 500; i++) l.add(\"a\".repeat(20000) + i); while (true) Collections.shuffle(l); }",
			"void main() { var b = java.math.BigInteger.TWO; while (true) b = b.multiply(b); }"]:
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
		var result := r.compile("class U { U dalsi; Supplier<Integer> f; }\nvoid main() { U a = new U(); U b = new U(); b.dalsi = a; a.dalsi = b; a.f = () -> a.dalsi == b ? 1 : 0; IO.println(a.f.get()); }")
		assert_true(result.ok,str(result.diagnostics))
		assert_true(r.run("main",[]).ok)
		r = null
		result = {}
		left.append(Performance.get_monitor(Performance.OBJECT_COUNT))
	assert_eq(left[5],left[2],str(left))


## Vnořená volání a lambdy se nepřekládají pro každou úroveň znovu. Výraz s příliš mnoha možnostmi se odmítne.
func test_nested_calls_compile_fast() -> void:
	var r := Runtime.new()
	r.compile("void main() { }")
	for case in [["List.of(@)",100,"1","void main() { var q = @; }",true],
			["Map.of(\"a\", @)",100,"1","void main() { var q = @; }",true],
			["List.of(@, #)",100,"1","void main() { List<Object> q = @; }",true],
			["new ArrayList<>(@)",100,"List.of(1)","void main() { var q = @; }",true],
			["Optional.of(@).map(x# -> x#)",100,"1","void main() { var q = @; }",true],
			["z.stream().map(a# -> @)",50,"a0","void main() { var z = List.of(1); var q = @; }",true]]:
		var code: String = case[2]
		for i in range(case[1] - 1,-1,-1):
			code = case[0].replace("#",str(i)).replace("@",code)
		code = case[3].replace("@",code)
		var start := Time.get_ticks_msec()
		var result := r.compile(code)
		assert_lt(Time.get_ticks_msec() - start,1500,case[0])      # cíl je 500 ms, zbytek je rezerva pro pomalý stroj
		assert_eq(result.ok,case[4],case[0] + str(result.diagnostics))


## Zápis a čtení čísel s velkým exponentem je dlouhá práce, a tak stojí víc kroků.
func test_extreme_exponents_cost_steps() -> void:
	var r := Runtime.new()
	var steps := []
	for x in ["1.5","1.5e-300"]:
		assert_true(r.compile("void main() { double x = %s; int n = 0; for (int i = 0; i < 100; i++) n += (\"\" + x * i).length(); }" % x).ok)
		steps.append(r.run("main",[],{"max_steps": 20000}).steps)
	assert_gt(steps[1],steps[0] + 5000)
