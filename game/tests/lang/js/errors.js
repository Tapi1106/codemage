const attempts = {
	nothing: () => null.x, method: () => undefined.f(), call: () => { const o = {}; o.go(); }, notFunction: () => { const n = 5; n(); },
	constant: () => { throw new RangeError("mimo"); }, text: () => { throw "jen text"; }, object: () => { throw { code: 7 }; },
	iterable: () => { for (const x of 5) ; }, spread: () => { const o = {}; return [...o]; }, wide: () => Math.max(...5), repeat: () => "a".repeat(-1), fixed: () => (1).toFixed(101),
	json: () => JSON.parse("{bad}"), radix: () => (5).toString(1), instance: () => ({}) instanceof 5, inOperator: () => "a" in "abc", newer: () => new (() => 1)(),
	deep: () => { const o = { a: {} }; return o.a.b.c; }, setter: () => { null.x = 1; }, callback: () => [1].map(3), entries: () => new Map([1]),
};
for (const [name, f] of Object.entries(attempts)) {
	try { f(); console.log(name, "bez chyby"); } catch (e) { console.log(name, e instanceof Error ? `${e.name}: ${e.message}` : e); }
}
const flow = (n) => { try { if (n === 0) return "návrat"; if (n === 1) throw new Error("chyba"); return "konec"; } catch (e) { return "catch " + e.message; } finally { console.log("finally", n); } };
console.log(flow(0), flow(1), flow(2));
const override = () => { try { return 1; } finally { return 2; } };
console.log(override());
for (let i = 0; i < 3; i++) { try { if (i === 1) continue; console.log("i", i); } finally { console.log("úklid", i); } }
try { try { throw new Error("vnitřní"); } finally { console.log("f1"); } } catch { console.log("bez jména"); }
try { try { throw new Error("a"); } catch (e) { throw new Error("b", { cause: e }); } } catch (e) { console.log(e.message, e.cause.message); }
const e = new Error("zpráva"); console.log(e.name, e.message, e.toString(), Object.keys(e), new Error().message === "", Error("bez new").message, new TypeError("t") instanceof Error);
