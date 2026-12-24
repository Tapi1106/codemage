const p = (ms, v, ok = true) => new Promise((a, b) => setTimeout(() => ok ? a(v) : b(new Error(v)), ms * 60));
Promise.all([p(3, "a"), p(1, "b"), 5]).then(x => console.log("all", x));
Promise.all([p(3, "a"), p(2, "zle", false)]).catch(e => console.log("all chyba", e.message));
Promise.race([p(3, "pomalý"), p(1, "rychlý")]).then(x => console.log("race", x));
Promise.allSettled([p(1, "x"), p(2, "y", false)]).then(r => r.forEach(x => console.log(x.status, x.value ?? x.reason.message)));
Promise.any([p(1, "n", false), p(4, "nakonec")]).then(x => console.log("any", x));
Promise.any([p(1, "n", false), p(2, "m", false)]).catch(e => console.log(e.name, e.message, e.errors.map(x => x.message)));
Promise.all([]).then(x => console.log("prázdné", x));
Promise.allSettled([1, Promise.reject(2)]).then(x => console.log(x));
