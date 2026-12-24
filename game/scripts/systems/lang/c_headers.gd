extends RefCounted
## Co přinášejí standardní hlavičky: funkce (návratový typ a parametry zápisem z c_types.gd), typy a makra.

const FUNCTIONS := {
	"stdio.h":{
		"printf":"int char!* ...", "fprintf":"int FILE* char!* ...", "sprintf":"int char* char!* ...",
		"snprintf":"int char* ulong char!* ...", "vprintf":"int char!* va_list", "vfprintf":"int FILE* char!* va_list",
		"vsprintf":"int char* char!* va_list", "vsnprintf":"int char* ulong char!* va_list",
		"scanf":"int char!* ...", "fscanf":"int FILE* char!* ...", "sscanf":"int char!* char!* ...",
		"puts":"int char!*", "fputs":"int char!* FILE*", "putchar":"int int", "putc":"int int FILE*", "fputc":"int int FILE*",
		"getchar":"int", "getc":"int FILE*", "fgetc":"int FILE*", "ungetc":"int int FILE*", "fgets":"char* char* int FILE*",
		"feof":"int FILE*", "ferror":"int FILE*", "clearerr":"void FILE*", "fflush":"int FILE*", "perror":"void char!*"},
	"string.h":{
		"strlen":"ulong char!*", "strcmp":"int char!* char!*", "strncmp":"int char!* char!* ulong", "strcoll":"int char!* char!*",
		"strcpy":"char* char* char!*", "strncpy":"char* char* char!* ulong", "strcat":"char* char* char!*",
		"strncat":"char* char* char!* ulong", "strchr":"char* char!* int", "strrchr":"char* char!* int",
		"strstr":"char* char!* char!*", "strpbrk":"char* char!* char!*", "strspn":"ulong char!* char!*",
		"strcspn":"ulong char!* char!*", "strtok":"char* char* char!*", "strerror":"char* int",
		"memcpy":"void* void* void!* ulong", "memmove":"void* void* void!* ulong", "memcmp":"int void!* void!* ulong",
		"memchr":"void* void!* int ulong", "memset":"void* void* int ulong"},
	"stdlib.h":{
		"abs":"int int", "labs":"long long", "llabs":"ll ll", "div":"div_t int int", "ldiv":"ldiv_t long long",
		"atoi":"int char!*", "atol":"long char!*", "atoll":"ll char!*", "atof":"double char!*",
		"strtol":"long char!* char** int", "strtoll":"ll char!* char** int", "strtoul":"ulong char!* char** int",
		"strtoull":"ull char!* char** int", "strtod":"double char!* char**", "strtof":"float char!* char**",
		"qsort":"void void* ulong ulong @cmp*", "bsearch":"void* void!* void!* ulong ulong @cmp*",
		"malloc":"void* ulong", "calloc":"void* ulong ulong", "realloc":"void* void* ulong", "free":"void void*",
		"exit":"void int", "abort":"void", "atexit":"int @hook*", "rand":"int", "srand":"void uint"},
	"math.h":{
		"sqrt":"double double", "cbrt":"double double", "exp":"double double", "exp2":"double double", "log":"double double",
		"log2":"double double", "log10":"double double", "sin":"double double", "cos":"double double", "tan":"double double",
		"asin":"double double", "acos":"double double", "atan":"double double", "sinh":"double double", "cosh":"double double",
		"tanh":"double double", "fabs":"double double", "floor":"double double", "ceil":"double double", "round":"double double",
		"trunc":"double double", "rint":"double double", "nearbyint":"double double", "pow":"double double double",
		"atan2":"double double double", "fmod":"double double double", "remainder":"double double double",
		"hypot":"double double double", "fmin":"double double double", "fmax":"double double double",
		"fdim":"double double double", "copysign":"double double double", "lround":"long double", "llround":"ll double",
		"lrint":"long double", "ldexp":"double double int", "modf":"double double double*", "frexp":"double double int*",
		"isnan":"int double", "isinf":"int double", "isfinite":"int double", "signbit":"int double"},
	"ctype.h":{
		"isalpha":"int int", "isdigit":"int int", "isalnum":"int int", "isspace":"int int", "isblank":"int int",
		"isupper":"int int", "islower":"int int", "ispunct":"int int", "isprint":"int int", "isgraph":"int int",
		"iscntrl":"int int", "isxdigit":"int int", "toupper":"int int", "tolower":"int int"},
	"assert.h":{"assert":"void ?"},
	"time.h":{"time":"long long*", "clock":"long", "difftime":"double long long"},
	"stdarg.h":{}, "stdbool.h":{}, "stdint.h":{}, "stddef.h":{}, "limits.h":{}, "float.h":{}, "errno.h":{}, "inttypes.h":{},
	"iso646.h":{}, "stdnoreturn.h":{}, "codemage.h":{},
}

