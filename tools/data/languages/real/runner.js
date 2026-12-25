"use strict";
// stdin: úlohy z lang_javascript.py; stdout: jeden řádek JSON za každý test.
const vm = require("vm");
const util = require("util");
const {MessageChannel, moveMessagePortToContext, receiveMessageOnPort} = require("worker_threads");
const limit = Number(process.argv[2]);
const nextTurn = () => new Promise(resolve => setImmediate(resolve));
const rejected = [];
process.on("unhandledRejection", reason => rejected.push(reason));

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
    const box = vm.createContext({
        print, console: {log: print, info: print, warn: print, error: print, debug: print,
            assert: (ok, ...rest) => { if (!ok) print(typeof rest[0] === "string" ? "Assertion failed: " + rest.shift() : "Assertion failed" + (rest.length ? ":" : ""), ...rest); }},
        readline: () => at < lines.length ? lines[at++] : null,
    }, {microtaskMode: "afterEvaluate"});
    box.structuredClone = (value, options) => {
        const {port1, port2} = new MessageChannel();
        try {
            // Příjem v kontextu zachová jeho prototypy, třeba pro klon mapy.
            const receiver = moveMessagePortToContext(port2, box);
            port1.postMessage(value, options?.transfer);
            return receiveMessageOnPort(receiver).message;
        } finally {
            port1.close();
        }
    };
    vm.runInContext(PROLOG, box);
    return box;
}

function clock(box, evaluate) {
    let now = 0;
    // Node drží časovače se stejnou prodlevou pohromadě.
    const groups = new Map();
    const timers = new Map();
    const insert = (handle, timer) => {
        if (!groups.has(timer.delay)) groups.set(timer.delay, new Map());
        timer.at = now + timer.delay;
        groups.get(timer.delay).set(handle, timer);
    };
    const schedule = (repeat, callback, delay, args) => {
        if (typeof callback !== "function") throw new TypeError("Časovač očekává funkci.");
        delay = +delay;
        delay = delay >= 1 && delay <= 2147483647 ? Math.trunc(delay) : 1;
        const handle = {};
        const timer = {delay, callback, args, repeat};
        timers.set(handle, timer);
        insert(handle, timer);
        return handle;
    };
    const clear = handle => {
        const timer = timers.get(handle);
        if (!timer) return;
        const group = groups.get(timer.delay);
        group.delete(handle);
        if (!group.size) groups.delete(timer.delay);
        timers.delete(handle);
    };
    Object.assign(box, {
        setTimeout: (callback, delay, ...args) => schedule(false, callback, delay, args),
        setInterval: (callback, delay, ...args) => schedule(true, callback, delay, args),
        clearTimeout: clear,
        clearInterval: clear,
    });
    // Promise i queueMicrotask musí sdílet frontu kontextu, kterou vm spouští s limitem.
    evaluate(`globalThis.queueMicrotask = ((resolved, then) => callback => {
        if (typeof callback !== "function") throw new TypeError("queueMicrotask očekává funkci.");
        then.call(resolved, () => { callback(); });
    })(Promise.resolve(), Promise.prototype.then);`);

    async function checkRejections() {
        // Node oznámí nezachycené odmítnutí až po vyprázdnění mikroúloh.
        await nextTurn();
        if (rejected.length) throw rejected[0];
    }

    return async function drain() {
        await checkRejections();
        while (timers.size) {
            let delay, first;
            for (const [period, group] of groups) {
                const timer = group.values().next().value;
                if (!first || timer.at < first.at) {
                    delay = period;
                    first = timer;
                }
            }
            const group = groups.get(delay);
            now = first.at;
            while (groups.get(delay) === group && group.size) {
                const [handle, next] = group.entries().next().value;
                if (next.at > now) break;
                group.delete(handle);
                if (!next.repeat) timers.delete(handle);
                box.__runTimer = () => {
                    Reflect.apply(next.callback, handle, next.args);
                    if (next.repeat && timers.has(handle)) insert(handle, next);
                };
                evaluate("__runTimer()");
                await checkRejections();
            }
            if (groups.get(delay) === group) {
                groups.delete(delay);
                if (group.size) groups.set(delay, group);
            }
        }
    };
}

function observeResult(expression) {
    return `const __result = ${expression};
        let __value = __result;
        if (__result instanceof Promise) {
            __value = undefined;
            __result.then(value => { __value = value; });
        }`;
}

async function run(job, test) {
    const output = {text: ""};
    const source = '"use strict";\n' + job.code;
    const location = {filename: "reseni.js", lineOffset: -1};
    let script;
    try {
        script = new vm.Script(source, location);
    } catch (error) {
        const where = String(error.stack).split("\n").slice(0, 3).join("\n");
        return {status: "compile", error: where + "\n" + error.message};
    }
    if (job.kind === "compile") return {status: "ok"};
    try {
        const box = context(test.stdin, output);
        const deadline = performance.now() + limit;
        const evaluate = code => {
            const timeout = Math.ceil(deadline - performance.now());
            if (timeout <= 0) throw Object.assign(new Error(), {code: "ERR_SCRIPT_EXECUTION_TIMEOUT"});
            const part = typeof code === "string" ? new vm.Script(code) : code;
            return part.runInContext(box, {timeout});
        };
        const drain = clock(box, evaluate);
        const plain = expression => JSON.parse(evaluate(`JSON.stringify(${PLAIN}(${expression}, 0))`));
        const entry = /^\w+$/.test(job.entry) ? job.entry : null;
        let value;
        if (job.kind === "call") {
            if (!entry) return {status: "error", error: `chybí funkce ${job.entry}`};
            box.__json = JSON.stringify(test.args);
            // Hra zavolá vstupní funkci ještě před první mikroúlohou z hlavního programu.
            evaluate(new vm.Script(`${source}
                if (typeof ${entry} !== "function") throw new Error("chybí funkce ${entry}");
                const __args = JSON.parse(__json);
                ${observeResult(`${entry}(...__args)`)}`, location));
            await drain();
            value = plain(test.expect === "args" ? "__args" : "__value");
        } else {
            evaluate(script);
            await drain();
            if (test.expect === "example" && !output.text && entry && evaluate(`typeof ${entry}`) === "function") {
                evaluate(observeResult(`${entry}()`));
                await drain();
                value = plain("__value");
            }
        }
        return {status: "ok", value, stdout: output.text};
    } catch (error) {
        if (error && error.code === "ERR_SCRIPT_EXECUTION_TIMEOUT") return {status: "timeout"};
        const text = error && error.message !== undefined ? `${error.name}: ${error.message}` : `throw ${util.format(error)}`;
        return {status: "error", error: text};
    } finally {
        await nextTurn();
        rejected.length = 0;
    }
}

const jobs = JSON.parse(require("fs").readFileSync(0, "utf8"));
async function main() {
    for (const [j, job] of jobs.entries()) {
        let timedOut = false;
        for (const [c, test] of job.cases.entries()) {
            const result = timedOut ? {status: "skipped"} : await run(job, test);
            timedOut = timedOut || result.status === "timeout";
            process.stdout.write(JSON.stringify({job: j, case: c, ...result}) + "\n");
        }
    }
}
main();
