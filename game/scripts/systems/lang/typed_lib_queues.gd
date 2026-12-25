extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: zásobníky, fronty, prioritní fronty a LinkedList C#.

const C = preload("res://scripts/systems/lang/typed_collections.gd")


static func _lists() -> GDScript:
	return load("res://scripts/systems/lang/typed_lib_lists.gd")


static func _empty(rt, message: Variant) -> Variant:
	return _lists().no_items(rt, message)


# ---------------------------------------------------------------- Stack a Queue C#

static func stack_new(rt, _o, a: Array) -> Variant:
	var out := C.Pile.new()
	out.t = rt._want
	if not a.is_empty() and not a[0] is int:
		out.a = _lists().copy_of(rt, a[0])
	rt._heap.append(out)
	return out


static func stack_push(rt, o, a: Array) -> Variant:
	if rt.reserve(1):
		o.a.append(a[0])
		o.version += 1
	return a[0] if rt.java else null


static func stack_pop(rt, o, _a: Array) -> Variant:
	if o.a.is_empty():
		return _empty(rt, "Stack empty.")
	o.version += 1
	return o.a.pop_back()


static func stack_peek(rt, o, _a: Array) -> Variant:
	return o.a[-1] if not o.a.is_empty() else _empty(rt, "Stack empty.")


static func _tried(rt, o: Variant, a: Array, last: bool, remove: bool) -> bool:
	if o.a.is_empty():
		a[0][0] = _lists().default_item(rt, o)
		return false
	a[0][0] = o.a[-1] if last else o.a[0]
	if remove:
		if last:
			o.a.pop_back()
		else:
			o.a.pop_front()
		o.version += 1
	return true


static func stack_tryPop(rt, o, a: Array) -> Variant:
	return _tried(rt, o, a, true, true)


static func stack_tryPeek(rt, o, a: Array) -> Variant:
	return _tried(rt, o, a, true, false)


static func queue_new(rt, _o, a: Array) -> Variant:
	return rt.new_list(null, _lists().copy_of(rt, a[0]) if not a.is_empty() and not a[0] is int else [])


static func queue_enqueue(rt, o, a: Array) -> Variant:
	return stack_push(rt, o, a)


static func queue_dequeue(rt, o, _a: Array) -> Variant:
	if o.a.is_empty():
		return _empty(rt, "Queue empty.")
	o.version += 1
	rt.spend(o.a.size() >> 9)
	return o.a.pop_front()


static func queue_peek(rt, o, _a: Array) -> Variant:
	return o.a[0] if not o.a.is_empty() else _empty(rt, "Queue empty.")


static func queue_tryDequeue(rt, o, a: Array) -> Variant:
	return _tried(rt, o, a, false, true)


static func queue_tryPeek(rt, o, a: Array) -> Variant:
	return _tried(rt, o, a, false, false)


# ---------------------------------------------------------------- Stack, Queue a Deque Javy

static func jstack_new(rt, _o, _a: Array) -> Variant:
	return rt.new_list(null, [])


static func jstack_push(rt, o, a: Array) -> Variant:
	return stack_push(rt, o, a)


static func _no_stack(rt) -> Variant:
	rt.fail("EmptyStackException", null, "Zásobník je prázdný.", "The stack is empty.", "Nejdřív ověř isEmpty().", "Check isEmpty() first.")
	return null


static func jstack_pop(rt, o, a: Array) -> Variant:
	return stack_pop(rt, o, a) if not o.a.is_empty() else _no_stack(rt)


static func jstack_peek(rt, o, _a: Array) -> Variant:
	return o.a[-1] if not o.a.is_empty() else _no_stack(rt)


static func jstack_empty(_rt, o, _a: Array) -> Variant:
	return o.a.is_empty()


static func jstack_search(rt, o, a: Array) -> Variant:
	var at: int = _lists().find(rt, o.a, a[0], o.a.size() - 1, -1)
	return o.a.size() - at if at >= 0 else -1


static func jqueue_new(rt, _o, a: Array) -> Variant:
	var data: Array = _lists().copy_of(rt, a[0]) if not a.is_empty() and not a[0] is int else []
	if null in data:
		rt.null_error()
	return rt.new_list(null, data)


