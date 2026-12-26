extends RefCounted
## Knihovna napsaná v Pythonu: třídy a typy (collections, dataclasses, enum, typing, abc, functools, contextlib, copy).
## Jména s podtržítkem, která se tu nikde nezakládají, dodává py_modules.gd.

const SOURCES := {
	"abc": r"""
def abstractmethod(fn):
    fn.__isabstractmethod__ = True
    return fn

class ABC(metaclass=ABCMeta):
    pass

""",
	"types": r"""
class SimpleNamespace:
    def __init__(self, /, **kw):
        self.__dict__.update(kw)
    def __repr__(self):
        return 'namespace(' + ', '.join([f'{k}={v!r}' for k, v in self.__dict__.items()]) + ')'
    def __eq__(self, other):
        return self.__dict__ == other.__dict__ if isinstance(other, SimpleNamespace) else NotImplemented

class MappingProxyType:
    def __init__(self, mapping):
        self._mapping = mapping
    def __getitem__(self, key): return self._mapping[key]
    def __iter__(self): return iter(self._mapping)
    def __len__(self): return len(self._mapping)
    def __contains__(self, key): return key in self._mapping
    def __repr__(self): return f'mappingproxy({self._mapping!r})'
    def get(self, key, default=None): return self._mapping.get(key, default)
    def keys(self): return self._mapping.keys()
    def values(self): return self._mapping.values()
    def items(self): return self._mapping.items()

def new_class(name, bases=(), kwds=None, exec_body=None):
    ns = {}
    if exec_body: exec_body(ns)
    return type(name, tuple(bases), ns)
""",
	"functools": r"""
_missing = object()
WRAPPER_ASSIGNMENTS = ('__module__', '__name__', '__qualname__', '__doc__', '__annotations__')

def reduce(function, iterable, initial=_missing, /):
    it = iter(iterable)
    if initial is _missing:
        initial = next(it, _missing)
        if initial is _missing:
            raise TypeError('reduce() of empty iterable with no initial value')
    for x in it:
        initial = function(initial, x)
    return initial

def update_wrapper(wrapper, wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=('__dict__',)):
    for name in assigned:
        value = getattr(wrapped, name, _missing)
        if value is not _missing:
            try: setattr(wrapper, name, value)
            except AttributeError: pass
    own = getattr(wrapped, '__dict__', None)
    if own and not isinstance(wrapped, type):
        for name, value in own.items(): setattr(wrapper, name, value)
    wrapper.__wrapped__ = wrapped
    return wrapper

def wraps(wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=('__dict__',)):
    return lambda wrapper: update_wrapper(wrapper, wrapped, assigned, updated)

def lru_cache(maxsize=128, typed=False):
    if callable(maxsize) and typed is False:
        return _cache(maxsize, 128, False)
    if maxsize is not None and not isinstance(maxsize, int):
        raise TypeError('Expected first argument to be an integer, a callable, or None')
    return lambda fn: _cache(fn, maxsize, typed)

def cache(fn, /):
    return _cache(fn, None, False)

def _cache(fn, maxsize, typed):
    from collections import namedtuple
    out = _cached(fn, maxsize, typed)
    info = namedtuple('CacheInfo', ['hits', 'misses', 'maxsize', 'currsize'])
    out.cache_info = lambda: info(*out._counts())
    out.cache_parameters = lambda: {'maxsize': maxsize, 'typed': typed}
    return update_wrapper(out, fn)

class cached_property:
    def __init__(self, func):
        self.func = func
        self.name = None
        self.__doc__ = func.__doc__
    def __set_name__(self, owner, name):
        self.name = name
    def __get__(self, instance, owner=None):
        if instance is None: return self
        value = self.func(instance)
        instance.__dict__[self.name] = value
        return value

class partialmethod:
    def __init__(self, func, /, *args, **keywords):
        self.func = func
        self.args = args
        self.keywords = keywords
    def __get__(self, obj, cls=None):
        return partial(self.func.__get__(obj, cls), *self.args, **self.keywords)

def cmp_to_key(mycmp):
    class K:
        __slots__ = ['obj']
        def __init__(self, obj): self.obj = obj
        def __lt__(self, other): return mycmp(self.obj, other.obj) < 0
        def __gt__(self, other): return mycmp(self.obj, other.obj) > 0
        def __eq__(self, other): return mycmp(self.obj, other.obj) == 0
        def __le__(self, other): return mycmp(self.obj, other.obj) <= 0
        def __ge__(self, other): return mycmp(self.obj, other.obj) >= 0
        __hash__ = None
    return K

def _swap(value):
    return value if value is NotImplemented else not value

def total_ordering(cls):
    own = {op for op in ('__lt__', '__le__', '__gt__', '__ge__') if getattr(cls, op) is not getattr(object, op)}
    if not own:
        raise ValueError('must define at least one ordering operation: < > <= >=')
    if '__lt__' in own:
        made = {'__gt__': lambda a, b: _swap(a < b) if a != b else False,
                '__le__': lambda a, b: a < b or a == b,
                '__ge__': lambda a, b: _swap(a < b)}
    elif '__le__' in own:
        made = {'__lt__': lambda a, b: a <= b and a != b,
                '__gt__': lambda a, b: _swap(a <= b),
                '__ge__': lambda a, b: not (a <= b) or a == b}
    elif '__gt__' in own:
        made = {'__lt__': lambda a, b: not (a > b) and a != b,
                '__ge__': lambda a, b: a > b or a == b,
                '__le__': lambda a, b: _swap(a > b)}
    else:
        made = {'__gt__': lambda a, b: a >= b and a != b,
                '__lt__': lambda a, b: _swap(a >= b),
                '__le__': lambda a, b: not (a >= b) or a == b}
    for name, fn in made.items():
        if name not in own:
            fn.__name__ = name
            setattr(cls, name, fn)
    return cls

def singledispatch(func):
    registry = {object: func}
    def dispatch(cls):
        for base in cls.__mro__:
            if base in registry: return registry[base]
        return func
    def register(cls, fn=None):
        if fn is None:
            if isinstance(cls, type): return lambda f: register(cls, f)
            fn = cls
            cls = next(iter(fn.__annotations__.values()))
            if isinstance(cls, str):
                cls = {t.__name__: t for t in (int, float, str, bool, list, dict, tuple, set, frozenset, object)}.get(cls) or fn.__globals__[cls]
        registry[cls] = fn
        return fn
    def wrapper(*args, **kw):
        if not args: raise TypeError(f'{func.__name__} requires at least 1 positional argument')
        return dispatch(args[0].__class__)(*args, **kw)
    wrapper.register = register
    wrapper.dispatch = dispatch
    wrapper.registry = registry
    return update_wrapper(wrapper, func)
""",
	"contextlib": r"""
from abc import ABC
from functools import wraps

class AbstractContextManager(ABC):
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_value, traceback): return None

class ContextDecorator:
    def _recreate_cm(self): return self
    def __call__(self, func):
        @wraps(func)
        def inner(*args, **kw):
            with self._recreate_cm():
                return func(*args, **kw)
        return inner

class _GeneratorContextManager(ContextDecorator):
    def __init__(self, func, args, kwds):
        self.gen = func(*args, **kwds)
        self.func, self.args, self.kwds = func, args, kwds
    def _recreate_cm(self):
        return self.__class__(self.func, self.args, self.kwds)
    def __enter__(self):
        try:
            return next(self.gen)
        except StopIteration:
            raise RuntimeError("generator didn't yield") from None
    def __exit__(self, typ, value, traceback):
        if typ is None:
            try:
                next(self.gen)
            except StopIteration:
                return False
            raise RuntimeError("generator didn't stop")
        try:
            self.gen.throw(value)
        except StopIteration as exc:
            return exc is not value
        except RuntimeError as exc:
            if exc is value: return False
            if isinstance(value, StopIteration) and exc.__cause__ is value: return False
            raise
        except BaseException as exc:
            if exc is not value: raise
            return False
        raise RuntimeError("generator didn't stop after throw()")

def contextmanager(func):
    @wraps(func)
    def helper(*args, **kwds):
        return _GeneratorContextManager(func, args, kwds)
    return helper

class closing:
    def __init__(self, thing): self.thing = thing
    def __enter__(self): return self.thing
    def __exit__(self, *exc): self.thing.close()

class suppress:
    def __init__(self, *exceptions): self._exceptions = exceptions
    def __enter__(self): pass
    def __exit__(self, exctype, excinst, exctb):
        return exctype is not None and issubclass(exctype, self._exceptions)

class nullcontext:
    def __init__(self, enter_result=None): self.enter_result = enter_result
    def __enter__(self): return self.enter_result
    def __exit__(self, *exc): pass

class redirect_stdout:
    def __init__(self, target): self._target = target
    def __enter__(self):
        import sys
        self._old = sys.stdout
        sys.stdout = self._target
        return self._target
    def __exit__(self, *exc):
        import sys
        sys.stdout = self._old
""",
	"copy": r"""
class Error(Exception): pass
_atoms = {int, str, float, bool, type(None), type, type(len), type(lambda: 0), type(...), type(NotImplemented), range}

def copy(x):
    cls = type(x)
    if cls in _atoms or issubclass(cls, type): return x
    if cls is list or cls is dict or cls is set: return x.copy()
    if cls is tuple or cls is frozenset: return x
    own = getattr(cls, '__copy__', None)
    if own is not None: return own(x)
    if not hasattr(x, '__dict__'): return x
    y = _put(cls, _parts(x))
    y.__dict__.update(x.__dict__)
    return y

def deepcopy(x, memo=None):
    cls = type(x)
    if cls in _atoms or issubclass(cls, type): return x
    if memo is None: memo = {}
    key = id(x)
    if key in memo: return memo[key]
    if cls is list:
        y = memo[key] = []
        y.extend([a if type(a) in _atoms else deepcopy(a, memo) for a in x])
        return y
    if cls is dict:
        y = memo[key] = {}
        for k, v in x.items():
            y[deepcopy(k, memo)] = v if type(v) in _atoms else deepcopy(v, memo)
        return y
    if cls is tuple:
        y = tuple([a if type(a) in _atoms else deepcopy(a, memo) for a in x])
        for a, b in zip(x, y):
            if a is not b: return y
        return x
    if cls is set or cls is frozenset:
        return cls([deepcopy(a, memo) for a in x])
    own = getattr(cls, '__deepcopy__', None)
    if own is not None:
        y = memo[key] = own(x, memo)
        return y
    if not hasattr(x, '__dict__'): return x
    parts = _parts(x)
    y = memo[key] = _put(cls, deepcopy(parts, memo) if parts is not None else None)
    for name, value in x.__dict__.items():
        y.__dict__[name] = value if type(value) in _atoms else deepcopy(value, memo)
    return y
""",
	"collections": r"""
from operator import itemgetter as _itemgetter

class deque:
    def __init__(self, iterable=(), maxlen=None):
        if maxlen is not None and maxlen < 0: raise ValueError('maxlen must be non-negative')
        self.maxlen = maxlen
        self._items = items = []
        if maxlen is None:
            items.extend(iterable)
            self.append = items.append
            self.extend = items.extend
        else:
            self.extend(iterable)
    def append(self, x):
        self._items.append(x)
        if len(self._items) > self.maxlen: self._items.pop(0)
    def appendleft(self, x):
        self._items.insert(0, x)
        if self.maxlen is not None and len(self._items) > self.maxlen: self._items.pop()
    def extend(self, iterable):
        for x in list(iterable): self.append(x)
    def extendleft(self, iterable):
        for x in list(iterable): self.appendleft(x)
    def pop(self):
        if not self._items: raise IndexError('pop from an empty deque')
        return self._items.pop()
    def popleft(self):
        if not self._items: raise IndexError('pop from an empty deque')
        return self._items.pop(0)
    def rotate(self, n=1):
        items = self._items
        if items:
            n = -n % len(items)
            items[:] = items[n:] + items[:n]
    def clear(self): self._items.clear()
    def copy(self): return self.__class__(self._items, self.maxlen)
    __copy__ = copy
    def count(self, x): return self._items.count(x)
    def index(self, x, *where):
        try: return self._items.index(x, *where)
        except ValueError: raise ValueError(f'{x!r} is not in deque') from None
    def insert(self, i, x):
        if self.maxlen is not None and len(self._items) >= self.maxlen: raise IndexError('deque already at its maximum size')
        self._items.insert(i, x)
    def remove(self, x):
        try: self._items.remove(x)
        except ValueError: raise ValueError('deque.remove(x): x not in deque') from None
    def reverse(self): self._items.reverse()
    def __len__(self): return len(self._items)
    def __iter__(self):
        size = len(self._items)
        for x in self._items:
            yield x
            if len(self._items) != size: raise RuntimeError('deque mutated during iteration')
    def __reversed__(self): return reversed(self._items)
    def __contains__(self, x): return x in self._items
    def __getitem__(self, i):
        if isinstance(i, slice): raise TypeError("sequence index must be integer, not 'slice'")
        try: return self._items[i]
        except IndexError: raise IndexError('deque index out of range') from None
    def __setitem__(self, i, x):
        try: self._items[i] = x
        except IndexError: raise IndexError('deque index out of range') from None
    def __delitem__(self, i): del self._items[i]
    def __eq__(self, other): return self._items == other._items if isinstance(other, deque) else NotImplemented
    def __lt__(self, other): return self._items < other._items if isinstance(other, deque) else NotImplemented
    __hash__ = None
    def __add__(self, other): return self.__class__(self._items + list(other), self.maxlen)
    def __iadd__(self, other):
        self.extend(other)
        return self
    def __mul__(self, n): return self.__class__(self._items * n, self.maxlen)
    def __deepcopy__(self, memo):
        from copy import deepcopy
        return self.__class__(deepcopy(self._items, memo), self.maxlen)
    def __repr__(self):
        return f'deque({self._items!r})' if self.maxlen is None else f'deque({self._items!r}, maxlen={self.maxlen})'

class defaultdict(dict):
    def __init__(self, default_factory=None, /, *args, **kw):
        if default_factory is not None and not callable(default_factory):
            raise TypeError('first argument must be callable or None')
        dict.__init__(self, *args, **kw)
        self.default_factory = default_factory
    def __missing__(self, key):
        if self.default_factory is None: raise KeyError(key)
        value = self.default_factory()
        dict.__setitem__(self, key, value)
        return value
    def copy(self): return self.__class__(self.default_factory, self)
    __copy__ = copy
    def __or__(self, other):
        out = self.copy()
        out.update(other)
        return out
    def __repr__(self): return f'defaultdict({self.default_factory!r}, {dict.__repr__(self)})'

class OrderedDict(dict):
    def move_to_end(self, key, last=True):
        value = dict.pop(self, key)
        if last:
            dict.__setitem__(self, key, value)
        else:
            rest = list(dict.items(self))
            dict.clear(self)
            dict.__setitem__(self, key, value)
            dict.update(self, rest)
    def popitem(self, last=True):
        if not self: raise KeyError('dictionary is empty')
        key = next(reversed(self) if last else iter(self))
        return key, dict.pop(self, key)
    def copy(self): return self.__class__(self)
    __copy__ = copy
    def __eq__(self, other):
        if isinstance(other, OrderedDict): return dict.__eq__(self, other) and list(self) == list(other)
        return dict.__eq__(self, other)
    __hash__ = None
    def __repr__(self):
        return f'{self.__class__.__name__}({dict.__repr__(self)})' if self else self.__class__.__name__ + '()'

class Counter(dict):
    def __init__(self, iterable=None, /, **kw):
        dict.__init__(self)
        self.update(iterable, **kw)
    def __missing__(self, key): return 0
    def update(self, iterable=None, /, **kw):
        if iterable is not None:
            if hasattr(iterable, 'keys'):
                for key in iterable.keys(): dict.__setitem__(self, key, dict.get(self, key, 0) + iterable[key])
            else: _count(self, iterable)
        if kw: self.update(kw)
    def subtract(self, iterable=None, /, **kw):
        if iterable is not None:
            if hasattr(iterable, 'items'):
                for key, n in iterable.items(): self[key] = self[key] - n
            else:
                for key in iterable: self[key] = self[key] - 1
        if kw: self.subtract(kw)
    def most_common(self, n=None):
        rows = sorted(self.items(), key=_itemgetter(1), reverse=True)
        return rows if n is None else rows[:max(n, 0)]
    def elements(self):
        for key, n in self.items():
            for _ in range(n): yield key
    def total(self): return sum(self.values())
    def copy(self): return self.__class__(self)
    __copy__ = copy
    def __add__(self, other): return self._merge(other, lambda a, b: a + b)
    def __sub__(self, other): return self._merge(other, lambda a, b: a - b)
    def __or__(self, other): return self._merge(other, max)
    def __and__(self, other): return self._merge(other, min)
    def _merge(self, other, fn):
        if not isinstance(other, Counter): return NotImplemented
        out = Counter()
        for key in [*self, *[k for k in other if k not in self]]:
            n = fn(self[key], other[key])
            if n > 0: out[key] = n
        return out
    def __pos__(self): return self + Counter()
    def __neg__(self): return Counter() - self
    def __iadd__(self, other): return self + other
    def __isub__(self, other): return self - other
    def __eq__(self, other):
        if not isinstance(other, Counter): return dict.__eq__(self, other)
        return all([self[k] == other[k] for k in [*self, *other]])
    __hash__ = None
    def __le__(self, other): return all([self[k] <= other[k] for k in [*self, *other]])
    def __ge__(self, other): return other <= self
    def __delitem__(self, key):
        if key in self: dict.__delitem__(self, key)
    def __repr__(self):
        if not self: return self.__class__.__name__ + '()'
        try: rows = self.most_common()
        except TypeError: rows = self.items()
        return self.__class__.__name__ + '({' + ', '.join([f'{k!r}: {v!r}' for k, v in rows]) + '})'

class ChainMap:
    def __init__(self, *maps): self.maps = list(maps) or [{}]
    def __getitem__(self, key):
        for m in self.maps:
            if key in m: return m[key]
        raise KeyError(key)
    def get(self, key, default=None): return self[key] if key in self else default
    def __contains__(self, key): return any([key in m for m in self.maps])
    def _merged(self):
        out = {}
        for m in reversed(self.maps): out.update(m)
        return out
    def __iter__(self): return iter(self._merged())
    def __len__(self): return len(self._merged())
    def keys(self): return self._merged().keys()
    def values(self): return [self[k] for k in self]
    def items(self): return [(k, self[k]) for k in self]
    def __setitem__(self, key, value): self.maps[0][key] = value
    def __delitem__(self, key): del self.maps[0][key]
    def new_child(self, m=None, **kw): return self.__class__({**(m or {}), **kw}, *self.maps)
    @property
    def parents(self): return self.__class__(*self.maps[1:])
    def __repr__(self): return f"ChainMap({', '.join([repr(m) for m in self.maps])})"

class UserDict:
    def __init__(self, dict=None, /, **kw):
        self.data = {}
        if dict is not None: self.update(dict)
        if kw: self.update(kw)
    def __len__(self): return len(self.data)
    def __getitem__(self, key):
        if key in self.data: return self.data[key]
        if hasattr(self.__class__, '__missing__'): return self.__class__.__missing__(self, key)
        raise KeyError(key)
    def __setitem__(self, key, item): self.data[key] = item
    def __delitem__(self, key): del self.data[key]
    def __iter__(self): return iter(self.data)
    def __contains__(self, key): return key in self.data
    def __repr__(self): return repr(self.data)
    def __eq__(self, other): return self.data == (other.data if isinstance(other, UserDict) else other)
    def get(self, key, default=None): return self[key] if key in self else default
    def keys(self): return self.data.keys()
    def values(self): return self.data.values()
    def items(self): return self.data.items()
    def update(self, other=(), /, **kw):
        for key, value in dict(other, **kw).items(): self[key] = value
    def pop(self, key, *default): return self.data.pop(key, *default)
    def setdefault(self, key, default=None):
        if key not in self: self[key] = default
        return self[key]
    def clear(self): self.data.clear()
    def copy(self): return self.__class__(self.data)

class UserList:
    def __init__(self, initlist=None): self.data = list(initlist) if initlist is not None else []
    def __len__(self): return len(self.data)
    def __getitem__(self, i): return self.__class__(self.data[i]) if isinstance(i, slice) else self.data[i]
    def __setitem__(self, i, x): self.data[i] = x
    def __delitem__(self, i): del self.data[i]
    def __contains__(self, x): return x in self.data
    def __repr__(self): return repr(self.data)
    def __eq__(self, other): return self.data == (other.data if isinstance(other, UserList) else other)
    def __add__(self, other): return self.__class__(self.data + list(other))
    def append(self, x): self.data.append(x)
    def insert(self, i, x): self.data.insert(i, x)
    def pop(self, i=-1): return self.data.pop(i)
    def remove(self, x): self.data.remove(x)
    def clear(self): self.data.clear()
    def index(self, x, *where): return self.data.index(x, *where)
    def count(self, x): return self.data.count(x)
    def reverse(self): self.data.reverse()
    def sort(self, /, **kw): self.data.sort(**kw)
    def extend(self, other): self.data.extend(other)

class UserString:
    def __init__(self, seq): self.data = str(seq)
    def __str__(self): return self.data
    def __repr__(self): return repr(self.data)
    def __len__(self): return len(self.data)
    def __getitem__(self, i): return self.__class__(self.data[i])
    def __eq__(self, other): return self.data == str(other)
    def __hash__(self): return hash(self.data)

def namedtuple(typename, field_names, *, rename=False, defaults=None, module=None):
    return _declare(_namedtuple, typename, field_names, rename, defaults, module)

def _namedtuple(typename, field_names, rename, defaults, module):
    if isinstance(field_names, str): field_names = field_names.replace(',', ' ').split()
    fields = [str(f) for f in field_names]
    seen = set()
    for i, name in enumerate(fields):
        bad = not name.isidentifier() or name in _keywords or name.startswith('_') or name in seen
        if bad and rename: fields[i] = name = f'_{i}'
        elif name in _keywords: raise ValueError(f'Type names and field names cannot be a keyword: {name!r}')
        elif not name.isidentifier(): raise ValueError(f'Type names and field names must be valid identifiers: {name!r}')
        elif name.startswith('_'): raise ValueError(f'Field names cannot start with an underscore: {name!r}')
        elif name in seen: raise ValueError(f'Encountered duplicate field name: {name!r}')
        seen.add(name)
    defaults = tuple(defaults or ())
    if len(defaults) > len(fields): raise TypeError('Got more default values than field names')
    line = ', '.join(fields)
    first = len(fields) - len(defaults)
    params = ', '.join([f if i < first else f'{f}=_d[{i - first}]' for i, f in enumerate(fields)])
    make = _define(f'def __new__(_cls, {params}):\n    return _new(_cls, ({line}{"," if fields else ""}))\n', {'_new': tuple.__new__, '_d': defaults}, '__new__')
    make.__qualname__ = typename + '.__new__'
    ns = {'__slots__': (), '_fields': tuple(fields), '_field_defaults': dict(zip(fields[first:], defaults)), '__new__': make,
          '__match_args__': tuple(fields), '__doc__': f'{typename}({line})', '__repr__': _nt_repr, '_asdict': _nt_asdict,
          '_replace': _nt_replace, '_make': classmethod(_nt_make), '__getnewargs__': lambda self: tuple(self)}
    for i, name in enumerate(fields): ns[name] = property(_itemgetter(i))
    if module is not None: ns['__module__'] = module
    else: ns['__module__'] = '__main__'
    return type(typename, (tuple,), ns)

def _nt_repr(self):
    return self.__class__.__name__ + '(' + ', '.join([f'{f}={v!r}' for f, v in zip(self._fields, self)]) + ')'
def _nt_asdict(self): return dict(zip(self._fields, self))
def _nt_make(cls, iterable):
    values = tuple(iterable)
    if len(values) != len(cls._fields): raise TypeError(f'Expected {len(cls._fields)} arguments, got {len(values)}')
    return tuple.__new__(cls, values)
def _nt_replace(self, /, **kw):
    out = self._make([kw.pop(f, v) for f, v in zip(self._fields, self)])
    if kw: raise ValueError(f'Got unexpected field names: {list(kw)!r}')
    return out
""",
	"collections.abc": r"""
from abc import ABC, ABCMeta, abstractmethod

class _Meta(ABCMeta):
    def __instancecheck__(cls, x): return cls.__subclasscheck__(type(x))
    def __subclasscheck__(cls, other):
        if cls in other.__mro__: return True
        if '_needs' in cls.__dict__:
            return all([getattr(other, name, None) is not None for name in cls._needs])
        return issubclass(other, cls.__dict__.get('_known', ()))

class Hashable(metaclass=_Meta): _needs = ('__hash__',)
class Iterable(metaclass=_Meta):
    _needs = ('__iter__',)
    @abstractmethod
    def __iter__(self): yield from ()
class Iterator(Iterable):
    _needs = ('__next__', '__iter__')
    @abstractmethod
    def __next__(self): raise StopIteration
    def __iter__(self): return self
class Generator(Iterator): _needs = ('send', 'throw', '__next__')
class Reversible(Iterable): _needs = ('__reversed__', '__iter__')
class Sized(metaclass=_Meta):
    _needs = ('__len__',)
    @abstractmethod
    def __len__(self): return 0
class Container(metaclass=_Meta):
    _needs = ('__contains__',)
    @abstractmethod
    def __contains__(self, x): return False
class Callable(metaclass=_Meta):
    @abstractmethod
    def __call__(self, *args, **kw): pass
    _needs = ('__call__',)
class Collection(Sized, Iterable, Container): _needs = ('__len__', '__iter__', '__contains__')

class Sequence(Reversible, Collection):
    _known = (list, tuple, str, range)
    @abstractmethod
    def __getitem__(self, index): raise IndexError
    def __iter__(self):
        for i in range(len(self)): yield self[i]
    def __contains__(self, value): return any([v is value or v == value for v in self])
    def __reversed__(self):
        for i in reversed(range(len(self))): yield self[i]
    def index(self, value, start=0, stop=None):
        for i in range(start, len(self) if stop is None else stop):
            if self[i] == value: return i
        raise ValueError
    def count(self, value): return sum([1 for v in self if v is value or v == value])

class MutableSequence(Sequence):
    _known = (list,)
    @abstractmethod
    def __setitem__(self, index, value): raise IndexError
    @abstractmethod
    def __delitem__(self, index): raise IndexError
    @abstractmethod
    def insert(self, index, value): raise IndexError
    def append(self, value): self.insert(len(self), value)
    def extend(self, values):
        for v in list(values): self.append(v)
    def pop(self, index=-1):
        v = self[index]
        del self[index]
        return v
    def remove(self, value): del self[self.index(value)]
    def clear(self):
        while len(self): self.pop()
    def reverse(self):
        rows = list(self)[::-1]
        for i, v in enumerate(rows): self[i] = v
    def __iadd__(self, values):
        self.extend(values)
        return self

class Set(Collection):
    _known = (set, frozenset, type({}.keys()), type({}.items()))
    @classmethod
    def _from_iterable(cls, it): return cls(it)
    def __le__(self, other): return len(self) <= len(other) and all([x in other for x in self])
    def __lt__(self, other): return len(self) < len(other) and self <= other
    def __ge__(self, other): return len(self) >= len(other) and all([x in self for x in other])
    def __gt__(self, other): return len(self) > len(other) and self >= other
    def __eq__(self, other): return isinstance(other, Set) and len(self) == len(other) and self <= other
    __hash__ = None
    def __and__(self, other): return self._from_iterable([x for x in other if x in self])
    def __or__(self, other): return self._from_iterable([*self, *other])
    def __sub__(self, other): return self._from_iterable([x for x in self if x not in other])
    def __xor__(self, other): return (self - other) | (other - self)
    def isdisjoint(self, other): return not any([x in self for x in other])

class MutableSet(Set):
    _known = (set,)
    @abstractmethod
    def add(self, value): raise NotImplementedError
    @abstractmethod
    def discard(self, value): raise NotImplementedError
    def remove(self, value):
        if value not in self: raise KeyError(value)
        self.discard(value)
    def pop(self):
        for value in self:
            self.discard(value)
            return value
        raise KeyError
    def clear(self):
        while len(self): self.pop()

class Mapping(Collection):
    _known = (dict,)
    @abstractmethod
    def __getitem__(self, key): raise KeyError
    def get(self, key, default=None):
        try: return self[key]
        except KeyError: return default
    def __contains__(self, key):
        try: self[key]
        except KeyError: return False
        return True
    def keys(self): return list(self)
    def values(self): return [self[k] for k in self]
    def items(self): return [(k, self[k]) for k in self]
    def __eq__(self, other): return dict(self.items()) == dict(other.items()) if isinstance(other, Mapping) else NotImplemented
    __hash__ = None

class MutableMapping(Mapping):
    _known = (dict,)
    _missing = object()
    @abstractmethod
    def __setitem__(self, key, value): raise KeyError
    @abstractmethod
    def __delitem__(self, key): raise KeyError
    def pop(self, key, default=_missing):
        try: value = self[key]
        except KeyError:
            if default is MutableMapping._missing: raise
            return default
        del self[key]
        return value
    def popitem(self):
        for key in self:
            value = self[key]
            del self[key]
            return key, value
        raise KeyError
    def clear(self):
        while len(self): self.popitem()
    def update(self, other=(), /, **kw):
        for key, value in dict(other, **kw).items(): self[key] = value
    def setdefault(self, key, default=None):
        try: return self[key]
        except KeyError: self[key] = default
        return default

class KeysView(Set): _known = (type({}.keys()),)
class ItemsView(Set): _known = (type({}.items()),)
class ValuesView(Collection): _known = (type({}.values()),)
class Awaitable(metaclass=_Meta): _needs = ('__await__',)
class Coroutine(Awaitable): _needs = ('send', 'throw', '__await__')
""",
	"enum": r"""
from types import FunctionType

class auto:
    def __init__(self, value=None): self.value = value

def _plain(value):
    return not (isinstance(value, (FunctionType, property, classmethod, staticmethod)) or hasattr(value, '__get__'))

class EnumMeta(type):
    def __new__(meta, name, bases, ns, **kw):
        if not any([isinstance(b, EnumMeta) for b in bases]):
            cls = super().__new__(meta, name, bases, ns)
            type.__setattr__(cls, '_member_map_', {})
            return cls
        for b in bases:
            if isinstance(b, EnumMeta) and b._member_map_:
                raise TypeError(f"<enum '{name}'> cannot extend {b!r}")
        return _declare(EnumMeta._build, meta, name, bases, ns)
    def _build(meta, name, bases, ns):
        ns = dict(ns)
        values = {k: v for k, v in ns.items() if not k.startswith('_') and _plain(v)} if ns['__module__'] != 'enum' else {}
        for k in values: del ns[k]
        cls = type.__new__(meta, name, bases, ns)
        members = {}
        type.__setattr__(cls, '_member_map_', members)
        data = next((b for b in cls.__mro__ if b in (int, str, float, tuple)), None)
        last = []
        make = cls.__new__ if isinstance(cls.__new__, FunctionType) else None
        init = cls.__init__ if isinstance(cls.__init__, FunctionType) else None
        for key, value in values.items():
            if isinstance(value, auto):
                value = cls._generate_next_value_(key, 1, len(last), list(last)) if value.value is None else value.value
            elif isinstance(value, tuple) and any([isinstance(v, auto) for v in value]):
                value = tuple([cls._generate_next_value_(key, 1, len(last), list(last)) if isinstance(v, auto) else v for v in value])
            args = value if isinstance(value, tuple) else (value,)
            if make is not None: member = make(cls, *args)
            elif data is not None: member = data.__new__(cls, *(args if data is not tuple else (args,)))
            else: member = object.__new__(cls)
            own = member.__dict__
            if '_value_' not in own:
                own['_value_'] = data(*args) if data is not None and data is not tuple and isinstance(value, tuple) else value
            own['_name_'] = key
            if init is not None: init(member, *args)
            value = own['_value_']
            last.append(value)
            same = next((m for m in members.values() if m._value_ == value and type(m._value_) == type(value)), None)
            if same is not None: member = same
            members[key] = member
            type.__setattr__(cls, key, member)
        return cls
    def __call__(cls, value, names=None, **kw):
        if not cls._member_map_:
            if names is None: raise TypeError(f'{cls!r} has no members')
            if isinstance(names, str): names = names.replace(',', ' ').split()
            rows = names.items() if hasattr(names, 'items') else [n if isinstance(n, tuple) else (n, auto()) for n in names]
            return cls.__class__(value, (cls,), dict(rows))
        return cls._find(value)
    def _find(cls, value):
        if isinstance(value, cls): return value
        for member in cls._member_map_.values():
            if member._value_ == value: return member
        found = cls._missing_(value)
        if isinstance(found, cls): return found
        raise ValueError(f'{value!r} is not a valid {cls.__qualname__}')
    def __getitem__(cls, name): return cls._member_map_[name]
    def __iter__(cls): return iter([m for n, m in cls._member_map_.items() if m._name_ == n])
    def __reversed__(cls): return reversed(list(cls))
    def __len__(cls): return len(list(cls))
    def __bool__(cls): return True
    def __contains__(cls, value):
        return isinstance(value, cls) or any([m._value_ == value for m in cls._member_map_.values()])
    @property
    def __members__(cls): return dict(cls._member_map_)
    def __setattr__(cls, name, value):
        if name in cls._member_map_: raise AttributeError(f'cannot reassign member {name!r}')
        super().__setattr__(name, value)
    def __delattr__(cls, name):
        if name in cls._member_map_: raise AttributeError(f'{cls.__name__!r} cannot delete member {name!r}.')
        super().__delattr__(name)
    def __repr__(cls): return f"<{'flag' if issubclass(cls, Flag) else 'enum'} {cls.__name__!r}>" if cls.__name__ != 'Flag' else "<flag 'Flag'>"
EnumType = EnumMeta

class Enum(metaclass=EnumMeta):
    @property
    def name(self): return self._name_
    @property
    def value(self): return self._value_
    @staticmethod
    def _generate_next_value_(name, start, count, last_values):
        if not last_values: return start
        try: return max(last_values) + 1
        except TypeError: pass
        for value in reversed(last_values):
            try: return value + 1
            except TypeError: pass
        return start
    @classmethod
    def _missing_(cls, value): return None
    def __repr__(self): return f'<{self.__class__.__name__}.{self._name_}: {self._value_!r}>'
    def __str__(self): return f'{self.__class__.__name__}.{self._name_}'
    def __format__(self, spec): return str.__format__(str(self), spec)
    def __dir__(self): return ['name', 'value']
    def __copy__(self): return self
    def __deepcopy__(self, memo): return self

class IntEnum(int, Enum):
    def __str__(self): return int.__repr__(self._value_)
    def __format__(self, spec): return format(self._value_, spec)

class StrEnum(str, Enum):
    @staticmethod
    def _generate_next_value_(name, start, count, last_values): return name.lower()
    def __str__(self): return self._value_
    def __format__(self, spec): return format(self._value_, spec)

class Flag(Enum):
    @staticmethod
    def _generate_next_value_(name, start, count, last_values):
        return 2 ** max(last_values).bit_length() if last_values else 1
    @classmethod
    def _missing_(cls, value):
        every = 0
        for m in cls._member_map_.values(): every |= m._value_
        if not isinstance(value, int): return None
        if value < 0: value = every & value
        if value & ~every: return None
        out = int.__new__(cls, value) if issubclass(cls, int) else object.__new__(cls)
        names = [m._name_ for m in cls if m._value_ and m._value_ & value == m._value_ and m._value_ & (m._value_ - 1) == 0]
        out.__dict__.update(_value_=value, _name_='|'.join(names) if names else None)
        return out
    def _join(self, other, value):
        return self.__class__(value) if isinstance(other, self.__class__) or isinstance(self, int) and isinstance(other, int) else NotImplemented
    def __or__(self, other): return self._join(other, self._value_ | getattr(other, '_value_', other)) if isinstance(other, (Flag, int)) else NotImplemented
    def __and__(self, other): return self._join(other, self._value_ & getattr(other, '_value_', other)) if isinstance(other, (Flag, int)) else NotImplemented
    def __xor__(self, other): return self._join(other, self._value_ ^ getattr(other, '_value_', other)) if isinstance(other, (Flag, int)) else NotImplemented
    __ror__ = __or__
    __rand__ = __and__
    __rxor__ = __xor__
    def __invert__(self): return self.__class__(~self._value_)
    def __bool__(self): return bool(self._value_)
    def __eq__(self, other): return self is other or (isinstance(other, self.__class__) or isinstance(self, int)) and self._value_ == getattr(other, '_value_', other)
    def __hash__(self): return hash(self._value_)
    def __contains__(self, other): return other._value_ & self._value_ == other._value_
    def __iter__(self): return iter([m for m in self.__class__ if m._value_ and m._value_ & self._value_ == m._value_ and m._value_ & (m._value_ - 1) == 0])
    def __len__(self): return self._value_.bit_count()
    def __repr__(self):
        return f'<{self.__class__.__name__}.{self._name_}: {self._value_!r}>' if self._name_ else f'<{self.__class__.__name__}: {self._value_!r}>'
    def __str__(self):
        return f'{self.__class__.__name__}.{self._name_}' if self._name_ else f'{self.__class__.__name__}({self._value_!r})'

class IntFlag(int, Flag):
    def __str__(self): return int.__repr__(self._value_)
    def __format__(self, spec): return format(self._value_, spec)

def unique(enumeration):
    twins = [(n, m._name_) for n, m in enumeration.__members__.items() if n != m._name_]
    if twins:
        raise ValueError(f"duplicate values found in {enumeration!r}: {', '.join([f'{a} -> {b}' for a, b in twins])}")
    return enumeration
""",
	"dataclasses": r"""
class FrozenInstanceError(AttributeError): pass
class _Missing:
    def __repr__(self): return '<dataclasses._MISSING_TYPE object>'
MISSING = _Missing()
class KW_ONLY: pass
class InitVar:
    def __init__(self, type): self.type = type
    def __class_getitem__(cls, type): return InitVar(type)

class Field:
    def __init__(self, default, default_factory, init, repr, hash, compare, metadata, kw_only):
        self.name = None
        self.type = None
        self.default = default
        self.default_factory = default_factory
        self.init = init
        self.repr = repr
        self.hash = hash
        self.compare = compare
        self.metadata = metadata or {}
        self.kw_only = kw_only
        self._kind = 'field'
    def __repr__(self):
        return f'Field(name={self.name!r},type={self.type!r},default={self.default!r},default_factory={self.default_factory!r},init={self.init!r},repr={self.repr!r},hash={self.hash!r},compare={self.compare!r},metadata={self.metadata!r},kw_only={self.kw_only!r})'

def field(*, default=MISSING, default_factory=MISSING, init=True, repr=True, hash=None, compare=True, metadata=None, kw_only=MISSING):
    if default is not MISSING and default_factory is not MISSING:
        raise ValueError('cannot specify both default and default_factory')
    return Field(default, default_factory, init, repr, hash, compare, metadata, kw_only)

def dataclass(cls=None, /, *, init=True, repr=True, eq=True, order=False, unsafe_hash=False, frozen=False,
              match_args=True, kw_only=False, slots=False, weakref_slot=False):
    def wrap(cls): return _declare(_process, cls, init, repr, eq, order, unsafe_hash, frozen, match_args, kw_only)
    return wrap if cls is None else wrap(cls)

def _kind(type):
    text = type if isinstance(type, str) else getattr(type, '_name', '')
    if isinstance(type, InitVar) or type is InitVar or text.startswith(('InitVar', 'dataclasses.InitVar')): return 'initvar'
    if text.startswith(('ClassVar', 'typing.ClassVar')) or 'ClassVar' in str(getattr(type, '__origin__', '')): return 'classvar'
    return 'kwonly' if type is KW_ONLY or text in ('KW_ONLY', 'dataclasses.KW_ONLY') else 'field'

_running = set()

def _process(cls, init, repr, eq, order, unsafe_hash, frozen, match_args, kw_only):
    fields = {}
    frozen_parent = plain_parent = False
    for base in cls.__mro__[-1:0:-1]:
        if '__dataclass_fields__' in base.__dict__:
            fields.update(base.__dataclass_fields__)
            if base.__dataclass_params__['frozen']: frozen_parent = True
            else: plain_parent = True
    if plain_parent and frozen: raise TypeError('cannot inherit frozen dataclass from a non-frozen one')
    if frozen_parent and not frozen: raise TypeError('cannot inherit non-frozen dataclass from a frozen one')
    own = cls.__dict__
    for name, type in own.get('__annotations__', {}).items():
        kind = _kind(type)
        if kind == 'kwonly':
            kw_only = True
            continue
        default = own.get(name, MISSING)
        f = default if isinstance(default, Field) else field(default=default)
        f.name, f.type, f._kind = name, type, kind
        if f.kw_only is MISSING: f.kw_only = kw_only
        if kind != 'classvar' and f.default is not MISSING and f.default.__class__.__hash__ is None:
            raise ValueError(f'mutable default {f.default.__class__} for field {name} is not allowed: use default_factory')
        if isinstance(default, Field):
            if f.default is MISSING: delattr(cls, name)
            else: setattr(cls, name, f.default)
        fields[name] = f
    for name, value in own.items():
        if isinstance(value, Field) and name not in own.get('__annotations__', {}):
            raise TypeError(f'{name!r} is a field but has no type annotation')
    cls.__dataclass_fields__ = fields
    cls.__dataclass_params__ = {'init': init, 'repr': repr, 'eq': eq, 'order': order, 'unsafe_hash': unsafe_hash, 'frozen': frozen}
    known = {'MISSING': MISSING, '_set': object.__setattr__, '_running': _running, '_fields': fields, 'FrozenInstanceError': FrozenInstanceError, '_cls': cls}
    def add(name, text, force=False):
        if name in own and not force: return False
        fn = _define(text, known, name)
        fn.__qualname__ = f'{cls.__qualname__}.{name}'
        fn.__module__ = cls.__module__
        setattr(cls, name, fn)
        return True
    real = [f for f in fields.values() if f._kind == 'field']
    if init and '__init__' not in own:
        params, named, body, after, seen = [], [], [], [], None
        for f in fields.values():
            if f._kind == 'classvar': continue
            n = f.name
            text = n
            if f.default is not MISSING: text = f'{n}=_fields[{n!r}].default'
            elif f.default_factory is not MISSING: text = f'{n}=MISSING'
            value = n
            if f.default_factory is not MISSING:
                value = f'_fields[{n!r}].default_factory()'
                if f.init: value += f' if {n} is MISSING else {n}'
            if f.init:
                if f.kw_only: named.append(text)
                else:
                    if '=' in text: seen = n
                    elif seen is not None: raise TypeError(f'non-default argument {n!r} follows default argument')
                    params.append(text)
            if f._kind == 'initvar': after.append(n)
            elif f.init or f.default_factory is not MISSING:
                body.append(f'_set(self, {n!r}, {value})' if frozen else f'self.{n} = {value}')
        if hasattr(cls, '__post_init__'): body.append(f"self.__post_init__({', '.join(after)})")
        if named: params += ['*', *named]
        add('__init__', f"def __init__({', '.join(['self', *params])}):\n    " + ('\n    '.join(body) or 'pass') + '\n')
    if repr:
        inside = ', '.join([f'{f.name}={{self.{f.name}!r}}' for f in real if f.repr])
        add('__repr__', "def __repr__(self):\n    if id(self) in _running: return '...'\n    _running.add(id(self))\n    try: return f'{self.__class__.__qualname__}(" + inside + ")'\n    finally: _running.discard(id(self))\n")
    mine = '(' + ''.join([f'self.{f.name}, ' for f in real if f.compare]) + ')'
    other = mine.replace('self.', 'other.')
    if eq: add('__eq__', f'def __eq__(self, other):\n    return {mine} == {other} if other.__class__ is self.__class__ else NotImplemented\n')
    if order:
        if not eq: raise ValueError('eq must be true if order is true')
        for name, op in (('__lt__', '<'), ('__le__', '<='), ('__gt__', '>'), ('__ge__', '>=')):
            if not add(name, f'def {name}(self, other):\n    return {mine} {op} {other} if other.__class__ is self.__class__ else NotImplemented\n'):
                raise TypeError(f'Cannot overwrite attribute {name} in class {cls.__name__}. Consider using functools.total_ordering')
    if frozen:
        for name, args, what in (('__setattr__', 'self, name, value', 'assign to'), ('__delattr__', 'self, name', 'delete')):
            rest = args.replace('self, ', '')
            if not add(name, f"def {name}({args}):\n    if type(self) is _cls or name in _fields: raise FrozenInstanceError(f'cannot {what} field {{name!r}}')\n    super(_cls, self).{name}({rest})\n"):
                raise TypeError(f'Cannot overwrite attribute {name} in class {cls.__name__}')
    own_hash = own.get('__hash__', MISSING)
    if unsafe_hash or eq and frozen and (own_hash is MISSING or own_hash is None and '__eq__' in own):
        if own_hash is MISSING or own_hash is None:
            keys = '(' + ''.join([f'self.{f.name}, ' for f in real if (f.compare if f.hash is None else f.hash)]) + ')'
            add('__hash__', f'def __hash__(self):\n    return hash({keys})\n', True)
    elif eq and own_hash is MISSING: cls.__hash__ = None
    if match_args and '__match_args__' not in own:
        cls.__match_args__ = tuple([f.name for f in fields.values() if f.init and not f.kw_only and f._kind != 'classvar'])
    if cls.__doc__ is None: cls.__doc__ = cls.__name__
    return cls

def fields(class_or_instance):
    found = getattr(class_or_instance, '__dataclass_fields__', None)
    if found is None: raise TypeError('must be called with a dataclass type or instance')
    return tuple([f for f in found.values() if f._kind == 'field'])

def is_dataclass(obj):
    return hasattr(obj if isinstance(obj, type) else type(obj), '__dataclass_fields__')

def _check(obj, name):
    if isinstance(obj, type) or not is_dataclass(obj): raise TypeError(f'{name}() should be called on dataclass instances')

def asdict(obj, *, dict_factory=dict):
    _check(obj, 'asdict')
    return _inner(obj, dict_factory, True)

def astuple(obj, *, tuple_factory=tuple):
    _check(obj, 'astuple')
    return _inner(obj, tuple_factory, False)

def _inner(obj, factory, named):
    cls = type(obj)
    if cls in (int, str, float, bool, type(None)): return obj
    if hasattr(cls, '__dataclass_fields__'):
        rows = [(f.name, _inner(getattr(obj, f.name), factory, named)) for f in fields(obj)]
        return factory(rows) if named else factory([v for _, v in rows])
    if isinstance(obj, tuple) and hasattr(obj, '_fields'): return cls(*[_inner(v, factory, named) for v in obj])
    if isinstance(obj, (list, tuple)): return cls([_inner(v, factory, named) for v in obj])
    if isinstance(obj, dict): return cls([(_inner(k, factory, named), _inner(v, factory, named)) for k, v in obj.items()])
    from copy import deepcopy
    return deepcopy(obj)

def replace(obj, /, **changes):
    _check(obj, 'replace')
    for f in obj.__dataclass_fields__.values():
        if f._kind == 'classvar': continue
        if not f.init:
            if f.name in changes: raise ValueError(f'field {f.name} is declared with init=False, it cannot be specified with replace()')
        elif f.name not in changes: changes[f.name] = getattr(obj, f.name)
    return obj.__class__(**changes)

def make_dataclass(cls_name, fields, *, bases=(), namespace=None, **kw):
    ns = dict(namespace or {})
    notes = {}
    for item in fields:
        if isinstance(item, str): item = (item, 'typing.Any')
        notes[item[0]] = item[1]
        if len(item) == 3: ns[item[0]] = item[2]
    ns['__annotations__'] = notes
    return dataclass(type(cls_name, tuple(bases), ns), **kw)
""",
	"typing": r"""
from abc import ABCMeta
from types import GenericAlias as _GenericAlias

TYPE_CHECKING = False

def _show(x):
    if x is ...: return '...'
    if x is None or x is type(None): return 'None'
    if isinstance(x, type): return x.__qualname__ if x.__module__ == 'builtins' else f'{x.__module__}.{x.__qualname__}'
    if isinstance(x, list): return '[' + ', '.join([_show(a) for a in x]) + ']'
    return repr(x)

class _Form:
    def __init__(self, name, origin=None):
        self._name = name
        self._of = origin
        self.__args__ = ()
    @property
    def __origin__(self):
        # Třídy z collections se načtou, až když je program opravdu potřebuje.
        if type(self._of) is str:
            module, name = self._of.split(':')
            self._of = getattr(__import__(module, None, None, [name]), name)
        return self._of
    def __getitem__(self, args):
        args = args if isinstance(args, tuple) else (args,)
        if self._name == 'Optional': return Union[args[0], None]
        if self._name == 'Union':
            flat = []
            for a in args:
                a = type(None) if a is None else a
                for one in (a.__args__ if isinstance(a, _Form) and a._name == 'Union' else (a,)):
                    if one not in flat: flat.append(one)
            if len(flat) == 1: return flat[0]
            args = tuple(flat)
        out = _Form(self._name, self._of if self._of is not None else self)
        out.__args__ = args
        return out
    def __call__(self, *args, **kw):
        if not callable(self.__origin__): raise TypeError(f'Cannot instantiate {self!r}')
        return self.__origin__(*args, **kw)
    def __instancecheck__(self, x):
        if self._name == 'Union': return isinstance(x, tuple(self.__args__))
        if self.__args__: raise TypeError('Subscripted generics cannot be used with class and instance checks')
        if self.__origin__ is None: raise TypeError(f'{self!r} cannot be used with isinstance()')
        return isinstance(x, self.__origin__)
    def __mro_entries__(self, bases): return (self.__origin__,) if isinstance(self.__origin__, type) else ()
    def __or__(self, other): return Union[self, other]
    def __ror__(self, other): return Union[other, self]
    def __eq__(self, other): return isinstance(other, _Form) and self._name == other._name and self.__args__ == other.__args__
    def __hash__(self): return hash((self._name, self.__args__))
    def __repr__(self):
        name = 'typing.' + self._name
        if not self.__args__: return name
        args = self.__args__
        if self._name == 'Union' and len(args) == 2 and type(None) in args:
            return f'typing.Optional[{_show(args[0] if args[1] is type(None) else args[1])}]'
        return f"{name}[{', '.join([_show(a) for a in args])}]"

for _name in ('Any', 'Union', 'Optional', 'Literal', 'Final', 'ClassVar', 'NoReturn', 'Never', 'Self', 'Annotated', 'TypeAlias', 'LiteralString', 'Concatenate', 'TypeGuard', 'Required', 'NotRequired', 'Unpack'):
    globals()[_name] = _Form(_name)
for _name, _origin in {'List': list, 'Dict': dict, 'Tuple': tuple, 'Set': set, 'FrozenSet': frozenset, 'Type': type, 'Text': str,
        'Deque': 'collections:deque', 'DefaultDict': 'collections:defaultdict', 'OrderedDict': 'collections:OrderedDict', 'Counter': 'collections:Counter', 'ChainMap': 'collections:ChainMap'}.items():
    globals()[_name] = _Form(_name, _origin)
for _name in ('Callable', 'Iterable', 'Iterator', 'Generator', 'Sequence', 'MutableSequence', 'Mapping', 'MutableMapping', 'MutableSet', 'Collection', 'Container', 'Sized', 'Hashable', 'Reversible', 'KeysView', 'ValuesView', 'ItemsView'):
    globals()[_name] = _Form(_name, 'collections.abc:' + _name)
AbstractSet = _Form('AbstractSet', 'collections.abc:Set')
Text = str

class TypeVar:
    def __init__(self, name, *constraints, bound=None, covariant=False, contravariant=False, infer_variance=False):
        self.__name__ = name
        self.__constraints__ = constraints
        self.__bound__ = bound
    def __or__(self, other): return Union[self, other]
    def __ror__(self, other): return Union[other, self]
    def __repr__(self): return '~' + self.__name__
class ParamSpec(TypeVar): pass
class TypeVarTuple(TypeVar): pass

class Generic:
    def __class_getitem__(cls, args):
        return _GenericAlias(cls, args if isinstance(args, tuple) else (args,))

_hidden = {'__abstractmethods__', '__annotations__', '__dict__', '__doc__', '__init__', '__module__', '__orig_bases__', '__slots__', '_is_runtime', '_is_protocol', '__class_getitem__', '__new__', '__hash__', '__eq__', '__type_params__'}
class _ProtocolMeta(ABCMeta):
    def __new__(meta, name, bases, ns, **kw):
        cls = super().__new__(meta, name, bases, ns, **kw)
        cls._is_protocol = any([b.__name__ in ('Protocol', 'Generic') for b in bases]) or not bases
        return cls
    def __call__(cls, *args, **kw):
        if cls._is_protocol: raise TypeError('Protocols cannot be instantiated')
        return super().__call__(*args, **kw)
    def __instancecheck__(cls, x):
        if cls in type(x).__mro__: return True
        if not cls._is_protocol: return False
        if not getattr(cls, '_is_runtime', False):
            raise TypeError('Instance and class checks can only be used with @runtime_checkable protocols')
        names = set()
        for base in cls.__mro__:
            if getattr(base, '_is_protocol', False) and base.__name__ != 'Protocol':
                names |= set(base.__dict__) | set(base.__dict__.get('__annotations__', {}))
        return all([hasattr(x, n) for n in names - _hidden])
class Protocol(metaclass=_ProtocolMeta):
    def __class_getitem__(cls, args):
        return _GenericAlias(cls, args if isinstance(args, tuple) else (args,))

def runtime_checkable(cls):
    cls._is_runtime = True
    return cls

class _NamedTupleMeta(type):
    def __new__(meta, name, bases, ns):
        if not bases: return super().__new__(meta, name, bases, ns)
        notes = ns.get('__annotations__', {})
        defaults = []
        for field in notes:
            if field in ns: defaults.append(ns[field])
            elif defaults: raise TypeError(f'Non-default namedtuple field {field} cannot follow default field{"s" if len(defaults) > 1 else ""} {", ".join([f for f in notes if f in ns])}')
        from collections import namedtuple
        out = namedtuple(name, list(notes), defaults=defaults, module=ns['__module__'])
        for key, value in ns.items():
            if key not in notes and key not in ('__module__', '__qualname__', '__classcell__') and value is not None: setattr(out, key, value)
        out.__annotations__ = notes
        out.__qualname__ = ns.get('__qualname__', name)
        return out
    def __call__(cls, typename, fields=()):
        from collections import namedtuple
        out = namedtuple(typename, [f for f, _ in fields])
        out.__annotations__ = dict(fields)
        return out
class NamedTuple(metaclass=_NamedTupleMeta): pass

class _TypedDictMeta(type):
    def __new__(meta, name, bases, ns, total=True):
        out = super().__new__(meta, name, (), {k: v for k, v in ns.items()})
        notes = {}
        for base in bases: notes.update(getattr(base, '__annotations__', {}))
        notes.update(ns.get('__annotations__', {}))
        out.__annotations__ = notes
        out.__total__ = total
        return out
    def __call__(cls, *args, **kw): return dict(*args, **kw)
    def __instancecheck__(cls, x): raise TypeError('TypedDict does not support instance and class checks')
class TypedDict(metaclass=_TypedDictMeta): pass

class NewType:
    def __init__(self, name, tp):
        self.__name__ = name
        self.__supertype__ = tp
    def __call__(self, x): return x
    def __repr__(self): return f'__main__.{self.__name__}'

def cast(typ, val): return val
def overload(func): return func
def final(f): return f
def override(f): return f
def no_type_check(f): return f
def assert_type(val, typ): return val
def assert_never(arg): raise AssertionError(f'Expected code to be unreachable, but got: {arg!r}')
def reveal_type(obj): return obj
def get_origin(tp): return getattr(tp, '__origin__', None)
def get_args(tp): return getattr(tp, '__args__', ())
def get_type_hints(obj, **kw):
    out = {}
    for base in reversed(obj.__mro__) if isinstance(obj, type) else [obj]: out.update(getattr(base, '__annotations__', {}))
    return out
class SupportsInt(Protocol, metaclass=_ProtocolMeta):
    _is_runtime = True
    def __int__(self): pass
class SupportsFloat(Protocol, metaclass=_ProtocolMeta):
    _is_runtime = True
    def __float__(self): pass
""",
}