## Funkce s jedním nebo dvěma double mají v math.h i variantu pro float (sqrtf).
const FLOAT_VARIANTS := ["sqrt","cbrt","exp","log","log2","log10","sin","cos","tan","asin","acos","atan","fabs","floor","ceil","round",
	"trunc","pow","atan2","fmod","hypot","fmin","fmax"]

## Typy z hlaviček. Tam, kde je hlaviček víc, stačí kterákoli.
const TYPES := {
	"size_t":["ulong","stddef.h","stdio.h","stdlib.h","string.h","time.h"], "ptrdiff_t":["long","stddef.h"],
	"int8_t":["char","stdint.h"], "uint8_t":["uchar","stdint.h"], "int16_t":["short","stdint.h"], "uint16_t":["ushort","stdint.h"],
	"int32_t":["int","stdint.h"], "uint32_t":["uint","stdint.h"], "int64_t":["long","stdint.h"], "uint64_t":["ulong","stdint.h"],
	"int_least8_t":["char","stdint.h"], "uint_least8_t":["uchar","stdint.h"], "int_least16_t":["short","stdint.h"],
	"uint_least16_t":["ushort","stdint.h"], "int_least32_t":["int","stdint.h"], "uint_least32_t":["uint","stdint.h"],
	"int_least64_t":["long","stdint.h"], "uint_least64_t":["ulong","stdint.h"], "int_fast8_t":["char","stdint.h"],
	"uint_fast8_t":["uchar","stdint.h"], "int_fast16_t":["long","stdint.h"], "uint_fast16_t":["ulong","stdint.h"],
	"int_fast32_t":["long","stdint.h"], "uint_fast32_t":["ulong","stdint.h"], "int_fast64_t":["long","stdint.h"],
	"uint_fast64_t":["ulong","stdint.h"],
	"intptr_t":["long","stdint.h","stddef.h"], "uintptr_t":["ulong","stdint.h","stddef.h"],
	"intmax_t":["long","stdint.h"], "uintmax_t":["ulong","stdint.h"],
	"bool":["bool","stdbool.h"], "time_t":["long","time.h"], "clock_t":["long","time.h"], "FILE":["FILE","stdio.h"],
	"va_list":["va_list","stdarg.h","stdio.h"], "div_t":["div_t","stdlib.h"], "ldiv_t":["ldiv_t","stdlib.h"],
}

