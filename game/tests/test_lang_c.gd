extends GutTest

const Runtime := preload("res://scripts/systems/lang/c_runtime.gd")


func test_main() -> void:
	var c := Runtime.new()
	var result := c.compile("int main(void) { int x = 1; return x + 2; }")
	assert_true(result.ok,str(result.diagnostics))
	assert_eq(c.run("main",[]).value,3)


func test_gcc() -> void:
	var cases: Array = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/c/programs.json"))
	assert_gte(cases.size(),40)
	for item in cases:
		var c := Runtime.new()
		var result := c.compile(item.code)
		assert_true(result.ok,item.name + str(result.diagnostics))
		if result.ok:
			var r := c.run("main",[],{"input":item.input,"max_steps":20000})
			assert_true(r.ok,item.name+str(r.errors))
			assert_eq(r.output,item.output,item.name)
			assert_eq(r.value,0,item.name)


## Programy, které musí skončit chybou: řádek, druh a začátek hlášky.
func test_wrong_programs() -> void:
	var cases: Array = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/c/errors.json"))
	assert_gte(cases.size(),100)
	for item in cases:
		var c := Runtime.new()
		var result := c.compile(item.code,{},"en")
		assert_eq(result.ok,item.kind != "compile",item.name)
		var errors: Array = result.diagnostics.filter(func(d): return d.severity == "error")
		if result.ok:
			var r := c.run("main",[],{"input":item.input,"max_steps":20000})
			assert_eq(r.error_kind,item.kind,item.name)
			errors = r.errors
		if errors:
			assert_eq(errors[0].line,int(item.line),item.name)
			assert_eq(errors[0].message,item.message,item.name)


func compiled(code: String) -> Runtime:
	var c := Runtime.new()
	var result := c.compile(code)
	assert_true(result.ok,str(result.diagnostics)+" "+code.left(80))
	return c


func test_compile_errors() -> void:
	var cases := [
		["int f(void){\n int i=0\n return i;}",2],
		["int f(void){\n return (1+2;}",2],
		["int f(void){\n int *p = 5; return *p;}",2],
		["int f(void){\n const int n=2; n++; return n;}",2],
		["int f(void){\n int x; const int *p=&x; *p=4; return x;}",2],
		["int f(int x){\n if(x)return x;\n}",3],
		["void f(void){\n g();}\nvoid g(void){}",2],
		["void f(int x){}\nvoid g(void){ f(); }",2],
		["void f(int *x){}\nvoid g(void){ f(2); }",2],
		["#include <stdio.h>\nvoid f(void){printf(\"%d\",2.5);}",2],
		["#include <stdio.h>\nvoid f(void){int n; scanf(\"%d\",n);}",2],
		["#include <unknown.h>\nint x;",1],
		["typedef struct {int xs[2];} A;\nvoid f(const A *a){ a->xs[0]=1; }",2],
		["int f(void){return sizeof(int a);}",1],
		["int f(void){return 1;}\nint x=f();",2],
		["int f(int x){\n static int y=x; return y;}",2],
		["int f(void){typedef int I;return 0;}\nI n;",2],
		["struct Node{struct Node next;};",1],
		["int x[999999999];",1],
		["int f(void){\n return "+"9".repeat(500)+";}",2],
		["int main(){\n return "+"(".repeat(600)+"3"+")".repeat(600)+";}",2],
		["void f(void){\n"+"{".repeat(300)+"}".repeat(300)+"}",2],
		["int main(){\n return "+"1+".repeat(500)+"2;}",2],
		["int main(){\n return 1;\n/*",3],
	]
	for item in cases:
		var c := Runtime.new()
		var result := c.compile(item[0])
		assert_false(result.ok,item[0].left(70))
		if result.diagnostics:
			assert_eq(result.diagnostics[0].line,item[1],item[0].left(70))
			assert_gt(result.diagnostics[0].col,0)
		assert_eq(c.run("main",[]).error_kind,"compile")


func test_help() -> void:
	var c := Runtime.new()
	var en := c.compile("int f(void){int count=0; return cont;}",{},"en")
	assert_string_contains(en.diagnostics[0].message,"Unknown")
	assert_string_contains(en.diagnostics[0].hint,"count")
	var cs := c.compile("int main(){puts(\"ahoj\");}")
	assert_string_contains(cs.diagnostics[0].hint,"stdio.h")
	var warning := c.compile("int f(int x){if(x=2)return 1; return 0;}")
	assert_true(warning.ok)
	assert_eq(warning.diagnostics[0].severity,"warning")
	assert_string_contains(warning.diagnostics[0].hint,"==")
	assert_false(c.compile("void cast(Mage *m,World *w){mage_heal(m,3);}",{"api":["Mage.hp"]}).ok)


