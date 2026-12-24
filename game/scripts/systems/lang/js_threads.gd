extends "res://scripts/systems/lang/js_machine.gd"
## Vlákna běhu. GDScript snese v jednom vlákně jen 1024 vnořených volání a neumí funkci v půlce pozastavit, takže hluboká
## rekurze i generátory a async funkce pokračují na pomocných vláknech. Vždy běží jen jedno, ostatní na něj čekají:
## kód se tedy provádí ve stejném pořadí, jako by vlákno bylo jediné. Hru volá vždy to vlákno, které spustilo run().

const MAX_WORKERS := 600

var _idle: Array[Worker] = []       ## vlákna bez práce
var _workers: Array[Worker] = []
var _running: Worker = null         ## právě pracující vlákno, null je to hlavní
var _root: Worker = null            ## na koho čeká hlavní vlákno
var _real_host: Callable
var _errand: Array = []             ## [api, argumenty] volání hry, které má vyřídit hlavní vlákno
var _errand_result: Variant = null
var _errand_done := Semaphore.new()
var _flow: V.Flow = null            ## rozběhnutý generátor nebo async funkce
var _flows: Array[V.Flow] = []      ## pozastavené i běžící


class Worker extends RefCounted:
	var thread := Thread.new()
	var go := Semaphore.new()
	var back := Semaphore.new()
	var job := Callable()           ## prázdná práce vlákno ukončí
	var result: Variant = null

	func work() -> void:
		Thread.set_thread_safety_checks_enabled(false)
		while true:
			go.wait()
			if job.is_null():
				return
			result = job.call()
			job = Callable()
			back.post()


# ---------------------------------------------------------------- vlákna

func _take_worker() -> Worker:
	if not _idle.is_empty():
		return _idle.pop_back()
	if _workers.size() >= MAX_WORKERS:
		abort("Najednou je rozběhnutých příliš mnoho generátorů nebo async funkcí.", "Too many generators or async functions are running at once.",
			"Dokonči některé, než spustíš další.", "Finish some of them before you start more.")
		return null
	var worker := Worker.new()
	if worker.thread.start(worker.work) != OK:
		abort("Došla paměť pro další volání.", "There is no memory left for another call.")
		return null
	_workers.append(worker)
	return worker


## Pustí vlákno a počká, až práci dokončí nebo se pozastaví. frames je, kolik volání už na něm visí.
func _hand_over(worker: Worker, frames: int) -> void:
	var before := _running
	var own_frames := _frames
	_running = worker
	_frames = frames
	if before == null:
		_root = worker
	worker.go.post()
	worker.back.wait()
	while before == null and not _errand.is_empty():
		var errand := _errand
		_errand = []
		_errand_result = _real_host.call(errand[0], errand[1])
		_errand_done.post()
		worker.back.wait()
	_running = before
	_frames = own_frames


## Provede práci s prázdným zásobníkem volání.
func deeper(work: Callable) -> Variant:
	var worker := _take_worker()
	if worker == null:
		return null
	worker.job = work
	_hand_over(worker, 4)
	_idle.append(worker)
	var out: Variant = worker.result
	worker.result = null
	return out


## Vnořená práce knihovny, která sama potřebuje frames volání, třeba jedna úroveň objektu v JSON.
func nested(frames: int, work: Callable) -> Variant:
	if _frames + frames > MAX_FRAMES:
		return deeper(work)
	_frames += frames
	var out: Variant = work.call()
	_frames -= frames
	return out


func set_host(host: Callable) -> void:
	_real_host = host
	super(_call_host if host.is_valid() else Callable())


func _call_host(api: String, args: Array) -> Variant:
	if not _real_host.is_valid():
		return null
	if _running == null:
		return _real_host.call(api, args)
	_errand = [api, args]
	_root.back.post()
	_errand_done.wait()
	var out: Variant = _errand_result
	_errand_result = null
	return out


# ---------------------------------------------------------------- generátory a async funkce

func new_flow(name: String, height: int, body: Callable) -> V.Flow:
	var out := V.Flow.new()
	out.name = name
	out.frames = height
	out.body = body
	return out


## Pustí tělo dál, dokud se znovu nepozastaví nebo neskončí (flow.done). Vrací předanou nebo návratovou hodnotu.
func resume_flow(flow: V.Flow, how: int, value: Variant) -> Variant:
	if _failed:
		return null
	if flow.running:
		throw_js("TypeError", "Generator is already running", "Generátor nemůže spustit sám sebe.", "A generator cannot run itself.")
		return null
	if flow.lost:
		abort("Generátor z předchozího spuštění už nejde dokončit.", "A generator from an earlier run cannot be continued.", "Vytvoř ho znovu.", "Create it again.")
		return null
	if not flow.started and how != V.Resume.NEXT:
		flow.done = true
	if flow.done:
		if how == V.Resume.THROW:
			throw_value(value)
		return value if how == V.Resume.RETURN else null
	if not enter_function(flow.name):
		return null
	if not flow.started:
		flow.worker = _take_worker()
		if flow.worker == null:
			return null
		flow.worker.job = _run_flow.bind(flow)
		flow.started = true
		_flows.append(flow)
	var line := _line
	var outer := _flow
	flow.how = how
	flow.value = value
	if how == V.Resume.RETURN:
		flow.returning = value
	flow.running = true
	_flow = flow
	var loops := _loops
	_loops += flow.loops
	_hand_over(flow.worker, flow.frames)
	flow.loops = _loops - loops
	_loops = loops
	flow.running = false
	_flow = outer
	leave_function()
	_line = line
	if flow.done:
		flow.worker.result = null
		_idle.append(flow.worker)
		flow.clear()
		_flows.erase(flow)
	var out: Variant = flow.value
	flow.value = null
	return null if _failed else out


func _run_flow(flow: V.Flow) -> void:
	var out: Variant = flow.body.call()
	if _failed and _exception == V.RETURNING:
		clear_failure()
		out = flow.returning
	flow.value = out
	flow.done = true


## Pozastaví právě běžící tělo (yield nebo await) a vrátí, co mu poslal ten, kdo ho pustil dál.
func pause(value: Variant, awaiting: bool) -> Variant:
	var flow := _flow
	var line := _line
	flow.value = value
	flow.awaiting = awaiting
	flow.frames = _frames
	flow.worker.back.post()
	flow.worker.go.wait()
	_line = line
	var sent: Variant = flow.value
	flow.value = null
	if _failed:
		return null
	match flow.how:
		V.Resume.THROW:
			throw_value(sent)
			return null
		V.Resume.RETURN:
			_failed = true
			_exception = V.RETURNING
			return null
	return sent


## Zruší chybu i návrat generátoru, aby mohl proběhnout blok finally.
func clear_failure() -> void:
	_failed = false
	_error = {}
	_exception = ""
	_unplaced = false


func catch_error() -> bool:
	return _exception != V.RETURNING and super()


## Ukončí všechna vlákna. Nedokončené generátory se zahodí a jejich finally už neproběhne, stejně jako v Node.
func _stop_threads() -> void:
	if _workers.is_empty():
		return
	var state := [_failed, _error, _exception, _thrown, _line, _steps]
	for flow in _flows.duplicate():
		_failed = true
		_exception = ""
		flow.lost = true
		_hand_over(flow.worker, flow.frames)
		flow.clear()
	_flows.clear()
	for worker in _workers:
		worker.go.post()
		worker.thread.wait_to_finish()
	_workers.clear()
	_idle.clear()
	_flow = null
	_root = null
	_failed = state[0]
	_error = state[1]
	_exception = state[2]
	_thrown = state[3]
	_line = state[4]
	_steps = state[5]
