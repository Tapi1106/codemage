try { console.log(x1); } catch (e) { console.log(e.name, e.message); }
let x1 = 1;
try { new K(); } catch (e) { console.log(e.name, e.message); }
class K { }
class Potomek extends K { constructor() { this.x = 1; super(); } }
try { new Potomek(); } catch (e) { console.log(e.name, e.message); }
try { K(); } catch (e) { console.log(e.name, e.message); }
try { [].at.call(null); } catch (e) { console.log(e.name); }
({}).x.y;
