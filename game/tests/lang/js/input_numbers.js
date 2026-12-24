const numbers = readline().trim().split(" ").map(Number);
print(Math.max(...numbers), Math.min(...numbers), numbers.reduce((a, b) => a + b) / numbers.length);
const grid = []; for (let row = readline(); row; row = readline()) grid.push([...row]);
print(grid.length, grid[0].length, grid.flat().filter((c) => c === "#").length);
print(grid.map((r) => r.toReversed().join("")).join("\n"));
