let first = true;
const id = setInterval(() => {
    if (first) {
        first = false;
        setTimeout(() => console.log("timeout"), 30);
    } else {
        console.log("interval");
        clearInterval(id);
    }
}, 30);
