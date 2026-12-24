let x = "vně";
{
	let x = "uvnitř";
	console.log(x);
	{ const x = 3; console.log(x); }
}
console.log(x);
function shadow(x) { if (x > 1) { let x = 100; x++; } return x; }
console.log(shadow(5));
try { console.log(early); let early = 1; } catch (e) { console.log(e.name + ": " + e.message); }
try { useLater(); } catch (e) { console.log(e.message); }
const later = 5;
function useLater() { return later; }
console.log(useLater(), hoisted());
function hoisted() { return "nahoře"; }
{
	console.log(inner());
	function inner() { return "blok"; }
}
for (let i = 0; i < 2; i++) { let i = "jiné"; console.log(i); }
const outer = () => { const a = 1; return () => { const b = a + 1; return () => a + b; }; };
console.log(outer()()());
switch (1) { case 0: let z = 1; case 1: try { z; } catch (e) { console.log(e.message); } }
console.log(typeof x, typeof nothing);
const f = function fact(n) { return n < 2 ? 1 : n * fact(n - 1); };
console.log(f(5), f.name, typeof fact);
