extends "res://scripts/systems/lang/c_stdio.gd"
## Funkce z math.h a ctype.h. Metoda c_jméno je funkce jazyka C, varianty pro float (sqrtf) doplní překlad.

const LN2 := 0.6931471805599453
const LN10 := 2.302585092994046
var actions := 0                  ## kolik akcí hra zatím provedla
var frames := 0                   ## vnořená volání GDScriptu v tomhle vlákně, viz c_execution.gd


## Výsledek, který vyšel z konečných čísel, musí být konečný.
func _finite(v: float, x: float, y := 0.0) -> float:
	if is_finite(v) or not is_finite(x) or not is_finite(y):
		return v
	fail("Funkce nemá pro tuto hodnotu výsledek.","The function has no result for this value.","Zkontroluj argument.","Check the argument.")
	return 0.0


func c_sqrt(x: float) -> float:
	if x < 0:
		fail("Odmocnina ze záporného čísla neexistuje.","A negative number has no square root.","Zkontroluj argument.","Check the argument.")
		return 0.0
	return sqrt(x)


func c_cbrt(x: float) -> float:
	if x == 0 or not is_finite(x):
		return x
	var r := signf(x)*pow(absf(x),1.0/3.0)
	return r-(r*r*r-x)/(3.0*r*r)


func c_exp(x: float) -> float:
	return _finite(exp(x),x)


func c_exp2(x: float) -> float:
	return _finite(pow(2.0,x),x)


func c_log(x: float) -> float:
	return _finite(log(x),x)


## Dvojkový a desítkový logaritmus přesně u celých mocnin.
func _log_to(x: float, base: float, natural: float) -> float:
	var v := _finite(log(x)/natural,x)
	if is_finite(v) and absf(v) < 300 and pow(base,roundf(v)) == x:
		return roundf(v)
	return v


func c_log2(x: float) -> float:
	return _log_to(x,2.0,LN2)


func c_log10(x: float) -> float:
	return _log_to(x,10.0,LN10)


func c_sin(x: float) -> float:
	return sin(x)


func c_cos(x: float) -> float:
	return cos(x)


func c_tan(x: float) -> float:
	return tan(x)


func c_asin(x: float) -> float:
	return asin(x) if absf(x) <= 1.0 else _finite(NAN,x)


func c_acos(x: float) -> float:
	return acos(x) if absf(x) <= 1.0 else _finite(NAN,x)


func c_atan(x: float) -> float:
	return atan(x)


func c_atan2(y: float, x: float) -> float:
	return atan2(y,x)


func c_sinh(x: float) -> float:
	return _finite(sinh(x),x)


func c_cosh(x: float) -> float:
	return _finite(cosh(x),x)


func c_tanh(x: float) -> float:
	return tanh(x)


func c_fabs(x: float) -> float:
	return absf(x)


func c_floor(x: float) -> float:
	return floorf(x)


func c_ceil(x: float) -> float:
	return ceilf(x)


func c_round(x: float) -> float:
	return roundf(x)


func c_trunc(x: float) -> float:
	return ceilf(x) if x < 0 else floorf(x)


## Půlky k sudému číslu.
func c_rint(x: float) -> float:
	var low := floorf(x)
	if x-low == 0.5:
		return low if fmod(low,2.0) == 0.0 else low+1.0
	return roundf(x)


func c_nearbyint(x: float) -> float:
	return c_rint(x)


func c_lround(x: float) -> int:
	return convert_to(roundf(x),LONG)


func c_llround(x: float) -> int:
	return c_lround(x)


func c_lrint(x: float) -> int:
	return convert_to(c_rint(x),LONG)


func c_pow(x: float, y: float) -> float:
	return _finite(pow(x,y),x,y)


func c_fmod(x: float, y: float) -> float:
	return _finite(fmod(x,y),x,y)


func c_remainder(x: float, y: float) -> float:
	return _finite(x-c_rint(x/y)*y,x,y)


func c_hypot(x: float, y: float) -> float:
	var v := sqrt(x*x+y*y)
	if is_inf(v) and is_finite(x) and is_finite(y):
		var most := maxf(absf(x),absf(y))
		v = most*sqrt(x/most*(x/most)+y/most*(y/most))
	return _finite(v,x,y)


func c_fmin(x: float, y: float) -> float:
	return y if is_nan(x) else (x if is_nan(y) else minf(x,y))


func c_fmax(x: float, y: float) -> float:
	return y if is_nan(x) else (x if is_nan(y) else maxf(x,y))


func c_fdim(x: float, y: float) -> float:
	return maxf(x-y,0.0)


func c_copysign(x: float, y: float) -> float:
	return -absf(x) if c_signbit(y) else absf(x)


func c_ldexp(x: float, n: int) -> float:
	n = clampi(n,-2200,2200)
	@warning_ignore("integer_division")
	var half := n/2               # samotné 2 na n by mohlo přetéct, i když výsledek ne
	return _finite(x*pow(2.0,half)*pow(2.0,n-half),x)


func c_modf(x: float, p: int) -> float:
	write(p,DOUBLE,c_trunc(x))
	return x-c_trunc(x)


func c_frexp(x: float, p: int) -> float:
	var n := 0
	var v := x
	if x != 0 and is_finite(x):
		while absf(v) >= 1.0:
			v /= 2.0
			n += 1
		while absf(v) < 0.5:
			v *= 2.0
			n -= 1
	write(p,INT,n)
	return v


func c_isnan(x: float) -> int:
	return int(is_nan(x))


func c_isinf(x: float) -> int:
	return int(is_inf(x))


func c_isfinite(x: float) -> int:
	return int(is_finite(x))


func c_signbit(x: float) -> int:
	return int(Format.bits(x) < 0)


# ---------------------------------------------------------------- znaky

func c_isdigit(c: int) -> int:
	return int(c >= 48 and c <= 57)


func c_isupper(c: int) -> int:
	return int(c >= 65 and c <= 90)


func c_islower(c: int) -> int:
	return int(c >= 97 and c <= 122)


func c_isalpha(c: int) -> int:
	return int((c >= 65 and c <= 90) or (c >= 97 and c <= 122))


func c_isalnum(c: int) -> int:
	return c_isalpha(c) | c_isdigit(c)


func c_isspace(c: int) -> int:
	return int(c == 32 or (c >= 9 and c <= 13))


func c_isblank(c: int) -> int:
	return int(c == 32 or c == 9)


func c_isprint(c: int) -> int:
	return int(c >= 32 and c <= 126)


func c_isgraph(c: int) -> int:
	return int(c >= 33 and c <= 126)


func c_ispunct(c: int) -> int:
	return int(c >= 33 and c <= 126 and not c_isalnum(c))


func c_iscntrl(c: int) -> int:
	return int((c >= 0 and c < 32) or c == 127)


func c_isxdigit(c: int) -> int:
	return int(c >= 48 and digit(c) < 16)


func c_toupper(c: int) -> int:
	return c-32 if c >= 97 and c <= 122 else c


func c_tolower(c: int) -> int:
	return c+32 if c >= 65 and c <= 90 else c
