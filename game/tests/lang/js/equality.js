const values = [0, 1, -1, "", "0", "1", "a", true, false, null, undefined, NaN];
for (const a of values) {
	console.log(a, values.map((b) => (a == b ? 1 : 0)).join(""), values.map((b) => (a === b ? 1 : 0)).join(""));
}
console.log([] == [], [1] == 1, [] == "", [1, 2] == "1,2", ({}) == "[object Object]", null == 0, null >= 0);
console.log("b" > "a", "B" > "a", "10" < "9", "10" < 9, 10 < "9", "abc" < "abd", "a" < "ab", "Z" < "a", "č" > "z");
console.log(null < 1, undefined < 1, undefined == null, undefined === null, NaN != NaN, NaN !== NaN);
console.log(Object.is(NaN, NaN), Object.is(0, -0), Object.is("a", "a"));
const o = { a: 1 }, p = o;
console.log(o === p, o === { a: 1 }, [1, 2].includes(1), [NaN].includes(NaN), [NaN].indexOf(NaN));
