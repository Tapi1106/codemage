const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const assert = require("node:assert/strict");
const cwd = fs.mkdtempSync(path.join(require("node:os").tmpdir(), "expenses-"));
function run(input) {
    return execFileSync(process.execPath, [path.join(__dirname, "main.js")], { cwd, input, encoding: "utf8" });
}
try {
    assert.equal(run("pridej vlak 9\ncelkem\n"), "9\n");
    assert.equal(run("pridej vlak 0\nsoucet vlak\n"), "chyba\n9\n");
} finally {
    fs.rmSync(cwd, { recursive: true });
}