func test_runtime_errors() -> void:
	var prefix := "#include <stdlib.h>\n#include <assert.h>\nint *dead(void){int x=4; return &x;}\nint main(void){\n"
	for item in [
		["int a[2]; a[2]=4;","outside"],["int a[2]; return a[-1];","outside"],
		["int x; return x;","uninitialized"],["int *p=NULL; *p=2;","NULL"],
		["int *p=dead(); return *p;","expired"],["int *p; {int x=3; p=&x;} return *p;","expired"],
		["int *p=malloc(4); free(p); return *p;","freed"],
		["int *p=malloc(4); free(p); free(p);","Double free"],
		["int *p=malloc(8); free(p+1);","start"],["int x; free(&x);","start"],
		["int *p=malloc(4); return *p;","uninitialized"],
		["int *p=malloc(4); *p=2; int *q=realloc(p,8); free(q); return *p;","freed"],
		["char *p=\"abc\"; p[1]='x';","read-only"],
		["int x=2147483647; ++x;","Overflow"],
		["const int a[2]={1,2}; int *p=(int*)a; p[1]=0;","read-only"],
		["int x=50000; return x*x;","Overflow"],
		["long x=9223372036854775807L; x+=1;","Overflow"],
		["int *p=malloc(4); return 5/0;","Division"],
		["assert(0);","Assertion"],["int x=1; return x<<32;","shift"],
		["malloc(2);\ncalloc(3,4);","Blocks: 2"],
	]:
		var c := Runtime.new()
		var result := c.compile(prefix+item[0]+"\n}",{},"en")
		assert_true(result.ok,str(result.diagnostics))
		var r := c.run("main",[])
		assert_eq(r.error_kind,"runtime",item[0])
		if r.errors:
			assert_eq(r.errors[0].line,5,item[0])
			assert_string_contains(r.errors[0].message,item[1])


func test_limits_and_stats() -> void:
	var c := compiled("void loop(void){for(;;){}} int f(int n){return f(n+1);}")
	var r := c.run("loop",[],{"max_steps":120})
	assert_eq(r.steps,120)
	assert_eq(r.error_kind,"step_limit")
	r = c.run("f",[0])
	assert_eq(r.error_kind,"runtime")
	assert_eq(r.stats.recursion_depth,256)
	assert_eq(c.run("loop",[],{"max_steps":50000}).steps,20000)
	c = compiled("""void heal(Mage *m,int n){if(n>0){mage_heal(m,1);heal(m,n-1);}}
void cast(Mage *me,World *w){
 for(int i=0;i<2;++i)for(int j=0;j<3;j++) mage_shield(me,2,0.5);
 heal(me,3);
}""")
	var log := []
	c.set_host(func(api,args): log.append([api,args]))
	r = c.run("cast",[7,4],{"trace":true,"max_trace":30,"trace_statements":true})
	assert_true(r.ok,str(r.errors))
	assert_eq(r.stats.actions,9)
	assert_eq(r.stats.loop_iterations,8)
	assert_true(r.stats.nested_loops)
	assert_eq(r.stats.recursion_depth,4)
	assert_eq(r.stats.recursive_actions,2)
	assert_eq(log.size(),9)
	assert_true(r.trace.any(func(e): return e.get("statement",false)))
	assert_true(r.trace.any(func(e): return e.get("name")=="i" and e.declaration and e.function=="cast"))
	assert_true(r.trace.any(func(e): return e.get("name")=="j" and not e.declaration and e.value=="1"))
	assert_lte(r.trace.size(),30)
	assert_gt(c.count_statements("cast"),0)
	assert_eq(c.count_statements(),c.count_statements("cast")+c.count_statements("heal"))


