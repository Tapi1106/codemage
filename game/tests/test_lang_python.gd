extends GutTest
## Referenční výpisy počítá Python 3.12 v tests/lang/python/expected.py.

const Runtime = preload("res://scripts/systems/python_runtime.gd")


func test_programs_match_python_312():
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/python/cases.json"))
	assert_gte(cases.size(), 150)
	var rt = Runtime.new()
	for i in cases.size():
		var sample = cases[i]
		var label = "%d %s" % [i, sample.source.left(100)]
		var result = rt.compile(sample.source)
		assert_true(result.ok, label + str(result.diagnostics))
		if result.ok:
			var run = rt.run("", [], {"max_steps": 200000})
			assert_true(run.ok, label + str(run.errors))
			if run.ok:
				assert_eq(run.output, sample.output, label)


func test_modules():
	var rt = Runtime.new()
	var code = CompilerBackend.join_files(
		{
			"main.py": "import sklad as s\nfrom sklad import Zbozi\nif __name__ == '__main__': print(s.__name__, Zbozi().cena)",
			"sklad.py": "print('import')\nclass Zbozi:\n    cena = 4"
		}
	)
	assert_true(rt.compile(code).ok)
	assert_eq(rt.run("main", []).output, "import\nsklad 4\n")
	code = CompilerBackend.join_files({"main.py": "import chyba\nchyba.f()", "chyba.py": "def f():\n    return 1/0"})
	assert_true(rt.compile(code).ok)
	var run = rt.run("", [])
	assert_eq(run.errors[0].file, "chyba.py")
	assert_eq(run.errors[0].line, 2)
	var bad = rt.compile(CompilerBackend.join_files({"main.py": "import chyba", "chyba.py": "if True\n    pass"}))
	assert_false(bad.ok)
	assert_eq(bad.diagnostics[0].file, "chyba.py")


func test_files():
	var rt = Runtime.new()
	var source = """import os
from pathlib import Path
import csv
with open('in') as src, open('out','w') as dst:
    print(src.readline().strip())
    for line in src: dst.write(line)
with open('out','a') as f: f.write(input())
print(f.closed, os.path.exists('out'))
p=Path('out')
print(p.exists(),p.read_text())
p.write_text('done')
with open('tab','w') as f:
    w=csv.writer(f)
    w.writerow(['a,b',2])
    w=csv.DictWriter(f, fieldnames=['n'])
    w.writeheader()
    w.writerow({'n':7})
try: open('res://project.godot')
except FileNotFoundError: print('missing')"""
	var input = {"in": "A\nB\n"}
	assert_true(rt.compile(source).ok)
	var run = rt.run("main", [], {"files": input, "input": "C"})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.output, "A\nTrue True\nTrue B\nC\nmissing\n")
	assert_eq(run.files, {"in": "A\nB\n", "out": "done", "tab": '"a,b",2\r\nn\r\n7\r\n'})
	assert_eq(input, {"in": "A\nB\n"})
	assert_false(rt.run("", []).ok)


func test_unittest_main():
	var rt = Runtime.new()
	var code = """import unittest
class T(unittest.TestCase):
    def setUp(self): self.x=1
    def test_x(self): self.assertEqual(self.x, 1)
def test_y(): assert 1==1
unittest.main()"""
	assert_true(rt.compile(code).ok)
	var run = rt.run("", [])
	assert_true(run.ok, str(run.errors))
	assert_true(rt.compile(code.replace("1==1", "1==2")).ok)
	assert_eq(rt.run("", []).exception, "AssertionError")
