extends RefCounted
## Knihovna napsaná v Pythonu: výpočty, iterátory, texty a soubory. Třídy a typy jsou v py_stdlib_types.gd.
## Zdroje se přeloží jednou za spuštění hry (python_runtime.gd) a jejich načtení se programu do kroků nepočítá.
## Jména s podtržítkem, která se tu nikde nezakládají, dodává py_modules.gd.

const Types := preload("res://scripts/systems/lang/py_stdlib_types.gd")

const OWN := {
	"__future__": r"""
annotations = division = print_function = generator_stop = None
""",
	"math": r"""
def prod(iterable, /, *, start=1):
    for x in iterable: start *= x
    return start

def lcm(*integers):
    out = 1
    for x in integers:
        if x == 0: return 0
        out = abs(out // gcd(out, x) * x)
    return out

def comb(n, k):
    if n < 0: raise ValueError('n must be a non-negative integer')
    if k < 0: raise ValueError('k must be a non-negative integer')
    if k > n: return 0
    k = min(k, n - k)
    out = 1
    for i in range(k): out = out * (n - i) // (i + 1)
    return out

def perm(n, k=None):
    if n < 0: raise ValueError('n must be a non-negative integer')
    if k is None: return factorial(n)
    if k < 0: raise ValueError('k must be a non-negative integer')
    if k > n: return 0
    return prod(range(n - k + 1, n + 1))

def isclose(a, b, *, rel_tol=1e-09, abs_tol=0.0):
    if rel_tol < 0 or abs_tol < 0: raise ValueError('tolerances must be non-negative')
    if a == b: return True
    if isinf(a) or isinf(b): return False
    return abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)

def hypot(*coordinates):
    top = max([abs(float(x)) for x in coordinates], default=0.0)
    if top == 0.0 or isinf(top): return top
    if len(coordinates) == 2 or 1e-100 < top < 1e100: return sqrt(fsum([float(x) * x for x in coordinates]))
    return top * sqrt(fsum([(x / top) ** 2 for x in coordinates]))

def dist(p, q):
    p, q = tuple(p), tuple(q)
    if len(p) != len(q): raise ValueError('both points must have the same number of dimensions')
    return hypot(*[a - b for a, b in zip(p, q)])

def fsum(seq):
    partials = []
    for x in seq:
        x = float(x)
        if not isfinite(x): return sum([x, *partials])
        i = 0
        for y in partials:
            if abs(x) < abs(y): x, y = y, x
            hi = x + y
            lo = y - (hi - x)
            if lo:
                partials[i] = lo
                i += 1
            x = hi
        partials[i:] = [x]
    total = 0.0
    while partials:
        x = partials.pop()
        hi = total + x
        lo = x - (hi - total)
        total = hi
        if lo:
            if partials and (lo < 0) == (partials[-1] < 0):
                y = lo * 2.0
                x = total + y
                if y == x - total: total = x
            break
    return total

def sumprod(p, q, /):
    return sum([a * b for a, b in zip(p, q, strict=True)])

def cbrt(x):
    if x == 0 or not isfinite(x): return float(x)
    out = copysign(abs(x) ** (1 / 3), x)
    near = float(round(out))
    return near if near ** 3 == x else out

def exp2(x): return 2.0 ** x
def expm1(x): return exp(x) - 1.0 if abs(x) > 1e-5 else x + x * x / 2 + x ** 3 / 6
def log1p(x): return log(1.0 + x) if abs(x) > 1e-5 else x - x * x / 2 + x ** 3 / 3

def frexp(x):
    if x == 0 or not isfinite(x): return x, 0
    m, e = abs(x), 0
    while m >= 1: m, e = m / 2, e + 1
    while m < 0.5: m, e = m * 2, e - 1
    return copysign(m, x), e

def gamma(x):
    if x == floor(x):
        if x <= 0: raise ValueError('math domain error')
        if x < 24: return float(factorial(int(x) - 1))
    if x < 0.5: return pi / (sin(pi * x) * gamma(1 - x))
    x -= 1
    a = 0.99999999999980993
    for i, c in enumerate((676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7)):
        a += c / (x + i + 1)
    t = x + 7.5
    return sqrt(2 * pi) * t ** (x + 0.5) * exp(-t) * a

def lgamma(x): return log(abs(gamma(x)))
def erf(x):
    if abs(x) > 6: return copysign(1.0, x)
    total = term = x
    n = 0
    while abs(term) > 1e-17 * abs(total) and n < 300:
        n += 1
        term *= -x * x / n
        total += term / (2 * n + 1)
    return 2 / sqrt(pi) * total
def erfc(x): return 1.0 - erf(x)
""",
	"random": r"""
from math import log as _log, sqrt as _sqrt, cos as _cos, exp as _exp, pi as _pi

class Random:
    def __init__(self, x=None):
        self.random, self._below, self._seed = _source(1)
        self.seed(x)
    def seed(self, a=None, version=2):
        self._next = None
        self._seed(a)
    def randrange(self, start, stop=None, step=1):
        if stop is None: start, stop = 0, start
        if not (isinstance(start, int) and isinstance(stop, int) and isinstance(step, int)):
            raise TypeError(f"'{type(start if not isinstance(start, int) else stop).__name__}' object cannot be interpreted as an integer")
        if step == 0: raise ValueError('zero step for randrange()')
        count = len(range(start, stop, step))
        if count <= 0: raise ValueError(f'empty range in randrange({start}, {stop}{"" if step == 1 else f", {step}"})')
        return start + step * self._below(count)
    def randint(self, a, b): return self.randrange(a, b + 1)
    def choice(self, seq):
        if not len(seq): raise IndexError('Cannot choose from an empty sequence')
        return seq[self._below(len(seq))]
    def shuffle(self, x):
        below = self._below
        for i in range(len(x) - 1, 0, -1):
            j = below(i + 1)
            x[i], x[j] = x[j], x[i]
    def sample(self, population, k, *, counts=None):
        if isinstance(population, (set, dict)): raise TypeError('Population must be a sequence.  For dicts or sets, use sorted(d).')
        pool = list(population)
        if counts is not None: pool = [x for x, n in zip(pool, counts) for _ in range(n)]
        if not 0 <= k <= len(pool): raise ValueError('Sample larger than population or is negative')
        out = []
        for i in range(k):
            j = self._below(len(pool) - i)
            out.append(pool[j])
            pool[j] = pool[len(pool) - i - 1]
        return out
    def choices(self, population, weights=None, *, cum_weights=None, k=1):
        from bisect import bisect
        from itertools import accumulate
        n = len(population)
        if cum_weights is None:
            if weights is None:
                if not n: raise IndexError('Cannot choose from an empty sequence')
                return [population[self._below(n)] for _ in range(k)]
            cum_weights = list(accumulate(weights))
        elif weights is not None: raise TypeError('Cannot specify both weights and cumulative weights')
        if len(cum_weights) != n: raise ValueError('The number of weights does not match the population')
        total = cum_weights[-1] + 0.0
        if total <= 0.0: raise ValueError('Total of weights must be greater than zero')
        return [population[bisect(cum_weights, self.random() * total, 0, n - 1)] for _ in range(k)]
    def uniform(self, a, b): return a + (b - a) * self.random()
    def triangular(self, low=0.0, high=1.0, mode=None):
        u = self.random()
        c = 0.5 if mode is None else (mode - low) / (high - low)
        if u > c: u, c, low, high = 1.0 - u, 1.0 - c, high, low
        return low + (high - low) * _sqrt(u * c)
    def gauss(self, mu=0.0, sigma=1.0):
        return mu + sigma * _sqrt(-2.0 * _log(1.0 - self.random())) * _cos(2.0 * _pi * self.random())
    normalvariate = gauss
    def expovariate(self, lambd=1.0): return -_log(1.0 - self.random()) / lambd
    def getrandbits(self, k): return self._below(1 << k)

class SystemRandom(Random): pass

_inst = Random.__new__(Random)
_inst.random, _inst._below, _inst._seed = _source()
random = _inst.random
for _name in ('seed', 'randrange', 'randint', 'choice', 'shuffle', 'sample', 'choices', 'uniform', 'triangular', 'gauss', 'normalvariate', 'expovariate', 'getrandbits'):
    globals()[_name] = getattr(_inst, _name)
""",
	"re": r"""
class error(Exception):
    def __init__(self, msg, pattern=None, pos=None):
        super().__init__(msg)
        self.msg = msg
        self.pattern = pattern
        self.pos = pos
PatternError = error
""",
	"json": r"""
class JSONDecodeError(ValueError):
    def __init__(self, msg, doc, pos):
        self.lineno = doc.count('\n', 0, pos) + 1
        self.colno = pos - doc.rfind('\n', 0, pos)
        ValueError.__init__(self, f'{msg}: line {self.lineno} column {self.colno} (char {pos})')
        self.msg = msg
        self.doc = doc
        self.pos = pos

class JSONEncoder:
    def __init__(self, **options):
        self._options = options
        if options.get('default') is not None: self.default = options['default']
    def default(self, o):
        raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')
    def encode(self, o): return dumps(o, **{**self._options, 'default': self.default})
    def iterencode(self, o): yield self.encode(o)
class JSONDecoder:
    def __init__(self, **options): self._options = options
    def decode(self, s): return loads(s, **self._options)

def dump(obj, fp, **kw): fp.write(dumps(obj, **kw))
def load(fp, **kw): return loads(fp.read(), **kw)
""",
	"sys": r"""
class _Version(tuple):
    major, minor, micro = 3, 12, 0
    def __repr__(self): return "sys.version_info(major=3, minor=12, micro=0, releaselevel='final', serial=0)"
version_info = _Version((3, 12, 0, 'final', 0))
class float_info:
    max, min, dig, epsilon = 1.7976931348623157e+308, 2.2250738585072014e-308, 15, 2.220446049250313e-16
def set_int_max_str_digits(n): pass
""",
	"os.path": r"""
sep = '/'
def _text(p): return p.__fspath__() if hasattr(p, '__fspath__') else p
def join(a, *parts):
    out = _text(a)
    for p in parts:
        p = _text(p)
        out = p if p.startswith('/') or not out else out + ('' if out.endswith('/') else '/') + p
    return out
def split(p):
    p = _text(p)
    i = p.rfind('/') + 1
    return p[:i].rstrip('/') or p[:i], p[i:]
def basename(p): return split(p)[1]
def dirname(p): return split(p)[0]
def splitext(p):
    p = _text(p)
    name = basename(p)
    i = name.rfind('.')
    return (p, '') if i <= 0 or not name[:i].strip('.') else (p[:len(p) - len(name) + i], name[i:])
def isfile(p): return _exists(p)
def isdir(p):
    p = _text(p).rstrip('/')
    return p in ('', '.') or any([f.startswith(p + '/') for f in _files()])
def exists(p): return isfile(p) or isdir(p)
def isabs(p): return _text(p).startswith('/')
def normpath(p):
    out = []
    for part in _text(p).split('/'):
        if part == '..' and out and out[-1] != '..': out.pop()
        elif part not in ('', '.'): out.append(part)
    return '/'.join(out) or '.'
def abspath(p): return '/' + normpath(p).lstrip('/')
def getsize(p):
    with open(p) as f: return len(f.read())
""",
	"os": r"""
import os.path as path
sep = '/'
linesep = '\n'
name = 'posix'
environ = {}
def getenv(key, default=None): return environ.get(key, default)
def getcwd(): return '/'
def fspath(p): return path._text(p)
def listdir(p='.'):
    p = path._text(p).strip('./')
    start = p + '/' if p else ''
    return sorted({f[len(start):].split('/')[0] for f in _files() if f.startswith(start)})
""",
	"pathlib": r"""
import os.path as _path

class PurePath:
    def __init__(self, *parts):
        text = _path.join(*parts) if parts else ''
        out = [p for p in text.split('/') if p not in ('', '.')]
        self._text = ('/' if text.startswith('/') else '') + '/'.join(out) or '.'
    def __str__(self): return self._text
    __fspath__ = __str__
    def as_posix(self): return self._text
    def __repr__(self): return f'PosixPath({self._text!r})'
    def __eq__(self, other): return self._text == other._text if isinstance(other, PurePath) else NotImplemented
    def __lt__(self, other): return self._text < other._text
    def __hash__(self): return hash(self._text)
    def __truediv__(self, other): return self.__class__(self._text, other)
    def __rtruediv__(self, other): return self.__class__(other, self._text)
    def joinpath(self, *parts): return self.__class__(self._text, *parts)
    @property
    def parts(self): return (('/',) if self._text.startswith('/') else ()) + tuple([p for p in self._text.split('/') if p and p != '.'])
    @property
    def name(self): return '' if self._text in ('.', '/') else self._text.split('/')[-1]
    @property
    def suffix(self): return _path.splitext(self.name)[1]
    @property
    def suffixes(self): return ['.' + s for s in self.name.lstrip('.').split('.')[1:]]
    @property
    def stem(self): return _path.splitext(self.name)[0]
    @property
    def parent(self): return self.__class__(_path.dirname(self._text) or '.')
    @property
    def parents(self):
        out = []
        p = self
        while p.parent != p:
            p = p.parent
            out.append(p)
        return tuple(out)
    def with_name(self, name): return self.parent / name
    def with_stem(self, stem): return self.with_name(stem + self.suffix)
    def with_suffix(self, suffix): return self.with_name(self.stem + suffix)
    def is_absolute(self): return self._text.startswith('/')
    def relative_to(self, other):
        base = str(self.__class__(other))
        if base == '.': return self
        if not (self._text + '/').startswith(base + '/'): raise ValueError(f'{self._text!r} is not in the subpath of {base!r}')
        return self.__class__(self._text[len(base) + 1:])
PurePosixPath = PurePath

class Path(PurePath):
    def exists(self): return _path.exists(self)
    def is_file(self): return _path.isfile(self)
    def is_dir(self): return _path.isdir(self)
    def open(self, mode='r', encoding=None, **kw): return open(self, mode)
    def read_text(self, encoding=None):
        with open(self) as f: return f.read()
    def write_text(self, data, encoding=None):
        if not isinstance(data, str): raise TypeError(f'data must be str, not {type(data).__name__}')
        with open(self, 'w') as f: return f.write(data)
    def touch(self, exist_ok=True):
        with open(self, 'a'): pass
    def mkdir(self, parents=False, exist_ok=False): pass
    def unlink(self, missing_ok=False):
        if self.is_file(): _remove(self._text)
        elif not missing_ok:
            with open(self): pass
    def iterdir(self):
        import os
        for name in os.listdir(self): yield self / name
    def glob(self, pattern):
        from fnmatch import fnmatch
        for p in self.iterdir():
            if fnmatch(p.name, pattern): yield p
    def resolve(self): return self.__class__(_path.abspath(self))
    absolute = resolve
    @classmethod
    def cwd(cls): return cls('/')
PosixPath = Path
""",
	"fnmatch": r"""
import re as _re
def translate(pat):
    out = ''
    for c in pat: out += '.*' if c == '*' else '.' if c == '?' else c if c in '[]' else _re.escape(c)
    return '(?s:' + out.replace('[!', '[^') + ')\\Z'
def fnmatchcase(name, pat): return _re.match(translate(pat), name) is not None
def fnmatch(name, pat): return fnmatchcase(name, pat)
def filter(names, pat): return [n for n in names if fnmatch(n, pat)]
""",
	"io": r"""
SEEK_SET, SEEK_CUR, SEEK_END = 0, 1, 2
""",
	"time": r"""
def time(): return 946684800.0 + _now()
def perf_counter(): return _now()
monotonic = process_time = perf_counter
def time_ns(): return int(time() * 1000000000)
def perf_counter_ns(): return int(_now() * 1000000000)
monotonic_ns = process_time_ns = perf_counter_ns
def _moment(seconds=None):
    from datetime import datetime
    return datetime.fromtimestamp(time() if seconds is None else seconds)
def localtime(seconds=None): return _moment(seconds).timetuple()
gmtime = localtime
def strftime(format, t=None): return (_moment() if t is None else __import__('datetime').datetime(*t[:6])).strftime(format)
""",
	"string": r"""
ascii_lowercase = 'abcdefghijklmnopqrstuvwxyz'
ascii_uppercase = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ascii_letters = ascii_lowercase + ascii_uppercase
digits = '0123456789'
hexdigits = digits + 'abcdefABCDEF'
octdigits = '01234567'
whitespace = ' \t\n\r\v\f'
punctuation = '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
printable = digits + ascii_letters + punctuation + whitespace
def capwords(s, sep=None): return (sep or ' ').join([x.capitalize() for x in s.split(sep)])
class Template:
    def __init__(self, template): self.template = template
    def _fill(self, values, safe):
        import re
        def one(m):
            if m[1] is not None: return '$'
            name = m[2] or m[3]
            if name is None: raise ValueError('Invalid placeholder in string')
            if safe and name not in values: return m[0]
            return str(values[name])
        return re.sub(r'\$(?:(\$)|([_a-zA-Z]\w*)|\{([_a-zA-Z]\w*)\}|)', one, self.template)
    def substitute(self, mapping={}, /, **kw): return self._fill({**mapping, **kw}, False)
    def safe_substitute(self, mapping={}, /, **kw): return self._fill({**mapping, **kw}, True)
""",
	"operator": r"""
def lt(a, b): return a < b
def le(a, b): return a <= b
def eq(a, b): return a == b
def ne(a, b): return a != b
def ge(a, b): return a >= b
def gt(a, b): return a > b
def not_(a): return not a
def truth(a): return bool(a)
def is_(a, b): return a is b
def is_not(a, b): return a is not b
def add(a, b): return a + b
def sub(a, b): return a - b
def mul(a, b): return a * b
def truediv(a, b): return a / b
def floordiv(a, b): return a // b
def mod(a, b): return a % b
def pow(a, b): return a ** b
def and_(a, b): return a & b
def or_(a, b): return a | b
def xor(a, b): return a ^ b
def lshift(a, b): return a << b
def rshift(a, b): return a >> b
def neg(a): return -a
def pos(a): return +a
def inv(a): return ~a
invert = inv
def concat(a, b): return a + b
def contains(a, b): return b in a
def getitem(a, b): return a[b]
def setitem(a, b, c): a[b] = c
def delitem(a, b): del a[b]
def countOf(a, b): return sum([1 for x in a if x == b])
def indexOf(a, b):
    for i, x in enumerate(a):
        if x == b: return i
    raise ValueError('sequence.index(x): x not in sequence')

def itemgetter(item, /, *items):
    if items:
        items = (item, *items)
        return lambda obj: tuple([obj[i] for i in items])
    return lambda obj: obj[item]
def attrgetter(attr, /, *attrs):
    def get(obj, path):
        for name in path.split('.'): obj = getattr(obj, name)
        return obj
    if attrs:
        attrs = (attr, *attrs)
        return lambda obj: tuple([get(obj, a) for a in attrs])
    return (lambda obj: get(obj, attr)) if '.' in attr else lambda obj: getattr(obj, attr)
def methodcaller(name, /, *args, **kw): return lambda obj: getattr(obj, name)(*args, **kw)
""",
	"itertools": r"""
def count(start=0, step=1):
    while True:
        yield start
        start += step

def repeat(object, times=None):
    if times is None:
        while True: yield object
    for _ in range(times): yield object

def cycle(iterable):
    saved = []
    for x in iterable:
        yield x
        saved.append(x)
    while saved:
        for x in saved: yield x

def chain(*iterables):
    for it in iterables: yield from it
def _from_iterable(iterables):
    for it in iterables: yield from it
chain.from_iterable = _from_iterable

def islice(iterable, *args):
    s = slice(*args)
    for v in (s.start, s.stop, s.step):
        if v is not None and (not isinstance(v, int) or v < 0):
            raise ValueError('Indices for islice() must be None or an integer: 0 <= x <= sys.maxsize.')
    at, stop, step = s.start or 0, s.stop, s.step or 1
    if s.step == 0: raise ValueError('Step for islice() must be a positive integer or None.')
    if stop is not None and at >= stop and at == 0: return
    i = 0
    it = iter(iterable)
    while stop is None or i < stop:
        try: x = next(it)
        except StopIteration: return
        if i == at:
            yield x
            at += step
        i += 1
        if stop is not None and at >= stop:
            while i < stop and at - step >= i:
                next(it, None)
                i += 1
            return

def accumulate(iterable, func=None, *, initial=None):
    it = iter(iterable)
    total = initial
    if initial is None:
        try: total = next(it)
        except StopIteration: return
    yield total
    for x in it:
        total = total + x if func is None else func(total, x)
        yield total

def takewhile(predicate, iterable):
    for x in iterable:
        if not predicate(x): break
        yield x

def dropwhile(predicate, iterable):
    it = iter(iterable)
    for x in it:
        if not predicate(x):
            yield x
            break
    yield from it

def filterfalse(function, iterable):
    for x in iterable:
        if not (x if function is None else function(x)): yield x

def starmap(function, iterable):
    for args in iterable: yield function(*args)

def pairwise(iterable):
    it = iter(iterable)
    for a in it:
        for b in it:
            yield a, b
            a = b

def compress(data, selectors):
    for x, ok in zip(data, selectors):
        if ok: yield x

def product(*iterables, repeat=1):
    pools = [tuple(p) for p in iterables] * repeat
    if not all(pools): return
    size = len(pools)
    at = [0] * size
    row = [p[0] for p in pools]
    while True:
        yield tuple(row)
        i = size - 1
        while i >= 0:
            at[i] += 1
            if at[i] < len(pools[i]):
                row[i] = pools[i][at[i]]
                break
            at[i] = 0
            row[i] = pools[i][0]
            i -= 1
        else: return

def permutations(iterable, r=None):
    pool = tuple(iterable)
    n = len(pool)
    r = n if r is None else r
    if r < 0: raise ValueError('r must be non-negative')
    if r > n: return
    indices = list(range(n))
    cycles = list(range(n, n - r, -1))
    yield pool[:r]
    while n:
        for i in reversed(range(r)):
            cycles[i] -= 1
            if cycles[i] == 0:
                indices[i:] = indices[i + 1:] + indices[i:i + 1]
                cycles[i] = n - i
            else:
                j = cycles[i]
                indices[i], indices[-j] = indices[-j], indices[i]
                yield tuple([pool[i] for i in indices[:r]])
                break
        else: return

def combinations(iterable, r):
    pool = tuple(iterable)
    n = len(pool)
    if r < 0: raise ValueError('r must be non-negative')
    if r > n: return
    indices = list(range(r))
    yield pool[:r]
    while True:
        for i in reversed(range(r)):
            if indices[i] != i + n - r: break
        else: return
        indices[i] += 1
        for j in range(i + 1, r): indices[j] = indices[j - 1] + 1
        yield tuple([pool[i] for i in indices])

def combinations_with_replacement(iterable, r):
    pool = tuple(iterable)
    n = len(pool)
    if r < 0: raise ValueError('r must be non-negative')
    if not n and r: return
    indices = [0] * r
    yield tuple([pool[0]] * r)
    while True:
        for i in reversed(range(r)):
            if indices[i] != n - 1: break
        else: return
        indices[i:] = [indices[i] + 1] * (r - i)
        yield tuple([pool[i] for i in indices])

def groupby(iterable, key=None):
    group = None
    for x in iterable:
        k = x if key is None else key(x)
        if group is not None and k == last: group.append(x)
        else:
            if group is not None: yield last, iter(group)
            group = [x]
            last = k
    if group is not None: yield last, iter(group)

def zip_longest(*iterables, fillvalue=None):
    its = [iter(it) for it in iterables]
    end = object()
    while its:
        row = [next(it, end) for it in its]
        if all([x is end for x in row]): return
        yield tuple([fillvalue if x is end else x for x in row])

def batched(iterable, n):
    if n < 1: raise ValueError('n must be at least one')
    it = iter(iterable)
    while batch := tuple(islice(it, n)): yield batch

def tee(iterable, n=2):
    it = iter(iterable)
    queues = [[] for _ in range(n)]
    def one(queue):
        while True:
            if not queue:
                try: x = next(it)
                except StopIteration: return
                for q in queues: q.append(x)
            yield queue.pop(0)
    return tuple([one(q) for q in queues])
""",
	"heapq": r"""
def heappush(heap, item):
    heap.append(item)
    at = len(heap) - 1
    while at > 0:
        up = (at - 1) >> 1
        parent = heap[up]
        if not item < parent: break
        heap[at] = parent
        at = up
    heap[at] = item

def _sift(heap, at):
    end = len(heap)
    item = heap[at]
    start = at
    child = 2 * at + 1
    while child < end:
        if child + 1 < end and not heap[child] < heap[child + 1]: child += 1
        heap[at] = heap[child]
        at = child
        child = 2 * at + 1
    while at > start:
        up = (at - 1) >> 1
        parent = heap[up]
        if not item < parent: break
        heap[at] = parent
        at = up
    heap[at] = item

def heappop(heap):
    last = heap.pop()
    if heap:
        first = heap[0]
        heap[0] = last
        _sift(heap, 0)
        return first
    return last

def heapify(x):
    for i in reversed(range(len(x) // 2)): _sift(x, i)

def heapreplace(heap, item):
    first = heap[0]
    heap[0] = item
    _sift(heap, 0)
    return first

def heappushpop(heap, item):
    if heap and heap[0] < item: return heapreplace(heap, item)
    return item

def nsmallest(n, iterable, key=None): return sorted(iterable, key=key)[:max(n, 0)]
def nlargest(n, iterable, key=None): return sorted(iterable, key=key, reverse=True)[:max(n, 0)]

def merge(*iterables, key=None, reverse=False):
    yield from sorted([x for it in iterables for x in it], key=key, reverse=reverse)
""",
	"bisect": r"""
def bisect_right(a, x, lo=0, hi=None, *, key=None):
    if lo < 0: raise ValueError('lo must be non-negative')
    if hi is None: hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if x < (a[mid] if key is None else key(a[mid])): hi = mid
        else: lo = mid + 1
    return lo
def bisect_left(a, x, lo=0, hi=None, *, key=None):
    if lo < 0: raise ValueError('lo must be non-negative')
    if hi is None: hi = len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if (a[mid] if key is None else key(a[mid])) < x: lo = mid + 1
        else: hi = mid
    return lo
def insort_right(a, x, lo=0, hi=None, *, key=None): a.insert(bisect_right(a, x if key is None else key(x), lo, hi, key=key), x)
def insort_left(a, x, lo=0, hi=None, *, key=None): a.insert(bisect_left(a, x if key is None else key(x), lo, hi, key=key), x)
bisect = bisect_right
insort = insort_right
""",
	"statistics": r"""
from math import fsum as _fsum, sqrt as _sqrt, exp as _exp, log as _log, isqrt as _isqrt, isfinite as _isfinite

class StatisticsError(ValueError): pass

def _data(data, name, least=1):
    data = list(data)
    if len(data) < least:
        raise StatisticsError(f"{name} requires at least {['', 'one data point', 'two data points'][least]}")
    return data
def _exact(data):
    # Čísla jako celé násobky 1/den. None znamená nekonečno nebo nan.
    if all([isinstance(x, int) for x in data]): return data, 1, False
    if not all([_isfinite(x) for x in data]): return None, 1, True
    parts = [x.as_integer_ratio() for x in data]
    den = max([d for _, d in parts])
    return [n * (den // d) for n, d in parts], den, True
def _ratio(a, b, real):
    return a // b if not real and a % b == 0 else a / b
def mean(data):
    data = _data(data, 'mean')
    whole, den, real = _exact(data)
    return _ratio(sum(whole), den * len(data), real) if whole is not None else sum(data) / len(data)
def fmean(data, weights=None):
    data = _data(data, 'fmean')
    if weights is None: return _fsum(data) / len(data)
    weights = list(weights)
    if len(weights) != len(data): raise StatisticsError('data and weights must be the same length')
    return _fsum([x * w for x, w in zip(data, weights)]) / _fsum(weights)
def geometric_mean(data): return _exp(fmean([_log(x) for x in data]))
def harmonic_mean(data, weights=None):
    data = _data(data, 'harmonic_mean')
    return len(data) / _fsum([1 / x for x in data])
def _sorted(data):
    data = sorted(data)
    if not data: raise StatisticsError('no median for empty data')
    return data
def median(data):
    data = _sorted(data)
    i = len(data) // 2
    return data[i] if len(data) % 2 else (data[i - 1] + data[i]) / 2
def median_low(data):
    data = _sorted(data)
    return data[(len(data) - 1) // 2]
def median_high(data):
    data = _sorted(data)
    return data[len(data) // 2]
def multimode(data):
    from collections import Counter
    counts = Counter(data)
    top = max(counts.values(), default=0)
    return [x for x, n in counts.items() if n == top]
def mode(data):
    found = multimode(data)
    if not found: raise StatisticsError('no mode for empty data')
    return found[0]
def _spread(data, name, less, xbar):
    data = _data(data, name, 1 + less)
    n = len(data)
    if xbar is not None: return _fsum([(x - xbar) ** 2 for x in data]), n - less, True
    whole, den, real = _exact(data)
    if whole is None: return float('nan'), 1, True
    return n * sum([x * x for x in whole]) - sum(whole) ** 2, n * (n - less) * den * den, real
def _root(a, b, real):
    if isinstance(a, float): return _sqrt(a / b)
    if not a: return 0.0
    q = (a.bit_length() - b.bit_length() - 109) // 2
    if q >= 0: b <<= 2 * q
    else: a <<= -2 * q
    root = _isqrt(a // b)
    root |= root * root * b != a
    return (root << q) / 1 if q >= 0 else root / (1 << -q)
def pvariance(data, mu=None): return _ratio(*_spread(data, 'pvariance', 0, mu))
def variance(data, xbar=None): return _ratio(*_spread(data, 'variance', 1, xbar))
def pstdev(data, mu=None): return _root(*_spread(data, 'pstdev', 0, mu))
def stdev(data, xbar=None): return _root(*_spread(data, 'stdev', 1, xbar))
def quantiles(data, *, n=4, method='exclusive'):
    if n < 1: raise StatisticsError('n must be at least 1')
    data = sorted(data)
    size = len(data)
    if size < 2: raise StatisticsError('must have at least two data points')
    out = []
    if method == 'inclusive':
        for i in range(1, n):
            j, delta = divmod(i * (size - 1), n)
            out.append((data[j] * (n - delta) + data[j + 1] * delta) / n)
        return out
    for i in range(1, n):
        j = min(max(i * (size + 1) // n, 1), size - 1)
        delta = i * (size + 1) - j * n
        out.append((data[j - 1] * (n - delta) + data[j] * delta) / n)
    return out
def correlation(x, y):
    a, b = fmean(x), fmean(y)
    return _fsum([(p - a) * (q - b) for p, q in zip(x, y)]) / _sqrt(_fsum([(p - a) ** 2 for p in x]) * _fsum([(q - b) ** 2 for q in y]))
""",
	"textwrap": r"""
def wrap(text, width=70, initial_indent='', subsequent_indent='', **kw):
    if width <= 0: raise ValueError(f'invalid width {width!r} (must be > 0)')
    lines, line = [], initial_indent
    empty = True
    for word in text.expandtabs().split():
        while True:
            room = width - len(line) - (0 if empty else 1)
            if len(word) <= room:
                line += word if empty else ' ' + word
                empty = False
                break
            if empty and len(word) > width - len(line):
                cut = max(width - len(line), 1)
                lines.append(line + word[:cut])
                word = word[cut:]
            else: lines.append(line)
            line = subsequent_indent
            empty = True
            if not word: break
    if not empty: lines.append(line)
    return lines
def fill(text, width=70, **kw): return '\n'.join(wrap(text, width, **kw))
def shorten(text, width, placeholder=' [...]', **kw):
    words = text.split()
    if len(' '.join(words)) <= width: return ' '.join(words)
    while words and len(' '.join(words) + placeholder) > width: words.pop()
    return ' '.join(words) + placeholder if words else placeholder.lstrip()
def dedent(text):
    lines = text.split('\n')
    margin = None
    for line in lines:
        if not line.strip(): continue
        space = line[:len(line) - len(line.lstrip())]
        if margin is None: margin = space
        while not space.startswith(margin): margin = margin[:-1]
    return '\n'.join([line[len(margin or ''):] if line.strip() else '' for line in lines])
def indent(text, prefix, predicate=None):
    return ''.join([prefix + line if (predicate(line) if predicate else line.strip()) else line for line in text.splitlines(True)])
""",
	"csv": r"""
QUOTE_MINIMAL, QUOTE_ALL, QUOTE_NONNUMERIC, QUOTE_NONE = 0, 1, 2, 3
class Error(Exception): pass

class reader:
    def __init__(self, csvfile, dialect='excel', *, delimiter=',', quotechar='"', skipinitialspace=False, quoting=0, **kw):
        if len(delimiter) != 1: raise TypeError('"delimiter" must be a 1-character string')
        self._lines = iter(csvfile)
        self.line_num = 0
        self._marks = (delimiter, quotechar, skipinitialspace)
        self._quoting = quoting
    def __iter__(self): return self
    def __next__(self):
        sep, quote, skip = self._marks
        row, field, inside, quoted = [], '', False, False
        while True:
            try: line = next(self._lines)
            except StopIteration:
                if not inside: raise
                row.append(field)
                return row
            if not isinstance(line, str): raise Error(f'iterator should return strings, not {type(line).__name__} (the file should be opened in text mode)')
            self.line_num += 1
            if not inside and quote not in line:
                line = line.rstrip('\r\n')
                if not line: return []
                row = line.split(sep)
                if skip: row = [x.lstrip(' ') for x in row]
                return [float(x) for x in row] if self._quoting == 2 else row
            i, end = 0, len(line)
            while i < end:
                c = line[i]
                if inside:
                    if c == quote:
                        if line[i + 1:i + 2] == quote:
                            field += quote
                            i += 1
                        else: inside = False
                    else: field += c
                elif c == quote and not field:
                    inside = quoted = True
                elif c == sep:
                    row.append(field)
                    field, quoted = '', False
                elif c in '\r\n': pass
                elif not (skip and c == ' ' and not field): field += c
                i += 1
            if not inside:
                row.append(field)
                return row

class writer:
    def __init__(self, csvfile, dialect='excel', *, delimiter=',', quotechar='"', lineterminator='\r\n', quoting=0, **kw):
        self._file = csvfile
        self._marks = (delimiter, quotechar, lineterminator, quoting)
    def writerow(self, row):
        sep, quote, end, how = self._marks
        parts = []
        for x in row:
            text = '' if x is None else x if type(x) is str else repr(x) if type(x) is float else str(x)
            if how == 1 or how == 2 and not isinstance(x, (int, float)) or how == 0 and (sep in text or quote in text or '\n' in text or '\r' in text):
                text = quote + text.replace(quote, quote + quote) + quote
            parts.append(text)
        if parts == ['']: parts = [quote + quote]
        return self._file.write(sep.join(parts) + end)
    def writerows(self, rows):
        for row in rows: self.writerow(row)

class DictReader:
    def __init__(self, f, fieldnames=None, restkey=None, restval=None, dialect='excel', **kw):
        self.reader = reader(f, dialect, **kw)
        self._names = list(fieldnames) if fieldnames is not None else None
        self.restkey = restkey
        self.restval = restval
    @property
    def line_num(self): return self.reader.line_num
    @property
    def fieldnames(self):
        if self._names is None: self._names = next(self.reader, None)
        return self._names
    def __iter__(self): return self
    def __next__(self):
        names = self.fieldnames
        row = next(self.reader)
        while row == []: row = next(self.reader)
        out = dict(zip(names, row))
        if len(row) > len(names): out[self.restkey] = row[len(names):]
        for name in names[len(row):]: out[name] = self.restval
        return out

class DictWriter:
    def __init__(self, f, fieldnames, restval='', extrasaction='raise', dialect='excel', **kw):
        self.fieldnames = list(fieldnames)
        self.restval = restval
        self.extrasaction = extrasaction
        self.writer = writer(f, dialect, **kw)
    def writeheader(self): return self.writer.writerow(self.fieldnames)
    def writerow(self, rowdict):
        if self.extrasaction == 'raise':
            wrong = [k for k in rowdict if k not in self.fieldnames]
            if wrong: raise ValueError('dict contains fields not in fieldnames: ' + ', '.join([repr(x) for x in wrong]))
        return self.writer.writerow([rowdict.get(k, self.restval) for k in self.fieldnames])
    def writerows(self, rowdicts):
        for row in rowdicts: self.writerow(row)
""",
	"datetime": r"""
from time import _now
MINYEAR, MAXYEAR = 1, 9999
_days = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
_long = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
_months = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

def _leap(y): return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
def _length(y, m): return 29 if m == 2 and _leap(y) else _long[m]
def _ordinal(y, m, d):
    p = y - 1
    return p * 365 + p // 4 - p // 100 + p // 400 + _days[m - 1] + (m > 2 and _leap(y)) + d
def _from_ordinal(n):
    n400, n = divmod(n - 1, 146097)
    n100, n = divmod(n, 36524)
    n4, n = divmod(n, 1461)
    n1, n = divmod(n, 365)
    y = n400 * 400 + n100 * 100 + n4 * 4 + n1 + 1
    if n1 == 4 or n100 == 4: return y - 1, 12, 31
    m = 1
    while n >= _length(y, m):
        n -= _length(y, m)
        m += 1
    return y, m, n + 1

class timedelta:
    def __init__(self, days=0, seconds=0, microseconds=0, milliseconds=0, minutes=0, hours=0, weeks=0):
        total = (days + weeks * 7) * 86400000000 + (seconds + minutes * 60 + hours * 3600) * 1000000 + milliseconds * 1000 + microseconds
        self._us = round(total)
    @property
    def days(self): return self._us // 86400000000
    @property
    def seconds(self): return self._us % 86400000000 // 1000000
    @property
    def microseconds(self): return self._us % 1000000
    def total_seconds(self): return self._us / 1000000
    def _of(self, us): return timedelta(microseconds=us)
    def __add__(self, other): return self._of(self._us + other._us) if isinstance(other, timedelta) else NotImplemented
    __radd__ = __add__
    def __sub__(self, other): return self._of(self._us - other._us) if isinstance(other, timedelta) else NotImplemented
    def __mul__(self, n): return self._of(round(self._us * n)) if isinstance(n, (int, float)) else NotImplemented
    __rmul__ = __mul__
    def __truediv__(self, n): return self._us / n._us if isinstance(n, timedelta) else self._of(round(self._us / n))
    def __floordiv__(self, n): return self._us // n._us if isinstance(n, timedelta) else self._of(self._us // n)
    def __mod__(self, n): return self._of(self._us % n._us)
    def __neg__(self): return self._of(-self._us)
    def __pos__(self): return self
    def __abs__(self): return self._of(abs(self._us))
    def __bool__(self): return self._us != 0
    def __eq__(self, other): return self._us == other._us if isinstance(other, timedelta) else NotImplemented
    def __lt__(self, other): return self._us < other._us if isinstance(other, timedelta) else NotImplemented
    def __le__(self, other): return self._us <= other._us if isinstance(other, timedelta) else NotImplemented
    def __gt__(self, other): return self._us > other._us if isinstance(other, timedelta) else NotImplemented
    def __ge__(self, other): return self._us >= other._us if isinstance(other, timedelta) else NotImplemented
    def __hash__(self): return hash(self._us)
    def __repr__(self):
        parts = [f'{n}={v}' for n, v in (('days', self.days), ('seconds', self.seconds), ('microseconds', self.microseconds)) if v]
        return f"datetime.timedelta({', '.join(parts) or '0'})"
    def __str__(self):
        m, s = divmod(self.seconds, 60)
        h, m = divmod(m, 60)
        out = f'{h}:{m:02d}:{s:02d}'
        if self.days: out = f"{self.days} day{'' if abs(self.days) == 1 else 's'}, " + out
        return out + (f'.{self.microseconds:06d}' if self.microseconds else '')
timedelta.resolution = timedelta(microseconds=1)

def _format(moment, spec):
    out, i = '', 0
    y, mo, d = moment.year, moment.month, moment.day
    h, mi, s, us = (moment.hour, moment.minute, moment.second, moment.microsecond) if hasattr(moment, 'hour') else (0, 0, 0, 0)
    n = _ordinal(y, mo, d)
    while i < len(spec):
        c = spec[i]
        i += 1
        if c != '%' or i >= len(spec):
            out += c
            continue
        c = spec[i]
        i += 1
        match c:
            case 'Y': out += f'{y:04d}'
            case 'y': out += f'{y % 100:02d}'
            case 'm': out += f'{mo:02d}'
            case 'd': out += f'{d:02d}'
            case 'H': out += f'{h:02d}'
            case 'I': out += f'{(h + 11) % 12 + 1:02d}'
            case 'M': out += f'{mi:02d}'
            case 'S': out += f'{s:02d}'
            case 'f': out += f'{us:06d}'
            case 'p': out += 'AM' if h < 12 else 'PM'
            case 'B': out += _months[mo]
            case 'b' | 'h': out += _months[mo][:3]
            case 'A': out += _weekdays[(n + 6) % 7]
            case 'a': out += _weekdays[(n + 6) % 7][:3]
            case 'w': out += str(n % 7)
            case 'u': out += str((n + 6) % 7 + 1)
            case 'j': out += f'{n - _ordinal(y, 1, 1) + 1:03d}'
            case 'F': out += f'{y:04d}-{mo:02d}-{d:02d}'
            case 'T': out += f'{h:02d}:{mi:02d}:{s:02d}'
            case 'z' | 'Z': pass
            case '%': out += '%'
            case _: raise ValueError('Invalid format string')
    return out

class _Ordered:
    def _pair(self, other, op):
        if self.__class__ is not other.__class__:
            return NotImplemented
        return op(self._key(), other._key())
    def __eq__(self, other): return self._pair(other, lambda a, b: a == b)
    def __lt__(self, other): return self._pair(other, lambda a, b: a < b)
    def __le__(self, other): return self._pair(other, lambda a, b: a <= b)
    def __gt__(self, other): return self._pair(other, lambda a, b: a > b)
    def __ge__(self, other): return self._pair(other, lambda a, b: a >= b)
    def __hash__(self): return hash(self._key())
    def __format__(self, spec): return self.strftime(spec) if spec else str(self)
    def strftime(self, format): return _format(self, format)

class date(_Ordered):
    def __init__(self, year, month, day):
        for v in (year, month, day):
            if not isinstance(v, int): raise TypeError(f"'{type(v).__name__}' object cannot be interpreted as an integer")
        if not 1 <= year <= 9999: raise ValueError(f'year {year} is out of range')
        if not 1 <= month <= 12: raise ValueError('month must be in 1..12')
        if not 1 <= day <= _length(year, month): raise ValueError('day is out of range for month')
        self.year, self.month, self.day = year, month, day
    @classmethod
    def today(cls): return cls.fromordinal(730120 + int(_now()) // 86400)
    @classmethod
    def fromordinal(cls, n):
        if not 1 <= n <= 3652059: raise OverflowError('date value out of range')
        return cls(*_from_ordinal(n))
    @classmethod
    def fromisoformat(cls, text):
        parts = text.split('-')
        if len(text) != 10 or len(parts) != 3 or not all([p.isdigit() for p in parts]): raise ValueError(f'Invalid isoformat string: {text!r}')
        return cls(*[int(p) for p in parts])
    @classmethod
    def fromtimestamp(cls, t): return datetime.fromtimestamp(t).date()
    def _key(self): return (self.year, self.month, self.day)
    def toordinal(self): return _ordinal(self.year, self.month, self.day)
    def weekday(self): return (self.toordinal() + 6) % 7
    def isoweekday(self): return self.weekday() + 1
    def isocalendar(self):
        from collections import namedtuple
        thursday = self.toordinal() - self.weekday() + 3
        year = _from_ordinal(thursday)[0]
        return namedtuple('IsoCalendarDate', 'year week weekday')(year, (thursday - _ordinal(year, 1, 1)) // 7 + 1, self.weekday() + 1)
    def isoformat(self): return f'{self.year:04d}-{self.month:02d}-{self.day:02d}'
    __str__ = isoformat
    def __repr__(self): return f'datetime.date({self.year}, {self.month}, {self.day})'
    def replace(self, year=None, month=None, day=None): return self.__class__(year or self.year, month or self.month, day or self.day)
    def timetuple(self): return _tuple(self, 0, 0, 0)
    def __add__(self, other): return self.fromordinal(self.toordinal() + other.days) if isinstance(other, timedelta) else NotImplemented
    __radd__ = __add__
    def __sub__(self, other):
        if isinstance(other, timedelta): return self.fromordinal(self.toordinal() - other.days)
        return timedelta(self.toordinal() - other.toordinal()) if isinstance(other, date) else NotImplemented

def _tuple(d, h, m, s):
    from collections import namedtuple
    n = d.toordinal()
    return namedtuple('struct_time', 'tm_year tm_mon tm_mday tm_hour tm_min tm_sec tm_wday tm_yday tm_isdst')(d.year, d.month, d.day, h, m, s, d.weekday(), n - _ordinal(d.year, 1, 1) + 1, -1)

def _check(h, m, s, us):
    if not 0 <= h <= 23: raise ValueError('hour must be in 0..23')
    if not 0 <= m <= 59: raise ValueError('minute must be in 0..59')
    if not 0 <= s <= 59: raise ValueError('second must be in 0..59')
    if not 0 <= us <= 999999: raise ValueError('microsecond must be in 0..999999')

class time(_Ordered):
    def __init__(self, hour=0, minute=0, second=0, microsecond=0, tzinfo=None):
        _check(hour, minute, second, microsecond)
        self.hour, self.minute, self.second, self.microsecond = hour, minute, second, microsecond
    @classmethod
    def fromisoformat(cls, text):
        whole, _, part = text.partition('.')
        try: return cls(*[int(p) for p in whole.split(':')], **({'microsecond': int(part.ljust(6, '0'))} if part else {}))
        except (ValueError, TypeError): raise ValueError(f'Invalid isoformat string: {text!r}') from None
    def _key(self): return (self.hour, self.minute, self.second, self.microsecond)
    def isoformat(self, timespec='auto'):
        out = f'{self.hour:02d}:{self.minute:02d}'
        if timespec == 'minutes': return out
        return out + f':{self.second:02d}' + (f'.{self.microsecond:06d}' if self.microsecond and timespec == 'auto' else '')
    def __str__(self): return self.isoformat()
    def __repr__(self):
        rest = f', {self.second}, {self.microsecond}' if self.microsecond else f', {self.second}' if self.second else ''
        return f'datetime.time({self.hour}, {self.minute}{rest})'
    def replace(self, **kw): return self.__class__(**{**{n: getattr(self, n) for n in ('hour', 'minute', 'second', 'microsecond')}, **kw})
    def strftime(self, format): return _format(datetime(1900, 1, 1, *self._key()), format)

class datetime(date):
    def __init__(self, year, month, day, hour=0, minute=0, second=0, microsecond=0, tzinfo=None):
        super().__init__(year, month, day)
        _check(hour, minute, second, microsecond)
        self.hour, self.minute, self.second, self.microsecond, self.tzinfo = hour, minute, second, microsecond, tzinfo
    def _us(self): return self.toordinal() * 86400000000 + ((self.hour * 60 + self.minute) * 60 + self.second) * 1000000 + self.microsecond
    @classmethod
    def _of(cls, us):
        days, us = divmod(us, 86400000000)
        s, us = divmod(us, 1000000)
        if not 1 <= days <= 3652059: raise OverflowError('date value out of range')
        return cls(*_from_ordinal(days), s // 3600, s // 60 % 60, s % 60, us)
    @classmethod
    def fromtimestamp(cls, t, tz=None): return cls._of(719163 * 86400000000 + round(t * 1000000))
    @classmethod
    def now(cls, tz=None): return cls.fromtimestamp(946684800 + _now())
    utcnow = today = now
    @classmethod
    def combine(cls, date, time): return cls(date.year, date.month, date.day, *time._key())
    @classmethod
    def fromordinal(cls, n): return cls(*_from_ordinal(n))
    @classmethod
    def fromisoformat(cls, text):
        if len(text) == 10: return cls.combine(date.fromisoformat(text), time())
        try: return cls.combine(date.fromisoformat(text[:10]), time.fromisoformat(text[11:]))
        except ValueError: raise ValueError(f'Invalid isoformat string: {text!r}') from None
    @classmethod
    def strptime(cls, text, format):
        import re
        codes = {'Y': r'(?P<Y>\d{4})', 'm': r'(?P<m>\d{1,2})', 'd': r'(?P<d>\d{1,2})', 'H': r'(?P<H>\d{1,2})', 'M': r'(?P<M>\d{1,2})', 'S': r'(?P<S>\d{1,2})',
                 'y': r'(?P<y>\d{2})', 'f': r'(?P<f>\d{1,6})', 'I': r'(?P<I>\d{1,2})', 'p': r'(?P<p>[AaPp][Mm])', 'B': r'(?P<B>[A-Za-z]+)', 'b': r'(?P<b>[A-Za-z]{3})', 'A': '[A-Za-z]+', 'a': '[A-Za-z]{3}', '%': '%'}
        pattern, i = '', 0
        while i < len(format):
            if format[i] == '%':
                i += 1
                if format[i] not in codes: raise ValueError(f"'{format[i]}' is a bad directive in format {format!r}")
                pattern += codes[format[i]]
            else: pattern += r'\s+' if format[i] == ' ' else re.escape(format[i])
            i += 1
        found = re.match(pattern, text)
        if not found: raise ValueError(f'time data {text!r} does not match format {format!r}')
        if found.end() != len(text): raise ValueError(f'unconverted data remains: {text[found.end():]}')
        g = found.groupdict()
        month = int(g.get('m') or 1)
        for name in (g.get('B'), g.get('b')):
            if name:
                rows = [i for i, m in enumerate(_months) if m and m.lower().startswith(name.lower())]
                if not rows: raise ValueError(f'time data {text!r} does not match format {format!r}')
                month = rows[0]
        year = int(g['Y']) if g.get('Y') else int(g['y']) + (2000 if int(g['y']) < 69 else 1900) if g.get('y') else 1900
        hour = int(g.get('H') or g.get('I') or 0)
        if g.get('p'): hour = hour % 12 + (12 if g['p'].lower() == 'pm' else 0)
        try: return cls(year, month, int(g.get('d') or 1), hour, int(g.get('M') or 0), int(g.get('S') or 0), int((g.get('f') or '0').ljust(6, '0')))
        except ValueError as e: raise ValueError(str(e)) from None
    def _key(self): return (self.year, self.month, self.day, self.hour, self.minute, self.second, self.microsecond)
    def date(self): return date(self.year, self.month, self.day)
    def time(self): return time(self.hour, self.minute, self.second, self.microsecond)
    def timestamp(self): return (self._us() - 719163 * 86400000000) / 1000000
    def timetuple(self): return _tuple(self, self.hour, self.minute, self.second)
    def isoformat(self, sep='T', timespec='auto'): return date.isoformat(self) + sep + self.time().isoformat(timespec)
    def __str__(self): return self.isoformat(' ')
    def __repr__(self):
        rest = f', {self.second}, {self.microsecond}' if self.microsecond else f', {self.second}' if self.second else ''
        return f'datetime.datetime({self.year}, {self.month}, {self.day}, {self.hour}, {self.minute}{rest})'
    def replace(self, **kw):
        return self.__class__(**{**{n: getattr(self, n) for n in ('year', 'month', 'day', 'hour', 'minute', 'second', 'microsecond')}, **kw})
    def __add__(self, other): return self._of(self._us() + other._us) if isinstance(other, timedelta) else NotImplemented
    __radd__ = __add__
    def __sub__(self, other):
        if isinstance(other, timedelta): return self._of(self._us() - other._us)
        return timedelta(microseconds=self._us() - other._us()) if isinstance(other, datetime) else NotImplemented

class tzinfo: pass
class timezone(tzinfo):
    def __init__(self, offset, name=None): self._offset, self._name = offset, name
    def __repr__(self): return 'datetime.timezone.utc'
    def __str__(self): return self._name or 'UTC'
timezone.utc = timezone(timedelta(0))
UTC = timezone.utc
date.min, date.max = date(1, 1, 1), date(9999, 12, 31)
""",
	"unittest": r"""
class SkipTest(Exception): pass

class _Raises:
    def __init__(self, exc, regex=None): self.expected, self.regex = exc, regex
    def __enter__(self): return self
    def __exit__(self, typ, value, tb):
        if typ is None:
            name = getattr(self.expected, '__name__', str(self.expected))
            raise AssertionError(f'{name} not raised')
        if not issubclass(typ, self.expected): return False
        self.exception = value
        if self.regex is not None:
            import re
            if not re.search(self.regex, str(value)): raise AssertionError(f'"{self.regex}" does not match "{value}"')
        return True

class _SubTest:
    def __enter__(self): pass
    def __exit__(self, *exc): return False

class TestCase:
    failureException = AssertionError
    def __init__(self, methodName='runTest'): self._testMethodName = methodName
    def setUp(self): pass
    def tearDown(self): pass
    @classmethod
    def setUpClass(cls): pass
    @classmethod
    def tearDownClass(cls): pass
    def subTest(self, msg=None, **params): return _SubTest()
    def id(self): return f'{type(self).__name__}.{self._testMethodName}'
    def skipTest(self, reason): raise SkipTest(reason)
    def fail(self, msg=None): raise AssertionError(msg)
    def _check(self, ok, text, msg):
        if not ok: raise AssertionError(text if msg is None else f'{text} : {msg}')
    def assertEqual(self, first, second, msg=None): self._check(first == second, f'{first!r} != {second!r}', msg)
    def assertNotEqual(self, first, second, msg=None): self._check(first != second, f'{first!r} == {second!r}', msg)
    def assertTrue(self, expr, msg=None): self._check(expr, f'{expr!r} is not true', msg)
    def assertFalse(self, expr, msg=None): self._check(not expr, f'{expr!r} is not false', msg)
    def assertIs(self, a, b, msg=None): self._check(a is b, f'{a!r} is not {b!r}', msg)
    def assertIsNot(self, a, b, msg=None): self._check(a is not b, f'unexpectedly identical: {a!r}', msg)
    def assertIsNone(self, obj, msg=None): self._check(obj is None, f'{obj!r} is not None', msg)
    def assertIsNotNone(self, obj, msg=None): self._check(obj is not None, 'unexpectedly None', msg)
    def assertIn(self, member, container, msg=None): self._check(member in container, f'{member!r} not found in {container!r}', msg)
    def assertNotIn(self, member, container, msg=None): self._check(member not in container, f'{member!r} unexpectedly found in {container!r}', msg)
    def assertIsInstance(self, obj, cls, msg=None): self._check(isinstance(obj, cls), f'{obj!r} is not an instance of {cls!r}', msg)
    def assertNotIsInstance(self, obj, cls, msg=None): self._check(not isinstance(obj, cls), f'{obj!r} is an instance of {cls!r}', msg)
    def assertGreater(self, a, b, msg=None): self._check(a > b, f'{a!r} not greater than {b!r}', msg)
    def assertGreaterEqual(self, a, b, msg=None): self._check(a >= b, f'{a!r} not greater than or equal to {b!r}', msg)
    def assertLess(self, a, b, msg=None): self._check(a < b, f'{a!r} not less than {b!r}', msg)
    def assertLessEqual(self, a, b, msg=None): self._check(a <= b, f'{a!r} not less than or equal to {b!r}', msg)
    def assertAlmostEqual(self, first, second, places=None, msg=None, delta=None):
        if first == second: return
        diff = abs(first - second)
        if delta is not None: self._check(diff <= delta, f'{first!r} != {second!r} within {delta!r} delta ({diff!r} difference)', msg)
        else: self._check(round(diff, 7 if places is None else places) == 0, f'{first!r} != {second!r} within {7 if places is None else places} places ({diff!r} difference)', msg)
    def assertNotAlmostEqual(self, first, second, places=7, msg=None): self._check(first != second and round(abs(first - second), places) != 0, f'{first!r} == {second!r} within {places} places', msg)
    def assertRegex(self, text, regex, msg=None):
        import re
        self._check(re.search(regex, text), f"Regex didn't match: {regex!r} not found in {text!r}", msg)
    def assertCountEqual(self, first, second, msg=None):
        from collections import Counter
        self._check(Counter(first) == Counter(second), f'Element counts were not equal: {list(first)!r}, {list(second)!r}', msg)
    def assertRaises(self, exc, fn=None, *args, **kw):
        if fn is None: return _Raises(exc)
        with _Raises(exc): fn(*args, **kw)
    def assertRaisesRegex(self, exc, regex, fn=None, *args, **kw):
        if fn is None: return _Raises(exc, regex)
        with _Raises(exc, regex): fn(*args, **kw)
    assertListEqual = assertTupleEqual = assertDictEqual = assertSetEqual = assertSequenceEqual = assertMultiLineEqual = assertEqual

def skip(reason): return lambda fn: _skipped
def skipIf(condition, reason): return (lambda fn: _skipped) if condition else (lambda fn: fn)
def skipUnless(condition, reason): return skipIf(not condition, reason)
def _skipped(*args): pass
def expectedFailure(fn): return fn

def main(*args, **kw):
    names = __import__('__main__').__dict__
    for name, value in list(names.items()):
        if name.startswith('test_') and callable(value) and not isinstance(value, type): value()
        if not (isinstance(value, type) and issubclass(value, TestCase) and value is not TestCase): continue
        value.setUpClass()
        for test in sorted([n for n in dir(value) if n.startswith('test')]):
            case = value(test)
            try:
                case.setUp()
                try: getattr(case, test)()
                finally: case.tearDown()
            except SkipTest: pass
        value.tearDownClass()
""",
}

static var SOURCES := OWN.merged(Types.SOURCES)