func test_values() -> void:
	var c := compiled("""#include <stdbool.h>
#include <stdlib.h>
typedef struct {int n; char c; bool ok; double x; int a[2];} Result;
Result *make(Result r){ Result *p=malloc(sizeof *p); *p=r; p->a[0]++; return p; }
Result *none(void){return NULL;}
char *text(char *s){s[1]='z'; return s;}
int swap(int *a){int t=a[0]; a[0]=a[1]; a[1]=t; return t;}
int size(void){return sizeof(long)+sizeof(void*)+sizeof(long long);}
char letter(char c){return c;}
""")
	var r := c.run("make",[{"n":3,"c":"A","ok":true,"x":1.5,"a":[1,2]}])
	assert_true(r.ok,str(r.errors))
	assert_eq(r.value,{"n":3,"c":"A","ok":true,"x":1.5,"a":[2,2]})
	assert_null(c.run("none",[]).value)
	r = c.run("text",["abcd"])
	assert_eq(r.value,"azcd")
	assert_eq(r.ref_args,["azcd"])
	r = c.run("swap",[[4,9]])
	assert_eq(r.value,4)
	assert_eq(r.ref_args,[[9,4]])
	assert_eq(c.run("size",[]).value,24)
	assert_eq(c.run("letter",["X"]).value,"X")
	c = compiled("typedef struct Node{struct Node *next;} Node; Node *cycle(void){static Node x; x.next=&x; return &x;}")
	assert_eq(c.run("cycle",[]).error_kind,"runtime")


func test_game_api() -> void:
	var c := compiled("""#include "codemage.h"
void cast(Mage *m, World *w) {
 Enemy *out[2]; int n=world_enemies(w,out,2);
 Enemy *e=world_nearest_enemy(w);
 if(e && n==2 && out[0]==e && !enemy_is_boss(e)){
   Vec2 delta=vec2_sub(enemy_pos(e),mage_pos(m));
   if(world_distance(w,enemy_pos(e),mage_pos(m))==5)
     mage_shoot(m,ELEMENT_ARCANE,vec2_normalized(delta),enemy_hp(e));
 }
 wait(0.5); mage_dash(m,mage_facing(m));
}""")
	var log := []
	c.set_host(func(api,args):
		log.append([api,args])
		match api:
			"World.enemies": return [42,43,44]
			"World.nearestEnemy": return 42
			"Enemy.isBoss": return false
			"Enemy.hp": return 5
			"Enemy.pos": return Vector2(4,3)
			"Mage.pos": return Vector2.ZERO
			"Mage.facing": return Vector2.RIGHT
		return null)
	var r := c.run("cast",[9,100])
	assert_true(r.ok,str(r.errors))
	assert_eq(r.stats.actions,2)
	assert_has(log,["Enemy.hp",[42]])
	assert_has(log,["Mage.shoot",[9,0,Vector2(0.8,0.6),5]])
	assert_has(log,["Mage.dash",[9,Vector2.RIGHT]])


func test_hooks() -> void:
	var c := compiled("""#include <stdbool.h>
Stats build(void){return (Stats){3,1,2,4,2};}
Damage on_hit(Damage d,Mage *m){d.amount-=mage_hp(m); return d;}
Spell on_spell_incoming(Spell s,Mage *m){s.damage--;return s;}
Spell on_cast(Spell s,Mage *m){s.count=2;return s;}
void on_dash(Mage *m){mage_heal(m,3);}
void on_tick(Mage *m,double dt){if(dt>0)mage_heal(m,1);}
void on_event(Event event,Mage *m){if(event==EVENT_SHIELD_BLOCK)mage_recover_mana(m,2);}
Spell boss(Target *t){return (Spell){true,10,ELEMENT_FIRE,t};}
""")
	var log := []
	c.set_host(func(api,args):
		log.append([api,args])
		return 4)
	var opts := {"gear_hook":true}
	assert_eq(c.run("build",[]).value,{"hp":3,"speed":1,"magic":2,"mana":4,"regen":2})
	var spell := c.run("boss",[21])
	assert_eq(spell.value,{"hit":true,"damage":10,"element":1,"target":21,"speed":0.0,"count":0})
	assert_eq(c.run("onHit",[{"amount":7},9],opts).value.amount,3)
	assert_eq(c.run("onSpellIncoming",[spell.value,9],opts).value.damage,9)
	assert_eq(c.run("onCast",[spell.value,9],opts).value.count,2)
	assert_true(c.run("onDash",[9],opts).ok)
	assert_true(c.run("onTick",[9,0.4],opts).ok)
	assert_true(c.run("onEvent",[Equipment.RingEvent.SHIELD_BLOCK,9],opts).ok)
	assert_has(log,["Mage.recoverMana",[9,2]])
	assert_has(log,["Mage.heal",[9,3]])
	assert_has(log,["Mage.heal",[9,1]])


