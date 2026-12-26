"""Spusť py -3.12 expected.py. Spouští jen zde zapsané ukázky, nikdy vstup ze hry."""
import io
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from contextlib import redirect_stdout

cases = []


def case(source):
    source = textwrap.dedent(source).strip()
    out = io.StringIO()
    with redirect_stdout(out):
        exec(compile(source, "main.py", "exec"), {"__name__": "__main__"})
    cases.append({"source": source, "output": out.getvalue()})


def expressions(lines, setup=""):
    for expr in lines.strip().splitlines():
        case(setup + "\nprint(" + expr.strip() + ")")


assert sys.version_info >= (3, 12)
expressions(r"""
2 ** 3 ** 2, -2 ** 2, 2 ** -3
-17 // 5, -17 % 5, 17 // -5, 17 % -5
1_024 + 0xff + 0b110 + 0o67
1e3, .25, 4.0, 7/2
1 << 10, -5 >> 1, 21 & 7, 5 | 2, ~1, 8 ^ 3
True + 2, False == 0, bool(None)
3 < 4 <= 5, 1 < 0 < 1/0
None is None, 3 not in [1, 2], 0 or 7, 8 and 2
'a' if False else 'b' if True else 'c'
('a',), tuple(), list('abc')
'abcdef'[::-2], 'abc'[-6:8:2], [1,2,3][-1]
(1,2,3,4)[1::2]
[2,3] * 2 + [4], 3 * ('a',)
list(range(7, -2, -2)), len(range(0,20,3))
list(reversed('abc')), tuple(reversed([1,2]))
min([], default=42), max('aa','b',key=len)
sum([1,2,3], 10), abs(-5), pow(3,3), divmod(-7,3)
round(2.5), round(3.5), round(-2.5), round(1.125,2)
ord('ž'), chr(65), int('ff',16), float('1e2')
hex(255), bin(10), oct(18)
sorted(['bc','a','ab','d'], key=len, reverse=True)
list(enumerate('abc', start=5))
list(zip('ab',[1,2,3]))
list(map(str,range(4)))
list(map(lambda x,y: x+y, [1,2],[4,5]))
list(filter(lambda x:x%2,range(6)))
all([]), any([]), any([0,2]), all([1,None])
type(1).__name__, type([]) is list, isinstance(True,int)
issubclass(bool,int), isinstance(1,(str,int)), callable(len)
callable(5), hash(42), len(frozenset([1,2,2]))
repr("it's"), repr([True,None,'a'])
r'C:\abc', 'a\tb', '\u017e', '\x61'
'první' 'druhý'
'one TWO'.capitalize(), 'test'.upper(), 'ABC'.lower()
'hello world'.title(), 'Abc'.swapcase(), 'ABC'.casefold()
'  a  b c '.split(), 'a:b:c'.rsplit(':',1)
'a\nb\n'.splitlines(), 'a\r\nb'.splitlines(True)
'ababa'.replace('a','xy',2)
'abc'.find('b'), 'abca'.rfind('a'), 'aaaa'.count('aa')
'abc'.startswith(('d','a')), 'abc'.endswith('c')
'a,b,c'.partition(','), 'ax'.rpartition(',')
'  abc  '.strip(), '!!ok!!'.strip('!'), '  z '.lstrip()
'test.py'.removesuffix('.py'), 'xyz'.removeprefix('x')
'x'.center(5,'-'), 'a'.ljust(3), 'x'.rjust(3), '-7'.zfill(4)
'34'.isdigit(), 'abc'.isalpha(), '3a'.isalnum(), ' '.isspace()
'ab'.islower(), 'ABC'.isupper(), 'abc'.isascii(), 'id_2'.isidentifier()
'-'.join(map(str,range(3)))
'{} {n:05d}'.format('X', n=7)
'{1} {0!r}'.format('a','b')
'%s %03d %.2f' % ('id',4,1.25)
format(7,'04d'), format(123456,',')
f"{3.1251:.2f} {42:05d} {12345:,}"
f"{'abc':>8} {{ok}}"
{x:x*x for x in range(4)}
[x*x for x in range(6) if x%2==0]
[(i,j) for i in range(3) for j in range(i)]
sorted({i%3 for i in range(5)})
sum(x*x for x in range(5))
dict(a=2,b=3), dict([('a',1)])
sorted({1,2} | {2,3}), sorted({1,2} & {2,3})
sorted({1,2} ^ {2,3}), sorted({1,2} - {2,3})
{1} < {1,2}, {1,2}.issuperset({1}), {1}.isdisjoint({2})
sorted({1,2}.union([3])), sorted({1,2}.intersection([2]))
(1,2,1).count(1), ('x','y').index('y')
""")
expressions("""
f"{x=} {x!r}"
f"{x:>8} {x:^5}"
""","x='ok'")
for program in r'''
x = 2; y = 3; x,y = y,x; print(x,y)
---
a,*b,c = range(5)
print(a,b,c)
---
x=[1,2]; x += [3]; x[1] **= 3; print(x)
---
a=[0,1,2,3]; a[1:3]=[7]; del a[0]; print(a)
---
x=[1,2,3]; y=x; y.append(4); print(x,id(x)==id(y))
---
x=[1,2]; x.extend([3,4]); x.insert(1,7); x.remove(3); print(x.pop(), x)
---
x=[3,1,2]; x.sort(reverse=True); print(x); x.reverse(); print(x.copy())
---
x=[]; x.append(x); print(x)
---
s={1,2}; s.add(3); s.discard(1); s.update([4,5]); print(sorted(s))
---
d={'a':1}; d['a']+=2; d.setdefault('b',[]).append(7); print(d.get('c',0), d)
---
d=dict.fromkeys('ab', 1); d.update(c=2); print(list(d.keys()), list(d.values()), d.pop('c'))
---
d={'a':1,'b':2}
for k,v in d.items(): print(k,v)
---
print([0,*range(3)],{**{'x':1}, 'y':2})
---
x="""a
b"""
print(x)
---
x = (1 +
     2)
y = 3 + \
    4
print(x,y)
---
if (n:=len('abc'))>2: print(n)
---
x=0
while x<3:
    x+=1
    if x==2: continue
    print(x)
else: print('ok')
---
for i in range(3):
    if i==1: break
else: print('never')
print(i)
---
for i in []: pass
else: print('empty')
---
def f(a:int,b=2,*args,c=3,**kw) -> int:
    """doc"""
    print(a,b,args,c,kw)
f(1,4,5,c=6,name='x')
print(f.__doc__)
---
def f(x,y=4): return x+y
print(f(y=2,x=3), f(*[2],**{'y':3}))
---
def f(x, /, *, y=1): return x-y
print(f(4,y=2))
---
def make(n):
    def inc():
        nonlocal n
        n+=1
        return n
    return inc
g=make(3)
print(g(),g())
---
x=1
def change():
    global x
    x+=3
change()
print(x)
---
def twice(fn):
    def inner(x): return fn(fn(x))
    return inner
@twice
def inc(x): return x+1
print(inc(2))
---
def fact(n):
    if n==0: return 1
    return n*fact(n-1)
print(fact(6))
---
def gen():
    yield 1
    yield from [2,3]
g=gen()
print(next(g),list(g),next(g,'end'))
---
def numbers():
    x=0
    while True:
        yield x
        x+=1
g=numbers()
print(next(g),next(g))
---
g=(x*2 for x in [1,2,3])
print(next(g),list(g))
---
it=iter([1]); print(next(it),next(it,'end'))
---
if __name__=="__main__": print("main")
---
class A:
    n=3
    def __init__(self,x): self.x=x
    def total(self): return self.n+self.x
class B(A):
    def total(self): return super().total()+1
b=B(4)
print(b.total(),isinstance(b,A),issubclass(B,A))
---
class A:
    @property
    def x(self): return self._x
    @x.setter
    def x(self,value): self._x=value+1
a=A()
a.x=4
print(a.x)
---
class A:
    n=3
    @classmethod
    def get(cls): return cls.n
    @staticmethod
    def add(a,b): return a+b
print(A.get(),A.add(2,3))
---
class V:
    def __init__(self,n): self.n=n
    def __repr__(self): return f'V({self.n})'
    def __str__(self): return str(self.n)
    def __add__(self,o): return V(self.n+o.n)
    def __eq__(self,o): return self.n==o.n
    def __lt__(self,o): return self.n<o.n
    def __hash__(self): return self.n
print(V(2)+V(3),sorted([V(3),V(1)]),V(2)==V(2),hash(V(5)))
---
class Bag:
    def __init__(self): self.a=[1,2]
    def __len__(self): return len(self.a)
    def __iter__(self): return iter(self.a)
    def __getitem__(self,i): return self.a[i]
    def __setitem__(self,i,v): self.a[i]=v
    def __contains__(self,x): return x in self.a
b=Bag()
b[1]+=3
print(len(b),b[1],list(b),1 in b)
---
class It:
    i=0
    def __iter__(self): return self
    def __next__(self):
        if self.i>=3: raise StopIteration
        self.i+=1
        return self.i
print(list(It()))
---
class Twice:
    def __call__(self,n): return n*2
t=Twice()
setattr(t,'x',9)
print(t(3),getattr(t,'x'),hasattr(t,'other'),callable(t))
---
class C:
    def __enter__(self): return 42
    def __exit__(self,typ,value,tb): print('exit')
with C() as a, C() as b: print(a+b)
---
from dataclasses import dataclass,field
@dataclass
class A:
    x:int
    items:list=field(default_factory=list)
a=A(1)
a.items.append(4)
print(a,A(1),a==A(1))
---
from dataclasses import dataclass
@dataclass(order=True,frozen=True)
class P:
    x:int
    y:int=2
print(sorted([P(2),P(1)]),P(1)==P(1))
try: P(1).x=4
except AttributeError: print('frozen')
---
from enum import Enum,auto
class Color(Enum):
    RED=auto()
    BLUE=auto()
print([(c.name,c.value) for c in Color],Color(1)==Color.RED)
---
from abc import ABC, abstractmethod
class A(ABC):
    @abstractmethod
    def f(self): pass
class B(A):
    def f(self): return 3
try: A()
except TypeError: print(B().f())
---
class Bad(ValueError): pass
try:
    raise Bad("bad")
except (LookupError,ValueError) as e:
    print(str(e),type(e).__name__)
finally: print('end')
---
try:
    try: raise ValueError('x')
    except ValueError as e: raise RuntimeError('y') from e
except RuntimeError as err: print(err, err.__cause__)
---
try: print(1)
except Exception: pass
else: print(2)
finally: print(3)
---
try: assert False,'x'
except AssertionError as e: print(e)
---
try: print({}['key'])
except LookupError: print('caught')
---
def f():
    try: return 7
    finally: print(1)
print(f())
---
for x in [1,2,3,4]:
    match x:
        case 1|2: print('small')
        case n if n>3: print(n)
        case _: print('other')
---
match [1,2,3]:
    case [a,*rest]: print(a,rest)
---
match {'x':2,'y':3}:
    case {'x':n,**rest}: print(n,rest)
---
from dataclasses import dataclass
@dataclass
class P:
    x:int
    y:int
match P(3,4):
    case P(x,y=4): print(x)
---
import random
random.seed(123)
a=random.random()
random.seed(123)
print(a==random.random(),0<=a<1,1<=random.randint(1,5)<=5)
---
from collections import Counter
c=Counter('banana')
print(c['a'],c['z'],c.most_common(2),c.total())
---
from collections import defaultdict
d=defaultdict(list)
d['a'].append(1)
print(dict(d))
---
from collections import deque
d=deque([1,2,3]); d.appendleft(4); d.rotate(1)
print(d.popleft(),list(d))
---
from collections import namedtuple
Point=namedtuple('Point','x y')
p=Point(2,4)
print(p,p.x,p.y)
---
from collections import OrderedDict
d=OrderedDict([('b',1),('a',2)])
print(list(d.items()))
---
from functools import reduce,partial
def add(x,y): return x+y
print(reduce(add,range(4)),partial(add,3)(4))
---
from functools import lru_cache
@lru_cache(maxsize=None)
def fib(n): return n if n<2 else fib(n-1)+fib(n-2)
print(fib(12))
---
from functools import cmp_to_key
print(sorted([1,3,2],key=cmp_to_key(lambda a,b:b-a)))
---
from copy import copy,deepcopy
x=[[1]]
a=copy(x)
b=deepcopy(x)
x[0].append(2)
print(a,b)
---
from typing import Optional, List
def f(x: List[int]) -> Optional[int]: return x[0] if x else None
print(f([]),f([1]))
---
import sys
print(type(sys.argv) is list)
try: sys.exit(2)
except SystemExit as e: print(e)
---
import csv
rows=csv.reader(['a,b','1,"a,b"'])
print(list(rows))
---
import csv
print(list(csv.DictReader(['id,name','1,Ada'])))
---
import re
m=re.search(r'(\w+)-(\d+)','abc-12')
print(m.group(1),m.groups(),m.span())
---
import unittest
class T(unittest.TestCase):
    def test_value(self):
        self.assertEqual(4,2+2)
        with self.assertRaises(ValueError): int('bad')
T().test_value()
print('ok')
'''.strip().split('\n---\n'):
    case(program)

