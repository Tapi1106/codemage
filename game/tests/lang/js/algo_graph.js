const edges = { A: { B: 4, C: 1 }, B: { D: 1 }, C: { B: 2, D: 5 }, D: { E: 3 }, E: {} };
function dijkstra(start) { const dist = Object.fromEntries(Object.keys(edges).map((k) => [k, Infinity])); dist[start] = 0; const open = new Set(Object.keys(edges)); while (open.size) { const u = [...open].reduce((a, b) => (dist[a] <= dist[b] ? a : b)); open.delete(u); for (const [v, w] of Object.entries(edges[u])) dist[v] = Math.min(dist[v], dist[u] + w); } return dist; }
console.log(dijkstra("A"), dijkstra("D"));
const maze = ["S.#.", "..#E", "...."].map((r) => [...r]);
function bfs() { const queue = [[0, 0, 0]], seen = new Set(["0,0"]); while (queue.length) { const [y, x, d] = queue.shift(); if (maze[y][x] === "E") return d; for (const [dy, dx] of [[0, 1], [1, 0], [0, -1], [-1, 0]]) { const ny = y + dy, nx = x + dx, k = `${ny},${nx}`; if (maze[ny]?.[nx] === undefined || maze[ny][nx] === "#" || seen.has(k)) continue; seen.add(k); queue.push([ny, nx, d + 1]); } } return -1; }
console.log(bfs());
const tree = { v: 1, kids: [{ v: 2, kids: [{ v: 4, kids: [] }] }, { v: 3, kids: [] }] };
const walk = (n, depth = 0) => [`${" ".repeat(depth)}${n.v}`, ...n.kids.flatMap((k) => walk(k, depth + 1))];
console.log(walk(tree).join("\n"));
const total = ({ v, kids }) => v + kids.map(total).reduce((a, b) => a + b, 0); console.log(total(tree));
console.log(tree);