func test_familiar() -> void:
	var c := compiled("""#include <stdio.h>
void cast(Mage *m,World *w){world_summon(w);}
void update(Familiar *owl,World *w,int state[8]){
 state[0]++; familiar_shoot(owl,ELEMENT_ARCANE,(Vec2){1,0},state[0]);
}
void on_finish(int state[8]){printf("%d",state[0]);}""")
	var log := []
	var host := func(api,args): log.append([api,args])
	c.set_host(host)
	var r := c.run("cast",[1,2],{"keep_familiar":true})
	assert_true(r.ok,str(r.errors))
	if r.has("familiar"):
		c.compile("int main(void){return 0;}")
		for i in 2:
			var step: Dictionary = r.familiar.familiar_step(host,false)
			assert_true(step.ok,str(step.errors))
		assert_eq(r.familiar.familiar_step(host,true).output,"2")
		assert_has(log,["Familiar.shoot",[0,Vector2.RIGHT,2]])
	else:
		fail_test("Chybí pomocník.")


func test_mutations() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 481516
	var cases: Array = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/c/programs.json"))
	var chars := "*/[](){}.;=<>&+-@\\\n'\"0 xy"
	var c := Runtime.new()
	for i in 500:
		var s: String = cases[rng.randi_range(0,cases.size()-1)].code
		for j in rng.randi_range(1,5):
			var pos := rng.randi_range(0,s.length()-1)
			s = s.erase(pos,rng.randi_range(0,3)).insert(pos,chars[rng.randi_range(0,chars.length()-1)])
		var result := c.compile(s)
		if result.ok:
			c.run("main",[],{"max_steps":300})
		else:
			assert_false(result.diagnostics.is_empty())


func test_run_cost() -> void:
	var c := compiled("int main(){ int n=0; while(1){ n+=1; } }")
	var start := Time.get_ticks_usec()
	var result := c.run("main",[])
	print("C bench: ",Time.get_ticks_usec()-start," us")
	assert_eq(result.steps,10000)
	assert_eq(result.error_kind,"step_limit")


func test_utf8_and_limits() -> void:
	var c := compiled("""#include <stdio.h>
#include <string.h>
int main(void){
 const char *s="kůň";
 printf("Délka %s je %zu.\\n",s,strlen(s));
 char a[4]="a\\0b";
 printf("%s %d",a,a[2]);
}""")
	var r := c.run("main",[])
	assert_true(r.ok,str(r.errors))
	assert_eq(r.output,"Délka kůň je 5.\na 98")
	c = compiled("""#include <stdio.h>
int main(void){
 char s[6]; if(fgets(s,6,stdin)) puts(s);
 int ch=getchar(); printf("%d",ch);
}""")
	assert_eq(c.run("main",[],{"input":"kůňX"}).output,"kůň\n88")
	c = compiled("""#include <stdio.h>
int main(void){ char s[6]; if(scanf("%5s",s)==1) puts(s); }""")
	assert_eq(c.run("main",[],{"input":"kůňX"}).output,"kůň\n")
	c = compiled("""#include <string.h>
#include <stdio.h>
int main(void){
 unsigned long long bits=0x7ff0000000000000ULL;
 double d; memcpy(&d,&bits,sizeof d);
 printf("%e",d);
}""")
	assert_eq(c.run("main",[]).output,"inf")
	c = compiled("#include <stdio.h>\nint main(void){ for(;;)printf(\"%1000d\",1); }")
	assert_eq(c.run("main",[]).error_kind,"runtime")


func test_repeated_runs() -> void:
	var c := compiled("""#include <stdlib.h>
#include <string.h>
char *name(void){ char *p=malloc(4); strcpy(p,"abc"); return p; }
int calls(void){static int n; return ++n;}
int dice(void){return rand_between(1,6);}
""")
	for i in 2:
		var r := c.run("name",[])
		assert_true(r.ok,str(r.errors))
		assert_eq(r.value,"abc")
		assert_eq(c.run("calls",[]).value,1)
	assert_eq(c.run("dice",[],{"seed":7}).value,c.run("dice",[],{"seed":7}).value)
	assert_true(c.is_compiled())
	assert_true(c.has_function("name"))
	assert_false(c.has_function("malloc"))