static func jqueue_offer(rt, o, a: Array) -> Variant:
	return _lists().append(rt, o, a[0])


static func jqueue_poll(rt, o, _a: Array) -> Variant:
	if o.a.is_empty():
		return null
	return pop_down(rt, o) if o is C.Heap else _lists().jlist_removeFirst(rt, o, [])


static func jqueue_peek(_rt, o, _a: Array) -> Variant:
	return o.a[0] if not o.a.is_empty() else null


static func jqueue_remove(rt, o, a: Array) -> Variant:
	return jqueue_poll(rt, o, a) if not o.a.is_empty() else _empty(rt, null)


static func jqueue_element(rt, o, _a: Array) -> Variant:
	return o.a[0] if not o.a.is_empty() else _empty(rt, null)


static func jqueue_offerFirst(rt, o, a: Array) -> Variant:
	_lists().jlist_addFirst(rt, o, a)
	return true


static func jqueue_offerLast(rt, o, a: Array) -> Variant:
	return _lists().append(rt, o, a[0])


static func jqueue_pollFirst(rt, o, a: Array) -> Variant:
	return jqueue_poll(rt, o, a)


static func jqueue_pollLast(rt, o, a: Array) -> Variant:
	return _lists().jlist_removeLast(rt, o, a) if not o.a.is_empty() else null


static func jqueue_peekFirst(rt, o, a: Array) -> Variant:
	return jqueue_peek(rt, o, a)


static func jqueue_peekLast(_rt, o, _a: Array) -> Variant:
	return o.a[-1] if not o.a.is_empty() else null


static func jqueue_push(rt, o, a: Array) -> Variant:
	return _lists().jlist_addFirst(rt, o, a)


static func jqueue_pop(rt, o, a: Array) -> Variant:
	return jqueue_remove(rt, o, a)


static func jqueue_descendingIterator(rt, o, _a: Array) -> Variant:
	var data: Array = _lists().copy_of(rt, o)
	data.reverse()
	return rt.iterate(rt.new_array(null, data))


static func jqueue_removeLastOccurrence(rt, o, a: Array) -> Variant:
	var at: int = _lists().find(rt, o.a, a[0], o.a.size() - 1, -1)
	if at >= 0:
		_lists().jlist_removeAt(rt, o, [at])
	return at >= 0


# ---------------------------------------------------------------- PriorityQueue Javy (dvojková halda)

static func jheap_new(rt, _o, a: Array) -> Variant:
	var out := C.Heap.new()
	out.t = rt._want
	rt._heap.append(out)
	if a.is_empty() or a.size() == 1 and a[0] is int:
		return out
	var given: Variant = a[-1]
	if given is Fn or given is C.Comparer or given == null or given is Obj and not given.ext.has("base"):
		out.cmp = given
		return out
	out.a = _lists().copy_of(rt, given)
	heapify(rt, out)
	return out


static func heapify(rt, o: C.Heap) -> void:
	for i in range((o.a.size() >> 1) - 1, -1, -1):
		_sift_down(rt, o, i, o.a[i])
	o.version += 1


static func push_up(rt, o: C.Heap, x: Variant) -> bool:
	if x == null:
		rt.null_error()
		return false
	if not rt.reserve(1):
		return false
	if o.a.is_empty():
		rt.compare_by(o.cmp, x, x)
	o.a.append(x)
	_sift_up(rt, o, o.a.size() - 1, x)
	o.version += 1
	return not rt._failed


static func _sift_up(rt, o: C.Heap, i: int, x: Variant) -> void:
	while i > 0 and rt.spend():
		var parent := (i - 1) >> 1
		if rt.compare_by(o.cmp, x, o.a[parent]) >= 0:
			break
		o.a[i] = o.a[parent]
		i = parent
	o.a[i] = x


static func _sift_down(rt, o: C.Heap, i: int, x: Variant) -> void:
	var size := o.a.size()
	while i < size >> 1 and rt.spend():
		var child := 2 * i + 1
		if child + 1 < size and rt.compare_by(o.cmp, o.a[child], o.a[child + 1]) > 0:
			child += 1
		if rt.compare_by(o.cmp, x, o.a[child]) <= 0:
			break
		o.a[i] = o.a[child]
		i = child
	o.a[i] = x