## Makra na _C mají jeden parametr c.
const MACROS := {
	"stddef.h":{"NULL":"((void*)0)"}, "stdio.h":{"NULL":"((void*)0)","EOF":"(-1)","BUFSIZ":"512"},
	"string.h":{"NULL":"((void*)0)"}, "time.h":{"NULL":"((void*)0)","CLOCKS_PER_SEC":"1000L"},
	"stdlib.h":{"NULL":"((void*)0)","EXIT_SUCCESS":"0","EXIT_FAILURE":"1","RAND_MAX":"32767"},
	"stdbool.h":{"true":"1","false":"0","__bool_true_false_are_defined":"1"},
	"limits.h":{"CHAR_BIT":"8","SCHAR_MIN":"(-128)","SCHAR_MAX":"127","UCHAR_MAX":"255","CHAR_MIN":"(-128)","CHAR_MAX":"127",
		"SHRT_MIN":"(-32768)","SHRT_MAX":"32767","USHRT_MAX":"65535","INT_MIN":"(-2147483647-1)","INT_MAX":"2147483647",
		"UINT_MAX":"4294967295U","LONG_MIN":"(-9223372036854775807L-1L)","LONG_MAX":"9223372036854775807L",
		"ULONG_MAX":"18446744073709551615UL","LLONG_MIN":"(-9223372036854775807LL-1LL)","LLONG_MAX":"9223372036854775807LL",
		"ULLONG_MAX":"18446744073709551615ULL"},
	"float.h":{"FLT_RADIX":"2","FLT_DIG":"6","DBL_DIG":"15","FLT_MANT_DIG":"24","DBL_MANT_DIG":"53",
		"FLT_MAX":"3.40282346638528859812e+38F","FLT_MIN":"1.17549435082228750797e-38F","FLT_EPSILON":"1.19209289550781250000e-7F",
		"DBL_MAX":"1.7976931348623157e+308","DBL_MIN":"2.2250738585072014e-308","DBL_EPSILON":"2.2204460492503131e-16"},
	"stdint.h":{"INT8_MIN":"(-128)","INT8_MAX":"127","UINT8_MAX":"255","INT16_MIN":"(-32768)","INT16_MAX":"32767","UINT16_MAX":"65535",
		"INT32_MIN":"(-2147483647-1)","INT32_MAX":"2147483647","UINT32_MAX":"4294967295U",
		"INT64_MIN":"(-9223372036854775807L-1L)","INT64_MAX":"9223372036854775807L","UINT64_MAX":"18446744073709551615UL",
		"INTMAX_MAX":"9223372036854775807L","UINTMAX_MAX":"18446744073709551615UL","SIZE_MAX":"18446744073709551615UL",
		"INT32_C":"c","UINT32_C":"c##U","INT64_C":"c##L","UINT64_C":"c##UL"},
	"inttypes.h":{"PRId8":'"d"',"PRId16":'"d"',"PRId32":'"d"',"PRId64":'"ld"',"PRIi32":'"i"',"PRIi64":'"li"',"PRIu8":'"u"',"PRIu16":'"u"',
		"PRIu32":'"u"',"PRIu64":'"lu"',"PRIx8":'"x"',"PRIx16":'"x"',"PRIx32":'"x"',"PRIx64":'"lx"',"PRIX32":'"X"',"PRIX64":'"lX"',
		"PRIdMAX":'"ld"',"PRIuMAX":'"lu"',"SCNd32":'"d"',"SCNu32":'"u"',"SCNd64":'"ld"',"SCNu64":'"lu"'},
	"math.h":{"INFINITY":"__builtin_inff()","NAN":"__builtin_nanf()","HUGE_VAL":"__builtin_inf()"},
	"errno.h":{"EPERM":"1","ENOENT":"2","EIO":"5","EAGAIN":"11","ENOMEM":"12","EACCES":"13","EEXIST":"17","EINVAL":"22","EDOM":"33","ERANGE":"34"},
	"assert.h":{"static_assert":"_Static_assert"},
	"iso646.h":{"and":"&&","or":"||","not":"!","xor":"^","bitand":"&","bitor":"|","compl":"~","and_eq":"&=","or_eq":"|=","xor_eq":"^=","not_eq":"!="},
	"stdnoreturn.h":{"noreturn":"_Noreturn"},
}

## Hlavičky, které přinášejí i jiné hlavičky.
const NESTED := {"inttypes.h":["stdint.h"]}

const ERRORS := {0:"No error",1:"Operation not permitted",2:"No such file or directory",5:"Input/output error",
	11:"Resource temporarily unavailable",12:"Not enough space",13:"Permission denied",17:"File exists",22:"Invalid argument",
	33:"Domain error",34:"Result too large"}

## Jména, která hráč najde v učebnici, ale ve hře nebo v C17 nejsou. [česky, anglicky]
const MISSING := {
	"gets":["gets v C17 není. Použij fgets(pole, sizeof pole, stdin).","C17 has no gets. Use fgets(buffer, sizeof buffer, stdin)."],
	"strdup":["strdup v C17 není. Zavolej malloc a strcpy.","C17 has no strdup. Call malloc and strcpy."],
	"M_PI":["M_PI v C17 není. Napiš si #define M_PI 3.14159265358979323846.","C17 has no M_PI. Write #define M_PI 3.14159265358979323846."],
}
const FILES := ["fopen","fclose","fread","fwrite","freopen","tmpfile","remove","rename","fseek","ftell","rewind","system","getenv","signal"]


## Která hlavička jméno přináší. Prázdný text = žádná.
static func header_of(name: String) -> String:
	for h in MACROS:
		if name in MACROS[h]:
			return h
	if name in TYPES:
		return TYPES[name][1]
	for h in FUNCTIONS:
		if name in FUNCTIONS[h]:
			return h
	return {"stdin":"stdio.h","stdout":"stdio.h","stderr":"stdio.h","errno":"errno.h","offsetof":"stddef.h","va_start":"stdarg.h",
		"va_arg":"stdarg.h","va_end":"stdarg.h","va_copy":"stdarg.h"}.get(name,"")