func outcome(code: String, opts := {}) -> Dictionary:
	return compiled(code).run("main",[],opts)


## Volání jde do 256 úrovní, i když je v nich hodně vnořených výrazů a bloků.
func test_depth() -> void:
	var bodies := {
		"prostá":"return n ? f(n-1) : 7;",
		"ve výrazu":"if (n > 0) { { { return 1+(0+(0+(0+(0+(0+(f(n-1)-1)))))); } } } return 7;",
		"v cyklu":"for (int i = 0; i < 1; i++) { while (n > 0) { switch (n > 0) { case 1: do { return f(n-1); } while (1); } } } return 7;",
		"s goto":"if (n == 0) goto konec; { int a[4] = {0}; a[0] = f(n-1); return a[0]; } konec: return 7;",
	}
	for name in bodies:
		var c := compiled("int f(int n) { %s }" % bodies[name])
		for depth in [16,100,200,255]:
			var r := c.run("f",[depth])
			assert_true(r.ok,"%s %d %s" % [name,depth,r.errors])
			assert_eq(r.value,7,name)
			assert_eq(r.stats.recursion_depth,depth+1)
		for depth in [256,5000]:
			var r := c.run("f",[depth])
			assert_eq(r.error_kind,"runtime",name)
			assert_string_contains(r.errors[0].message,"Příliš hluboké volání funkce f")


## Porovnávací funkce qsort a bsearch může sama volat do hloubky, i další qsort.
func test_depth_in_library() -> void:
	var r := outcome("""#include <stdio.h>
#include <stdlib.h>
static int down(int n) { return n ? down(n-1) : 0; }
static int cmp(const void *a, const void *b) { return down(200)+*(const int*)a-*(const int*)b; }
static int nested(int n) { return n ? nested(n-1) : bsearch(&(int){2},(int[]){1,2,3},3,sizeof(int),cmp) != NULL; }
int main(void) {
	int a[] = {3,1,2};
	qsort(a,3,sizeof *a,cmp);
	printf("%d%d%d %d\\n",a[0],a[1],a[2],nested(50));
	return 0;
}""",{"max_steps":20000})
	assert_true(r.ok,str(r.errors))
	assert_eq(r.output,"123 1\n")
	r = outcome("""#include <stdlib.h>
static int cmp(const void *a, const void *b) { int x[] = {2,1}; (void)a; (void)b; qsort(x,2,sizeof *x,cmp); return 0; }
int main(void) { int a[] = {3,1}; qsort(a,2,sizeof *a,cmp); return 0; }""")
	assert_eq(r.error_kind,"runtime")
	assert_string_contains(r.errors[0].message,"Příliš hluboké volání funkce cmp")


func test_nested_expressions() -> void:
	for n in [10,30,45]:
		var r := outcome("int main(void) { int a = 1; return %sa%s; }" % ["(1+".repeat(n),")".repeat(n)])
		assert_true(r.ok,str(r.errors))
		assert_eq(r.value,n+1)
	# Vnořený výraz na dně hluboké rekurze.
	var c := compiled("int f(int n) { return n ? f(n-1) : %sn%s; }" % ["(1+".repeat(40),")".repeat(40)])
	assert_eq(c.run("f",[250]).value,40)
	for code in ["int main(void) { return %s1; }" % "!".repeat(400),"int main(void) { int a[1] = {0}; return a%s; }" % "[a".repeat(200),
			"int main(void) { int x = 1; return %s0; }" % "x ? 1 : ".repeat(300),"int x = %s1%s;" % ["{".repeat(200),"}".repeat(200)],
			"int %sx%s;" % ["(".repeat(200),")".repeat(200)],"struct a { ".repeat(200)]:
		var wrong := Runtime.new()
		assert_false(wrong.compile(code).ok,code.left(60))


## Upozornění nesmí vytlačit chybu ze seznamu.
func test_error_among_warnings() -> void:
	var c := Runtime.new()
	var result := c.compile("int main(void) {\n"+"	if (1) { int a; if (a = 2) { } }\n".repeat(60)+"	return x;\n}")
	assert_false(result.ok)
	assert_true(result.diagnostics.any(func(d): return d.severity == "error" and d.line == 62),str(result.diagnostics.back()))


