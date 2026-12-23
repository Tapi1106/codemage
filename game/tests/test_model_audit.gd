extends GutTest
## Hlášení geometrie musí odpovídat modelům v pracovním stromu.

const MODEL_DIR: String = "res://assets/models"
const HOLE_CHECKS: Dictionary = {
	"hole_ratio": "see_through",
	"sphere_ratio": "sphere",
	"close_ratio": "close_underhang",
	"foundation_ratio": "foundation",
}


func test_audit_covers_every_model_without_blocking_findings() -> void:
	var report_path: String = ProjectSettings.globalize_path("res://").path_join(
		"../tools/art/model_audit.json"
	)
	assert_true(FileAccess.file_exists(report_path), "Chybí model_audit.json. Spusť audit_models.py --write.")
	if not FileAccess.file_exists(report_path):
		return
	var json: JSON = JSON.new()
	var parse_result: Error = json.parse(FileAccess.get_file_as_string(report_path))
	assert_eq(parse_result, OK, "Neplatný JSON reportu modelů.")
	if parse_result != OK or not (json.data is Dictionary):
		assert_true(false, "Report modelů musí být slovník.")
		return
	var report: Dictionary = json.data
	assert_eq(int(report.get("version", 0)), 2, "Neznámá verze reportu modelů.")
	var models: Dictionary = report.get("models", {})
	var exceptions: Dictionary = report.get("exceptions", {})
	var directory: DirAccess = DirAccess.open(MODEL_DIR)
	assert_not_null(directory, "Chybí složka modelů.")
	if directory == null:
		return
	var stale: PackedStringArray = []
	var failures: PackedStringArray = []
	var scanned: int = 0
	for file: String in directory.get_files():
		if file.get_extension() != "glb":
			continue
		scanned += 1
		var name: String = file.get_basename()
		var entry: Dictionary = models.get(name, {})
		var digest: String = FileAccess.get_sha256(MODEL_DIR.path_join(file))
		if digest.is_empty() or entry.get("sha256", "") != digest:
			stale.append(file)
			continue
		var counts: Dictionary = entry.get("counts", {})
		var allowed: Dictionary = exceptions.get(name, {})
		var findings: PackedStringArray = []
		var viewpoints: Dictionary = entry.get("viewpoints", {})
		var sphere: Dictionary = viewpoints.get("sphere", {})
		var vertical: Dictionary = sphere.get("vertical", {})
		var below: Dictionary = vertical.get("below", {})
		var above: Dictionary = vertical.get("above", {})
		if not entry.has_all(HOLE_CHECKS.keys()) or not counts.has_all(["coplanar", "flipped", "degenerate"]) \
				or int(above.get("rays", 0)) <= 0 or not below.has("rays"):
			stale.append(file)
			continue
		if (name.ends_with("_lid") or not bool(entry.get("grounded", true))) and int(below["rays"]) <= 0:
			stale.append(file)
			continue
		for field: String in HOLE_CHECKS:
			var ratio: float = float(entry[field])
			var view: String = HOLE_CHECKS[field]
			if ratio > 0.0 and String(allowed.get(view, "")).strip_edges().is_empty():
				findings.append("%s %.4f %% zadních zásahů" % [view, ratio * 100.0])
		for kind: String in ["coplanar", "flipped", "degenerate"]:
			var count: int = int(counts[kind])
			if count > 0 and String(allowed.get(kind, "")).strip_edges().is_empty():
				findings.append("%s %d" % [kind, count])
		if not findings.is_empty():
			failures.append("%s (%s)" % [name, ", ".join(findings)])
	assert_gt(scanned, 0, "Složka modelů musí obsahovat GLB.")
	assert_true(stale.is_empty(), "Chybějící nebo zastaralý audit. Spusť audit_models.py --write. %s" % ", ".join(stale))
	assert_true(failures.is_empty(), "Závady v geometrii modelů.\n%s" % "\n".join(failures))


## Strom pro dálku skládá skript, audit .glb ho nevidí: obě koruny a kmen musí být uzavřené a lícem ven.
func test_far_tree_mesh_is_closed_and_faces_outwards() -> void:
	var terrain: WorldTerrain = autofree(WorldTerrain.new())
	var arrays: Array = terrain._make_cone().surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var edges: Dictionary = {}
	for t: int in range(0, verts.size(), 3):
		var front: Vector3 = (verts[t + 2] - verts[t]).cross(verts[t + 1] - verts[t]).normalized()
		assert_gt(front.dot(normals[t]), 0.99, "Trojúhelník %d má líc na opačné straně než normála." % (t / 3))
		for k: int in 3:
			var a: Vector3i = Vector3i((verts[t + k] * 1000.0).round())
			var b: Vector3i = Vector3i((verts[t + (k + 1) % 3] * 1000.0).round())
			if a.y == b.y and (a.y == 0 or a.y == 1600):
				continue      # konce kmene jsou v zemi a v koruně
			edges[[a, b]] = int(edges.get([a, b], 0)) + 1
	for edge: Array in edges:
		assert_eq(int(edges.get([edge[1], edge[0]], 0)), int(edges[edge]), "Hrana %s nemá druhou stranu." % str(edge))
