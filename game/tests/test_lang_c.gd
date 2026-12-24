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
			var r := c.run("main",[],{"input":item.input})
			assert_true(r.ok,item.name+str(r.errors))
			assert_eq(r.output,item.output,item.name)
			assert_eq(r.value,0,item.name)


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
		["#include <stdio.h>\nvoid f(char *fmt){printf(fmt,1);}",2],
		["void f(int n){\n int a[n]; }",2],
		["union A {double d; int x;};",1],
		["struct Node{struct Node next;};",1],
		["int x[999999999];",1],
		["#define SUM(x) ((x)+1)\nint i;",1],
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
	assert_eq(r.stats.recursion_depth,32)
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
	assert_eq(c.run("main",[]).error_kind,"runtime")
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