## Chyba v rozvinutém makru ukazuje na řádek, kde ho hráč použil.
func test_macro_errors() -> void:
	var c := Runtime.new()
	var result := c.compile("#define ADD(a, b) ((a) + \\\n	(c))\nint main(void) {\n	return ADD(1, 2);\n}")
	assert_false(result.ok)
	assert_eq(result.diagnostics[0].line,4)
	assert_eq(result.diagnostics[0].col,9)
	assert_string_contains(result.diagnostics[0].message,"ADD")
	c = compiled("#define DIV(a, b) \\\n	((a) / (b))\nint main(void) {\n	int n = 0;\n	return DIV(1, n);\n}")
	assert_eq(c.run("main",[]).errors[0].line,5)


## Makra se nesmí rozvíjet donekonečna ani vyrobit obří program.
func test_macro_limits() -> void:
	var bomb := "#define A0 1+1+1+1+1+1+1+1\n"
	for i in 12:
		bomb += "#define A%d A%d+A%d+A%d+A%d\n" % [i+1,i,i,i,i]
	var start := Time.get_ticks_msec()
	for code in [bomb+"int main(void) { return A12; }","#define A B\n#define B A\nint main(void) { return A; }",
			"#define F(x) F(x) F(x)\nint main(void) { return F(F(F(F(1)))); }"]:
		var c := Runtime.new()
		assert_false(c.compile(code).ok,code.left(40))
	assert_lt(Time.get_ticks_msec()-start,3000)


func test_limits_of_new_parts() -> void:
	var r := outcome("int main(void) { znovu: goto znovu; }",{"max_steps":500})
	assert_eq(r.error_kind,"step_limit")
	assert_eq(r.steps,500)
	r = outcome("#include <stdlib.h>\nint main(void) { for (;;) { char a[1000]; a[0] = 1; } }",{"max_steps":20000})
	assert_true(r.error_kind in ["step_limit","runtime"])
	r = outcome("#include <stdlib.h>\nint main(void) { char *p = NULL; for (int n = 1; ; n *= 2) p = realloc(p,n); }")
	assert_eq(r.error_kind,"runtime")
	r = outcome("#include <stdio.h>\nint main(void) { for (;;) fputs(\"text\",stderr); }",{"max_steps":20000})
	assert_true(r.error_kind in ["step_limit","runtime"])
	assert_eq(r.output,"")


func test_warnings_like_gcc() -> void:
	for code in ["int main(void) { int x = 'ab'; return x-x; }","int main(void) { int a[2] = {1,2,3}; return a[0]-1; }",
			"int f(void) { return 0; }\nint main(void) { return f == 5; }",
			"#include <stdio.h> navic\nint main(void) { return 0; }","#include <stdio.h>\nint main(void) { int x = 1; printf(\"%d\",&x); return 0; }",
			"#include <stdio.h>\nint main(void) { printf(\"\\ x\"); return 0; }","struct a { int x };\nint main(void) { return 0; }"]:
		var c := Runtime.new()
		var result := c.compile(code)
		assert_true(result.ok,code+str(result.diagnostics))
		assert_true(result.diagnostics.any(func(d): return d.severity == "warning"),code)
	compiled("struct a { int x; ; };\nint main(void) { return 0; }")


