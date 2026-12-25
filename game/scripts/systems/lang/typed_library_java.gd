extends RefCounted
## Popis knihovny Javy, zápis vysvětluje typed_library.gd. Funkce s předponou "jlist|list" se nejdřív hledá jako jlist_….

const ALIASES := {}
const TEXT := """
class Object = jobj|obj
	new() = obj_new; equals(Object): bool; hashCode(): int; toString(): String; getClass(): Class<*>
class Class<T> = type
	getSimpleName(): String = type_name; getName(): String = type_fullName; isInstance(Object): bool; cast(Object): T; getSuperclass(): Class<*>; isInterface(): bool; isRecord(): bool; isEnum(): bool; getEnumConstants(): T[]
class Enum<E> : Comparable<E> = enum
	name(): String; ordinal(): int; compareTo(E): int; getDeclaringClass(): Class<E>; equals(Object): bool = obj_equals; .valueOf<T>(Class<T>, String): T = enum_valueOfClass
class Record = jobj|obj
interface Comparable<T>
	!compareTo(T): int = any_compareTo
interface CharSequence = jstr|str
	length(): int; charAt(int): char; isEmpty(): bool; toString(): String = obj_toString; chars(): IntStream; subSequence(int, int): CharSequence = jstr_substring
interface Runnable
	!run()
interface Callable<V> @java.util.concurrent
	!call(): V throws Exception
interface AutoCloseable
	!close() = any_dispose throws Exception
interface Closeable : AutoCloseable @java.io
	!close() = any_dispose throws IOException
interface Cloneable
interface Serializable @java.io
interface Iterator<E> = jiter|iter @java.util
	!hasNext(): bool; !next(): E; remove(); forEachRemaining(Consumer<-E>)
interface ListIterator<E> : Iterator<E> = jiter|iter @java.util
	hasNext(): bool; next(): E; hasPrevious(): bool; previous(): E; nextIndex(): int; previousIndex(): int; set(E); add(E); remove()
interface Iterable<T> = jcol|col
	!iterator(): Iterator<T>; forEach(Consumer<-T>)
interface Collection<E> : Iterable<E> = jcol|col @java.util
	iterator(): Iterator<E>; size(): int = col_count; isEmpty(): bool; contains(Object): bool; add(E): bool; remove(Object): bool; addAll(Collection<+E>): bool; removeAll(Collection<*>): bool; retainAll(Collection<*>): bool; containsAll(Collection<*>): bool; clear(); removeIf(Predicate<-E>): bool; toArray(): Object[]; toArray<T>(T[]): T[]; toArray<T>(IntFunction<T[]>): T[] = jcol_toArrayBy; stream(): Stream<E> = seq_stream; parallelStream(): Stream<E> = seq_stream; hashCode(): int = obj_hashCode; equals(Object): bool = obj_equals
interface SequencedCollection<E> : Collection<E> = jlist|list @java.util
	getFirst(): E; getLast(): E; removeFirst(): E; removeLast(): E; addFirst(E); addLast(E); reversed(): Collection<E> = jlist_reversed
interface List<E> : SequencedCollection<E> = jlist|list @java.util
	get(int): E; set(int, E): E; add(E): bool = jcol_add; add(int, E) = jlist_insert; remove(int): E = jlist_removeAt; remove(Object): bool = jcol_remove; indexOf(Object): int; lastIndexOf(Object): int; sort(Comparator<-E>); subList(int, int): List<E>; replaceAll(UnaryOperator<E>); addAll(int, Collection<+E>): bool = jlist_addAllAt; addAll(Collection<+E>): bool = jcol_addAll; listIterator(): ListIterator<E>; listIterator(int): ListIterator<E>; reversed(): List<E>
	.of<T>(): List<T>; .of<T>(T): List<T>; .of<T>(T, T): List<T>; .of<T>(T, T, T): List<T>; .of<T>(T...): List<T>; .copyOf<T>(Collection<+T>): List<T>
class AbstractCollection<E> : Collection<E> = jcol|col @java.util
class AbstractList<E> : List<E> = jlist|list @java.util
class ArrayList<E> : AbstractList<E> = jlist|list @java.util
	new(); new(int); new(Collection<+E>); ensureCapacity(int) = console_nothing; trimToSize() = console_nothing; clone(): Object
class Vector<E> : AbstractList<E> = jlist|list @java.util
	new(); new(int); new(Collection<+E>)
class Stack<E> : Vector<E> = jstack|stack @java.util
	new(); elementAt(int): E = jlist_get; firstElement(): E = jlist_getFirst; lastElement(): E = jlist_getLast; addElement(E) = jcol_add; removeAllElements() = jcol_clear; push(E): E; pop(): E; peek(): E; empty(): bool; search(Object): int
interface Queue<E> : Collection<E> = jqueue|queue @java.util
	offer(E): bool; poll(): E; peek(): E; remove(): E; element(): E; remove(Object): bool = jcol_remove
interface Deque<E> : Queue<E>, SequencedCollection<E> = jqueue|queue @java.util
	offerFirst(E): bool; offerLast(E): bool; pollFirst(): E; pollLast(): E; peekFirst(): E; peekLast(): E; push(E); pop(): E; descendingIterator(): Iterator<E>; removeFirstOccurrence(Object): bool = jcol_remove; removeLastOccurrence(Object): bool; reversed(): Deque<E> = jlist_reversed
class LinkedList<E> : AbstractList<E>, Deque<E> = jlist|list @java.util
	new(); new(Collection<+E>); reversed(): LinkedList<E>; clone(): Object
class ArrayDeque<E> : AbstractCollection<E>, Deque<E> = jqueue|queue @java.util
	new(); new(int); new(Collection<+E>)
class PriorityQueue<E> : AbstractCollection<E>, Queue<E> = jheap|heap @java.util
	new(); new(int); new(Comparator<-E>); new(int, Comparator<-E>); new(Collection<+E>)
interface Set<E> : Collection<E> = jset|set @java.util
	.of<T>(): Set<T>; .of<T>(T): Set<T>; .of<T>(T, T): Set<T>; .of<T>(T...): Set<T>; .copyOf<T>(Collection<+T>): Set<T>
interface SortedSet<E> : Set<E> = jset|set @java.util
	first(): E; last(): E; headSet(E): SortedSet<E>; tailSet(E): SortedSet<E>; subSet(E, E): SortedSet<E>; getFirst(): E = jset_first; getLast(): E = jset_last; removeFirst(): E; removeLast(): E
interface NavigableSet<E> : SortedSet<E> = jset|set @java.util
	floor(E): E; ceiling(E): E; lower(E): E; higher(E): E; pollFirst(): E; pollLast(): E; descendingSet(): NavigableSet<E>; reversed(): NavigableSet<E>; descendingIterator(): Iterator<E>; headSet(E, bool): NavigableSet<E>; tailSet(E, bool): NavigableSet<E>; subSet(E, bool, E, bool): NavigableSet<E>; headSet(E): SortedSet<E>; tailSet(E): SortedSet<E>; subSet(E, E): SortedSet<E>
class AbstractSet<E> : AbstractCollection<E>, Set<E> = jset|set @java.util
class HashSet<E> : AbstractSet<E> = jset|set @java.util
	clone(): Object; new(); new(int); new(Collection<+E>)
class LinkedHashSet<E> : HashSet<E> = jset|set @java.util
	new() = jset_newLinked; new(int) = jset_newLinked; new(Collection<+E>) = jset_newLinked; getFirst(): E = jset_first; getLast(): E = jset_last; addFirst(E); addLast(E); removeFirst(): E; removeLast(): E; reversed(): Set<E>
class TreeSet<E> : AbstractSet<E>, NavigableSet<E> = jset|set @java.util
	clone(): Object; new() = jset_newSorted; new(Comparator<-E>) = jset_newSorted; new(Collection<+E>) = jset_newSorted
class EnumSet<E> : AbstractSet<E> = jset|set @java.util
	.noneOf<T>(Class<T>): EnumSet<T>; .allOf<T>(Class<T>): EnumSet<T>; .of<T>(T, T...): EnumSet<T> = jset_enumOf; .copyOf<T>(Collection<T>): EnumSet<T> = jset_enumCopy; .range<T>(T, T): EnumSet<T> = jset_enumRange; .complementOf<T>(EnumSet<T>): EnumSet<T> = jset_enumRest
interface Map<K,V> = jmap|map @java.util
	get(Object): V; put(K, V): V; getOrDefault(Object, V): V; containsKey(Object): bool; containsValue(Object): bool; remove(Object): V; remove(Object, Object): bool = jmap_removePair; putIfAbsent(K, V): V; putAll(Map<+K,+V>); size(): int = map_count; isEmpty(): bool; clear(); keySet(): Set<K>; values(): Collection<V>; entrySet(): Set<Map.Entry<K,V>>; computeIfAbsent(K, Function<-K,+V>): V; computeIfPresent(K, BiFunction<-K,-V,+V>): V; compute(K, BiFunction<-K,-V,+V>): V; merge(K, V, BiFunction<-V,-V,+V>): V; forEach(BiConsumer<-K,-V>); replaceAll(BiFunction<-K,-V,+V>); replace(K, V): V; replace(K, V, V): bool = jmap_replacePair; hashCode(): int = obj_hashCode; equals(Object): bool = obj_equals
	.of<A,B>(): Map<A,B>; .of<A,B>(A, B): Map<A,B>; .of<A,B>(A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B): Map<A,B>; .of<A,B>(A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B, A, B): Map<A,B>; .copyOf<A,B>(Map<+A,+B>): Map<A,B>; .entry<A,B>(A, B): Map.Entry<A,B>; .ofEntries<A,B>(Map.Entry<+A,+B>...): Map<A,B>
interface Map.Entry<K,V> = entry @java.util.Map
	getKey(): K = entry_key; getValue(): V = entry_value; setValue(V): V; .comparingByKey<A:Comparable<-A>,B>(): Comparator<Map.Entry<A,B>>; .comparingByValue<A,B:Comparable<-B>>(): Comparator<Map.Entry<A,B>>; .comparingByKey<A,B>(Comparator<-A>): Comparator<Map.Entry<A,B>>; .comparingByValue<A,B>(Comparator<-B>): Comparator<Map.Entry<A,B>>
class AbstractMap<K,V> : Map<K,V> = jmap|map @java.util
class AbstractMap.SimpleEntry<K,V> : Map.Entry<K,V> = entry @java.util.AbstractMap
	new(K, V)
interface SortedMap<K,V> : Map<K,V> = jmap|map @java.util
	firstKey(): K; lastKey(): K; headMap(K): SortedMap<K,V>; tailMap(K): SortedMap<K,V>; subMap(K, K): SortedMap<K,V>
interface NavigableMap<K,V> : SortedMap<K,V> = jmap|map @java.util
	firstEntry(): Map.Entry<K,V>; lastEntry(): Map.Entry<K,V>; floorKey(K): K; ceilingKey(K): K; lowerKey(K): K; higherKey(K): K; floorEntry(K): Map.Entry<K,V>; ceilingEntry(K): Map.Entry<K,V>; lowerEntry(K): Map.Entry<K,V>; higherEntry(K): Map.Entry<K,V>; pollFirstEntry(): Map.Entry<K,V>; pollLastEntry(): Map.Entry<K,V>; descendingMap(): NavigableMap<K,V>; descendingKeySet(): NavigableSet<K>; navigableKeySet(): NavigableSet<K>; headMap(K, bool): NavigableMap<K,V>; subMap(K, bool, K, bool): NavigableMap<K,V> = jmap_subMapBy; tailMap(K, bool): NavigableMap<K,V>; headMap(K): SortedMap<K,V>; tailMap(K): SortedMap<K,V>
class HashMap<K,V> : AbstractMap<K,V> = jmap|map @java.util
	clone(): Object; new(); new(int); new(int, float); new(Map<+K,+V>)
class LinkedHashMap<K,V> : HashMap<K,V> = jmap|map @java.util
	new() = jmap_newLinked; new(int) = jmap_newLinked; new(int, float) = jmap_newLinked; new(int, float, bool) = jmap_newLinked; new(Map<+K,+V>) = jmap_newLinked; firstEntry(): Map.Entry<K,V>; lastEntry(): Map.Entry<K,V>; pollFirstEntry(): Map.Entry<K,V>; pollLastEntry(): Map.Entry<K,V>; putFirst(K, V): V; putLast(K, V): V; reversed(): Map<K,V>; #removeEldestEntry(Map.Entry<K,V>): bool
class TreeMap<K,V> : AbstractMap<K,V>, NavigableMap<K,V> = jmap|map @java.util
	clone(): Object; reversed(): NavigableMap<K,V>; new() = jmap_newSorted; new(Comparator<-K>) = jmap_newSorted; new(Map<+K,+V>) = jmap_newSorted
class EnumMap<K,V> : AbstractMap<K,V> = jmap|map @java.util
	new(Class<K>) = jmap_newSorted; new(Map<K,+V>) = jmap_newSorted
class Hashtable<K,V> : AbstractMap<K,V> = jmap|map @java.util
	new()
class ConcurrentHashMap<K,V> : AbstractMap<K,V> = jmap|map @java.util.concurrent
	new()
interface Comparator<T> = jcomparator|comparator @java.util
	!compare(T, T): int = any_compare; reversed(): Comparator<T>; thenComparing(Comparator<-T>): Comparator<T>; thenComparing<U:Comparable<-U>>(Function<-T,+U>): Comparator<T> = jcomparator_thenBy; thenComparing<U>(Function<-T,+U>, Comparator<-U>): Comparator<T> = jcomparator_thenBy; thenComparingInt(ToIntFunction<-T>): Comparator<T> = jcomparator_thenBy; thenComparingDouble(ToDoubleFunction<-T>): Comparator<T> = jcomparator_thenBy; thenComparingLong(ToLongFunction<-T>): Comparator<T> = jcomparator_thenBy
	.comparing<T,U:Comparable<-U>>(Function<-T,+U>): Comparator<T>; .comparing<T,U>(Function<-T,+U>, Comparator<-U>): Comparator<T>; .comparingInt<T>(ToIntFunction<-T>): Comparator<T> = jcomparator_comparing; .comparingDouble<T>(ToDoubleFunction<-T>): Comparator<T> = jcomparator_comparing; .comparingLong<T>(ToLongFunction<-T>): Comparator<T> = jcomparator_comparing; .naturalOrder<T:Comparable<-T>>(): Comparator<T>; .reverseOrder<T:Comparable<-T>>(): Comparator<T>; .nullsFirst<T>(Comparator<-T>): Comparator<T>; .nullsLast<T>(Comparator<-T>): Comparator<T>
interface Function<T,R> = fun @java.util.function
	!apply(T): R; andThen<V>(Function<-R,+V>): Function<T,V>; compose<V>(Function<-V,+T>): Function<V,R>; .identity<A>(): Function<A,A>
interface BiFunction<T,U,R> = fun @java.util.function
	!apply(T, U): R; andThen<V>(Function<-R,+V>): BiFunction<T,U,V>
interface UnaryOperator<T> : Function<T,T> = fun @java.util.function
	.identity<A>(): UnaryOperator<A>
interface BinaryOperator<T> : BiFunction<T,T,T> = fun @java.util.function
	.minBy<A>(Comparator<-A>): BinaryOperator<A>; .maxBy<A>(Comparator<-A>): BinaryOperator<A>
interface Predicate<T> = fun @java.util.function
	!test(T): bool; and(Predicate<-T>): Predicate<T>; or(Predicate<-T>): Predicate<T>; negate(): Predicate<T>; .not<A>(Predicate<-A>): Predicate<A> = fun_negateOf; .isEqual<A>(Object): Predicate<A>
interface BiPredicate<T,U> = fun @java.util.function
	!test(T, U): bool; and(BiPredicate<-T,-U>): BiPredicate<T,U>; or(BiPredicate<-T,-U>): BiPredicate<T,U>; negate(): BiPredicate<T,U>
interface Supplier<T> @java.util.function
	!get(): T
interface Consumer<T> = fun @java.util.function
	!accept(T); andThen(Consumer<-T>): Consumer<T> = fun_both
interface BiConsumer<T,U> = fun @java.util.function
	!accept(T, U); andThen(BiConsumer<-T,-U>): BiConsumer<T,U> = fun_both
interface IntFunction<R> @java.util.function
	!apply(int): R
interface IntPredicate = fun @java.util.function
	!test(int): bool; and(IntPredicate): IntPredicate; or(IntPredicate): IntPredicate; negate(): IntPredicate
interface IntUnaryOperator = fun @java.util.function
	!applyAsInt(int): int; .identity(): IntUnaryOperator; andThen(IntUnaryOperator): IntUnaryOperator; compose(IntUnaryOperator): IntUnaryOperator
interface IntBinaryOperator @java.util.function
	!applyAsInt(int, int): int
interface IntConsumer = fun @java.util.function
	!accept(int); andThen(IntConsumer): IntConsumer = fun_both
interface IntSupplier @java.util.function
	!getAsInt(): int
interface IntToDoubleFunction @java.util.function
	!applyAsDouble(int): double
interface IntToLongFunction @java.util.function
	!applyAsLong(int): long
interface ToIntFunction<T> @java.util.function
	!applyAsInt(T): int
interface ToLongFunction<T> @java.util.function
	!applyAsLong(T): long
interface ToDoubleFunction<T> @java.util.function
	!applyAsDouble(T): double
interface ToIntBiFunction<T,U> @java.util.function
	!applyAsInt(T, U): int
interface ToDoubleBiFunction<T,U> @java.util.function
	!applyAsDouble(T, U): double
interface LongFunction<R> @java.util.function
	!apply(long): R
interface LongPredicate = fun @java.util.function
	!test(long): bool; and(LongPredicate): LongPredicate; or(LongPredicate): LongPredicate; negate(): LongPredicate
interface LongUnaryOperator = fun @java.util.function
	!applyAsLong(long): long; .identity(): LongUnaryOperator; andThen(LongUnaryOperator): LongUnaryOperator; compose(LongUnaryOperator): LongUnaryOperator
interface LongBinaryOperator @java.util.function
	!applyAsLong(long, long): long
interface LongToIntFunction @java.util.function
	!applyAsInt(long): int
interface LongToDoubleFunction @java.util.function
	!applyAsDouble(long): double
interface DoubleToLongFunction @java.util.function
	!applyAsLong(double): long
interface LongConsumer = fun @java.util.function
	!accept(long); andThen(LongConsumer): LongConsumer = fun_both
interface LongSupplier @java.util.function
	!getAsLong(): long
interface DoubleFunction<R> @java.util.function
	!apply(double): R
interface DoublePredicate = fun @java.util.function
	!test(double): bool; and(DoublePredicate): DoublePredicate; or(DoublePredicate): DoublePredicate; negate(): DoublePredicate
interface DoubleUnaryOperator = fun @java.util.function
	!applyAsDouble(double): double; .identity(): DoubleUnaryOperator; andThen(DoubleUnaryOperator): DoubleUnaryOperator; compose(DoubleUnaryOperator): DoubleUnaryOperator
interface DoubleBinaryOperator @java.util.function
	!applyAsDouble(double, double): double
interface DoubleConsumer = fun @java.util.function
	!accept(double); andThen(DoubleConsumer): DoubleConsumer = fun_both
interface DoubleSupplier @java.util.function
	!getAsDouble(): double
interface DoubleToIntFunction @java.util.function
	!applyAsInt(double): int
interface BooleanSupplier @java.util.function
	!getAsBoolean(): bool
class Number = jnum|num
	intValue(): int; longValue(): long; doubleValue(): double; floatValue(): float; shortValue(): short; byteValue(): byte
class Integer : Number, Comparable<Integer> = jnum|num
	.MAX_VALUE: int = 2147483647; .MIN_VALUE: int = -2147483648; .parseInt(String): int = num_parseInt; .parseInt(String, int): int = jnum_parseBase; .valueOf(int): Integer = conv_same; .valueOf(String): Integer = num_parseInt; .valueOf(String, int): Integer = jnum_parseBase; .toString(int): String = obj_text; .toString(int, int): String = jnum_toBase; .toBinaryString(int): String; .toHexString(int): String; .toOctalString(int): String; .compare(int, int): int = any_compare; .max(int, int): int = math_max; .min(int, int): int = math_min; .sum(int, int): int; .signum(int): int = math_sign; .bitCount(int): int; .reverse(int): int; .hashCode(int): int = any_hashBy; .highestOneBit(int): int; .numberOfTrailingZeros(int): int; .numberOfLeadingZeros(int): int; .SIZE: int = 32; .BYTES: int = 4; .lowestOneBit(int): int = bits_lowest; .rotateLeft(int, int): int = bits_rotateLeft; .rotateRight(int, int): int = bits_rotateRight; .reverseBytes(int): int = bits_reverseBytes; .compareUnsigned(int, int): int = bits_compareUnsigned; .toUnsignedString(int): String = bits_unsignedText; .toUnsignedLong(int): long = bits_toLong; .divideUnsigned(int, int): int = bits_divideUnsigned; .remainderUnsigned(int, int): int = bits_remainderUnsigned; .parseUnsignedInt(String): int = bits_parseUnsigned; .parseUnsignedInt(String, int): int = bits_parseUnsigned; .decode(String): Integer = bits_decode
	compareTo(Integer): int = any_compareTo; equals(Object): bool = obj_equals; toString(): String = obj_toString; hashCode(): int = obj_hashCode
class Long : Number, Comparable<Long> = jnum|num
	.MAX_VALUE: long = 9223372036854775807; .MIN_VALUE: long = -9223372036854775808; .parseLong(String): long = num_parseLong; .valueOf(long): Long = conv_same; .valueOf(String): Long = num_parseLong; .valueOf(String, int): Long = jnum_parseBaseLong; .toString(long): String = obj_text; .toString(long, int): String = jnum_toBase; .parseLong(String, int): long = jnum_parseBaseLong; .compare(long, long): int = any_compare; .max(long, long): long = math_max; .min(long, long): long = math_min; .sum(long, long): long = jnum_sumLong; .toBinaryString(long): String = jnum_toBinaryLong; .toHexString(long): String = jnum_toHexLong; .bitCount(long): int = jnum_bitCountLong; .hashCode(long): int = jnum_hashLong; .signum(long): int = math_sign; .SIZE: int = 64; .BYTES: int = 8; .lowestOneBit(long): long = bits_lowest; .rotateLeft(long, int): long = bits_rotateLeft; .rotateRight(long, int): long = bits_rotateRight; .reverseBytes(long): long = bits_reverseBytes; .compareUnsigned(long, long): int = bits_compareUnsigned; .toUnsignedString(long): String = bits_unsignedTextLong; .highestOneBit(long): long = bits_highestLong; .numberOfTrailingZeros(long): int = bits_trailingLong; .numberOfLeadingZeros(long): int = bits_leadingLong; .reverse(long): long = bits_reverseLong
	compareTo(Long): int = any_compareTo; equals(Object): bool = jnum_equalsLong; toString(): String = obj_toString; hashCode(): int = jnum_hashLong
class Double : Number, Comparable<Double> = jnum|num
	.MAX_VALUE: double = 1.7976931348623157e308; .MIN_VALUE: double = num_epsilon; .POSITIVE_INFINITY: double = num_infinity; .NEGATIVE_INFINITY: double = num_negativeInfinity; .NaN: double = num_nan; .parseDouble(String): double = num_parseDouble; .valueOf(double): Double = conv_same; .valueOf(String): Double = num_parseDouble; .toString(double): String = obj_text; .compare(double, double): int = any_compare; .max(double, double): double = math_max; .min(double, double): double = math_min; .sum(double, double): double = jnum_sumDouble; .isNaN(double): bool; .isInfinite(double): bool = num_isInfinity; .isFinite(double): bool; .hashCode(double): int = any_hashBy; .SIZE: int = 64; .BYTES: int = 8; .doubleToLongBits(double): long; .longBitsToDouble(long): double
	compareTo(Double): int = any_compareTo; equals(Object): bool = obj_equals; toString(): String = obj_toString; isNaN(): bool; isInfinite(): bool = num_isInfinity; hashCode(): int = obj_hashCode
class Float : Number, Comparable<Float> = jnum|num
	.MAX_VALUE: float = 3.4028234663852886e38; .MIN_VALUE: float = 1.401298464324817e-45; .parseFloat(String): float = num_parseFloat; .valueOf(float): Float = conv_same; .valueOf(String): Float = num_parseFloat; .toString(float): String = obj_text; .hashCode(float): int = any_hashBy; .compare(float, float): int = any_compare; .max(float, float): float = math_max; .min(float, float): float = math_min; .sum(float, float): float = jnum_sumFloat; .isNaN(float): bool; .POSITIVE_INFINITY: float = num_infinityFloat; .NEGATIVE_INFINITY: float = num_negativeInfinityFloat; .NaN: float = num_nanFloat; .isInfinite(float): bool = num_isInfinity; .isFinite(float): bool; isNaN(): bool; isInfinite(): bool = num_isInfinity; hashCode(): int = obj_hashCode; .SIZE: int = 32; .BYTES: int = 4
	compareTo(Float): int = any_compareTo; equals(Object): bool = obj_equals; toString(): String = obj_toString
class Short : Number, Comparable<Short> = jnum|num
	.MAX_VALUE: short = 32767; .MIN_VALUE: short = -32768; .parseShort(String): short = num_parseShort; .valueOf(short): Short = conv_same; .toString(short): String = obj_text; .hashCode(short): int = any_hashBy; .compare(short, short): int = jnum_difference; compareTo(Short): int = jnum_difference; toString(): String = obj_toString; .SIZE: int = 16; .BYTES: int = 2; .valueOf(String): Short = num_parseShort; .toUnsignedInt(short): int = jnum_unsignedShort; equals(Object): bool = jnum_equalsShort; hashCode(): int = obj_hashCode
class Byte : Number, Comparable<Byte> = jnum|num
	.MAX_VALUE: byte = 127; .MIN_VALUE: byte = -128; .parseByte(String): byte = num_parseSbyte; .valueOf(byte): Byte = conv_same; .toUnsignedInt(byte): int; .toString(byte): String = obj_text; .hashCode(byte): int = any_hashBy; .compare(byte, byte): int = jnum_difference; compareTo(Byte): int = jnum_difference; toString(): String = obj_toString; .SIZE: int = 8; .BYTES: int = 1; .valueOf(String): Byte = num_parseSbyte; equals(Object): bool = jnum_equalsByte; hashCode(): int = obj_hashCode
class Boolean : Comparable<Boolean> = jnum|num
	.TRUE: Boolean = jnum_yes; .FALSE: Boolean = jnum_no; .parseBoolean(String): bool; .valueOf(bool): Boolean = conv_same; .valueOf(String): Boolean = jnum_parseBoolean; .toString(bool): String = obj_text; .hashCode(bool): int = any_hashBy; .compare(bool, bool): int = any_compare; .logicalAnd(bool, bool): bool; .logicalOr(bool, bool): bool; .logicalXor(bool, bool): bool; compareTo(Boolean): int = any_compareTo; equals(Object): bool = obj_equals; booleanValue(): bool = conv_receiver; toString(): String = obj_toString; hashCode(): int = obj_hashCode
class Character : Comparable<Character> = jchr|chr
	.isLetter(char): bool; .isDigit(char): bool; .isLetterOrDigit(char): bool; .isAlphabetic(int): bool = chr_isLetter; .isWhitespace(char): bool = chr_isWhiteSpace; .isSpaceChar(char): bool = chr_isSeparator; .isUpperCase(char): bool = chr_isUpper; .isLowerCase(char): bool = chr_isLower; .toUpperCase(char): char = chr_toUpper; .toLowerCase(char): char = chr_toLower; .getNumericValue(char): int; .isLetter(int): bool; .isDigit(int): bool; .isLetterOrDigit(int): bool; .isWhitespace(int): bool = chr_isWhiteSpace; .isUpperCase(int): bool = chr_isUpper; .isLowerCase(int): bool = chr_isLower; .toUpperCase(int): int = jchr_toUpperCode; .toLowerCase(int): int = jchr_toLowerCode; .toString(char): String = obj_text; .toString(int): String = jchr_fromCode; .valueOf(char): Character = conv_same; .compare(char, char): int; .digit(char, int): int; .forDigit(int, int): char; .toChars(int): char[]; .hashCode(char): int = any_hashBy; .MAX_VALUE: char = 65535; .MIN_VALUE: char = 0
	charValue(): char = conv_receiver; compareTo(Character): int = jchr_compare; equals(Object): bool = obj_equals; toString(): String = obj_toString; hashCode(): int = obj_hashCode
class String : CharSequence, Comparable<String> = jstr|str
	new() = jstr_new; new(String) = jstr_new; new(char[]) = str_newChars; new(char[], int, int) = str_newChars; new(StringBuilder) = jstr_new; indexOf(String, int, int): int = str_indexOfPart; indexOf(int, int, int): int = str_indexOfPart; toUpperCase(Locale): String = str_toUpper; toLowerCase(Locale): String = str_toLower; getBytes(): byte[]; getBytes(Charset): byte[]; new(byte[]) = jstr_newBytes; new(byte[], Charset) = jstr_newBytes; transform<R>(Function<-String,+R>): R; regionMatches(int, String, int, int): bool; regionMatches(bool, int, String, int, int): bool; codePoints(): IntStream = jstr_chars
	substring(int): String; substring(int, int): String; indexOf(String): int; indexOf(int): int; indexOf(String, int): int; indexOf(int, int): int; lastIndexOf(String): int; lastIndexOf(int): int; lastIndexOf(String, int): int; lastIndexOf(int, int): int; contains(CharSequence): bool; startsWith(String): bool; startsWith(String, int): bool; endsWith(String): bool
	toUpperCase(): String = str_toUpper; toLowerCase(): String = str_toLower; trim(): String; strip(): String = str_trim; stripLeading(): String = str_trimStart; stripTrailing(): String = str_trimEnd; isBlank(): bool; replace(char, char): String; replace(CharSequence, CharSequence): String; replaceAll(String, String): String; replaceFirst(String, String): String; split(String): String[]; split(String, int): String[]; toCharArray(): char[]; chars(): IntStream; concat(String): String; repeat(int): String; compareTo(String): int = any_compareTo; compareToIgnoreCase(String): int; equals(Object): bool = obj_equals; equalsIgnoreCase(String): bool; hashCode(): int = obj_hashCode; toString(): String = obj_toString; formatted(Object...): String; matches(String): bool; contentEquals(CharSequence): bool; lines(): Stream<String>; intern(): String; codePointAt(int): int; indent(int): String; stripIndent(): String = str_clone
	.valueOf(Object): String; .valueOf(char[]): String = str_ofChars; .valueOf(int): String; .valueOf(long): String; .valueOf(double): String; .valueOf(float): String; .valueOf(char): String; .valueOf(bool): String; .copyValueOf(char[]): String = str_ofChars; .valueOf(char[], int, int): String = str_newChars; .copyValueOf(char[], int, int): String = str_newChars; .format(String, Object...): String; .join(CharSequence, CharSequence...): String; .join(CharSequence, Iterable<+CharSequence>): String; .CASE_INSENSITIVE_ORDER: Comparator<String> = comparer_ordinalIgnoreCase
class StringBuilder : CharSequence, Comparable<StringBuilder> = jsb|sb
	new(); new(int); new(String); append(String): StringBuilder; append(char): StringBuilder; append(int): StringBuilder; append(long): StringBuilder; append(double): StringBuilder; append(float): StringBuilder; append(bool): StringBuilder; append(char[]): StringBuilder; append(Object): StringBuilder; append(CharSequence, int, int): StringBuilder = jsb_appendPart; insert(int, String): StringBuilder; insert(int, char): StringBuilder; insert(int, int): StringBuilder; insert(int, double): StringBuilder; insert(int, Object): StringBuilder; reverse(): StringBuilder; deleteCharAt(int): StringBuilder; delete(int, int): StringBuilder; replace(int, int, String): StringBuilder; setCharAt(int, char); setLength(int); length(): int; charAt(int): char; indexOf(String): int; indexOf(String, int): int; lastIndexOf(String): int; toString(): String; substring(int): String; substring(int, int): String; capacity(): int; compareTo(StringBuilder): int = any_compareTo; repeat(CharSequence, int): StringBuilder; repeat(int, int): StringBuilder; lastIndexOf(String, int): int = jsb_lastIndexOfFrom; insert(int, long): StringBuilder; insert(int, bool): StringBuilder; insert(int, char[]): StringBuilder
class StringBuffer : StringBuilder = jsb|sb
	new(); new(int); new(String)
class StringJoiner = joiner @java.util
	new(CharSequence); new(CharSequence, CharSequence, CharSequence); add(CharSequence): StringJoiner; toString(): String; setEmptyValue(CharSequence): StringJoiner; length(): int
class Charset = obj @java.nio.charset
class StandardCharsets = obj @java.nio.charset
	.UTF_8: Charset = jstr_charset; .US_ASCII: Charset = jstr_charset; .UTF_16: Charset = jstr_charset
static Math = jmath|math
	PI: double = 3.141592653589793; E: double = 2.718281828459045; abs(int): int = jmath_absInt; abs(long): long = jmath_absLong; abs(float): float; abs(double): double; max(int, int): int; max(long, long): long; max(float, float): float; max(double, double): double; min(int, int): int; min(long, long): long; min(float, float): float; min(double, double): double; pow(double, double): double; sqrt(double): double; cbrt(double): double; floor(double): double; ceil(double): double = math_ceiling; round(double): long; round(float): int = jmath_roundFloat; rint(double): double; sin(double): double; cos(double): double; tan(double): double; asin(double): double; acos(double): double; atan(double): double; atan2(double, double): double; exp(double): double; log(double): double; log10(double): double; hypot(double, double): double; random(): double; signum(double): double; toRadians(double): double; toDegrees(double): double; TAU: double = 6.283185307179586; copySign(double, double): double = math_copySign; sinh(double): double; cosh(double): double; tanh(double): double; log1p(double): double = math_log1p; expm1(double): double = math_expm1; fma(double, double, double): double = math_fma; ceilMod(int, int): int; multiplyFull(int, int): long = math_bigMul; signum(float): float = jmath_signumFloat; clamp(float, float, float): float = math_clamp; nextUp(double): double; ulp(double): double
	floorDiv(int, int): int; floorDiv(long, long): long = jmath_floorDivLong; floorMod(int, int): int; floorMod(long, long): long; floorMod(long, int): int; floorMod(long, int): int; ceilDiv(int, int): int; ceilDiv(long, long): long = jmath_ceilDivLong; divideExact(int, int): int; divideExact(long, long): long = jmath_divideExactLong; addExact(int, int): int; addExact(long, long): long = jmath_addExactLong; subtractExact(int, int): int; subtractExact(long, long): long = jmath_subtractExactLong; multiplyExact(int, int): int; multiplyExact(long, long): long = jmath_multiplyExactLong; negateExact(int): int; incrementExact(int): int; decrementExact(int): int; toIntExact(long): int; absExact(int): int; clamp(long, int, int): int = math_clamp; clamp(double, double, double): double
class BigInteger : Number, Comparable<BigInteger> = big @java.math
	new(String); .valueOf(long): BigInteger; .ZERO: BigInteger; .ONE: BigInteger; .TWO: BigInteger; .TEN: BigInteger; add(BigInteger): BigInteger; subtract(BigInteger): BigInteger; multiply(BigInteger): BigInteger; divide(BigInteger): BigInteger; mod(BigInteger): BigInteger; remainder(BigInteger): BigInteger; pow(int): BigInteger; compareTo(BigInteger): int = any_compareTo; equals(Object): bool = obj_equals; negate(): BigInteger; abs(): BigInteger; signum(): int; max(BigInteger): BigInteger; min(BigInteger): BigInteger; gcd(BigInteger): BigInteger; toString(): String = obj_toString; longValueExact(): long = big_longValue; intValueExact(): int = big_intValue; isProbablePrime(int): bool; sqrt(): BigInteger; new(String, int) = big_newBase; toString(int): String = big_toBase; shiftLeft(int): BigInteger; shiftRight(int): BigInteger; and(BigInteger): BigInteger; or(BigInteger): BigInteger; xor(BigInteger): BigInteger; not(): BigInteger; testBit(int): bool; setBit(int): BigInteger; clearBit(int): BigInteger; flipBit(int): BigInteger; bitCount(): int; divideAndRemainder(BigInteger): BigInteger[]; modInverse(BigInteger): BigInteger; nextProbablePrime(): BigInteger; bitLength(): int; modPow(BigInteger, BigInteger): BigInteger
class BigDecimal : Number, Comparable<BigDecimal> = big @java.math
	new(String) = big_newDecimal; new(int) = big_newDecimal; new(long) = big_newDecimal; new(double) = big_newDecimal; .valueOf(double): BigDecimal = big_ofDouble; .valueOf(long): BigDecimal = big_ofLong; .ZERO: BigDecimal; .ONE: BigDecimal; .TEN: BigDecimal; add(BigDecimal): BigDecimal; subtract(BigDecimal): BigDecimal; multiply(BigDecimal): BigDecimal; divide(BigDecimal, RoundingMode): BigDecimal = big_divideBy; divide(BigDecimal, int, RoundingMode): BigDecimal = big_divideBy; divide(BigDecimal): BigDecimal = big_divideExact; setScale(int, RoundingMode): BigDecimal; setScale(int): BigDecimal; compareTo(BigDecimal): int = any_compareTo; equals(Object): bool = big_equalsScale; negate(): BigDecimal; abs(): BigDecimal; signum(): int; scale(): int; max(BigDecimal): BigDecimal; min(BigDecimal): BigDecimal; toString(): String = obj_toString; toPlainString(): String; new(BigInteger) = big_newWhole; new(BigInteger, int) = big_newWhole; .TWO: BigDecimal; .valueOf(long, int): BigDecimal = big_ofScaled; stripTrailingZeros(): BigDecimal; precision(): int; unscaledValue(): BigInteger; toBigInteger(): BigInteger; movePointLeft(int): BigDecimal; movePointRight(int): BigDecimal; remainder(BigDecimal): BigDecimal = big_remainderDecimal; pow(int): BigDecimal = big_powDecimal; round(MathContext): BigDecimal; add(BigDecimal, MathContext): BigDecimal = big_addRounded; subtract(BigDecimal, MathContext): BigDecimal = big_subtractRounded; multiply(BigDecimal, MathContext): BigDecimal = big_multiplyRounded; divide(BigDecimal, MathContext): BigDecimal = big_divideRounded; sqrt(MathContext): BigDecimal = big_sqrtRounded
class MathContext = context @java.math
	new(int); new(int, RoundingMode); .DECIMAL32: MathContext; .DECIMAL64: MathContext; .DECIMAL128: MathContext; .UNLIMITED: MathContext; getPrecision(): int
enum RoundingMode @java.math UP, DOWN, CEILING, FLOOR, HALF_UP, HALF_DOWN, HALF_EVEN, UNNECESSARY
static System = sys
	out: PrintStream; err: PrintStream; in: InputStream; currentTimeMillis(): long; nanoTime(): long; exit(int); lineSeparator(): String; identityHashCode(Object): int; arraycopy(Object, int, Object, int, int)
class InputStream = obj @java.io
class PrintStream = out @java.io
	println(); println(String); println(Object); println(int); println(long); println(double); println(float); println(char); println(bool); println(char[]); print(String); print(Object); print(int); print(long); print(double); print(float); print(char); print(bool); print(char[]); printf(String, Object...): PrintStream; format(String, Object...): PrintStream = out_printf; flush() = console_nothing; printf(Locale, String, Object...): PrintStream = out_printfBy
class Locale = obj @java.util
	.US: Locale = obj_culture; .ROOT: Locale = obj_culture; .ENGLISH: Locale = obj_culture
static IO = io
	println(Object) = out_println; println() = out_println; print(Object) = out_print; readln(): String; readln(String): String
class Scanner : Iterator<String>, Closeable = scanner @java.util
	new(InputStream); new(String); nextInt(): int; nextLong(): long; nextDouble(): double; nextBoolean(): bool; next(): String; nextLine(): String; hasNext(): bool; hasNextInt(): bool; hasNextDouble(): bool; hasNextLong(): bool; hasNextLine(): bool; useLocale(Locale): Scanner = obj_itself; close() = console_nothing; hasNextBoolean(): bool; nextFloat(): float; nextShort(): short; nextByte(): byte
class Random = random @java.util
	new(); new(long); nextInt(): int = random_nextAny; nextInt(int): int = random_next; nextInt(int, int): int = random_next; nextDouble(): double; nextBoolean(): bool; nextLong(): long; nextGaussian(): double; ints(long, int, int): IntStream; ints(long): IntStream = random_intsAny; ints(): IntStream = random_intsAny; ints(int, int): IntStream = random_intsBetween; doubles(): DoubleStream; doubles(long): DoubleStream; doubles(long, double, double): DoubleStream; setSeed(long); nextFloat(): float; nextFloat(float): float; nextDouble(double): double = random_nextDoubleBy; nextDouble(double, double): double = random_nextDoubleBy; nextLong(long): long = random_nextLongBy; nextLong(long, long): long = random_nextLongBy; nextBytes(byte[])
class ThreadLocalRandom : Random = random @java.util.concurrent
	.current(): ThreadLocalRandom = random_shared
static Thread = thread
	sleep(long) = console_nothing throws InterruptedException
static Arrays = arrays @java.util
	toString(int[]): String; toString(long[]): String; toString(double[]): String; toString(float[]): String; toString(char[]): String; toString(bool[]): String; toString(short[]): String; toString(byte[]): String; toString(Object[]): String; deepToString(Object[]): String
	sort(int[]); sort(long[]); sort(double[]); sort(float[]); sort(char[]); sort(short[]); sort(byte[]); sort(Object[]); sort<T>(T[], Comparator<-T>); sort(int[], int, int) = array_sortBetween; sort(Object[], int, int) = array_sortBetween
	fill(int[], int); fill(long[], long); fill(double[], double); fill(char[], char); fill(bool[], bool); fill(Object[], Object); fill(int[], int, int, int) = arrays_fillBetween; fill(char[], int, int, char) = arrays_fillBetween
	copyOf(int[], int): int[]; copyOf(long[], int): long[]; copyOf(double[], int): double[]; copyOf(char[], int): char[]; copyOf(bool[], int): bool[]; copyOf<T>(T[], int): T[]; copyOfRange(int[], int, int): int[]; copyOfRange(double[], int, int): double[]; copyOfRange(char[], int, int): char[]; copyOfRange<T>(T[], int, int): T[]
	equals(int[], int[]): bool; equals(long[], long[]): bool; equals(double[], double[]): bool; equals(char[], char[]): bool; equals(bool[], bool[]): bool; equals(Object[], Object[]): bool; deepEquals(Object[], Object[]): bool = arrays_deepEquals; hashCode(int[]): int; hashCode(Object[]): int
	asList<T>(T...): List<T>; stream(int[]): IntStream = seq_stream; stream(long[]): LongStream = seq_stream; stream(double[]): DoubleStream = seq_stream; stream<T>(T[]): Stream<T> = seq_stream; stream(int[], int, int): IntStream = seq_streamPart; stream<T>(T[], int, int): Stream<T> = seq_streamPart; binarySearch(int[], int): int; binarySearch(char[], char): int; binarySearch(double[], double): int; binarySearch(Object[], Object): int; setAll(int[], IntUnaryOperator); setAll<T>(T[], IntFunction<+T>); setAll(double[], IntToDoubleFunction); setAll(long[], IntToLongFunction); hashCode(double[]): int; hashCode(char[]): int; hashCode(long[]): int; hashCode(bool[]): int; deepHashCode(Object[]): int; sort<T>(T[], int, int, Comparator<-T>) = arrays_sortPart; sort(char[], int, int) = array_sortBetween; sort(double[], int, int) = array_sortBetween; binarySearch(int[], int, int, int): int = arrays_binarySearchPart; binarySearch(long[], long): int; binarySearch<T>(T[], T, Comparator<-T>): int; equals(int[], int, int, int[], int, int): bool = arrays_equalsPart; equals(byte[], byte[]): bool; equals(float[], float[]): bool; compare(int[], int[]): int; compare(char[], char[]): int; compare<T:Comparable<-T>>(T[], T[]): int; mismatch(int[], int[]): int; mismatch(char[], char[]): int; mismatch(Object[], Object[]): int; parallelSort(int[]) = arrays_sort; parallelSort(double[]) = arrays_sort; parallelSort(long[]) = arrays_sort; parallelPrefix(int[], IntBinaryOperator); parallelPrefix(long[], LongBinaryOperator); parallelPrefix(double[], DoubleBinaryOperator); fill(float[], float); fill(byte[], byte); fill(short[], short); fill(double[], int, int, double) = arrays_fillBetween; fill(bool[], int, int, bool) = arrays_fillBetween; fill(long[], int, int, long) = arrays_fillBetween; fill(Object[], int, int, Object) = arrays_fillBetween; copyOf(byte[], int): byte[]; copyOf(float[], int): float[]; copyOfRange(long[], int, int): long[]; copyOfRange(byte[], int, int): byte[]; copyOfRange(bool[], int, int): bool[]; stream(double[], int, int): DoubleStream = seq_streamPart; stream(long[], int, int): LongStream = seq_streamPart
static Collections = colls @java.util
	sort<T:Comparable<-T>>(List<T>) = jlist_sortOf; sort<T>(List<T>, Comparator<-T>) = jlist_sortOf; reverse(List<*>); shuffle(List<*>); shuffle(List<*>, Random); swap(List<*>, int, int); max<T:Comparable<-T>>(Collection<+T>): T; max<T>(Collection<+T>, Comparator<-T>): T; min<T:Comparable<-T>>(Collection<+T>): T; min<T>(Collection<+T>, Comparator<-T>): T; unmodifiableList<T>(List<+T>): List<T>; unmodifiableSet<T>(Set<+T>): Set<T>; unmodifiableMap<K,V>(Map<+K,+V>): Map<K,V>; unmodifiableCollection<T>(Collection<+T>): Collection<T>; synchronizedList<T>(List<T>): List<T> = conv_same; synchronizedMap<K,V>(Map<K,V>): Map<K,V> = conv_same; emptyList<T>(): List<T>; emptyMap<K,V>(): Map<K,V>; emptySet<T>(): Set<T>; singletonList<T>(T): List<T>; singleton<T>(T): Set<T>; frequency(Collection<*>, Object): int; nCopies<T>(int, T): List<T>; reverseOrder<T>(): Comparator<T> = jcomparator_reverseOrder; reverseOrder<T>(Comparator<T>): Comparator<T> = colls_reverseOf; addAll<T>(Collection<-T>, T...): bool; binarySearch<T>(List<+T>, T): int; disjoint(Collection<*>, Collection<*>): bool; fill<T>(List<-T>, T); rotate(List<*>, int); emptyIterator<T>(): Iterator<T>; replaceAll<T>(List<T>, T, T): bool; singletonMap<K,V>(K, V): Map<K,V>; copy<T>(List<-T>, List<+T>); indexOfSubList(List<*>, List<*>): int; lastIndexOfSubList(List<*>, List<*>): int; binarySearch<T>(List<+T>, T, Comparator<-T>): int; synchronizedSet<T>(Set<T>): Set<T> = conv_same; synchronizedCollection<T>(Collection<T>): Collection<T> = conv_same; unmodifiableSortedSet<T>(SortedSet<T>): SortedSet<T> = colls_unmodifiableSet; unmodifiableSortedMap<K,V>(SortedMap<K,+V>): SortedMap<K,V> = colls_unmodifiableMap
static Objects = objects @java.util
	equals(Object, Object): bool = obj_same; hash(Object...): int; hashCode(Object): int; toString(Object): String = obj_text; toString(Object, String): String; requireNonNull<T>(T): T; requireNonNull<T>(T, String): T; isNull(Object): bool; nonNull(Object): bool; requireNonNullElse<T>(T, T): T; requireNonNullElseGet<T>(T, Supplier<+T>): T; deepEquals(Object, Object): bool; compare<T>(T, T, Comparator<-T>): int; checkIndex(int, int): int
class Optional<T> = optional @java.util
	.of<A>(A): Optional<A>; .ofNullable<A>(A): Optional<A>; .empty<A>(): Optional<A>; isPresent(): bool; isEmpty(): bool; get(): T; orElse(T): T; orElseGet(Supplier<+T>): T; orElseThrow(): T = optional_get; orElseThrow<X:Throwable>(Supplier<+X>): T = optional_orElseThrow throws X; ifPresent(Consumer<-T>); ifPresentOrElse(Consumer<-T>, Runnable); map<R>(Function<-T,+R>): Optional<R>; flatMap<R>(Function<-T,+Optional<+R>>): Optional<R>; filter(Predicate<-T>): Optional<T>; or(Supplier<+Optional<+T>>): Optional<T>; stream(): Stream<T>; toString(): String = obj_toString; equals(Object): bool = obj_equals
class OptionalInt = optional @java.util
	.of(int): OptionalInt; .empty(): OptionalInt; isPresent(): bool; isEmpty(): bool; getAsInt(): int = optional_get; orElse(int): int; orElseThrow(): int = optional_get; ifPresent(IntConsumer); orElseGet(IntSupplier): int; orElseThrow<X:Throwable>(Supplier<+X>): int throws X; ifPresentOrElse(IntConsumer, Runnable)
class OptionalLong = optional @java.util
	.of(long): OptionalLong; .empty(): OptionalLong; isPresent(): bool; isEmpty(): bool; getAsLong(): long = optional_get; orElse(long): long; orElseThrow(): long = optional_get; ifPresent(LongConsumer); orElseGet(LongSupplier): long; orElseThrow<X:Throwable>(Supplier<+X>): long throws X; ifPresentOrElse(LongConsumer, Runnable)
class OptionalDouble = optional @java.util
	.of(double): OptionalDouble; .empty(): OptionalDouble; isPresent(): bool; isEmpty(): bool; getAsDouble(): double = optional_get; orElse(double): double; orElseThrow(): double = optional_get; ifPresent(DoubleConsumer); orElseGet(DoubleSupplier): double; orElseThrow<X:Throwable>(Supplier<+X>): double throws X; ifPresentOrElse(DoubleConsumer, Runnable)
interface BaseStream<T,S> = jseq|seq @java.util.stream
interface Stream<T> : BaseStream<T,Stream<T>> = jseq|seq @java.util.stream
	.of<A>(A): Stream<A>; .of<A>(A...): Stream<A>; .empty<A>(): Stream<A>; .iterate<A>(A, UnaryOperator<A>): Stream<A>; .iterate<A>(A, Predicate<-A>, UnaryOperator<A>): Stream<A> = jseq_iterateWhile; .generate<A>(Supplier<+A>): Stream<A>; .concat<A>(Stream<+A>, Stream<+A>): Stream<A> = jseq_concatOf; .ofNullable<A>(A): Stream<A>; .builder<A>(): Stream.Builder<A>
	filter(Predicate<-T>): Stream<T> = seq_where; map<R>(Function<-T,+R>): Stream<R> = seq_select; mapToInt(ToIntFunction<-T>): IntStream = seq_select; mapToLong(ToLongFunction<-T>): LongStream = seq_select; mapToDouble(ToDoubleFunction<-T>): DoubleStream = seq_select; flatMap<R>(Function<-T,+Stream<+R>>): Stream<R> = seq_selectMany; flatMapToInt(Function<-T,+IntStream>): IntStream = seq_selectMany; flatMapToDouble(Function<-T,+DoubleStream>): DoubleStream = seq_selectMany; distinct(): Stream<T>; sorted(): Stream<T>; sorted(Comparator<-T>): Stream<T>; limit(long): Stream<T>; skip(long): Stream<T>; takeWhile(Predicate<-T>): Stream<T>; dropWhile(Predicate<-T>): Stream<T> = seq_skipWhile; peek(Consumer<-T>): Stream<T>; parallel(): Stream<T> = jseq_itself; sequential(): Stream<T> = jseq_itself; onClose(Runnable): Stream<T> = jseq_itself; iterator(): Iterator<T>
	forEach(Consumer<-T>); forEachOrdered(Consumer<-T>) = jseq_forEach; collect<R,A>(Collector<-T,A,R>): R; collect<R>(Supplier<R>, BiConsumer<R,-T>, BiConsumer<R,R>): R = jseq_collectInto; mapMulti<R>(BiConsumer<-T,-Consumer<R>>): Stream<R>; flatMapToLong(Function<-T,+LongStream>): LongStream = seq_selectMany; unordered(): Stream<T> = jseq_itself; toList(): List<T>; toArray(): Object[]; toArray<A>(IntFunction<A[]>): A[]; reduce(T, BinaryOperator<T>): T; reduce(BinaryOperator<T>): Optional<T>; reduce<U>(U, BiFunction<U,-T,U>, BinaryOperator<U>): U; count(): long; min(Comparator<-T>): Optional<T>; max(Comparator<-T>): Optional<T>; anyMatch(Predicate<-T>): bool = seq_any; allMatch(Predicate<-T>): bool = seq_all; noneMatch(Predicate<-T>): bool; findFirst(): Optional<T>; findAny(): Optional<T> = jseq_findFirst
interface Stream.Builder<T> : Consumer<T> = builder @java.util.stream.Stream
	accept(T); add(T): Stream.Builder<T>; build(): Stream<T>
interface IntStream : BaseStream<Integer,IntStream> = jseq|seq @java.util.stream
	.range(int, int): IntStream; .rangeClosed(int, int): IntStream; .of(int...): IntStream; .empty(): IntStream; .iterate(int, IntUnaryOperator): IntStream; .iterate(int, IntPredicate, IntUnaryOperator): IntStream = jseq_iterateWhile; .generate(IntSupplier): IntStream; .concat(IntStream, IntStream): IntStream = jseq_concatOf
	filter(IntPredicate): IntStream = seq_where; map(IntUnaryOperator): IntStream = seq_select; mapToObj<R>(IntFunction<+R>): Stream<R> = seq_select; mapToDouble(IntToDoubleFunction): DoubleStream = seq_select; mapToLong(IntToLongFunction): LongStream = seq_select; asDoubleStream(): DoubleStream; asLongStream(): LongStream = jseq_boxed; boxed(): Stream<Integer>; flatMap(IntFunction<+IntStream>): IntStream = seq_selectMany; distinct(): IntStream; sorted(): IntStream; limit(long): IntStream; skip(long): IntStream; takeWhile(IntPredicate): IntStream; dropWhile(IntPredicate): IntStream = seq_skipWhile; peek(IntConsumer): IntStream; parallel(): IntStream = jseq_itself; forEach(IntConsumer); forEachOrdered(IntConsumer) = jseq_forEach
	sum(): int = jseq_sumInt; average(): OptionalDouble; min(): OptionalInt; max(): OptionalInt; count(): long; reduce(int, IntBinaryOperator): int; reduce(IntBinaryOperator): OptionalInt; anyMatch(IntPredicate): bool = seq_any; allMatch(IntPredicate): bool = seq_all; noneMatch(IntPredicate): bool; findFirst(): OptionalInt; findAny(): OptionalInt = jseq_findFirst; toArray(): int[]; iterator(): Iterator<Integer>; sequential(): IntStream = jseq_itself; summaryStatistics(): IntSummaryStatistics
interface LongStream : BaseStream<Long,LongStream> = jseq|seq @java.util.stream
	.range(long, long): LongStream; .rangeClosed(long, long): LongStream; .of(long...): LongStream; .iterate(long, LongUnaryOperator): LongStream; filter(LongPredicate): LongStream = seq_where; map(LongUnaryOperator): LongStream = seq_select; mapToObj<R>(LongFunction<+R>): Stream<R> = seq_select; boxed(): Stream<Long>; limit(long): LongStream; skip(long): LongStream; sorted(): LongStream; distinct(): LongStream; takeWhile(LongPredicate): LongStream; forEach(LongConsumer); asDoubleStream(): DoubleStream; mapToInt(LongToIntFunction): IntStream = seq_select; mapToDouble(LongToDoubleFunction): DoubleStream = seq_select; dropWhile(LongPredicate): LongStream = seq_skipWhile; peek(LongConsumer): LongStream; .iterate(long, LongPredicate, LongUnaryOperator): LongStream = jseq_iterateWhile; .generate(LongSupplier): LongStream; .empty(): LongStream; .concat(LongStream, LongStream): LongStream = jseq_concatOf; findFirst(): OptionalLong; findAny(): OptionalLong = jseq_findFirst; reduce(LongBinaryOperator): OptionalLong; iterator(): Iterator<Long>; parallel(): LongStream = jseq_itself; summaryStatistics(): LongSummaryStatistics
	sum(): long = jseq_sumLong; average(): OptionalDouble; min(): OptionalLong; max(): OptionalLong; count(): long; reduce(long, LongBinaryOperator): long; anyMatch(LongPredicate): bool = seq_any; allMatch(LongPredicate): bool = seq_all; noneMatch(LongPredicate): bool; toArray(): long[]
interface DoubleStream : BaseStream<Double,DoubleStream> = jseq|seq @java.util.stream
	.of(double...): DoubleStream; .iterate(double, DoubleUnaryOperator): DoubleStream; .generate(DoubleSupplier): DoubleStream; filter(DoublePredicate): DoubleStream = seq_where; map(DoubleUnaryOperator): DoubleStream = seq_select; mapToObj<R>(DoubleFunction<+R>): Stream<R> = seq_select; mapToInt(DoubleToIntFunction): IntStream = seq_select; boxed(): Stream<Double>; limit(long): DoubleStream; skip(long): DoubleStream; sorted(): DoubleStream; distinct(): DoubleStream; peek(DoubleConsumer): DoubleStream; forEach(DoubleConsumer); mapToLong(DoubleToLongFunction): LongStream = seq_select; takeWhile(DoublePredicate): DoubleStream; dropWhile(DoublePredicate): DoubleStream = seq_skipWhile; .empty(): DoubleStream; .concat(DoubleStream, DoubleStream): DoubleStream = jseq_concatOf; findAny(): OptionalDouble = jseq_findFirst; iterator(): Iterator<Double>; parallel(): DoubleStream = jseq_itself; .iterate(double, DoublePredicate, DoubleUnaryOperator): DoubleStream = jseq_iterateWhile
	sum(): double = jseq_sumDouble; average(): OptionalDouble; min(): OptionalDouble; max(): OptionalDouble; count(): long; reduce(double, DoubleBinaryOperator): double; reduce(DoubleBinaryOperator): OptionalDouble; anyMatch(DoublePredicate): bool = seq_any; allMatch(DoublePredicate): bool = seq_all; noneMatch(DoublePredicate): bool; findFirst(): OptionalDouble; toArray(): double[]; summaryStatistics(): DoubleSummaryStatistics
class LongSummaryStatistics : LongConsumer = stats @java.util
	new(); accept(long); combine(LongSummaryStatistics); getMin(): long; getMax(): long; getAverage(): double; getSum(): long; getCount(): long
class IntSummaryStatistics : IntConsumer = stats @java.util
	new(); accept(int); combine(IntSummaryStatistics); getMin(): int; getMax(): int; getAverage(): double; getSum(): long; getCount(): long
class DoubleSummaryStatistics : DoubleConsumer = stats @java.util
	new(); accept(double); combine(DoubleSummaryStatistics); getMin(): double; getMax(): double; getAverage(): double; getSum(): double; getCount(): long
interface Collector<T,A,R> @java.util.stream
static Collectors = coll @java.util.stream
	toList<T>(): Collector<T,*,List<T>>; toUnmodifiableList<T>(): Collector<T,*,List<T>>; toSet<T>(): Collector<T,*,Set<T>>; toUnmodifiableSet<T>(): Collector<T,*,Set<T>> = coll_toSet; joining(): Collector<CharSequence,*,String>; joining(CharSequence): Collector<CharSequence,*,String>; joining(CharSequence, CharSequence, CharSequence): Collector<CharSequence,*,String>; counting<T>(): Collector<T,*,Long>; summingInt<T>(ToIntFunction<-T>): Collector<T,*,Integer>; summingLong<T>(ToLongFunction<-T>): Collector<T,*,Long>; summingDouble<T>(ToDoubleFunction<-T>): Collector<T,*,Double>; averagingInt<T>(ToIntFunction<-T>): Collector<T,*,Double> = coll_averaging; averagingDouble<T>(ToDoubleFunction<-T>): Collector<T,*,Double> = coll_averaging; averagingLong<T>(ToLongFunction<-T>): Collector<T,*,Double> = coll_averaging; minBy<T>(Comparator<-T>): Collector<T,*,Optional<T>>; maxBy<T>(Comparator<-T>): Collector<T,*,Optional<T>>; mapping<T,U,A,R>(Function<-T,+U>, Collector<-U,A,R>): Collector<T,*,R>; filtering<T,A,R>(Predicate<-T>, Collector<-T,A,R>): Collector<T,*,R>; flatMapping<T,U,A,R>(Function<-T,+Stream<+U>>, Collector<-U,A,R>): Collector<T,*,R>; reducing<T>(T, BinaryOperator<T>): Collector<T,*,T>; reducing<T>(BinaryOperator<T>): Collector<T,*,Optional<T>> = coll_reducingFirst; reducing<T,U>(U, Function<-T,+U>, BinaryOperator<U>): Collector<T,*,U> = coll_reducingBy; toUnmodifiableMap<T,K,U>(Function<-T,+K>, Function<-T,+U>): Collector<T,*,Map<K,U>> = coll_toMap; summarizingLong<T>(ToLongFunction<-T>): Collector<T,*,LongSummaryStatistics> = coll_summarizing; collectingAndThen<T,A,R,S>(Collector<T,A,R>, Function<R,S>): Collector<T,A,S>
	groupingBy<T,K>(Function<-T,+K>): Collector<T,*,Map<K,List<T>>>; groupingBy<T,K,A,D>(Function<-T,+K>, Collector<-T,A,D>): Collector<T,*,Map<K,D>>; groupingBy<T,K,D,A,M:Map<K,D>>(Function<-T,+K>, Supplier<M>, Collector<-T,A,D>): Collector<T,*,M> = coll_groupingInto; partitioningBy<T>(Predicate<-T>): Collector<T,*,Map<Boolean,List<T>>>; partitioningBy<T,D,A>(Predicate<-T>, Collector<-T,A,D>): Collector<T,*,Map<Boolean,D>>
	toMap<T,K,U>(Function<-T,+K>, Function<-T,+U>): Collector<T,*,Map<K,U>>; toMap<T,K,U>(Function<-T,+K>, Function<-T,+U>, BinaryOperator<U>): Collector<T,*,Map<K,U>>; toMap<T,K,U,M:Map<K,U>>(Function<-T,+K>, Function<-T,+U>, BinaryOperator<U>, Supplier<M>): Collector<T,*,M>; toCollection<T,C:Collection<T>>(Supplier<C>): Collector<T,*,C>; summarizingInt<T>(ToIntFunction<-T>): Collector<T,*,IntSummaryStatistics> = coll_summarizing; summarizingDouble<T>(ToDoubleFunction<-T>): Collector<T,*,DoubleSummaryStatistics> = coll_summarizing; teeing<T,A,B,R>(Collector<-T,*,A>, Collector<-T,*,B>, BiFunction<-A,-B,R>): Collector<T,*,R>
class AtomicInteger : Number = atomic @java.util.concurrent.atomic
	new(); new(int); get(): int; set(int); incrementAndGet(): int; getAndIncrement(): int; decrementAndGet(): int; getAndDecrement(): int; addAndGet(int): int; getAndAdd(int): int; updateAndGet(IntUnaryOperator): int; intValue(): int = atomic_get; toString(): String = obj_toString; compareAndSet(int, int): bool
class AtomicLong : Number = atomic @java.util.concurrent.atomic
	new(); new(long); get(): long; set(long); incrementAndGet(): long; getAndIncrement(): long; addAndGet(long): long; toString(): String = obj_toString
class UUID = obj @java.util
class Throwable = exc
	getMessage(): String = exc_message; getLocalizedMessage(): String = exc_message; getCause(): Throwable = exc_innerException; printStackTrace(); toString(): String; initCause(Throwable): Throwable; addSuppressed(Throwable); getSuppressed(): Throwable[]; getStackTrace(): StackTraceElement[]
class StackTraceElement = obj
exception Exception : Throwable
exception Error : Throwable
exception RuntimeException : Exception
exception IllegalArgumentException : RuntimeException
exception IllegalStateException : RuntimeException
exception NumberFormatException : IllegalArgumentException
exception ArithmeticException : RuntimeException
exception NullPointerException : RuntimeException
exception ClassCastException : RuntimeException
exception IndexOutOfBoundsException : RuntimeException
	new(int) = exc_newIndex
exception ArrayIndexOutOfBoundsException : IndexOutOfBoundsException
exception StringIndexOutOfBoundsException : IndexOutOfBoundsException
exception NegativeArraySizeException : RuntimeException
exception ArrayStoreException : RuntimeException
exception UnsupportedOperationException : RuntimeException
exception CloneNotSupportedException : Exception
exception InterruptedException : Exception
exception ReflectiveOperationException : Exception
exception ClassNotFoundException : ReflectiveOperationException
exception MatchException : RuntimeException
exception AssertionError : Error
	new(Object) = exc_newObject
exception VirtualMachineError : Error
exception StackOverflowError : VirtualMachineError
exception OutOfMemoryError : VirtualMachineError
exception NoSuchElementException : RuntimeException @java.util
exception InputMismatchException : NoSuchElementException @java.util
exception ConcurrentModificationException : RuntimeException @java.util
exception IllegalFormatException : IllegalArgumentException @java.util
exception MissingFormatArgumentException : IllegalFormatException @java.util
exception IllegalFormatConversionException : IllegalFormatException @java.util
exception UnknownFormatConversionException : IllegalFormatException @java.util
exception EmptyStackException : RuntimeException @java.util
exception DateTimeException : RuntimeException @java.time
exception IOException : Exception @java.io
exception FileNotFoundException : IOException @java.io
exception UncheckedIOException : RuntimeException @java.io
exception TimeoutException : Exception @java.util.concurrent
exception ExecutionException : Exception @java.util.concurrent
class Vec2 = vec
	new(double, double); x: double; y: double; x(): double; y(): double; add(Vec2): Vec2; sub(Vec2): Vec2; scale(double): Vec2; length(): double; normalized(): Vec2; dot(Vec2): double
class Target = obj
	new() = obj_new
class Mage = game
	shoot(Element, Vec2, int) = api; shoot(Element, Vec2, int, double) = api; heal(int) = api; shield(int, double) = api; dash(Vec2) = api; recoverMana(int) = api; hp(): int = api; maxHp(): int = api; mana(): int = api; maxMana(): int = api; pos(): Vec2 = api; facing(): Vec2 = api
class Enemy = game
	hp(): int = api; maxHp(): int = api; pos(): Vec2 = api; weakness(): Element = api; isBoss(): bool = api
class World = game
	nearestEnemy(): Enemy = api; enemies(): List<Enemy> = api; time(): double = api; distance(Vec2, Vec2): double = api; summon() = api
class Familiar = game
	pos(): Vec2 = api; shoot(Element, Vec2, int) = api
class Damage = data
	new(); new(int, Element); new(int, Element, bool, int); amount: int rw = data_0; element: Element rw = data_1; critical: bool rw = data_2; pierce: int rw = data_3
class Spell = data
	new(); new(bool, int, Element, Target); hit: bool rw = data_0; damage: int rw = data_1; element: Element rw = data_2; target: Target rw = data_3; speed: double rw = data_4; count: int rw = data_5
class Stats = data
	new(); new(int, int, int, int, int); hp: int rw = data_0; speed: int rw = data_1; magic: int rw = data_2; mana: int rw = data_3; regen: int rw = data_4
static Functions = game
	wait(double) = api; rand(int, int): int = api; level(): int = api; print(Object) = out_println
enum Element ARCANE, FIRE, ICE, LIGHTNING, EARTH, POISON, WIND, LIGHT, SHADOW
enum Event LOW_HP, ENEMY_KILLED, MANA_EMPTY, HIT, CAST, DASH, LEVEL_UP, SHIELD_BLOCK, PRECISE_HIT
"""
