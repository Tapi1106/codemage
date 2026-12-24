const it = [1, 2].values();
console.log(it.next(), [...it], it.next());
const e = ["a", "b"].entries(); for (const [i, v] of e) { console.log(i, v); break; } console.log([...e]);
const keys = new Map([["x", 1], ["y", 2]]).keys(); console.log(keys.next().value, [...keys]);
console.log(Math.max(...new Set([3, 9, 4])), [..."ab", ...[1], ...new Map([[1, 2]])], Array.from([5, 6].entries()));
const [first, ...others] = new Map([["a", 1], ["b", 2], ["c", 3]]); console.log(first, others);
console.log([1, 2].values(), "ab".length, Object.fromEntries(["x", "y"].entries()));