## Hodnoty na hranici hry: pole proměnné délky, ukazatel na ukazatel, struktury a bitová pole. Argumenty se vrací změněné
## ve stejném tvaru, v jakém přišly.
func test_changed_arguments() -> void:
	for item in [
		["int test(int n,int a[n][n]){a[0][1]=9;return a[1][1];}",[2,[[2,3],[4,5]]],5,[2,[[2,9],[4,5]]]],
		["int test(int n,int m,int a[][n][m]){return a[1][0][1]++;}",[2,2,[[[1,2],[3,4]],[[5,6],[7,8]]]],6,[2,2,[[[1,2],[3,4]],[[5,7],[7,8]]]]],
		["int test(int n,int (*a)[n]){return a[1][0];}",[2,[[2,3],[4,5]]],4,[2,[[2,3],[4,5]]]],
		["int test(int **x){x[0][1]++;return x[0][1];}",[[[2,3],[4,5]]],4,[[[2,4],[4,5]]]],
		["int test(char **w){w[0][0]='X';w[1]=\"ba\";return 1;}",[["ab","cd"]],1,[["Xb","ba"]]],
		["struct X{int a;};int test(struct X *x){x->a=5;return x->a;}",[{"a":2}],5,[{"a":5}]],
		["struct X{int a;char *s;};int test(struct X *x){x[1].a=7;return x[0].a;}",[[{"a":1,"s":"k"},{"a":2,"s":"l"}]],1,[[{"a":1,"s":"k"},{"a":7,"s":"l"}]]],
		["struct X{unsigned a:2,b:3;int c:3;};int test(struct X *x){x->b=7;return x->c;}",[{"a":2,"b":1,"c":-2}],-2,[{"a":2,"b":7,"c":-2}]],
		["struct X{unsigned a:2,b:2;int c:3;_Bool d:1;};struct X test(void){return (struct X){2,3,-1,1};}",[],{"a":2,"b":3,"c":-1,"d":true},[]],
		["struct N{int v;struct N *next;};int test(struct N *n){n->next=n;n->v=4;return 0;}",[{"v":1}],0,[{"v":4,"next":null}]],
		["int test(int **p){int x=3;p[0]=&x;return *p[0];}",[[[1,2]]],3,[[null]]],
		["int test(int *p){*p=8;return 0;}",[3],0,[8]],
	]:
		var r := compiled(item[0]).run("test",item[1])
		assert_true(r.ok,item[0]+str(r.errors))
		assert_eq(r.value,item[2],item[0])
		assert_eq(r.ref_args,item[3],item[0])
	var r := compiled("int test(int n,int a[n][n]){return a[1][0];}").run("test",[2,[[2,3],[4]]])
	assert_eq(r.error_kind,"runtime")


## Funkce, které volá hra, se zkontrolují už při překladu. Statická proměnná nesmí nic spustit před kouzlem.
func test_game_functions() -> void:
	var cast := "void cast(Mage *m,World *w){world_summon(w);}"
	for code in ["void update(int x,int y,int z){}","void update(Familiar *f,World *w,int s[8]){}\nvoid on_finish(int a,int b){}",
			"void update(Familiar *f,World *w,long s[8]){}"]:
		var c := Runtime.new()
		assert_false(c.compile(code+"\n"+cast).ok,code)
	compiled("void update(Familiar *f,World *w,int *s){}\nvoid on_finish(const int s[8]){}\n"+cast)
	compiled("int update(int x){return x;}\nvoid cast(Mage *m,World *w){update(1);}")
	assert_false(Runtime.new().compile("int f(void){for(;;);return 1;}int *p=&(int){f()};void cast(Mage *m,World *w){}").ok)


func test_print_details() -> void:
	var r := outcome("""#include <stdio.h>
int main(void){
 int a=0;short b=0;signed char c=0;long d=0;
 printf("ab%ncd%hnef%hhngh%ln|",&a,&b,&c,&d);printf("%d %d %d %ld|",a,b,c,d);
 printf("%a %a %A %a",0.5,1.0,-10.75,0.0);return 0;}""")
	assert_eq(r.output,"abcdefgh|2 4 6 8|0x1p-1 0x1p+0 -0X1.58P+3 0x0p+0")


