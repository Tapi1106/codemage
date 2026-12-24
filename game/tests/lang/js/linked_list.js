class Node { constructor(value, next = null) { this.value = value; this.next = next; } }
class List { head = null; size = 0; add(v) { this.head = new Node(v, this.head); this.size++; return this; } reverse() { let p = null, c = this.head; while (c) { const n = c.next; c.next = p; p = c; c = n; } this.head = p; return this; } toArray() { const o = []; for (let n = this.head; n; n = n.next) o.push(n.value); return o; } }
const l = new List().add(1).add(2).add(3); console.log(l.toArray(), l.reverse().toArray(), l.size); console.log(l);
const build = (...v) => v.reduce((t, x) => insert(t, x), null); const insert = (t, v) => !t ? { v, l: null, r: null } : v < t.v ? { ...t, l: insert(t.l, v) } : { ...t, r: insert(t.r, v) };
const inorder = (t) => (t ? [...inorder(t.l), t.v, ...inorder(t.r)] : []); const t = build(5, 2, 8, 1, 9, 3); console.log(inorder(t)); console.log(t);
const height = (t) => (t ? 1 + Math.max(height(t.l), height(t.r)) : 0); console.log(height(t));
const a = { n: "a" }, b = { n: "b", a }; a.b = b; console.log(a, [a, b]);
