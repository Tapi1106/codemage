"use strict";
// stdin: úlohy z lang_javascript.py; stdout: jeden řádek JSON za každý test.
const vm = require("vm");
const util = require("util");
const limit = Number(process.argv[2]);

const PROLOG = `
const Element = Object.freeze({ARCANE: 0, FIRE: 1, ICE: 2, LIGHTNING: 3, EARTH: 4, POISON: 5, WIND: 6, LIGHT: 7, SHADOW: 8});
const Event = Object.freeze({LOW_HP: 0, ENEMY_KILLED: 1, MANA_EMPTY: 2, HIT: 3, CAST: 4, DASH: 5, LEVEL_UP: 6, SHIELD_BLOCK: 7, PRECISE_HIT: 8});
class Vec2 {
    constructor(x = 0, y = 0) { this.x = x; this.y = y; }
    add(o) { return new Vec2(this.x + o.x, this.y + o.y); }
    sub(o) { return new Vec2(this.x - o.x, this.y - o.y); }
    scale(k) { return new Vec2(this.x * k, this.y * k); }
    length() { return Math.hypot(this.x, this.y); }
    normalized() { const n = this.length(); return n ? this.scale(1 / n) : new Vec2(); }
    dot(o) { return this.x * o.x + this.y * o.y; }
}
function wait() {}
function rand(a) { return a; }
function level() { return 1; }
`;

// Uvnitř kontextu, aby instanceof platilo pro jeho vlastní Map a Set.
const PLAIN = `(function plain(v, depth) {
    if (depth > 32) throw new RangeError("výsledek je příliš hluboký");
    if (v === undefined || v === null) return null;
    if (typeof v === "number") return Number.isFinite(v) ? v : String(v);
    if (typeof v !== "object") return typeof v === "function" ? "<funkce>" : typeof v === "bigint" ? Number(v) : v;
    if (v instanceof Set) v = [...v];
    if (Array.isArray(v)) return v.map(x => plain(x, depth + 1));
    const entries = v instanceof Map ? [...v] : Object.entries(v);
    return Object.fromEntries(entries.map(([k, x]) => [k, plain(x, depth + 1)]));
})`;

function context(stdin, output) {
    const lines = stdin.replace(/\r\n/g, "\n").split("\n");
    if (lines[lines.length - 1] === "") lines.pop();
    let at = 0;
    const print = (...args) => {
        output.text += util.format(...args) + "\n";
        if (output.text.length > 100000) throw new RangeError("výstup je příliš dlouhý");
    };
    const box = vm.createContext({print, console: {log: print, info: print, warn: print, error: print},
        readline: () => at < lines.length ? lines[at++] : null});
    vm.runInContext(PROLOG, box);
    return box;
}

function run(job, test) {
    const output = {text: ""};
    let script;
    try {
        script = new vm.Script('"use strict";\n' + job.code, {filename: "reseni.js", lineOffset: -1});
    } catch (error) {
        const where = String(error.stack).split("\n").slice(0, 3).join("\n");
        return {status: "compile", error: where + "\n" + error.message};
    }
    if (job.kind === "compile") return {status: "ok"};
    try {
        const box = context(test.stdin, output);
        script.runInContext(box, {timeout: limit});
        let value;
        const callable = /^\w+$/.test(job.entry) && vm.runInContext(`typeof ${job.entry}`, box) === "function";
        if (job.kind === "call") {
            if (!callable) return {status: "error", error: `chybí funkce ${job.entry}`};
            box.__json = JSON.stringify(test.args);
            const after = test.expect === "args" ? "__args" : "__result";
            value = vm.runInContext(`const __args = JSON.parse(__json); const __result = ${job.entry}(...__args);
                JSON.stringify(${PLAIN}(${after}, 0))`, box, {timeout: limit});
            value = JSON.parse(value);
        } else if (test.expect === "example" && !output.text && callable) {
            value = JSON.parse(vm.runInContext(`JSON.stringify(${PLAIN}(${job.entry}(), 0))`, box, {timeout: limit}));
        }
        return {status: "ok", value, stdout: output.text};
    } catch (error) {
        if (error && error.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") return {status: "timeout"};
        const text = error && error.message !== undefined ? `${error.name}: ${error.message}` : `throw ${util.format(error)}`;
        return {status: "error", error: text};
    }
}

const jobs = JSON.parse(require("fs").readFileSync(0, "utf8"));
jobs.forEach((job, j) => {
    let timedOut = false;
    job.cases.forEach((test, c) => {
        const result = timedOut ? {status: "skipped"} : run(job, test);
        timedOut = timedOut || result.status === "timeout";
        process.stdout.write(JSON.stringify({job: j, case: c, ...result}) + "\n");
    });
});
