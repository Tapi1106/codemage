console.log("1");
setTimeout(() => console.log("timeout 0"), 0);
setTimeout(() => console.log("timeout 10"), 10);
Promise.resolve().then(() => console.log("mikro 1")).then(() => console.log("mikro 2"));
queueMicrotask(() => console.log("queue"));
(async () => { console.log("async start"); await null; console.log("async po await"); await undefined; console.log("async 3"); })();
new Promise(r => { console.log("executor"); r("hodnota"); console.log("po resolve"); }).then(v => console.log(v));
console.log("2");
