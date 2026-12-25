extends RefCounted
## Popis knihovny C#, zápis vysvětluje typed_library.gd.

const ALIASES := {"Int32": "int", "Int64": "long", "Double": "double", "Single": "float", "Boolean": "bool", "Char": "char",
	"Decimal": "decimal", "Byte": "byte", "SByte": "sbyte", "Int16": "short", "UInt16": "ushort", "UInt32": "uint", "UInt64": "ulong"}
const TEXT := """
class Object = obj
	new() = obj_new; Equals(Object): bool; GetHashCode(): int; ToString(): String; GetType(): Type
	.Equals(Object, Object): bool = obj_same; .ReferenceEquals(Object, Object): bool; MemberwiseClone(): Object
class ValueType = obj
class Type = type
	Name: String; FullName: String; BaseType: Type; IsClass: bool; IsValueType: bool; IsInterface: bool; IsEnum: bool; IsAbstract: bool
class Enum = enum
	HasFlag(Object): bool; CompareTo(Object): int; ToString(String): String = obj_toStringFormat
	.GetValues<E>(): E[]; .GetNames<E>(): String[]; .GetValues(Type): Array = enum_valuesOf; .GetNames(Type): String[] = enum_namesOf
	.Parse<E>(String): E; .Parse<E>(String, bool): E; .TryParse<E>(String, out E): bool; .TryParse<E>(String, bool, out E): bool = enum_tryParseCase
	.IsDefined<E>(E): bool; .IsDefined(Type, Object): bool = enum_isDefinedOf; .GetName<E>(E): String; .GetName(Type, Object): String = enum_getNameOf
	.Parse(Type, String): Object = enum_parseOf; .Parse(Type, String, bool): Object = enum_parseOf
interface IComparable
	!CompareTo(Object): int = any_compareTo
interface IComparable<-T>
	!CompareTo(T): int = any_compareTo
interface IEquatable<T>
	!Equals(T): bool = obj_equals
interface IFormattable
interface IDisposable
	!Dispose() = any_dispose
interface ICloneable
	!Clone(): Object = any_clone
interface IEnumerator @System.Collections
	!MoveNext(): bool = iter_moveNext; Current: Object = iter_current; !Reset() = iter_reset
interface IEnumerator<+T> : IEnumerator, IDisposable @System.Collections.Generic
	Current: T = iter_current
interface IEnumerable @System.Collections
	!GetEnumerator(): IEnumerator = any_getEnumerator
interface IEnumerable<+T> : IEnumerable @System.Collections.Generic
	!GetEnumerator(): IEnumerator<T> = any_getEnumerator
interface ICollection<T> : IEnumerable<T> = col
	Count: int; !Add(T) = col_add; !Contains(T): bool = col_contains; !Remove(T): bool = col_remove; !Clear() = col_clear; !CopyTo(T[], int) = col_copyTo; IsReadOnly: bool
interface IReadOnlyCollection<+T> : IEnumerable<T> = col
	Count: int
interface IList<T> : ICollection<T> = list
	this[int]: T rw; !IndexOf(T): int = list_indexOf; !Insert(int, T) = list_insert; !RemoveAt(int) = list_removeAt
interface IReadOnlyList<+T> : IReadOnlyCollection<T> = list
	this[int]: T
interface IDictionary<K,V> : ICollection<KeyValuePair<K,V>> = map
	this[K]: V rw; Keys: ICollection<K>; Values: ICollection<V>; !Add(K, V) = map_add; !ContainsKey(K): bool = map_containsKey; !Remove(K): bool = map_remove; !TryGetValue(K, out V): bool = map_tryGetValue
interface IReadOnlyDictionary<K,V> : IReadOnlyCollection<KeyValuePair<K,V>> = map
	this[K]: V; Keys: IEnumerable<K>; Values: IEnumerable<V>; !ContainsKey(K): bool = map_containsKey; !TryGetValue(K, out V): bool = map_tryGetValue
interface ISet<T> : ICollection<T> = set
	!Add(T): bool = set_add; !UnionWith(IEnumerable<T>) = set_unionWith; !IntersectWith(IEnumerable<T>) = set_intersectWith; !ExceptWith(IEnumerable<T>) = set_exceptWith; !IsSubsetOf(IEnumerable<T>): bool = set_isSubsetOf; !IsSupersetOf(IEnumerable<T>): bool = set_isSupersetOf; !IsProperSubsetOf(IEnumerable<T>): bool = set_isProperSubsetOf; !IsProperSupersetOf(IEnumerable<T>): bool = set_isProperSupersetOf; !SymmetricExceptWith(IEnumerable<T>) = set_symmetricExceptWith; !Overlaps(IEnumerable<T>): bool = set_overlaps; !SetEquals(IEnumerable<T>): bool = set_setEquals
interface IReadOnlySet<T> : IReadOnlyCollection<T> = set
	!Contains(T): bool = set_contains; !IsSubsetOf(IEnumerable<T>): bool = set_isSubsetOf; !IsSupersetOf(IEnumerable<T>): bool = set_isSupersetOf; !IsProperSubsetOf(IEnumerable<T>): bool = set_isProperSubsetOf; !IsProperSupersetOf(IEnumerable<T>): bool = set_isProperSupersetOf; !Overlaps(IEnumerable<T>): bool = set_overlaps; !SetEquals(IEnumerable<T>): bool = set_setEquals
interface IComparer<-T>
	!Compare(T, T): int = any_compare
interface IEqualityComparer<-T>
	!Equals(T, T): bool = any_equalsBy; !GetHashCode(T): int = any_hashBy
interface IGrouping<+K,+T> : IEnumerable<T> = group
	Key: K
interface ILookup<K,T> : IEnumerable<IGrouping<K,T>> = lookup
	Count: int; this[K]: IEnumerable<T>; Contains(K): bool
interface IOrderedEnumerable<+T> : IEnumerable<T>
class Comparer<T> : IComparer<T> = comparer
	.Default: Comparer<T>; .Create(Comparison<T>): Comparer<T>; Compare(T, T): int = any_compare
class EqualityComparer<T> : IEqualityComparer<T> = comparer
	.Default: EqualityComparer<T>; Equals(T, T): bool = any_equalsBy; GetHashCode(T): int = any_hashBy
class StringComparer : IComparer<String>, IEqualityComparer<String> = comparer
	.Ordinal: StringComparer; .OrdinalIgnoreCase: StringComparer; .CurrentCulture: StringComparer = comparer_culture; .InvariantCulture: StringComparer = comparer_culture; .CurrentCultureIgnoreCase: StringComparer = comparer_ordinalIgnoreCase; .InvariantCultureIgnoreCase: StringComparer = comparer_ordinalIgnoreCase
	Compare(String, String): int = any_compare; Equals(String, String): bool = any_equalsBy
class Nullable = opt
class ValueTuple = tuple
	.Create<A,B>(A, B): (A, B); .Create<A,B,C>(A, B, C): (A, B, C) = tuple_create; Equals(Object): bool = obj_equals; CompareTo(Object): int = any_compareTo
class Tuple<A,B> = pair
	new(A, B); Item1: A; Item2: B
class Tuple<A,B,C> = pair
	new(A, B, C); Item1: A; Item2: B; Item3: C
class Tuple = pair
	.Create<A,B>(A, B): Tuple<A,B>; .Create<A,B,C>(A, B, C): Tuple<A,B,C> = pair_create
delegate Action
	!Invoke()
delegate Action<-A>
	!Invoke(A)
delegate Action<-A,-B>
	!Invoke(A, B)
delegate Action<-A,-B,-C>
	!Invoke(A, B, C)
delegate Action<-A,-B,-C,-D>
	!Invoke(A, B, C, D)
delegate Func<+R>
	!Invoke(): R
delegate Func<-A,+R>
	!Invoke(A): R
delegate Func<-A,-B,+R>
	!Invoke(A, B): R
delegate Func<-A,-B,-C,+R>
	!Invoke(A, B, C): R
delegate Func<-A,-B,-C,-D,+R>
	!Invoke(A, B, C, D): R
delegate Predicate<-T>
	!Invoke(T): bool
delegate Comparison<-T>
	!Invoke(T, T): int
delegate Converter<-A,+R>
	!Invoke(A): R
delegate EventHandler
	!Invoke(Object, EventArgs)
delegate EventHandler<E>
	!Invoke(Object, E)
class Delegate = fn
	GetInvocationList(): Delegate[]; Method: MethodInfo; Target: Object
class MethodInfo = method @System.Reflection
	Name: String
class EventArgs = obj
	new() = obj_new; .Empty: EventArgs = obj_emptyArgs
class Attribute = obj
	new() = obj_new
struct int : IComparable, IComparable<int>, IEquatable<int>, IFormattable = num
	.MaxValue: int = 2147483647; .MinValue: int = -2147483648; .Parse(String): int = num_parseInt; .TryParse(String, out int): bool = num_tryInt; .DivRem(int, int): (int Quotient, int Remainder) = math_divRem; .PopCount(int): int = bits_count; .LeadingZeroCount(int): int = bits_leading; .TrailingZeroCount(int): int = bits_trailing; .RotateLeft(int, int): int = bits_rotateLeft; .RotateRight(int, int): int = bits_rotateRight; .Log2(int): int = bits_log2
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(int): int = any_compareTo; Equals(int): bool = obj_equals
	.Max(int, int): int = math_max; .Min(int, int): int = math_min; .Abs(int): int = math_absInt; .IsEvenInteger(int): bool; .IsOddInteger(int): bool; .Sign(int): int = math_sign; .Clamp(int, int, int): int = math_clamp; .IsNegative(int): bool; .IsPositive(int): bool; .IsPow2(int): bool
struct long : IComparable, IComparable<long>, IEquatable<long>, IFormattable = num
	.MaxValue: long = 9223372036854775807; .MinValue: long = -9223372036854775808; .Parse(String): long = num_parseLong; .TryParse(String, out long): bool = num_tryLong; .DivRem(long, long): (long Quotient, long Remainder) = math_divRemLong; .PopCount(long): long = bits_countLong; .LeadingZeroCount(long): long = bits_leadingLong; .TrailingZeroCount(long): long = bits_trailingLong; .RotateLeft(long, int): long = bits_rotateLeft; .RotateRight(long, int): long = bits_rotateRight; .Log2(long): long = bits_log2; .Abs(long): long = math_absLong; .Sign(long): int = math_sign; .Clamp(long, long, long): long = math_clamp; .IsEvenInteger(long): bool; .IsOddInteger(long): bool; .IsNegative(long): bool; .IsPositive(long): bool; .IsPow2(long): bool
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(long): int = any_compareTo; Equals(long): bool = obj_equals; .Max(long, long): long = math_max; .Min(long, long): long = math_min
struct short : IComparable, IComparable<short>, IEquatable<short>, IFormattable = num
	.MaxValue: short = 32767; .MinValue: short = -32768; .Parse(String): short = num_parseShort; .TryParse(String, out short): bool = num_tryShort; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(short): int = any_compareTo; Equals(short): bool = obj_equals; .Max(short, short): short = math_max; .Min(short, short): short = math_min; .IsEvenInteger(short): bool; .IsOddInteger(short): bool; .IsPow2(short): bool; .Clamp(short, short, short): short = math_clamp
struct ushort : IComparable, IComparable<ushort>, IEquatable<ushort>, IFormattable = num
	.MaxValue: ushort = 65535; .MinValue: ushort = 0; .Parse(String): ushort = num_parseUshort; .TryParse(String, out ushort): bool = num_tryUshort; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(ushort): int = any_compareTo; Equals(ushort): bool = obj_equals; .Max(ushort, ushort): ushort = math_max; .Min(ushort, ushort): ushort = math_min; .IsEvenInteger(ushort): bool; .IsOddInteger(ushort): bool; .IsPow2(ushort): bool; .Clamp(ushort, ushort, ushort): ushort = math_clamp
struct byte : IComparable, IComparable<byte>, IEquatable<byte>, IFormattable = num
	.MaxValue: byte = 255; .MinValue: byte = 0; .Parse(String): byte = num_parseByte; .TryParse(String, out byte): bool = num_tryByte; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(byte): int = any_compareTo; Equals(byte): bool = obj_equals; .Max(byte, byte): byte = math_max; .Min(byte, byte): byte = math_min; .IsEvenInteger(byte): bool; .IsOddInteger(byte): bool; .IsPow2(byte): bool; .Clamp(byte, byte, byte): byte = math_clamp
struct sbyte : IComparable, IComparable<sbyte>, IEquatable<sbyte>, IFormattable = num
	.MaxValue: sbyte = 127; .MinValue: sbyte = -128; .Parse(String): sbyte = num_parseSbyte; .TryParse(String, out sbyte): bool = num_trySbyte; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(sbyte): int = any_compareTo; Equals(sbyte): bool = obj_equals; .Max(sbyte, sbyte): sbyte = math_max; .Min(sbyte, sbyte): sbyte = math_min; .IsEvenInteger(sbyte): bool; .IsOddInteger(sbyte): bool; .IsPow2(sbyte): bool; .Clamp(sbyte, sbyte, sbyte): sbyte = math_clamp
struct uint : IComparable, IComparable<uint>, IEquatable<uint>, IFormattable = num
	.MaxValue: uint = 4294967295; .MinValue: uint = 0; .Parse(String): uint = num_parseUint; .TryParse(String, out uint): bool = num_tryUint; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(uint): int = any_compareTo; Equals(uint): bool = obj_equals; .Max(uint, uint): uint = math_max; .Min(uint, uint): uint = math_min; .IsEvenInteger(uint): bool; .IsOddInteger(uint): bool; .IsPow2(uint): bool; .Clamp(uint, uint, uint): uint = math_clamp
struct ulong : IComparable, IComparable<ulong>, IEquatable<ulong>, IFormattable = num
	.MaxValue: ulong = -1; .MinValue: ulong = 0; .Parse(String): ulong = num_parseUlong; .TryParse(String, out ulong): bool = num_tryUlong; ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(ulong): int = any_compareTo; Equals(ulong): bool = obj_equals; .Max(ulong, ulong): ulong = math_max; .Min(ulong, ulong): ulong = math_min; .IsEvenInteger(ulong): bool; .IsOddInteger(ulong): bool; .IsPow2(ulong): bool; .PopCount(ulong): ulong = bits_countLong
struct double : IComparable, IComparable<double>, IEquatable<double>, IFormattable = num
	.MaxValue: double = 1.7976931348623157e308; .MinValue: double = -1.7976931348623157e308; .Epsilon: double = num_epsilon; .NaN: double = num_nan; .PositiveInfinity: double = num_infinity; .NegativeInfinity: double = num_negativeInfinity; .Pi: double = 3.141592653589793; .E: double = 2.718281828459045; .Tau: double = 6.283185307179586; .Pow(double, double): double = math_pow; .Sqrt(double): double = math_sqrt; .Cbrt(double): double = math_cbrt; .Hypot(double, double): double = jmath_hypot; .Floor(double): double = math_floor; .Ceiling(double): double = math_ceiling; .Truncate(double): double = math_truncate; .Round(double): double = math_round; .Sin(double): double = math_sin; .Cos(double): double = math_cos; .Tan(double): double = math_tan; .Atan2(double, double): double = math_atan2; .Exp(double): double = math_exp; .Log(double): double = math_log; .Log(double, double): double = math_log; .Log10(double): double = math_log10; .Log2(double): double = math_log2; .Clamp(double, double, double): double = math_clamp; .Sign(double): int = math_sign; .IsInteger(double): bool = num_isWhole; .IsNegative(double): bool = num_isNegativeReal; .IsPositive(double): bool = num_isPositiveReal; .DegreesToRadians(double): double = net_radians; .RadiansToDegrees(double): double = net_degrees
	.Parse(String): double = num_parseDouble; .Parse(String, IFormatProvider): double = num_parseDouble; .TryParse(String, out double): bool = num_tryDouble; .TryParse(String, IFormatProvider, out double): bool = num_tryDoubleBy; .TryParse(String, NumberStyles, IFormatProvider, out double): bool = num_tryDoubleBy; .IsNaN(double): bool; .IsInfinity(double): bool; .IsPositiveInfinity(double): bool; .IsNegativeInfinity(double): bool; .IsFinite(double): bool; .Max(double, double): double = math_max; .Min(double, double): double = math_min; .Abs(double): double = math_abs; .Round(double, int): double = math_round
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; ToString(IFormatProvider): String = obj_toString; ToString(String, IFormatProvider): String = obj_toStringFormat; CompareTo(double): int = any_compareTo; Equals(double): bool = obj_equals
struct float : IComparable, IComparable<float>, IEquatable<float>, IFormattable = num
	.MaxValue: float = 3.4028234663852886e38; .MinValue: float = -3.4028234663852886e38; .Epsilon: float = 1.401298464324817e-45; .NaN: float = num_nanFloat; .Parse(String): float = num_parseFloat; .TryParse(String, out float): bool = num_tryFloat; .IsNaN(float): bool = num_isNaN; .PositiveInfinity: float = num_infinityFloat; .NegativeInfinity: float = num_negativeInfinityFloat; .IsInfinity(float): bool = num_isInfinity; .IsFinite(float): bool = num_isFinite; .Pi: float = 3.1415927410125732; .Max(float, float): float = math_max; .Min(float, float): float = math_min; .Abs(float): float = math_abs; .Clamp(float, float, float): float = math_clamp; .Sqrt(float): float = math_sqrtFloat; .Parse(String, IFormatProvider): float = num_parseFloat
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; ToString(String, IFormatProvider): String = obj_toStringFormat; CompareTo(float): int = any_compareTo; Equals(float): bool = obj_equals
struct decimal : IComparable, IComparable<decimal>, IEquatable<decimal>, IFormattable = dec
	.Zero: decimal; .One: decimal; .MaxValue: decimal; .MinValue: decimal; .Parse(String): decimal; .Parse(String, IFormatProvider): decimal; .TryParse(String, out decimal): bool; .Round(decimal): decimal = math_roundDec; .Round(decimal, int): decimal = math_roundDec; .Floor(decimal): decimal = math_floorDec; .Ceiling(decimal): decimal = math_ceilingDec; .Truncate(decimal): decimal = math_truncateDec; .Abs(decimal): decimal = math_abs; .Max(decimal, decimal): decimal = math_max; .Min(decimal, decimal): decimal = math_min; .Clamp(decimal, decimal, decimal): decimal = math_clamp; .Sign(decimal): int = math_sign; .Add(decimal, decimal): decimal; .Subtract(decimal, decimal): decimal; .Multiply(decimal, decimal): decimal; .Divide(decimal, decimal): decimal; .Remainder(decimal, decimal): decimal; .Negate(decimal): decimal; .Compare(decimal, decimal): int; .ToInt32(decimal): int = net_decToInt; .ToDouble(decimal): double = conv_decToDouble; .MinusOne: decimal = net_minusOne; .Round(decimal, MidpointRounding): decimal = math_roundDecMode; .Round(decimal, int, MidpointRounding): decimal = math_roundDecMode
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; ToString(IFormatProvider): String = obj_toString; ToString(String, IFormatProvider): String = obj_toStringFormat; CompareTo(decimal): int = any_compareTo; Equals(decimal): bool = obj_equals
struct BigInteger : IComparable, IComparable<BigInteger>, IEquatable<BigInteger>, IFormattable = bigint|big @System.Numerics
	new(int) = bigint_of; new(long) = bigint_of; new(double) = bigint_ofFraction; new(decimal) = bigint_ofFraction; .Zero: BigInteger = big_zERO; .One: BigInteger = big_oNE; .MinusOne: BigInteger = bigint_minusOne; IsEven: bool; IsZero: bool; IsOne: bool; Sign: int = big_signum; .Log(BigInteger): double; .Log(BigInteger, double): double; .Log10(BigInteger): double; .DivRem(BigInteger, BigInteger): (BigInteger Quotient, BigInteger Remainder); .DivRem(BigInteger, BigInteger, out BigInteger): BigInteger = bigint_divRemOut; .Compare(BigInteger, BigInteger): int = dec_compare; IsPowerOfTwo: bool = bigint_isPow2
	.Parse(String): BigInteger; .TryParse(String, out BigInteger): bool; .Pow(BigInteger, int): BigInteger; .ModPow(BigInteger, BigInteger, BigInteger): BigInteger; .Abs(BigInteger): BigInteger; .Max(BigInteger, BigInteger): BigInteger; .Min(BigInteger, BigInteger): BigInteger; .GreatestCommonDivisor(BigInteger, BigInteger): BigInteger = bigint_gcd; .Add(BigInteger, BigInteger): BigInteger = bigint_plus; .Subtract(BigInteger, BigInteger): BigInteger = bigint_minus; .Multiply(BigInteger, BigInteger): BigInteger = bigint_times; .Divide(BigInteger, BigInteger): BigInteger = bigint_over; .Remainder(BigInteger, BigInteger): BigInteger = bigint_rest; .Negate(BigInteger): BigInteger = bigint_negated
	ToString(): String = obj_toString; ToString(String): String = obj_toStringFormat; CompareTo(BigInteger): int = any_compareTo; Equals(BigInteger): bool = obj_equals
	.operator +(BigInteger, BigInteger): BigInteger = bigint_plus; .operator -(BigInteger, BigInteger): BigInteger = bigint_minus; .operator *(BigInteger, BigInteger): BigInteger = bigint_times; .operator /(BigInteger, BigInteger): BigInteger = bigint_over; .operator %(BigInteger, BigInteger): BigInteger = bigint_rest; .operator -(BigInteger): BigInteger = bigint_negated; .operator +(BigInteger): BigInteger = bigint_same; .operator ++(BigInteger): BigInteger = bigint_next; .operator --(BigInteger): BigInteger = bigint_previous
	.operator <(BigInteger, BigInteger): bool = bigint_less; .operator >(BigInteger, BigInteger): bool = bigint_more; .operator <=(BigInteger, BigInteger): bool = bigint_atMost; .operator >=(BigInteger, BigInteger): bool = bigint_atLeast; .operator ==(BigInteger, BigInteger): bool = bigint_equal; .operator !=(BigInteger, BigInteger): bool = bigint_different
	.operator implicit(int): BigInteger = bigint_of; .operator implicit(uint): BigInteger = bigint_of; .operator implicit(long): BigInteger = bigint_of; .operator implicit(ulong): BigInteger = bigint_ofUlong; .operator explicit(double): BigInteger = bigint_ofFraction; .operator explicit(decimal): BigInteger = bigint_ofFraction; .operator explicit(BigInteger): int = bigint_toInt; .operator explicit(BigInteger): long = bigint_toLong; .operator explicit(BigInteger): double = bigint_toDouble; .operator explicit(BigInteger): float = bigint_toFloat; .operator explicit(BigInteger): decimal = bigint_toDecimal
struct bool : IComparable, IComparable<bool>, IEquatable<bool> = num
	.Parse(String): bool = num_parseBool; .TryParse(String, out bool): bool = num_tryBool; .TrueString: String = "True"; .FalseString: String = "False"; ToString(): String = obj_toString; CompareTo(bool): int = any_compareTo; Equals(bool): bool = obj_equals
struct char : IComparable, IComparable<char>, IEquatable<char> = chr
	.IsLetter(char): bool; .IsDigit(char): bool; .IsNumber(char): bool = chr_isDigit; .IsLetterOrDigit(char): bool; .IsWhiteSpace(char): bool; .IsUpper(char): bool; .IsLower(char): bool; .IsPunctuation(char): bool; .IsSymbol(char): bool; .IsControl(char): bool; .IsSeparator(char): bool; .ToUpper(char): char; .ToLower(char): char; .ToUpperInvariant(char): char = chr_toUpper; .ToLowerInvariant(char): char = chr_toLower; .GetNumericValue(char): double; .Parse(String): char; .TryParse(String, out char): bool; .IsAsciiDigit(char): bool; .IsAsciiLetter(char): bool; .IsBetween(char, char, char): bool; .IsAsciiLetterUpper(char): bool; .IsAsciiLetterLower(char): bool; .IsAsciiLetterOrDigit(char): bool
	.IsLetter(String, int): bool = chr_isLetterAt; .IsDigit(String, int): bool = chr_isDigitAt; .MaxValue: char = 65535; .MinValue: char = 0; .ToString(char): String = obj_text
	ToString(): String = obj_toString; CompareTo(char): int = any_compareTo; Equals(char): bool = obj_equals
class String : IComparable, IComparable<String>, IEquatable<String>, IEnumerable<char>, ICloneable = str
	new(char, int) = str_newRepeat; new(char[]) = str_newChars; new(char[], int, int) = str_newChars; IndexOf(char, int, int): int = str_indexOfPart; IndexOf(String, int, int): int = str_indexOfPart; LastIndexOf(char, int): int = str_lastIndexOfPart; LastIndexOf(String, int): int = str_lastIndexOfPart; LastIndexOfAny(char[]): int; ToUpper(CultureInfo): String; ToLower(CultureInfo): String; ReplaceLineEndings(): String; ReplaceLineEndings(String): String; CopyTo(int, char[], int, int) = str_tryCopyTo; .Create(IFormatProvider, String): String = net_second
	Length: int; this[int]: char; .Empty: String = ""
	Substring(int): String; Substring(int, int): String; IndexOf(char): int; IndexOf(String): int; IndexOf(char, int): int; IndexOf(String, int): int; IndexOf(String, StringComparison): int = str_indexOfCompare; LastIndexOf(char): int; LastIndexOf(String): int; IndexOfAny(char[]): int
	Contains(String): bool; Contains(char): bool; Contains(String, StringComparison): bool; StartsWith(String): bool; StartsWith(char): bool; StartsWith(String, StringComparison): bool; EndsWith(String): bool; EndsWith(char): bool; EndsWith(String, StringComparison): bool
	ToUpper(): String; ToLower(): String; ToUpperInvariant(): String = str_toUpper; ToLowerInvariant(): String = str_toLower; Trim(): String; Trim(char...): String; TrimStart(): String; TrimStart(char...): String; TrimEnd(): String; TrimEnd(char...): String
	Replace(String, String): String; Replace(char, char): String; Replace(String, String, StringComparison): String; Insert(int, String): String; Remove(int): String; Remove(int, int): String; PadLeft(int): String; PadLeft(int, char): String; PadRight(int): String; PadRight(int, char): String
	Split(char...): String[]; Split(char, StringSplitOptions options): String[] = str_splitOptions; Split(char, int, StringSplitOptions options=0): String[] = str_splitCount; Split(String, StringSplitOptions options=0): String[] = str_splitOptions; Split(char[], StringSplitOptions options): String[] = str_splitOptions; Split(String[], StringSplitOptions options): String[] = str_splitOptions; Split(String, int, StringSplitOptions options=0): String[] = str_splitCount
	ToCharArray(): char[]; ToCharArray(int, int): char[]; CompareTo(String): int = any_compareTo; CompareTo(Object): int = any_compareTo; Equals(String): bool = obj_equals; Equals(String, StringComparison): bool; ToString(): String = obj_toString; Clone(): Object; Normalize(): String = str_clone; GetEnumerator(): CharEnumerator = any_getEnumerator
	.IsNullOrEmpty(String): bool; .IsNullOrWhiteSpace(String): bool; .Concat(Object): String; .Concat(String, String): String; .Concat(String, String, String): String; .Concat(String...): String = str_concatAll; .Concat(Object...): String = str_concatAll; .Concat<T>(IEnumerable<T>): String = str_concatAll
	.Join(String, String...): String; .Join(char, String...): String; .Join(String, Object...): String; .Join(char, Object...): String; .Join<T>(String, IEnumerable<T>): String; .Join<T>(char, IEnumerable<T>): String; .Join(String, String[], int, int): String = str_joinPart
	.Format(String, Object...): String; .Format(IFormatProvider, String, Object...): String = str_formatBy; .Compare(String, String): int; .Compare(String, String, bool): int; .Compare(String, String, StringComparison): int = str_compareWith; .CompareOrdinal(String, String): int; .Equals(String, String): bool = obj_same; .Equals(String, String, StringComparison): bool = str_sameWith; .Copy(String): String = obj_text
class CharEnumerator : IEnumerator<char>
class StringBuilder = sb @System.Text
	new(); new(int); new(String); new(String, int); Length: int rw; Capacity: int; this[int]: char rw; Insert(int, String, int): StringBuilder = sb_insertTimes; EnsureCapacity(int): int = list_ensureCapacity
	Append(String): StringBuilder; Append(char): StringBuilder; Append(char, int): StringBuilder = sb_appendRepeat; Append(Object): StringBuilder; Append(char[]): StringBuilder; Append(StringBuilder): StringBuilder; Append(int): StringBuilder; Append(double): StringBuilder; Append(bool): StringBuilder; Append(decimal): StringBuilder; Append(long): StringBuilder; Append(float): StringBuilder; Append(String, int, int): StringBuilder = sb_appendPart
	AppendLine(): StringBuilder; AppendLine(String): StringBuilder; AppendFormat(String, Object...): StringBuilder; AppendJoin(String, Object...): StringBuilder; AppendJoin<T>(String, IEnumerable<T>): StringBuilder; AppendJoin<T>(char, IEnumerable<T>): StringBuilder
	Insert(int, String): StringBuilder; Insert(int, char): StringBuilder; Insert(int, Object): StringBuilder; Insert(int, int): StringBuilder; Remove(int, int): StringBuilder; Replace(String, String): StringBuilder; Replace(char, char): StringBuilder; Clear(): StringBuilder; ToString(): String; ToString(int, int): String; Equals(StringBuilder): bool
static Console = console
	WriteLine(); WriteLine(String); WriteLine(Object); WriteLine(int); WriteLine(long); WriteLine(double); WriteLine(float); WriteLine(decimal); WriteLine(char); WriteLine(bool); WriteLine(uint); WriteLine(ulong); WriteLine(char[]); WriteLine(String, Object...) = console_writeLineFormat; CursorLeft: int rw = console_number; CursorTop: int rw = console_number; SetCursorPosition(int, int) = console_nothing; WindowWidth: int rw = console_width; WindowHeight: int rw = console_height; BufferWidth: int = console_width; KeyAvailable: bool = console_flag; SetWindowSize(int, int) = console_nothing
	Write(String); Write(Object); Write(int); Write(long); Write(double); Write(float); Write(decimal); Write(char); Write(bool); Write(uint); Write(ulong); Write(char[]); Write(String, Object...) = console_writeFormat
	ReadLine(): String; Read(): int; Clear() = console_nothing; Beep() = console_nothing; Beep(int, int) = console_nothing; ResetColor() = console_nothing; ReadKey(): Object = console_readLine; ReadKey(bool): Object = console_readLine; Out: TextWriter; Error: TextWriter; ForegroundColor: ConsoleColor rw = console_color; BackgroundColor: ConsoleColor rw = console_color; OutputEncoding: Encoding rw = console_encoding; InputEncoding: Encoding rw = console_encoding; Title: String rw = console_title; CursorVisible: bool rw = console_flag
class TextWriter = writer @System.IO
	WriteLine(); WriteLine(Object); WriteLine(String, Object...) = writer_writeLineFormat; Write(Object); Write(String, Object...) = writer_writeFormat; Flush() = console_nothing
class Encoding = obj @System.Text
	.UTF8: Encoding = console_encoding; .Unicode: Encoding = console_encoding; .ASCII: Encoding = console_encoding; .Default: Encoding = console_encoding; GetBytes(String): byte[] = enc_getBytes; GetString(byte[]): String = enc_getString; GetByteCount(String): int = enc_getByteCount
enum ConsoleColor Black, DarkBlue, DarkGreen, DarkCyan, DarkRed, DarkMagenta, DarkYellow, Gray, DarkGray, Blue, Green, Cyan, Red, Magenta, Yellow, White
enum StringComparison CurrentCulture, CurrentCultureIgnoreCase, InvariantCulture, InvariantCultureIgnoreCase, Ordinal, OrdinalIgnoreCase
enum StringSplitOptions None, RemoveEmptyEntries, TrimEntries
enum MidpointRounding ToEven, AwayFromZero, ToZero, ToNegativeInfinity, ToPositiveInfinity
enum NumberStyles None=0, Integer=7, Number=111, Float=167, Any=511
enum DayOfWeek Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
interface IFormatProvider
class CultureInfo : IFormatProvider = obj @System.Globalization
	.InvariantCulture: CultureInfo = obj_culture; .CurrentCulture: CultureInfo rw = obj_culture; .CurrentUICulture: CultureInfo rw = obj_culture; .DefaultThreadCurrentCulture: CultureInfo rw = obj_culture; new(String) = obj_new; .GetCultureInfo(String): CultureInfo = obj_culture
static Math = math
	PI: double = 3.141592653589793; E: double = 2.718281828459045; Tau: double = 6.283185307179586; Max(ushort, ushort): ushort; Max(sbyte, sbyte): sbyte; Min(ushort, ushort): ushort; Min(sbyte, sbyte): sbyte; Clamp(byte, byte, byte): byte; Sign(long): int; Sign(float): int = mathf_sign; DivRem(long, long): (long Quotient, long Remainder) = math_divRemLong; CopySign(double, double): double; FusedMultiplyAdd(double, double, double): double = math_fma; Acosh(double): double = net_acosh; Asinh(double): double = net_asinh; Atanh(double): double = net_atanh
	Abs(int): int = math_absInt; Abs(long): long = math_absLong; Abs(float): float; Abs(double): double; Abs(decimal): decimal
	Max(int, int): int; Max(uint, uint): uint; Max(long, long): long; Max(ulong, ulong): ulong; Max(float, float): float; Max(double, double): double; Max(decimal, decimal): decimal; Max(byte, byte): byte; Max(short, short): short
	Min(int, int): int; Min(uint, uint): uint; Min(long, long): long; Min(ulong, ulong): ulong; Min(float, float): float; Min(double, double): double; Min(decimal, decimal): decimal; Min(byte, byte): byte; Min(short, short): short
	Clamp(int, int, int): int; Clamp(long, long, long): long; Clamp(float, float, float): float; Clamp(double, double, double): double; Clamp(decimal, decimal, decimal): decimal
	Pow(double, double): double; Sqrt(double): double; Cbrt(double): double; Floor(double): double; Floor(decimal): decimal = math_floorDec; Ceiling(double): double; Ceiling(decimal): decimal = math_ceilingDec; Truncate(double): double; Truncate(decimal): decimal = math_truncateDec
	Round(double value): double; Round(double value, int digits): double; Round(double value, MidpointRounding mode): double = math_roundMode; Round(double value, int digits, MidpointRounding mode): double = math_roundMode; Round(decimal d): decimal = math_roundDec; Round(decimal d, int decimals): decimal = math_roundDec; Round(decimal d, MidpointRounding mode): decimal = math_roundDecMode; Round(decimal d, int decimals, MidpointRounding mode): decimal = math_roundDecMode
	Sign(int): int; Sign(double): int; Sign(decimal): int; Sin(double): double; Cos(double): double; Tan(double): double; Asin(double): double; Acos(double): double; Atan(double): double; Atan2(double, double): double; Sinh(double): double; Cosh(double): double; Tanh(double): double; Exp(double): double; Log(double): double; Log(double, double): double; Log10(double): double; Log2(double): double; DivRem(int, int): (int Quotient, int Remainder); DivRem(int, int, out int): int = math_divRemOut; BigMul(int, int): long
static BitOperations = bits @System.Numerics
	PopCount(uint): int = bits_count; PopCount(ulong): int = bits_countLong; LeadingZeroCount(uint): int = bits_leading; LeadingZeroCount(ulong): int = bits_leadingLong; TrailingZeroCount(int): int = bits_trailing; TrailingZeroCount(uint): int = bits_trailing; TrailingZeroCount(long): int = bits_trailingLong; TrailingZeroCount(ulong): int = bits_trailingLong; Log2(uint): int = net_log2; Log2(ulong): int = net_log2; IsPow2(int): bool = num_isPow2; IsPow2(uint): bool = num_isPow2; IsPow2(long): bool = num_isPow2; RotateLeft(uint, int): uint = bits_rotateLeft; RotateRight(uint, int): uint = bits_rotateRight; RotateLeft(ulong, int): ulong = bits_rotateLeft; RotateRight(ulong, int): ulong = bits_rotateRight; RoundUpToPowerOf2(uint): uint = net_roundUp
static MathF = math
	PI: float = 3.1415927410125732; Sqrt(float): float = math_sqrtFloat; Abs(float): float = math_abs; Max(float, float): float = math_max; Min(float, float): float = math_min; Pow(float, float): float = math_powFloat; Round(float): float = math_roundFloat; Floor(float): float = math_floorFloat; Ceiling(float): float = math_ceilingFloat; E: float = 2.7182817459106445; Tau: float = 6.2831854820251465; Sin(float): float = mathf_sin; Cos(float): float = mathf_cos; Tan(float): float = mathf_tan; Asin(float): float = mathf_asin; Acos(float): float = mathf_acos; Atan(float): float = mathf_atan; Atan2(float, float): float = mathf_atan2; Exp(float): float = mathf_exp; Log(float): float = mathf_log; Log(float, float): float = mathf_log; Log10(float): float = mathf_log10; Log2(float): float = mathf_log2; Cbrt(float): float = mathf_cbrt; Truncate(float): float = mathf_truncate; Sign(float): int = mathf_sign; Round(float, int): float = mathf_roundTo
static Convert = conv
	ToInt32(String): int = num_parseIntNull; ToInt32(double): int; ToInt32(char): int = conv_code; ToInt32(bool): int = conv_flag; ToInt32(int): int = conv_same; ToInt32(long): int = conv_narrow; ToInt32(decimal): int = conv_decToInt; ToInt32(Object): int = conv_any; ToInt32(String, int): int = conv_fromBase; ToSingle(Object): float = conv_anyFloat; ToInt16(Object): short = conv_any; ToUInt16(Object): ushort = conv_any; ToSByte(Object): sbyte = conv_any; ToUInt32(Object): uint = conv_any; ToUInt64(Object): ulong = conv_any; ToByte(Object): byte = conv_any; ToByte(String, int): byte = conv_fromBase; ToDecimal(Object): decimal = net_toDecimal; ToBase64String(byte[]): String = conv_toBase64; FromBase64String(String): byte[] = conv_fromBase64; ToHexString(byte[]): String = conv_toHex; FromHexString(String): byte[] = conv_fromHex
	ToInt64(String): long = num_parseLongNull; ToInt64(double): long; ToInt64(int): long = conv_same; ToInt64(long): long = conv_same; ToInt64(Object): long = conv_any; ToInt64(String, int): long = conv_fromBase
	ToDouble(String): double = num_parseDoubleNull; ToDouble(int): double = conv_float; ToDouble(double): double = conv_same; ToDouble(decimal): double = conv_decToDouble; ToDouble(Object): double = conv_anyDouble; ToDouble(String, IFormatProvider): double = num_parseDoubleNull
	ToDecimal(String): decimal = dec_parse; ToDecimal(int): decimal = conv_decimal; ToDecimal(double): decimal = conv_decimal; ToDecimal(decimal): decimal = conv_same
	ToString(Object): String = conv_text; ToString(int): String = obj_text; ToString(double): String = obj_text; ToString(char): String = obj_text; ToString(bool): String = obj_text; ToString(int, int): String = conv_toBase; ToString(long, int): String = conv_toBaseLong
	ToChar(int): char; ToChar(String): char = chr_parse; ToBoolean(String): bool = num_parseBoolNull; ToBoolean(int): bool = conv_truth; ToByte(int): byte = conv_byte; ToByte(String): byte = num_parseByte
class Random = random
	new(); new(int); .Shared: Random; Next(): int; Next(int): int; Next(int, int): int; NextDouble(): double; NextInt64(long, long): long; Shuffle<T>(T[]); GetItems<T>(T[], int): T[]; NextSingle(): float; NextInt64(): long = random_nextInt64Any; NextInt64(long): long = random_nextInt64Any; NextBytes(byte[])
class Array<T> : IList<T>, IReadOnlyList<T>, ICloneable = array
	Length: int; Rank: int; LongLength: long = array_length; GetLength(int): int; GetUpperBound(int): int; GetLowerBound(int): int; Clone(): Object; CopyTo(T[], int); GetValue(int): Object; SetValue(Object, int); GetEnumerator(): IEnumerator = any_getEnumerator
class Array : IEnumerable = array
	Length: int; Rank: int; LongLength: long = array_length; GetLength(int): int; GetUpperBound(int): int; GetLowerBound(int): int; GetValue(int): Object; SetValue(Object, int); Clone(): Object
	.Sort<T>(T[]); .Sort<T>(T[], Comparison<T>); .Sort<T>(T[], IComparer<T>); .Sort<T>(T[], int, int) = array_sortRange; .Sort<K,V>(K[], V[]) = array_sortKeys; .Reverse<T>(T[]); .Reverse<T>(T[], int, int); .IndexOf<T>(T[], T): int; .IndexOf<T>(T[], T, int): int; .LastIndexOf<T>(T[], T): int; .LastIndexOf<T>(T[], T, int): int = array_lastIndexOfFrom; .FindIndex<T>(T[], int, Predicate<T>): int = array_findIndexFrom; .BinarySearch<T>(T[], T, IComparer<T>): int = array_binarySearchBy; .Sort<T>(T[], int, int, IComparer<T>) = array_sortRangeBy; .Fill<T>(T[], T); .Fill<T>(T[], T, int, int); .Clear(Array); .Clear<T>(T[]) = array_clear; .Clear<T>(T[], int, int) = array_clearRange; .Copy<T>(T[], T[], int) = array_copy; .Copy<T>(T[], int, T[], int, int) = array_copyRange; .Resize<T>(ref T[], int); .Empty<T>(): T[]; .AsReadOnly<T>(T[]): ReadOnlyCollection<T> = list_asReadOnlyOf
	.Exists<T>(T[], Predicate<T>): bool; .Find<T>(T[], Predicate<T>): T; .FindAll<T>(T[], Predicate<T>): T[]; .FindIndex<T>(T[], Predicate<T>): int; .FindLastIndex<T>(T[], Predicate<T>): int; .FindLast<T>(T[], Predicate<T>): T; .ForEach<T>(T[], Action<T>); .TrueForAll<T>(T[], Predicate<T>): bool; .ConvertAll<T,R>(T[], Converter<T,R>): R[]; .BinarySearch<T>(T[], T): int
class List<T> : IList<T>, IReadOnlyList<T> = list @System.Collections.Generic
	new(); new(int); new(IEnumerable<T>); Count: int = col_count; Capacity: int rw; this[int]: T rw
	Add(T); AddRange(IEnumerable<T>); Insert(int, T); InsertRange(int, IEnumerable<T>); Remove(T): bool; RemoveAt(int); RemoveRange(int, int); RemoveAll(Predicate<T>): int; Clear() = col_clear; Contains(T): bool = col_contains; IndexOf(T): int; IndexOf(T, int): int; LastIndexOf(T): int; IndexOf(T, int, int): int = list_indexOfPart; LastIndexOf(T, int): int = list_lastIndexOfFrom; FindIndex(int, Predicate<T>): int = list_findIndexFrom; BinarySearch(T, IComparer<T>): int = list_binarySearchBy; Sort(int, int, IComparer<T>) = list_sortPart
	Sort(); Sort(Comparison<T>); Sort(IComparer<T>); Reverse(); Reverse(int, int); BinarySearch(T): int; ToArray(): T[] = col_toArray; CopyTo(T[]) = col_copyTo; CopyTo(T[], int) = col_copyTo; GetRange(int, int): List<T>; Slice(int, int): List<T> = list_getRange; Find(Predicate<T>): T; FindLast(Predicate<T>): T; FindAll(Predicate<T>): List<T>; FindIndex(Predicate<T>): int; FindLastIndex(Predicate<T>): int; Exists(Predicate<T>): bool; TrueForAll(Predicate<T>): bool; ForEach(Action<T>); ConvertAll<R>(Converter<T,R>): List<R>; AsReadOnly(): ReadOnlyCollection<T>; EnsureCapacity(int): int; TrimExcess() = console_nothing; GetEnumerator(): IEnumerator<T> = any_getEnumerator
class ReadOnlyCollection<T> : IList<T>, IReadOnlyList<T> = list @System.Collections.ObjectModel
	new(IList<T>) = list_newView; Count: int = col_count; this[int]: T; Contains(T): bool = col_contains; IndexOf(T): int
class Collection<T> : IList<T>, IReadOnlyList<T> = list @System.Collections.ObjectModel
	new(); Count: int = col_count; this[int]: T rw; Add(T); Remove(T): bool; Clear() = col_clear; Contains(T): bool = col_contains
class LinkedList<T> : ICollection<T>, IReadOnlyCollection<T> = links @System.Collections.Generic
	new(); new(IEnumerable<T>); Count: int = col_count; First: LinkedListNode<T>; Last: LinkedListNode<T>; AddFirst(T): LinkedListNode<T>; AddLast(T): LinkedListNode<T>; AddAfter(LinkedListNode<T>, T): LinkedListNode<T>; AddBefore(LinkedListNode<T>, T): LinkedListNode<T>; Remove(T): bool; Remove(LinkedListNode<T>) = links_removeNode; RemoveFirst(); RemoveLast(); Contains(T): bool = col_contains; Clear(); Find(T): LinkedListNode<T>; FindLast(T): LinkedListNode<T>; CopyTo(T[], int) = col_copyTo
class LinkedListNode<T> = link @System.Collections.Generic
	new(T); Value: T rw; Next: LinkedListNode<T>; Previous: LinkedListNode<T>; List: LinkedList<T>
class Stack<T> : IReadOnlyCollection<T> = stack @System.Collections.Generic
	new(); new(int); new(IEnumerable<T>); Count: int = col_count; Push(T); Pop(): T; Peek(): T; TryPop(out T): bool; TryPeek(out T): bool; Contains(T): bool = col_contains; Clear() = col_clear; ToArray(): T[] = col_toArray; CopyTo(T[], int) = col_copyTo; EnsureCapacity(int): int = list_ensureCapacity; TrimExcess() = console_nothing
class Queue<T> : IReadOnlyCollection<T> = queue @System.Collections.Generic
	new(); new(int); new(IEnumerable<T>); Count: int = col_count; Enqueue(T); Dequeue(): T; Peek(): T; TryDequeue(out T): bool; TryPeek(out T): bool; Contains(T): bool = col_contains; Clear() = col_clear; ToArray(): T[] = col_toArray; CopyTo(T[], int) = col_copyTo; EnsureCapacity(int): int = list_ensureCapacity; TrimExcess() = console_nothing
class PriorityQueue<T,P> = heap @System.Collections.Generic
	new(); new(int); new(IComparer<P>); Count: int; Enqueue(T, P); Dequeue(): T; Peek(): T; TryDequeue(out T, out P): bool; TryPeek(out T, out P): bool; Clear(); EnqueueDequeue(T, P): T; UnorderedItems: IEnumerable<(T Element, P Priority)>; DequeueEnqueue(T, P): T; EnqueueRange(IEnumerable<(T Element, P Priority)>); EnqueueRange(IEnumerable<T>, P); EnsureCapacity(int): int = list_ensureCapacity; TrimExcess() = console_nothing
struct KeyValuePair<+K,+V> = entry @System.Collections.Generic
	new(K, V); Key: K; Value: V; Deconstruct(out K, out V)
static KeyValuePair = entry
	Create<K,V>(K, V): KeyValuePair<K,V>
class Dictionary<K,V> : IDictionary<K,V>, IReadOnlyDictionary<K,V> = map @System.Collections.Generic
	new(); new(int); new(IDictionary<K,V>); new(IEnumerable<KeyValuePair<K,V>>); new(IEqualityComparer<K>); Count: int; this[K]: V rw; Keys: KeyCollection<K>; Values: ValueCollection<V>
	Add(K, V); TryAdd(K, V): bool; Remove(K): bool; Remove(K, out V): bool; ContainsKey(K): bool; ContainsValue(V): bool; TryGetValue(K, out V): bool; Clear(); EnsureCapacity(int): int = list_ensureCapacity; TrimExcess() = console_nothing
class KeyCollection<K> : ICollection<K>, IReadOnlyCollection<K> = col
	Count: int
class ValueCollection<V> : ICollection<V>, IReadOnlyCollection<V> = col
	Count: int
class SortedDictionary<K,V> : IDictionary<K,V>, IReadOnlyDictionary<K,V> = map @System.Collections.Generic
	new() = map_newSorted; new(IComparer<K>) = map_newSorted; new(IDictionary<K,V>) = map_newSorted; Count: int; this[K]: V rw; Keys: KeyCollection<K>; Values: ValueCollection<V>
	Add(K, V); TryAdd(K, V): bool; Remove(K): bool; ContainsKey(K): bool; ContainsValue(V): bool; TryGetValue(K, out V): bool; Clear()
class SortedList<K,V> : IDictionary<K,V>, IReadOnlyDictionary<K,V> = map @System.Collections.Generic
	new() = map_newSorted; new(IComparer<K>) = map_newSorted; new(IDictionary<K,V>) = map_newSorted; Count: int; this[K]: V rw; Keys: IList<K> = map_keyList; Values: IList<V> = map_valueList
	Add(K, V); TryAdd(K, V): bool; Remove(K): bool; ContainsKey(K): bool; ContainsValue(V): bool; TryGetValue(K, out V): bool; Clear(); IndexOfKey(K): int; IndexOfValue(V): int; RemoveAt(int); GetKeyAtIndex(int): K; GetValueAtIndex(int): V
class HashSet<T> : ISet<T>, IReadOnlySet<T> = set @System.Collections.Generic
	new(); new(int); new(IEnumerable<T>); new(IEqualityComparer<T>); new(IEnumerable<T>, IEqualityComparer<T>); Count: int; Add(T): bool; Remove(T): bool; Contains(T): bool; Clear(); UnionWith(IEnumerable<T>); IntersectWith(IEnumerable<T>); ExceptWith(IEnumerable<T>); SymmetricExceptWith(IEnumerable<T>); IsSubsetOf(IEnumerable<T>): bool; IsSupersetOf(IEnumerable<T>): bool; IsProperSubsetOf(IEnumerable<T>): bool; IsProperSupersetOf(IEnumerable<T>): bool; Overlaps(IEnumerable<T>): bool; SetEquals(IEnumerable<T>): bool; RemoveWhere(Predicate<T>): int; TryGetValue(T, out T): bool; CopyTo(T[]) = col_copyTo; EnsureCapacity(int): int = list_ensureCapacity; TrimExcess() = console_nothing
class SortedSet<T> : ISet<T>, IReadOnlySet<T> = set @System.Collections.Generic
	new() = set_newSorted; new(IEnumerable<T>) = set_newSorted; new(IComparer<T>) = set_newSorted; new(IEnumerable<T>, IComparer<T>) = set_newSorted; Count: int; Min: T; Max: T; Add(T): bool; Remove(T): bool; Contains(T): bool; Clear(); UnionWith(IEnumerable<T>); IntersectWith(IEnumerable<T>); ExceptWith(IEnumerable<T>); IsSubsetOf(IEnumerable<T>): bool; IsSupersetOf(IEnumerable<T>): bool; Overlaps(IEnumerable<T>): bool; SetEquals(IEnumerable<T>): bool; RemoveWhere(Predicate<T>): int; GetViewBetween(T, T): SortedSet<T>; SymmetricExceptWith(IEnumerable<T>); IsProperSubsetOf(IEnumerable<T>): bool; IsProperSupersetOf(IEnumerable<T>): bool; TryGetValue(T, out T): bool; CopyTo(T[]) = col_copyTo; Reverse(): IEnumerable<T>
class Lazy<T> = lazy
	new(Func<T>); Value: T; IsValueCreated: bool
struct Index = index
	new(int); new(int, bool); Value: int; IsFromEnd: bool; GetOffset(int): int; .operator implicit(int): Index = index_new; .Start: Index = index_first; .End: Index = index_end
class HashCode = hashcode
	new(); Add<T>(T); ToHashCode(): int; .Combine<A>(A): int; .Combine<A,B>(A, B): int; .Combine<A,B,C>(A, B, C): int; .Combine<A,B,C,D>(A, B, C, D): int; .Combine<A,B,C,D,E>(A, B, C, D, E): int; .Combine<A,B,C,D,E,F>(A, B, C, D, E, F): int
struct Range = range
	new(Index, Index); Start: Index; End: Index; GetOffsetAndLength(int): (int Offset, int Length); .All: Range = range_all; .StartAt(Index): Range; .EndAt(Index): Range
class Stopwatch = watch @System.Diagnostics
	.StartNew(): Stopwatch; new(); Start() = console_nothing; Stop() = console_nothing; Restart() = console_nothing; Reset() = console_nothing; ElapsedMilliseconds: long; ElapsedTicks: long = watch_elapsedMilliseconds
static Debug = debug
	Assert(bool); Assert(bool, String); WriteLine(Object) = console_nothing; Write(Object) = console_nothing; WriteLineIf(bool, Object) = console_nothing
static Thread = thread
	Sleep(int) = console_nothing
static GC = obj
	SuppressFinalize(Object) = console_nothing; Collect() = console_nothing
static Environment = env
	NewLine: String; Exit(int); TickCount: int
class Exception = exc
	Message: String; InnerException: Exception; StackTrace: String; Source: String = exc_stackTrace; ToString(): String; GetBaseException(): Exception; HelpLink: String = exc_stackTrace
exception SystemException : Exception
exception ApplicationException : Exception
exception ArithmeticException : SystemException
exception DivideByZeroException : ArithmeticException
exception OverflowException : ArithmeticException
exception ArgumentException : SystemException
	new(String message, String paramName) = exc_newArgument; new(String, String, Exception) = exc_newArgument; ParamName: String; .ThrowIfNullOrEmpty(String argument, String paramName=0) = exc_ifEmpty; .ThrowIfNullOrWhiteSpace(String argument, String paramName=0) = exc_ifBlank
exception ArgumentNullException : ArgumentException
	new(String paramName, String message) = exc_newNull; .ThrowIfNull(Object argument, String paramName=0) = exc_ifNull
exception ArgumentOutOfRangeException : ArgumentException
	new(String paramName, String message) = exc_newRange; new(String paramName, Object actualValue, String message) = exc_newRange; ActualValue: Object; .ThrowIfNegative<T>(T value, String paramName=0) = exc_ifNegative; .ThrowIfNegativeOrZero<T>(T value, String paramName=0) = exc_ifNotPositive; .ThrowIfZero<T>(T value, String paramName=0) = exc_ifZero; .ThrowIfGreaterThan<T>(T value, T other, String paramName=0) = exc_ifGreater; .ThrowIfLessThan<T>(T value, T other, String paramName=0) = exc_ifLess
exception InvalidOperationException : SystemException
exception ObjectDisposedException : InvalidOperationException
	new(String objectName, String message) = exc_newDisposed; ObjectName: String
exception NotSupportedException : SystemException
exception NotImplementedException : SystemException
exception NullReferenceException : SystemException
exception IndexOutOfRangeException : SystemException
exception InvalidCastException : SystemException
exception ArrayTypeMismatchException : SystemException
exception FormatException : SystemException
exception OutOfMemoryException : SystemException
exception StackOverflowException : SystemException
exception InsufficientExecutionStackException : SystemException
exception TimeoutException : SystemException
exception UnauthorizedAccessException : SystemException
exception KeyNotFoundException : SystemException @System.Collections.Generic
exception IOException : SystemException @System.IO
exception FileNotFoundException : IOException @System.IO
exception InvalidDataException : SystemException @System.IO
exception AggregateException : Exception
exception SwitchExpressionException : InvalidOperationException @System.Runtime.CompilerServices
static Enumerable = seq
	Range(int, int): IEnumerable<int>; Repeat<T>(T, int): IEnumerable<T>; Empty<T>(): IEnumerable<T>
	Where<T>(this IEnumerable<T>, Func<T,bool>): IEnumerable<T>; Where<T>(this IEnumerable<T>, Func<T,int,bool>): IEnumerable<T> = seq_whereIndex; Select<T,R>(this IEnumerable<T>, Func<T,R>): IEnumerable<R>; Select<T,R>(this IEnumerable<T>, Func<T,int,R>): IEnumerable<R> = seq_selectIndex; SelectMany<T,R>(this IEnumerable<T>, Func<T,IEnumerable<R>>): IEnumerable<R>; SelectMany<T,C,R>(this IEnumerable<T>, Func<T,IEnumerable<C>>, Func<T,C,R>): IEnumerable<R> = seq_selectManyWith
	Sum(this IEnumerable<int>): int = seq_sumInt; Sum(this IEnumerable<long>): long = seq_sumLong; Sum(this IEnumerable<double>): double; Sum(this IEnumerable<float>): float; Sum(this IEnumerable<decimal>): decimal; Sum(this IEnumerable<int?>): int? = seq_sumInt; Sum(this IEnumerable<double?>): double? = seq_sum; Sum(this IEnumerable<long?>): long? = seq_sumLong; Sum(this IEnumerable<float?>): float?; Sum(this IEnumerable<decimal?>): decimal?
	Sum<T>(this IEnumerable<T>, Func<T,int>): int = seq_sumInt; Sum<T>(this IEnumerable<T>, Func<T,long>): long = seq_sumLong; Sum<T>(this IEnumerable<T>, Func<T,double>): double; Sum<T>(this IEnumerable<T>, Func<T,float>): float; Sum<T>(this IEnumerable<T>, Func<T,decimal>): decimal; Sum<T>(this IEnumerable<T>, Func<T,int?>): int? = seq_sumInt; Sum<T>(this IEnumerable<T>, Func<T,long?>): long? = seq_sumLong; Sum<T>(this IEnumerable<T>, Func<T,double?>): double?; Sum<T>(this IEnumerable<T>, Func<T,decimal?>): decimal?
	Average(this IEnumerable<int>): double; Average(this IEnumerable<long>): double; Average(this IEnumerable<double>): double; Average(this IEnumerable<float>): float; Average(this IEnumerable<decimal>): decimal; Average<T>(this IEnumerable<T>, Func<T,int>): double; Average<T>(this IEnumerable<T>, Func<T,long>): double; Average<T>(this IEnumerable<T>, Func<T,double>): double; Average<T>(this IEnumerable<T>, Func<T,float>): float; Average<T>(this IEnumerable<T>, Func<T,decimal>): decimal; Average(this IEnumerable<int?>): double?; Average(this IEnumerable<long?>): double?; Average(this IEnumerable<double?>): double?; Average(this IEnumerable<float?>): float?; Average(this IEnumerable<decimal?>): decimal?; Average<T>(this IEnumerable<T>, Func<T,int?>): double?; Average<T>(this IEnumerable<T>, Func<T,long?>): double?; Average<T>(this IEnumerable<T>, Func<T,double?>): double?; Average<T>(this IEnumerable<T>, Func<T,decimal?>): decimal?
	Count<T>(this IEnumerable<T>): int; Count<T>(this IEnumerable<T>, Func<T,bool>): int; LongCount<T>(this IEnumerable<T>): long = seq_count; Any<T>(this IEnumerable<T>): bool; Any<T>(this IEnumerable<T>, Func<T,bool>): bool; All<T>(this IEnumerable<T>, Func<T,bool>): bool
	Min<T>(this IEnumerable<T>): T; Min<T,R>(this IEnumerable<T>, Func<T,R>): R; Max<T>(this IEnumerable<T>): T; Max<T,R>(this IEnumerable<T>, Func<T,R>): R; MinBy<T,K>(this IEnumerable<T>, Func<T,K>): T; MaxBy<T,K>(this IEnumerable<T>, Func<T,K>): T
	First<T>(this IEnumerable<T>): T; First<T>(this IEnumerable<T>, Func<T,bool>): T; FirstOrDefault<T>(this IEnumerable<T>): T; FirstOrDefault<T>(this IEnumerable<T>, T): T = seq_firstOr; FirstOrDefault<T>(this IEnumerable<T>, Func<T,bool>): T; FirstOrDefault<T>(this IEnumerable<T>, Func<T,bool>, T): T = seq_firstOr; Last<T>(this IEnumerable<T>): T; Last<T>(this IEnumerable<T>, Func<T,bool>): T; LastOrDefault<T>(this IEnumerable<T>): T; LastOrDefault<T>(this IEnumerable<T>, Func<T,bool>): T; LastOrDefault<T>(this IEnumerable<T>, T): T = seq_lastOr; LastOrDefault<T>(this IEnumerable<T>, Func<T,bool>, T): T = seq_lastOr; Single<T>(this IEnumerable<T>): T; Single<T>(this IEnumerable<T>, Func<T,bool>): T; SingleOrDefault<T>(this IEnumerable<T>): T; SingleOrDefault<T>(this IEnumerable<T>, Func<T,bool>): T; SingleOrDefault<T>(this IEnumerable<T>, T): T = seq_singleOr; SingleOrDefault<T>(this IEnumerable<T>, Func<T,bool>, T): T = seq_singleOr; ElementAt<T>(this IEnumerable<T>, int): T; ElementAt<T>(this IEnumerable<T>, Index): T = seq_elementAtIndex; ElementAtOrDefault<T>(this IEnumerable<T>, int): T; DefaultIfEmpty<T>(this IEnumerable<T>): IEnumerable<T>; DefaultIfEmpty<T>(this IEnumerable<T>, T): IEnumerable<T>
	OrderBy<T,K>(this IEnumerable<T>, Func<T,K>): IOrderedEnumerable<T>; OrderBy<T,K>(this IEnumerable<T>, Func<T,K>, IComparer<K>): IOrderedEnumerable<T>; OrderByDescending<T,K>(this IEnumerable<T>, Func<T,K>): IOrderedEnumerable<T>; OrderByDescending<T,K>(this IEnumerable<T>, Func<T,K>, IComparer<K>): IOrderedEnumerable<T>; ThenBy<T,K>(this IOrderedEnumerable<T>, Func<T,K>): IOrderedEnumerable<T>; ThenBy<T,K>(this IOrderedEnumerable<T>, Func<T,K>, IComparer<K>): IOrderedEnumerable<T>; ThenByDescending<T,K>(this IOrderedEnumerable<T>, Func<T,K>): IOrderedEnumerable<T>; Order<T>(this IEnumerable<T>): IOrderedEnumerable<T>; OrderDescending<T>(this IEnumerable<T>): IOrderedEnumerable<T>; Reverse<T>(this IEnumerable<T>): IEnumerable<T>
	Take<T>(this IEnumerable<T>, int): IEnumerable<T>; Take<T>(this IEnumerable<T>, Range): IEnumerable<T> = seq_takeRange; Skip<T>(this IEnumerable<T>, int): IEnumerable<T>; TakeLast<T>(this IEnumerable<T>, int): IEnumerable<T>; SkipLast<T>(this IEnumerable<T>, int): IEnumerable<T>; TakeWhile<T>(this IEnumerable<T>, Func<T,bool>): IEnumerable<T>; SkipWhile<T>(this IEnumerable<T>, Func<T,bool>): IEnumerable<T>; Distinct<T>(this IEnumerable<T>): IEnumerable<T>; Distinct<T>(this IEnumerable<T>, IEqualityComparer<T>): IEnumerable<T>; DistinctBy<T,K>(this IEnumerable<T>, Func<T,K>): IEnumerable<T>
	Concat<T>(this IEnumerable<T>, IEnumerable<T>): IEnumerable<T>; Append<T>(this IEnumerable<T>, T): IEnumerable<T>; Prepend<T>(this IEnumerable<T>, T): IEnumerable<T>; Union<T>(this IEnumerable<T>, IEnumerable<T>): IEnumerable<T>; Intersect<T>(this IEnumerable<T>, IEnumerable<T>): IEnumerable<T>; Except<T>(this IEnumerable<T>, IEnumerable<T>): IEnumerable<T>; Union<T>(this IEnumerable<T>, IEnumerable<T>, IEqualityComparer<T>): IEnumerable<T>; Intersect<T>(this IEnumerable<T>, IEnumerable<T>, IEqualityComparer<T>): IEnumerable<T>; Except<T>(this IEnumerable<T>, IEnumerable<T>, IEqualityComparer<T>): IEnumerable<T>; UnionBy<T,K>(this IEnumerable<T>, IEnumerable<T>, Func<T,K>): IEnumerable<T>; IntersectBy<T,K>(this IEnumerable<T>, IEnumerable<K>, Func<T,K>): IEnumerable<T>; ExceptBy<T,K>(this IEnumerable<T>, IEnumerable<K>, Func<T,K>): IEnumerable<T>
	Zip<A,B>(this IEnumerable<A>, IEnumerable<B>): IEnumerable<(A First, B Second)>; Zip<A,B,R>(this IEnumerable<A>, IEnumerable<B>, Func<A,B,R>): IEnumerable<R>; Index<T>(this IEnumerable<T>): IEnumerable<(int Index, T Item)>; Chunk<T>(this IEnumerable<T>, int): IEnumerable<T[]>
	GroupBy<T,K>(this IEnumerable<T>, Func<T,K>): IEnumerable<IGrouping<K,T>>; GroupBy<T,K,E>(this IEnumerable<T>, Func<T,K>, Func<T,E>): IEnumerable<IGrouping<K,E>>; GroupBy<T,K,R>(this IEnumerable<T>, Func<T,K>, Func<K,IEnumerable<T>,R>): IEnumerable<R> = seq_groupByResult; CountBy<T,K>(this IEnumerable<T>, Func<T,K>): IEnumerable<KeyValuePair<K,int>>; ToLookup<T,K>(this IEnumerable<T>, Func<T,K>): ILookup<K,T>
	Join<A,B,K,R>(this IEnumerable<A>, IEnumerable<B>, Func<A,K>, Func<B,K>, Func<A,B,R>): IEnumerable<R>; GroupJoin<A,B,K,R>(this IEnumerable<A>, IEnumerable<B>, Func<A,K>, Func<B,K>, Func<A,IEnumerable<B>,R>): IEnumerable<R>
	Aggregate<T>(this IEnumerable<T>, Func<T,T,T>): T; Aggregate<T,A>(this IEnumerable<T>, A, Func<A,T,A>): A = seq_fold; Aggregate<T,A,R>(this IEnumerable<T>, A, Func<A,T,A>, Func<A,R>): R = seq_fold; Contains<T>(this IEnumerable<T>, T): bool; SequenceEqual<T>(this IEnumerable<T>, IEnumerable<T>): bool
	ToList<T>(this IEnumerable<T>): List<T>; ToArray<T>(this IEnumerable<T>): T[]; ToHashSet<T>(this IEnumerable<T>): HashSet<T>; ToDictionary<T,K>(this IEnumerable<T>, Func<T,K>): Dictionary<K,T>; ToDictionary<T,K,V>(this IEnumerable<T>, Func<T,K>, Func<T,V>): Dictionary<K,V>; ToDictionary<K,V>(this IEnumerable<KeyValuePair<K,V>>): Dictionary<K,V> = seq_toDictionaryPairs; ToDictionary<K,V>(this IEnumerable<(K, V)>): Dictionary<K,V> = seq_toDictionaryPairs; AsEnumerable<T>(this IEnumerable<T>): IEnumerable<T>; Cast<R>(this IEnumerable): IEnumerable<R>; OfType<R>(this IEnumerable): IEnumerable<R>
static CollectionExtensions = map
	GetValueOrDefault<K,V>(this IReadOnlyDictionary<K,V>, K): V; GetValueOrDefault<K,V>(this IReadOnlyDictionary<K,V>, K, V): V
struct Vec2 = vec
	new(double, double); new(); X: double rw; Y: double rw; Add(Vec2): Vec2; Sub(Vec2): Vec2; Scale(double): Vec2; Length(): double; Normalized(): Vec2; Dot(Vec2): double
class Target = obj
	new() = obj_new
class Mage = game
	Shoot(Element, Vec2, int) = api; Shoot(Element, Vec2, int, double) = api; Heal(int) = api; Shield(int, double) = api; Dash(Vec2) = api; RecoverMana(int) = api; Hp(): int = api; MaxHp(): int = api; Mana(): int = api; MaxMana(): int = api; Pos(): Vec2 = api; Facing(): Vec2 = api
class Enemy = game
	Hp(): int = api; MaxHp(): int = api; Pos(): Vec2 = api; Weakness(): Element = api; IsBoss(): bool = api
class World = game
	NearestEnemy(): Enemy = api; Enemies(): List<Enemy> = api; Time(): double = api; Distance(Vec2, Vec2): double = api; Summon() = api
class Familiar = game
	Pos(): Vec2 = api; Shoot(Element, Vec2, int) = api
class Damage = data
	new(); new(int amount, Element element, bool critical=0, int pierce=0); Amount: int rw = data_0; Element: Element rw = data_1; Critical: bool rw = data_2; Pierce: int rw = data_3
class Spell = data
	new(); new(bool hit, int damage, Element element, Target target); Hit: bool rw = data_0; Damage: int rw = data_1; Element: Element rw = data_2; Target: Target rw = data_3; Speed: double rw = data_4; Count: int rw = data_5
class Stats = data
	new(); new(int hp, int speed, int magic, int mana, int regen); Hp: int rw = data_0; Speed: int rw = data_1; Magic: int rw = data_2; Mana: int rw = data_3; Regen: int rw = data_4
static Functions = game
	Wait(double) = api; Rand(int, int): int = api; Level(): int = api; Print(Object) = console_writeLine
enum Element Arcane, Fire, Ice, Lightning, Earth, Poison, Wind, Light, Shadow
enum Event LowHp, EnemyKilled, ManaEmpty, Hit, Cast, Dash, LevelUp, ShieldBlock, PreciseHit
"""