## Programy, které dřív zamrzly nebo shodily hru, skončí chybou nebo limitem v rozumném čase.
func test_demanding_programs() -> void:
	var many := func(text: String, n: int) -> String: return text.repeat(n)
	var parts := {
		"int a%s;int main(void){return 0;}" % many.call("[1]",3000):false,
		"int %sa%s;int main(void){return 0;}" % [many.call("(",3000),many.call(")",3000)]:false,
		"int %sf%s;int main(void){return 0;}" % [many.call("(*",1500),many.call(")(int)",1500)]:false,
		"int main(void){int x=%s1;return x;}" % many.call("- ",5000):false,
		"int main(void)%s%s" % [many.call("{",5000),many.call("}",5000)]:false,
		"#if %s1%s\n#endif\nint main(void){return 0;}" % [many.call("(",5000),many.call(")",5000)]:false,
		"#if %s1\n#endif\nint main(void){return 0;}" % many.call("!",9000):false,
		"#define S(x) #x\n#define Q(x) S(x)\nchar *s=%s\"a\"%s;int main(void){return 0;}" % [many.call("Q(",20),many.call(")",20)]:false,
		"#define X(x) x\nint main(void){int x=%s%s;return 0;}" % [many.call("X(",90),many.call(")",90)]:false,
		"#define C(a,b) a##b\n#define D(a) C(a,a)\n#define E(a) D(a)\nint main(void){int x=%s1%s;return 0;}" % [many.call("E(",25),many.call(")",25)]:false,
		"int main(void){%sreturn 0;}" % "".join(range(300).map(func(i): return "int a%d[4096]={[0 ... 4095]=1};" % i)):false,
		"int main(void){switch(1){case -9223372036854775807LL-1 ... 9223372036854775807LL:;}return 0;}":false,
		"int main(void){struct X{};struct X x={1};return 0;}":false,
		"int main(void){return _Generic(1,%sint:0);}" % "".join(range(1,900).map(func(i): return "int(*)[%d]:1," % i)):false,
		"int main(void){int a[4096][24]={[0 ... 4095]={%s1}};return a[0][0];}" % many.call("1,",23):false,
		"int a[2000][2]={[0 ... 1999]={1,1},%s};int main(void){return 0;}" % ",".join(range(1000).map(func(i): return "[%d]={1}" % i)):false,
		"%s#define X800 1\nint main(void){int a=%sX0;}" % ["".join(range(800).map(func(i): return "#define X%d X%d\n" % [i,i+1])),many.call("X0+",22)]:false,
		"int x%s=1;int main(void){return 0;}" % many.call("\\\n",7000):true,
		"#if 0 && ((-9223372036854775807LL-1)/-1)\n#endif\n#if (-9223372036854775807LL-1)%-1\n#endif\nint main(void){return 0;}":true,
		"#include <limits.h>\nenum{A=(int)(LONG_MIN%-1)};int b[(LONG_MIN/-1<0)+1];int main(void){return A;}":true,
	}
	for code: String in parts:
		var c := Runtime.new()
		var start := Time.get_ticks_msec()
		var result := c.compile(code)
		assert_eq(result.ok,parts[code],code.left(60))
		if result.ok:
			assert_true(c.run("main",[]).ok,code.left(60))
		assert_lt(Time.get_ticks_msec()-start,2000,code.left(60))


## Knihovna platí kroky i za dlouhé texty.
func test_library_costs() -> void:
	var head := "#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nchar a[300001],b[50001],c[200];\nint main(void){memset(a,65,300000);memset(b,66,50000);int n=0;double d;for(int i=0;i<9000;i++){"
	for body in ["n+=strstr(a,b)!=0;","n+=strcspn(a,b)>0;","n+=strspn(a,\"xA\")>0;","n+=strpbrk(a,\"xyz\")!=0;","n+=strlen(a+i)>5;",
			"n+=strchr(a,'q')!=0;","n+=strcmp(a,a+1)>0;","n+=sscanf(a,\"%*s%d\",&n);","b[0]=' ';n+=atoi(b);","memset(b,'1',50000);d=strtod(b,0);",
			"sprintf(c,\"%.90e\",1e300);","qsort(b,50000,1,(int(*)(const void*,const void*))strcmp);","memmove(a,a+1,200000);","n+=memcmp(a,a+1,200000);"]:
		var start := Time.get_ticks_msec()
		var r := outcome(head+body+"}return 0;}")
		assert_false(r.ok,body)
		assert_lt(Time.get_ticks_msec()-start,2000,body)


## Osm čtení čísla dlouhého milion znaků se do limitu kroků nevejde, ať je dlouhá kterákoli jeho část.
func test_long_numbers() -> void:
	var head := "#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\nchar a[1048576];double d;int main(void){"
	for part in ["0x1p","0x1p-","1e","1e-","0x","0x.","0.","1"]:
		for read in ["d=strtod(a,NULL);","d=atof(a);","sscanf(a,\"%lf\",&d);","d=strtol(a,NULL,0);"]:
			if read.contains("strtol") and part != "0x" and part != "1":
				continue
			var body := "memset(a,'0',sizeof a-1);memcpy(a,\"%s\",%d);for(int i=0;i<8;i++){%s}return 0;}" % [part,part.length(),read]
			var start := Time.get_ticks_msec()
			assert_false(outcome(head+body).ok,part+" "+read)
			assert_lt(Time.get_ticks_msec()-start,500,part+" "+read)
	var zeros := "0".repeat(5000)
	assert_eq(outcome("#include <stdio.h>\nint main(void){printf(\"%%g %%g\",0x1p%s3,1e-%s2);return 0;}" % [zeros,zeros]).output,"8 0.01")
