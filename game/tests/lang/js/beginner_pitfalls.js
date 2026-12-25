console.log(0.1 + 0.2, 0.1 + 0.2 === 0.3, Math.abs(0.3 - (0.1 + 0.2)) < Number.EPSILON, "5" * "2", "5" + 2, "5" - 2, +"", +"abc", [] + [], [] + {}, [1, 2] + [3]);
console.log([10, 9, 1].sort(), ["b", undefined, "a"].sort(), [1, 2, 3].indexOf("2"), [NaN].includes(NaN), [NaN].indexOf(NaN), ["1", "2", "3"].map(parseInt), ["1", "2"].map(Number));
console.log(typeof null, typeof undefined, typeof NaN, typeof [], typeof (() => 1), typeof class {}, null ?? "x", 0 || "x", 0 ?? "x", "" && 5);
let a = [1, 2, 3], b = a; b.push(4); console.log(a, a === b, [1] === [1], { a: 1 } === { a: 1 }, a.length = 2, a, new Array(3), new Array(3).fill(0), [, 1], [...Array(3).keys()]);
console.log(parseInt("42px"), parseFloat("3.14abc"), Number("42px"), Number(""), Number(" 12 "), Number(null), Number(undefined), Number(true), Number([5]), Number("0x1f"), (25).toString(2), parseInt("ff", 16));
const v = [[0, 0], [0, 0]]; v[0][0] = 1; const sp = Array(2).fill([]); sp[0].push(1); console.log(v, sp, [3, 1, 2].reverse(), "abc".split("").reverse().join(""), delete a[0], a);
console.log(1 < 2 < 3, 3 > 2 > 1, !!"false", !![], null == undefined, null == 0, null >= 0, "b" > "a", "B" > "a", "10" < "9", 10 < 9, isNaN("abc"), Number.isNaN("abc"));
function bezReturn() { } console.log(bezReturn(), (() => { })(), (() => ({}))(), void 0, [1, 2, 3].forEach(x => x), Math.max(), Math.min(), Math.round(-2.5), Math.round(2.5), -7 % 3, 5 / 0);
var o = { a: 1, "b-c": 2, 3: "tři" }; for (const k in o) console.log(k, typeof k, o[k]); console.log(o.nic, o?.nic?.dal, "a" in o, o.hasOwnProperty("x"));