static func pop_down(rt, o: C.Heap) -> Variant:
	var out: Variant = o.a[0]
	var last: Variant = o.a.pop_back()
	o.version += 1
	if not o.a.is_empty():
		_sift_down(rt, o, 0, last)
	return out


static func remove_at(rt, o: C.Heap, i: int) -> void:
	var last: Variant = o.a.pop_back()
	o.version += 1
	if i < o.a.size():
		_sift_down(rt, o, i, last)
		if is_same(o.a[i], last):
			_sift_up(rt, o, i, last)


# ---------------------------------------------------------------- PriorityQueue C# (čtyřková halda)

static func heap_new(rt, _o, a: Array) -> Variant:
	var out := C.Heap.new()
	out.t = rt._want
	if not a.is_empty() and not a[0] is int:
		out.cmp = a[0]
	rt._heap.append(out)
	return out


static func heap_count(_rt, o, _a: Array) -> Variant:
	return o.a.size()


static func _place(o: C.Heap, i: int, x: Variant, rank: Variant) -> void:
	o.a[i] = x
	o.ranks[i] = rank


static func _four_down(rt, o: C.Heap, x: Variant, rank: Variant) -> void:
	var i := 0
	while i * 4 + 1 < o.a.size() and rt.spend():
		var best := i * 4 + 1
		for child in range(best + 1, mini(i * 4 + 5, o.a.size())):
			if rt.compare_by(o.cmp, o.ranks[child], o.ranks[best]) < 0:
				best = child
		if rt.compare_by(o.cmp, rank, o.ranks[best]) <= 0:
			break
		_place(o, i, o.a[best], o.ranks[best])
		i = best
	_place(o, i, x, rank)


static func heap_enqueue(rt, o, a: Array) -> Variant:
	if not rt.reserve(2):
		return null
	o.a.append(a[0])
	o.ranks.append(a[1])
	o.version += 1
	var i: int = o.a.size() - 1
	while i > 0 and rt.spend():
		var parent := (i - 1) >> 2
		if rt.compare_by(o.cmp, a[1], o.ranks[parent]) >= 0:
			break
		_place(o, i, o.a[parent], o.ranks[parent])
		i = parent
	_place(o, i, a[0], a[1])
	return null


static func heap_dequeue(rt, o, _a: Array) -> Variant:
	if o.a.is_empty():
		return _empty(rt, "Queue empty.")
	var out: Variant = o.a[0]
	var last: Variant = o.a.pop_back()
	var rank: Variant = o.ranks.pop_back()
	o.version += 1
	if not o.a.is_empty():
		_four_down(rt, o, last, rank)
	return out


static func heap_peek(rt, o, _a: Array) -> Variant:
	return o.a[0] if not o.a.is_empty() else _empty(rt, "Queue empty.")


static func heap_tryPeek(rt, o, a: Array) -> Variant:
	var some: bool = not o.a.is_empty()
	a[0][0] = o.a[0] if some else rt.default_of(o.t.args[0])
	a[1][0] = o.ranks[0] if some else rt.default_of(o.t.args[1])
	return some


static func heap_tryDequeue(rt, o, a: Array) -> Variant:
	if not heap_tryPeek(rt, o, a):
		return false
	heap_dequeue(rt, o, [])
	return true


static func heap_enqueueDequeue(rt, o, a: Array) -> Variant:
	if o.a.is_empty() or rt.compare_by(o.cmp, a[1], o.ranks[0]) <= 0:
		return a[0]
	var out: Variant = o.a[0]
	_four_down(rt, o, a[0], a[1])
	o.version += 1
	return out


static func heap_clear(_rt, o, _a: Array) -> Variant:
	o.a.clear()
	o.ranks.clear()
	o.version += 1
	return null


static func heap_unorderedItems(rt, o, _a: Array) -> Variant:
	var data := []
	for i in o.a.size():
		var pair := Tup.new()
		pair.t = rt._want.args[0]
		pair.a = [o.a[i], o.ranks[i]]
		data.append(pair)
	return rt.new_list(rt.L.make(rt.L.info("List`1"), [rt._want.args[0]]), data)