expressions("""
math.sqrt(16), math.ceil(1.2), math.floor(-1.2)
math.factorial(6), math.gcd(12,18), math.lcm(3,5)
math.prod(range(1,5)), math.isclose(0.1+0.2,0.3)
math.hypot(3,4), math.comb(5,2)
""","import math")
expressions("""
list(islice(count(1,2),4))
list(islice(cycle('ab'),5))
list(repeat('x',3))
list(chain([1,2],[3,4]))
list(accumulate([1,2,3]))
list(product('ab',repeat=2))
list(combinations('abc',2))
list(permutations('abc',2))
list(pairwise(range(4)))
list(zip_longest('a','xyz',fillvalue='?'))
list(takewhile(lambda x:x<3,range(6)))
list(dropwhile(lambda x:x<3,range(6)))
[(k,list(g)) for k,g in groupby('aabbc')]
list(batched(range(5),2))
""","from itertools import *")
expressions("""
re.findall(r'\\d+', '1 a 22')
re.fullmatch(r'[A-Z]+','ABC') is not None
re.match(r'\\w+', 'hello!').group()
[m.start() for m in re.finditer('ab','abab')]
re.sub(r'\\s+', '-', 'a b c')
re.split(r'[,;]', 'a,b;c')
""","import re")
expressions(r"""
json.dumps({'c':'č','a':[1,True,None]},sort_keys=True)
json.dumps({'x':'ž','s':[1,2]},indent=2,ensure_ascii=False)
json.loads('{"x":[1,2,true,null]}')
""","import json")
expressions("""
mean([1,2,3]),median([1,5,3]),mode('aab')
mean([1,2]),median([2,4]),stdev([1,2,3])
""","from statistics import mean,median,mode,stdev")
case("from datetime import date\nprint(date(2024,2,29).isoformat())")
case("import string\nprint(string.ascii_lowercase,string.digits)")
case("import os.path as path\nprint(path.join('foo','bar').replace(chr(92),'/'))")
expressions("""
0.1+0.2, 1/3, 1e-5, 1e16
round(2.675,2), round(250,-2),round(-350,-2)
f'{2.5:.0f} {3.5:.0f} {2.675:.2f}'
-9223372036854775808, -9223372036854775807 // 3
""")
case("""
    def rows():
        try:
            yield 1
            raise ValueError('bad')
        except ValueError as e:
            yield str(e)
        finally:
            yield 2
    print(list(rows()))
""")
case("""
    class C:
        def __enter__(self): return self
        def __exit__(self, tp, err, tb):
            print('end')
            return True
    def rows():
        with C():
            yield 1
            raise ValueError()
    g = rows()
    print(next(g))
    print(next(g, 'done'))
""")
case("""
    a = [1]; b = a; a *= 2
    d = {'a':2}; e = d; d |= {'b':3}
    s = {1,2}; t = s; s ^= {2,3}
    print(b,e,sorted(t))
""")
case("""
    values = [n for s in ['a','xyz','cd'] if (n:=len(s))>1]
    print(values,n)
""")
case("""
    from collections import namedtuple
    Pair=namedtuple('Pair', ['a','b'])
    x,y=Pair(2,3)
    print(x,y,Pair(4,5)[0])
""")
case("""
    def make(x):
        def middle():
            def inner():
                nonlocal x
                x+=1
                return x
            return inner
        return middle()
    f=make(3)
    print(f(),f())
""")


def programs():
    """Delší programy v programs.txt: jádro jazyka a opravené rozdíly proti Pythonu. Každý běží sám v prázdné složce."""
    text = Path(__file__).with_name("programs.txt").read_text(encoding="utf-8")
    for part in text.split("#### ")[1:]:
        name, source = part.split("\n", 1)
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "main.py").write_text(source, encoding="utf-8", newline="\n")
            run = subprocess.run([sys.executable, "-X", "utf8", "main.py"], cwd=folder, input="", capture_output=True, encoding="utf-8")
        assert run.returncode == 0, name + "\n" + run.stderr
        cases.append({"source": source.strip(), "output": run.stdout})


programs()
Path(__file__).with_name("cases.json").write_text(
    json.dumps(cases, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
)
print(len(cases))
