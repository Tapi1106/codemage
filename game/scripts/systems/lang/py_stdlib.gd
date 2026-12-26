extends RefCounted
## Krátké funkce knihovny ve stejném jazyce jako program. I nekonečné
## iterátory tak používají společné pokračování a počítadlo kroků.
const SOURCES = {
	"itertools":
	"""
def count(start=0, step=1):
    while True:
        yield start
        start += step

def repeat(obj, times=None):
    while times is None or times > 0:
        yield obj
        if times is not None: times -= 1

def cycle(seq):
    saved = []
    for item in seq:
        saved.append(item)
        yield item
    while saved:
        yield from saved

def chain(*seqs):
    for seq in seqs:
        yield from seq

def islice(seq, *bounds):
    indices = iter(range(*bounds))
    target = next(indices, None)
    if target is None: return
    for i, x in enumerate(seq):
        if i == target:
            yield x
            target = next(indices, None)
            if target is None: return

def accumulate(seq, func=None, *, initial=None):
    it = iter(seq)
    missing = []
    acc = next(it, missing) if initial is None else initial
    if acc is missing: return
    yield acc
    for x in it:
        acc = acc + x if func is None else func(acc, x)
        yield acc

def takewhile(pred, seq):
    for x in seq:
        if not pred(x): break
        yield x

def dropwhile(pred, seq):
    drop = True
    for x in seq:
        if drop and pred(x): continue
        drop = False
        yield x

def filterfalse(pred, seq):
    for x in seq:
        if not (x if pred is None else pred(x)): yield x

def starmap(fn, seq):
    for xs in seq: yield fn(*xs)

def pairwise(seq):
    it = iter(seq)
    prev = next(it, None)
    for x in it:
        yield prev, x
        prev = x

def product(*seqs, repeat=1):
    pools = [tuple(s) for s in seqs] * repeat
    def visit(i, row):
        if i == len(pools): yield row
        else:
            for x in pools[i]:
                yield from visit(i+1, row+(x,))
    yield from visit(0, ())

def permutations(seq, r=None):
    seq = tuple(seq)
    if r is None: r = len(seq)
    if r == 0: yield ()
    elif r <= len(seq):
        for i, x in enumerate(seq):
            for tail in permutations(seq[:i]+seq[i+1:], r-1):
                yield (x,) + tail

def combinations(seq, r):
    seq = tuple(seq)
    if r == 0: yield ()
    else:
        for i in range(len(seq)-r+1):
            for tail in combinations(seq[i+1:], r-1):
                yield (seq[i],) + tail

def combinations_with_replacement(seq, r):
    seq = tuple(seq)
    if r == 0: yield ()
    else:
        for i in range(len(seq)):
            for tail in combinations_with_replacement(seq[i:], r-1):
                yield (seq[i],) + tail

def groupby(seq, key=None):
    group = []
    for x in seq:
        k = key(x) if key else x
        if group and k != prev:
            yield prev, iter(group)
            group = []
        prev = k
        group.append(x)
    if group: yield prev, iter(group)

def zip_longest(*seqs, fillvalue=None):
    its = [iter(s) for s in seqs]
    marker = []
    while its:
        row = [next(it, marker) for it in its]
        if all(x is marker for x in row): return
        yield tuple(fillvalue if x is marker else x for x in row)

def batched(seq, n):
    if n < 1: raise ValueError()
    it = iter(seq)
    while True:
        row = tuple(islice(it, n))
        if not row: break
        yield row

def compress(seq, selectors):
    for x, ok in zip(seq, selectors):
        if ok: yield x
""",
	"functools":
	"""
_missing = []
def reduce(fn, seq, initial=_missing):
    it = iter(seq)
    acc = next(it, _missing) if initial is _missing else initial
    if acc is _missing: raise TypeError()
    for x in it: acc = fn(acc, x)
    return acc

def cmp_to_key(fn):
    class Key:
        def __init__(self, value):
            self.value = value
        def __lt__(self, other):
            return fn(self.value, other.value) < 0
    return Key
""",
	"statistics":
	"""
def mean(seq):
    a = list(seq)
    if not a: raise ValueError()
    total = sum(a)
    return total // len(a) if type(total) is int and total % len(a) == 0 else total / len(a)
def fmean(seq):
    return float(mean(seq))
def median(seq):
    a = sorted(seq)
    i = len(a) // 2
    return a[i] if len(a) % 2 else (a[i-1]+a[i])/2
def mode(seq):
    from collections import Counter
    return Counter(seq).most_common(1)[0][0]
def pvariance(seq):
    a = list(seq)
    m = mean(a)
    return mean((x-m)**2 for x in a)
def variance(seq):
    a = list(seq)
    return pvariance(a) * len(a) / (len(a)-1)
def pstdev(seq):
    return pvariance(seq)**0.5
def stdev(seq):
    return variance(seq)**0.5
""",
	"math":
	"""
def prod(seq, *, start=1):
    for x in seq: start *= x
    return start
def factorial(n):
    if n < 0: raise ValueError()
    return prod(range(2, n+1))
def gcd(*args):
    a = 0
    for b in args:
        while b: a, b = b, a % b
    return abs(a)
def lcm(*args):
    a = 1
    for b in args:
        a = abs(a // gcd(a,b) * b) if a and b else 0
    return a
def comb(n,k):
    r = 1
    for i in range(min(k,n-k)):
        r = r * (n-i) // (i+1)
    return r
def isclose(a,b,*,rel_tol=1e-9,abs_tol=0.0):
    return abs(a-b) <= max(rel_tol * max(abs(a),abs(b)), abs_tol)
def hypot(*args):
    return sqrt(sum(x*x for x in args))
def dist(a,b):
    return hypot(*(x-y for x,y in zip(a,b)))
def fsum(seq):
    return sum(seq, 0.0)
""",
	"abc":
	"""
class ABC:
    pass
""",
	"unittest":
	"""
class _Raises:
    def __init__(self, exc):
        self.exc = exc
    def __enter__(self):
        return self
    def __exit__(self, typ, value, tb):
        if typ is None: raise AssertionError('No exception')
        self.exception = value
        return isinstance(value, self.exc)

class TestCase:
    def assertEqual(self, a, b, msg=None): assert a == b, msg
    def assertNotEqual(self, a, b, msg=None): assert a != b, msg
    def assertTrue(self, a, msg=None): assert a, msg
    def assertFalse(self, a, msg=None): assert not a, msg
    def assertIs(self, a, b, msg=None): assert a is b, msg
    def assertIsNot(self, a, b, msg=None): assert a is not b, msg
    def assertIsNone(self, a, msg=None): assert a is None, msg
    def assertIsNotNone(self, a, msg=None): assert a is not None, msg
    def assertIn(self, a, b, msg=None): assert a in b, msg
    def assertNotIn(self, a, b, msg=None): assert a not in b, msg
    def assertIsInstance(self, a, b, msg=None): assert isinstance(a,b), msg
    def assertGreater(self, a, b, msg=None): assert a > b, msg
    def assertGreaterEqual(self, a, b, msg=None): assert a >= b, msg
    def assertLess(self, a, b, msg=None): assert a < b, msg
    def assertLessEqual(self, a, b, msg=None): assert a <= b, msg
    def assertAlmostEqual(self, a, b, places=7): assert round(a-b, places) == 0
    def fail(self, msg=None): raise AssertionError(msg)
    def assertRaises(self, exc, fn=None, *args, **kwargs):
        if fn is None: return _Raises(exc)
        with _Raises(exc): fn(*args, **kwargs)
    assertListEqual = assertEqual
    assertTupleEqual = assertEqual
    assertDictEqual = assertEqual
    assertSetEqual = assertEqual
""",
}