# ---------------------------------------------------------------- LinkedList C#

static func links_new(rt, _o, a: Array) -> Variant:
	var out := C.Links.new()
	out.t = rt._want
	rt._heap.append(out)
	if not a.is_empty():
		for x in _lists().copy_of(rt, a[0]):
			links_addLast(rt, out, [x])
	return out


static func _node(rt, o: C.Links, x: Variant, before: C.Link, after: C.Link) -> Variant:
	if not rt.reserve(1):
		return null
	var out := C.Link.new()
	out.t = rt.L.make(rt.L.info("LinkedListNode`1"), o.t.args)
	out.value = x
	out.home = o
	out.prev = before
	out.next = after
	if before == null:
		o.first = out
	else:
		before.next = out
	if after == null:
		o.last = out
	else:
		after.prev = out
	o.count += 1
	o.version += 1
	return out


static func links_first(_rt, o, _a: Array) -> Variant:
	return o.first


static func links_last(_rt, o, _a: Array) -> Variant:
	return o.last


static func links_addFirst(rt, o, a: Array) -> Variant:
	return _node(rt, o, a[0], null, o.first)


static func links_addLast(rt, o, a: Array) -> Variant:
	return _node(rt, o, a[0], o.last, null)


static func _belongs(rt, o: C.Links, node: Variant) -> bool:
	if node == null:
		return not _lists().missing(rt, null, "node")
	if node.home != o:
		rt.fail("InvalidOperationException", "The LinkedList node does not belong to current LinkedList.", "Tenhle uzel do seznamu nepatří.", "This node does not belong to the list.")
		return false
	return true


static func links_addAfter(rt, o, a: Array) -> Variant:
	return _node(rt, o, a[1], a[0], a[0].next) if _belongs(rt, o, a[0]) else null


static func links_addBefore(rt, o, a: Array) -> Variant:
	return _node(rt, o, a[1], a[0].prev, a[0]) if _belongs(rt, o, a[0]) else null


static func _unlink(o: C.Links, n: C.Link) -> void:
	if n.prev == null:
		o.first = n.next
	else:
		n.prev.next = n.next
	if n.next == null:
		o.last = n.prev
	else:
		n.next.prev = n.prev
	n.home = null
	n.next = null
	n.prev = null
	o.count -= 1
	o.version += 1


static func links_find(rt, o, a: Array) -> Variant:
	var n: C.Link = o.first
	while n != null and rt.spend():
		if rt.equal(n.value, a[0]):
			return n
		n = n.next
	return null


static func links_remove(rt, o, a: Array) -> Variant:
	var n: C.Link = links_find(rt, o, a)
	if n != null:
		_unlink(o, n)
	return n != null


static func links_removeNode(rt, o, a: Array) -> Variant:
	if _belongs(rt, o, a[0]):
		_unlink(o, a[0])
	return null


static func links_removeFirst(rt, o, _a: Array) -> Variant:
	if o.first == null:
		return _empty(rt, "The LinkedList is empty.")
	_unlink(o, o.first)
	return null


static func links_removeLast(rt, o, _a: Array) -> Variant:
	if o.last == null:
		return _empty(rt, "The LinkedList is empty.")
	_unlink(o, o.last)
	return null


static func links_clear(_rt, o, _a: Array) -> Variant:
	o.drop()
	o.count = 0
	o.version += 1
	return null


static func link_new(rt, _o, a: Array) -> Variant:
	var out := C.Link.new()
	out.t = rt._want
	out.value = a[0]
	rt._heap.append(out)
	return out


static func link_value(_rt, o, _a: Array) -> Variant:
	return o.value


static func link_set_value(_rt, o, a: Array) -> Variant:
	o.value = a[0]
	return null


static func link_next(_rt, o, _a: Array) -> Variant:
	return o.next


static func link_previous(_rt, o, _a: Array) -> Variant:
	return o.prev


static func link_list(_rt, o, _a: Array) -> Variant:
	return o.home
