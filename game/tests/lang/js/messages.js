const x=[[]]; x.y={};
try { ({a:1,b:x}).v() } catch(e) { console.log("({a:1,b:x}).v()", "→", e.message) }
try { [1,x].v() } catch(e) { console.log("[1,x].v()", "→", e.message) }
try { [].v() } catch(e) { console.log("[].v()", "→", e.message) }
try { [...{}] } catch(e) { console.log("[...{}]", "→", e.message) }
try { const [q]={a:1} } catch(e) { console.log("const [q]={a:1}", "→", e.message) }
try { ({a(){}}).v() } catch(e) { console.log("({a(){}}).v()", "→", e.message) }
try { 'a'.v() } catch(e) { console.log("'a'.v()", "→", e.message) }
try { (1).v() } catch(e) { console.log("(1).v()", "→", e.message) }
try { `a`.v() } catch(e) { console.log("`a`.v()", "→", e.message) }
try { (()=>1).v() } catch(e) { console.log("(()=>1).v()", "→", e.message) }
try { (x+1).v() } catch(e) { console.log("(x+1).v()", "→", e.message) }
try { x.y.v() } catch(e) { console.log("x.y.v()", "→", e.message) }
try { x[0].v() } catch(e) { console.log("x[0].v()", "→", e.message) }
try { x[x].v() } catch(e) { console.log("x[x].v()", "→", e.message) }
try { new Date().v() } catch(e) { console.log("new Date().v()", "→", e.message) }
try { (function(){}).v() } catch(e) { console.log("(function(){}).v()", "→", e.message) }
try { /a/.v() } catch(e) { console.log("/a/.v()", "→", e.message) }
try { [1,[2]].v() } catch(e) { console.log("[1,[2]].v()", "→", e.message) }
try { ({a:{}}).v() } catch(e) { console.log("({a:{}}).v()", "→", e.message) }
try { for (const q of {a:1}); } catch(e) { console.log("for (const q of {a:1});", "→", e.message) }
try { null.v } catch(e) { console.log("null.v", "→", e.message) }
try { (x?1:2).v() } catch(e) { console.log("(x?1:2).v()", "→", e.message) }
try { `a${x}`.v() } catch(e) { console.log("`a${x}`.v()", "→", e.message) }
try { (-x).v() } catch(e) { console.log("(-x).v()", "→", e.message) }
try { typeof x() } catch(e) { console.log("typeof x()", "→", e.message) }
try { 1n.v() } catch(e) { console.log("1n.v()", "→", e.message) }