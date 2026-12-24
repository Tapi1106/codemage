let world = ["....."," ..#..".trim(),"..#..","..#..","....."].map((r) => [...r].map((c) => c === "#"));
const at = (y, x) => (world[y]?.[x] ? 1 : 0);
const step = () => { world = world.map((row, y) => row.map((alive, x) => { let n = -at(y, x); for (const dy of [-1, 0, 1]) for (const dx of [-1, 0, 1]) n += at(y + dy, x + dx); return n === 3 || (alive && n === 2); })); };
const show = () => world.map((r) => r.map((c) => (c ? "#" : ".")).join("")).join("\n");
console.log(show()); step(); console.log(show()); console.log(world[2]);
