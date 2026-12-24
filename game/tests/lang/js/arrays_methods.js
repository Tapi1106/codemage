const a = [5, 1, 4];
console.log(a.push(2, 3), a.pop(), a.unshift(0), a.shift(), a);
console.log(a.map((v, i) => v * i), a.filter((v) => v > 1), a.reduce((s, v) => s + v), a.reduce((s, v) => s + v, ""), a.reduceRight((s, v) => s + "-" + v));
console.log(a.find((v) => v > 3), a.find((v) => v > 9), a.findIndex((v) => v === 4), a.findIndex((v) => v > 9), a.findLast((v) => v > 1), a.findLastIndex((v) => v > 1));
console.log(a.some((v) => v > 4), a.every((v) => v > 4), [].some(() => true), [].every(() => false), a.includes(4), a.indexOf(4), a.lastIndexOf(9));
console.log(a.slice(1), a.slice(-2), a.slice(1, -1), a.slice(), a.concat(6, [7, [8]]), a.join("-"), a.join(), [null, undefined, 1].join());
const s = [1, 2, 3, 4, 5];
console.log(s.splice(1, 2), s, s.splice(1, 0, "x", "y"), s, s.splice(-1), s, s.splice(1), s);
console.log([1, 2, 3].reverse(), new Array(3).fill(0), [1, 2, 3, 4].fill(9, 1, 3), [1, [2, [3, [4]]]].flat(), [1, [2, [3, [4]]]].flat(Infinity), [1, 2].flatMap((v) => [v, v * 10]));
console.log([1, 2, 3].at(-1), [1, 2, 3].at(5), [..."ab"].entries().next(), [...["a", "b"].entries()], [...["a", "b"].keys()]);
console.log(Array.from("abc"), Array.from([1, 2], (v) => v * 2), Array.from({ length: 3 }, (_, i) => i * i), Array.from(new Set([1, 1, 2])), Array.of(7), Array.isArray([]), Array.isArray("a"));
console.log([3, 1, 2].toSorted(), [1, 2].toReversed(), [1, 2, 3].with(1, 9), [1, 2, 3].toSpliced(0, 1));
const seen = [];
[10, 20].forEach((v, i, all) => seen.push([v, i, all.length]));
console.log(seen, [1, 2, 3].indexOf(2, 2), [1, 2, 1].lastIndexOf(1), [1, 2, 1].lastIndexOf(1, -2));
const grid = Array.from({ length: 2 }, () => Array(3).fill("."));
grid[0][1] = "#";
console.log(grid.map((r) => r.join("")).join("\n"));
try { [].reduce((x, y) => x); } catch (e) { console.log(e.name + ": " + e.message); }
