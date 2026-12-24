class ChybaKouzla extends Error {
  constructor(m, kod, options) { super(m, options); this.name = "ChybaKouzla"; this.kod = kod; }
}
function nacti() { try { JSON.parse("{zle"); } catch (e) { throw new ChybaKouzla("Nejde načíst", 42, { cause: e }); } }
try { nacti(); } catch (e) {
  console.log(e.name, e.message, e.kod, e.cause.name, e instanceof ChybaKouzla, e instanceof Error, String(e));
  console.log(e.cause instanceof SyntaxError, Object.keys(e), e.stack.split("\n")[0]);
}
console.log(new Error("a", { cause: "b" }).cause, "cause" in new Error("x"));
const f = () => { try { return "try"; } finally { console.log("finally"); } }; console.log(f());
const g = () => { try { throw 1; } catch { return "catch"; } finally { return "vyhrál finally"; } }; console.log(g());
try { try { throw new Error("vnitřní"); } finally { console.log("úklid"); } } catch ({ message }) { console.log(message); }
try { null.x; } catch (e) { console.log(e.constructor.name, e.message); }
try { undefined.volej(); } catch (e) { console.log(e.message); }
try { ({}).volej(); } catch (e) { console.log(e.message); }
