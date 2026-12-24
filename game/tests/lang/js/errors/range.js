try { new Array(-1); } catch (e) { console.log(e.name, e.message); }
try { "a".repeat(-1); } catch (e) { console.log(e.name, e.message); }
try { (1).toFixed(101); } catch (e) { console.log(e.name, e.message); }
try { (function r() { r(); })(); } catch (e) { console.log(e.name, e.message); }
try { (10).toString(1); } catch (e) { console.log(e.name, e.message); }
[].reduce((a, b) => a + b);
