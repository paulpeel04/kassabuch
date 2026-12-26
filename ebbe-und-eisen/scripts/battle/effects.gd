class_name Effects
extends Node2D
## Papierschnipsel, Rauch, Funken, Spritzer und schwebende Texte.

var parts := []
var texts := []
var flip := 1.0
var hd := false

func _add(p: Vector2, v: Vector2, life: float, size: float, col: Color, kind: String) -> void:
	if parts.size() < 420:
		parts.append({"p": p, "v": v, "t": life, "l": life, "s": size, "c": col, "k": kind, "a": randf() * TAU})

func debris(at: Vector2, col: Color, n: int, speed: float) -> void:
	for i in n:
		_add(at, Vector2.from_angle(randf_range(-PI, 0)) * speed * randf_range(0.4, 1.2), randf_range(0.5, 1.1), randf_range(2, 6), col.lightened(randf_range(-0.1, 0.3)), "scrap")

func splash(at: Vector2, n: int) -> void:
	for i in n:
		_add(at, Vector2(randf_range(-60, 60), randf_range(-190, -70)), 0.6, randf_range(1.5, 3.5), Color("#e9fbf5"), "drop")

## Ausbesserung der Burg: heller Mörtelstaub und ein paar Splitter
func mend(at: Vector2, col: Color) -> void:
	_add(at, Vector2(randf_range(-12, 12), -16), 0.7, 7.0, Color("#e9dfc8"), "smoke")
	for i in 2:
		_add(at, Vector2(randf_range(-40, 40), randf_range(-70, -20)), 0.5, 2.6, col.lightened(0.25), "scrap")

func smoke(at: Vector2, n: int, col := Color("#6a6468")) -> void:
	for i in n:
		_add(at + Vector2(randf_range(-14, 14), randf_range(-8, 8)), Vector2(randf_range(-22, 22), randf_range(-58, -18)), randf_range(0.9, 1.9), randf_range(8, 18), col, "smoke")

func burn(at: Vector2, amount: float) -> void:
	for i in int(amount * 6):
		_add(at + Vector2(randf_range(-16, 16), randf_range(-6, 6)), Vector2(randf_range(-10, 10), randf_range(-75, -30)), randf_range(0.4, 0.9), randf_range(5, 11), Color("#ff9a3d"), "flame")

func blast(at: Vector2, r: float) -> void:
	_add(at, Vector2.ZERO, 0.35, r, Color("#ffe9b0"), "ring")
	burn(at, 4.0)
	smoke(at, 9)
	debris(at, Color("#8a5a35"), 14, 230.0)

## Einsturz: Staubwolke und fallende Steine
func collapse(at: Vector2) -> void:
	for i in 34:
		_add(at + Vector2(randf_range(-90, 90), randf_range(-50, 80)), Vector2(randf_range(-46, 46), randf_range(-46, 6)), randf_range(1.2, 2.8), randf_range(20, 46), Color(0.50, 0.46, 0.41), "smoke")
	debris(at, Color("#8d8678"), 40, 260.0)

func text(at: Vector2, s: String, col: Color, size := 18) -> void:
	# Zwei Zahlen kurz nacheinander an derselben Stelle: die neue rückt über die alte
	var free := false
	while not free:
		free = true
		for o: Dictionary in texts:
			if absf(o["p"].x - at.x) < 34.0 and absf(o["p"].y - at.y) < 17.0 and o["t"] > 0.35:
				at.y = o["p"].y - 18.0
				free = false
	texts.append({"p": at, "s": s, "c": col, "z": size, "t": 1.3})

func step(dt: float) -> void:
	for p: Dictionary in parts:
		p["t"] -= dt
		if p["k"] in ["scrap", "drop"]:
			p["v"].y += 520.0 * dt
		p["p"] += p["v"] * dt
		p["a"] += dt * 7.0
	parts = parts.filter(func(p: Dictionary) -> bool: return p["t"] > 0.0)
	for t: Dictionary in texts:
		t["t"] -= dt
		t["p"].y -= 34.0 * dt
	texts = texts.filter(func(t: Dictionary) -> bool: return t["t"] > 0.0)
	queue_redraw()

func _draw() -> void:
	if hd:
		_draw_hd()
	for p: Dictionary in ([] if hd else parts):
		var k: float = p["t"] / p["l"]
		var c: Color = p["c"]
		var s: float = p["s"]
		match p["k"]:
			"scrap": draw_colored_polygon(Paper.turn([Vector2(-s, -s * 0.6), Vector2(s, -s * 0.4), Vector2(s * 0.5, s * 0.8)], p["p"], p["a"]), Color(c, minf(1.0, k * 2.0)))
			"drop": draw_circle(p["p"], s, Color(c, k))
			"smoke": draw_circle(p["p"], s * (1.7 - k), Color(c, k * 0.42))
			"flame":
				draw_circle(p["p"], s * k * 1.7, Color(1.0, 0.45, 0.15, k * 0.35))
				draw_circle(p["p"], s * k, Color(c.lerp(Color("#fff0b0"), k * 0.7), k))
			"ring":
				draw_circle(p["p"], s * (1.15 - k * 0.6), Color(c, k * 0.55))
				draw_arc(p["p"], s * (1.25 - k * 0.6), 0, TAU, 36, Color(1, 1, 1, k), 3.0, true)
	for t: Dictionary in texts:
		var a := clampf(t["t"] * 2.0, 0.0, 1.0)
		draw_set_transform(t["p"], 0.0, Vector2(flip, 1))
		draw_string_outline(UiKit.bold(), Vector2(-110, 0), t["s"], HORIZONTAL_ALIGNMENT_CENTER, 220, t["z"], 5, Color(0.05, 0.12, 0.15, a * 0.8))
		draw_string(UiKit.bold(), Vector2(-110, 0), t["s"], HORIZONTAL_ALIGNMENT_CENTER, 220, t["z"], Color(t["c"], a))
	draw_set_transform(Vector2.ZERO)

## Weiche Wolken, Glut und eckige Steinbrocken für die gerenderte Grafik.
func _draw_hd() -> void:
	for p: Dictionary in parts:
		var k: float = p["t"] / p["l"]
		var c: Color = p["c"]
		var s: float = p["s"]
		match p["k"]:
			"scrap":
				s *= 0.62
				var q := Color(c.darkened(0.25), minf(1.0, k * 2.0))
				draw_colored_polygon(Paper.turn([Vector2(-s, -s * 0.5), Vector2(-s * 0.2, -s * 0.8), Vector2(s * 0.9, -s * 0.3), Vector2(s * 0.6, s * 0.7), Vector2(-s * 0.6, s * 0.6)], p["p"], p["a"]), q)
				draw_colored_polygon(Paper.turn([Vector2(-s, -s * 0.5), Vector2(-s * 0.2, -s * 0.8), Vector2(s * 0.9, -s * 0.3), Vector2(0, 0)], p["p"], p["a"]), Color(c.lightened(0.15), q.a))
			"drop": HdArt.puff(self, p["p"], s * 2.2, 0, Color(0.85, 0.9, 0.9, k * 0.8))
			"smoke": HdArt.puff(self, p["p"], s * (2.9 - k * 1.5), p["a"] * 0.08, Color(c.darkened(0.25), k * 0.55))
			"flame": HdArt.puff(self, p["p"], s * k * 2.2 + 2.0, p["a"] * 0.3, Color(1.0, 0.25 + k * 0.55, 0.05 + k * 0.25, k * 0.85))
			"ring": HdArt.puff(self, p["p"], s * (1.5 - k * 0.5), 0, Color(1.0, 0.78, 0.42, k * 0.9))
