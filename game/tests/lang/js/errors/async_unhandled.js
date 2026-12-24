const nacti = async () => { await null; throw new RangeError("mimo"); };
(async () => { console.log("start"); await nacti(); console.log("ne"); })();
