async function f() { throw new Error("nikdo nechytá"); }
console.log("před");
f();
setTimeout(() => console.log("už ne"), 0);
Promise.resolve().then(() => console.log("mikro"));
