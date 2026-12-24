const bubble = (list) => { const a = [...list]; for (let i = 0; i < a.length; i++) for (let j = 0; j < a.length - 1 - i; j++) if (a[j] > a[j + 1]) [a[j], a[j + 1]] = [a[j + 1], a[j]]; return a; };
const quick = (a) => { if (a.length < 2) return a; const [p, ...r] = a; return [...quick(r.filter((x) => x < p)), p, ...quick(r.filter((x) => x >= p))]; };
function merge(a) { if (a.length < 2) return a; const m = a.length >> 1, l = merge(a.slice(0, m)), r = merge(a.slice(m)), o = []; while (l.length && r.length) o.push(l[0] <= r[0] ? l.shift() : r.shift()); return [...o, ...l, ...r]; }
const data = [5, 2, 9, -1, 5, 0, 13, 8, 3.5];
console.log(bubble(data), quick(data), merge(data)); console.log(data);
function insertion(a) { for (let i = 1; i < a.length; i++) { const v = a[i]; let j = i - 1; while (j >= 0 && a[j] > v) a[j + 1] = a[j--]; a[j + 1] = v; } return a; }
console.log(insertion(["d", "a", "c", "b"]));
const search = (a, v) => { let lo = 0, hi = a.length - 1; while (lo <= hi) { const mid = Math.floor((lo + hi) / 2); if (a[mid] === v) return mid; if (a[mid] < v) lo = mid + 1; else hi = mid - 1; } return -1; };
console.log(search([1, 3, 5, 7, 9, 11], 7), search([1, 3, 5], 4));
