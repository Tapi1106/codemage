function f(x) { var x; return x }
console.log(f(5));
function g(x) { var x = 7; return x }
console.log(g(5));
let x = 2;
function h(a = x) { var x; return a + ":" + x }
console.log(h(), h(1));
function i(a = 2, b = a) { var a; return a + b }
console.log(i(), i(5), i(5, 6));
function j(a = 1, read = () => a) { var a; a = 9; return a + ":" + read() }
console.log(j());
function k(a, read = () => a) { a = 9; return a + ":" + read() }
console.log(k(1));
function l({ a }, [b] = [a]) { var a = a + 1, b; return [a, b] }
console.log(l({ a: 4 }));
function m(a = 1) { function a() { return "uvnitř" } return typeof a }
console.log(m());
const n = (a = 3, ...rest) => { var rest; var a; return rest.length + a };
console.log(n(1, 2, 3), n());
function o(a = 1) { if (a) { var c = 5 } return c }
console.log(o(), o(0));
function p(a = 1) { let c = a * 2; const d = () => c + a; class E { static v = c } return d() + E.v }
console.log(p(), p(2));
function* q(a = 1) { var a; yield a; a = 5; yield a }
console.log([...q()], [...q(8)]);
async function r(a = 1) { var a; await null; return a }
r(3).then(v => console.log("async", v));
function s(a = 1) { var b = arguments.length; var a; return [a, b, this === undefined] }
console.log(s(), s(2, 3));
const t = function u(a = 1) { return typeof u };
console.log(t());
const v = function w(a = 1) { var w; return typeof w };
console.log(v());
function y(a = z(), b) { function z() { return "z" } return a }
function z() { return "venku" }
console.log(y());
class K { constructor(a = 1) { var a; this.a = a } m(b = this.a) { var b; return b } static set v(q = 1) { var q; console.log("set", q) } }
console.log(new K().m(), new K(4).m(), new K(4).m(6));
K.v = undefined;
function rec(n = 3) { var n; if (n <= 0) return 0; return n + rec(n - 1) }
console.log(rec());
function loops(a = 1) { for (var i = 0; i < 2; i++) { var a; a += i } return a + ":" + i }
console.log(loops());
