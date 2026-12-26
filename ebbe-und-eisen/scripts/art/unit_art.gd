class_name UnitArt
extends RefCounted
## Alle Truppen als gegliederte Figuren. Blick nach +x, Füße bei (0,0).

const COAT := [Color("#c08a2e"), Color("#643050")]
const TRIM := [Color("#23443c"), Color("#cfc4ab")]
const DARK := [Color("#4e3a28"), Color("#2c2530")]
const STEEL := Color("#9ba3a8")
const IRON_RIM := Color("#33302f")
const MAIL := Color("#70767b")
const WOOD := Color("#6d4a2c")
const SKIN := Color("#e2b48c")
const HORSE := [Color("#6a432b"), Color("#2e2a2e")]

static func coat(team: int) -> Color:
	return COAT[team]

static func draw(ci: CanvasItem, id: String, team: int, s: Dictionary) -> void:
	var w: float = s.get("walk", 0.0)
	var sw: float = s.get("swing", 0.0)
	var step := sin(w) if s.get("moving", false) else 0.0
	var dead: float = s.get("dead", 0.0)
	if dead > 0.0 and id != "drachenreiter":
		ci.draw_set_transform(Vector2(-6 * dead, 0), -1.45 * dead)
	elif s.get("moving", false):
		ci.draw_set_transform(Vector2(0, -absf(step) * 1.6))
	if id != "drachenreiter":
		ci.draw_colored_polygon(Paper.oval(Vector2(0, 1), 26.0 if id in ["reiter", "katapult"] else 12.0, 3.0, 12), Color(0.02, 0.05, 0.08, 0.28))
	match id:
		"schwert", "axt", "bogen": _soldier(ci, id, team, step, sw)
		"reiter": _rider(ci, team, step, w, sw)
		"katapult": _catapult(ci, team, w, sw)
		"drachenreiter": _kite(ci, team, w, dead)
	if s.get("carrying", false):
		Paper.glow(ci, Vector2(-8, -58), 22, Color("#ffd27a"))
		Paper.poly(ci, Paper.box(-12, -65, 8, 12), Color("#ffe9ad"))
		ci.draw_line(Vector2(-8, -53), Vector2(2, -32), WOOD, 2.0, true)
	if s.get("rooted", false):
		for i in 5:
			ci.draw_line(Vector2(-18 + i * 9, -44), Vector2(-24 + i * 12, 2), Color("#efe3c4", 0.8), 1.3, true)
			ci.draw_line(Vector2(-20, -40 + i * 10), Vector2(22, -42 + i * 10), Color("#efe3c4", 0.8), 1.3, true)
	var f: float = s.get("flash", 0.0)
	if f > 0.0:
		ci.draw_circle(Vector2(0, -26), 20.0 * f, Color(1, 0.95, 0.8, 0.45 * f))
	ci.draw_set_transform(Vector2.ZERO)

static func _legs(ci: CanvasItem, team: int, step: float) -> void:
	for k: float in [-1.0, 1.0]:
		var foot := Vector2(k * step * 9.0 + k * 2.0, 0)
		var knee := Vector2(k * step * 5.0 + k * 1.6 + 1.5, -9)
		var c := MAIL.darkened(0.42 if k < 0 else 0.2)
		Paper.poly(ci, Paper.limb(Vector2(k * 1.6, -20), knee, 3.2, 2.5), c)
		Paper.poly(ci, Paper.limb(knee, foot + Vector2(0, -1), 2.5, 2.0), c.darkened(0.1))
		Paper.poly(ci, PackedVector2Array([foot + Vector2(-2.4, -3.4), foot + Vector2(2.6, -3.2), foot + Vector2(6.2, 0), foot + Vector2(-2.6, 0)]), Color("#2a1e17"))

static func _head(ci: CanvasItem, at: Vector2, team: int, heavy: bool) -> void:
	# Kettenhaube
	Paper.poly(ci, PackedVector2Array([at + Vector2(-5.4, -3), at + Vector2(0, -6.5), at + Vector2(4.6, -3), at + Vector2(5, 4), at + Vector2(7, 8), at + Vector2(-7, 8)]), MAIL.darkened(0.15))
	if heavy:
		# Topfhelm mit Sehschlitz
		Paper.grad(ci, PackedVector2Array([at + Vector2(-5.8, -6), at + Vector2(-3, -8.4), at + Vector2(3.4, -8.4), at + Vector2(6, -6), at + Vector2(6.6, 3), at + Vector2(3, 6.4), at + Vector2(-5, 5)]), STEEL.lightened(0.25), STEEL.darkened(0.4))
		ci.draw_line(at + Vector2(0.4, -1.6), at + Vector2(6.6, -1.6), Color("#15110f"), 1.8)
		ci.draw_line(at + Vector2(3.4, -7), at + Vector2(3.8, 5), Color("#c9a24a"), 1.2, true)
		for i in 3:
			ci.draw_circle(at + Vector2(2.0 + i * 1.6, 2.6), 0.55, Color("#15110f"))
	else:
		Paper.poly(ci, Paper.oval(at + Vector2(2, 0.6), 3.4, 4.2, 10), SKIN.darkened(0.12))
		if team == 0:
			# Eisenhut
			Paper.grad(ci, PackedVector2Array([at + Vector2(-8, -1.6), at + Vector2(-4.6, -3.6), at + Vector2(-3.4, -8), at + Vector2(1, -9.6), at + Vector2(4.8, -7.4), at + Vector2(5.6, -3.4), at + Vector2(9, -1.2)]), STEEL.lightened(0.25), STEEL.darkened(0.3))
		else:
			# Spitzhelm mit Nasensteg
			Paper.grad(ci, PackedVector2Array([at + Vector2(-5.4, -2), at + Vector2(-3.4, -8), at + Vector2(1, -13), at + Vector2(5, -7), at + Vector2(6, -2)]), STEEL.lightened(0.1), STEEL.darkened(0.45))
			ci.draw_line(at + Vector2(5.2, -3), at + Vector2(5.8, 2.6), STEEL, 1.6, true)

static func _torso(ci: CanvasItem, team: int, heavy: bool) -> void:
	var b := 2.2 if heavy else 0.0
	Paper.poly(ci, PackedVector2Array([Vector2(-6.4 - b, -35), Vector2(6.4 + b, -35), Vector2(7.4 + b, -13), Vector2(-8.4 - b, -13)]), MAIL.darkened(0.12), 1.4)
	for i in 5:
		for k in 5:
			ci.draw_circle(Vector2(-6.0 - b * 0.7 + k * 3.1 + (i % 2) * 1.5, -33 + i * 4.4), 0.8, MAIL.lightened(0.22))
	# Wappenrock, längs geteilt
	Paper.grad(ci, PackedVector2Array([Vector2(-4.6 - b, -35), Vector2(0.6, -35), Vector2(0.8, -10), Vector2(-7.4 - b, -10)]), COAT[team].lightened(0.1), COAT[team].darkened(0.3))
	Paper.grad(ci, PackedVector2Array([Vector2(0.6, -35), Vector2(5 + b, -35), Vector2(7 + b, -10), Vector2(0.8, -10)]), TRIM[team].lightened(0.1), TRIM[team].darkened(0.3))
	if heavy:
		Paper.grad(ci, PackedVector2Array([Vector2(-10, -34), Vector2(-7, -38), Vector2(7, -38), Vector2(10, -34), Vector2(8.4, -29), Vector2(-8.4, -29)]), STEEL.lightened(0.15), STEEL.darkened(0.35))
	ci.draw_line(Vector2(-7.6 - b, -21), Vector2(7 + b, -21), Color("#2f2018"), 2.4, true)
	ci.draw_circle(Vector2(1, -21), 1.5, Color("#c9a24a"))

static func _soldier(ci: CanvasItem, id: String, team: int, step: float, sw: float) -> void:
	var heavy := id == "axt"
	_legs(ci, team, step)
	_torso(ci, team, heavy)
	_head(ci, Vector2(1, -42), team, heavy)
	var sh := Vector2(3, -32)
	match id:
		"schwert":
			var a := -0.9 + step * 0.12 + sin(sw * PI) * 1.7
			var hand := sh + Vector2.from_angle(a + 0.7) * 11.0
			Paper.poly(ci, Paper.turn([Vector2(0, -1.7), Vector2(20, -1.3), Vector2(24, 0), Vector2(20, 1.3), Vector2(0, 1.7)], hand, a), STEEL.lightened(0.3))
			Paper.poly(ci, Paper.turn([Vector2(-1, -4), Vector2(1.4, -4), Vector2(1.4, 4), Vector2(-1, 4)], hand, a), Color("#a47a34"))
			Paper.poly(ci, Paper.limb(sh, hand, 3.0, 2.3), COAT[team].darkened(0.2))
			var shield := [Vector2(-5.6, -9), Vector2(0, -10.4), Vector2(5.6, -9), Vector2(5, 0), Vector2(0, 10), Vector2(-5, 0)]
			Paper.poly(ci, Paper.turn(shield.map(func(v: Vector2) -> Vector2: return v * 1.16), Vector2(-5, -25), 0.08), IRON_RIM)
			Paper.grad(ci, Paper.turn(shield, Vector2(-5, -25), 0.08), COAT[team].lightened(0.12), COAT[team].darkened(0.25))
			ci.draw_line(Vector2(-5, -34), Vector2(-5.6, -17), TRIM[team], 2.0, true)
			ci.draw_line(Vector2(-10, -28), Vector2(0, -27), TRIM[team], 2.0, true)
		"axt":
			var a := -1.35 + step * 0.1 + sin(sw * PI) * 2.0
			var hand := sh + Vector2.from_angle(a + 0.8) * 11.0
			Paper.poly(ci, Paper.turn([Vector2(-9, -1.4), Vector2(23, -1.4), Vector2(23, 1.4), Vector2(-9, 1.4)], hand, a), WOOD)
			Paper.grad(ci, Paper.turn([Vector2(15, 1), Vector2(13, 11), Vector2(20, 13), Vector2(27, 9), Vector2(23, 1)], hand, a), STEEL.lightened(0.35), STEEL.darkened(0.2))
			Paper.poly(ci, Paper.limb(sh, hand, 3.8, 2.8), COAT[team].darkened(0.22))
		"bogen":
			var hand := sh + Vector2(12, 1)
			ci.draw_arc(hand - Vector2(6, 0), 14, -1.15, 1.15, 14, WOOD.lightened(0.15), 2.6, true)
			var tip := hand - Vector2(6, 0) + Vector2.from_angle(1.15) * 14.0
			var pull := Vector2(hand.x - 13.0 * (1.0 - sw), hand.y)
			ci.draw_polyline(PackedVector2Array([Vector2(tip.x, 2 * hand.y - tip.y), pull, tip]), Color("#f1e8d2"), 1.0, true)
			if sw < 0.3:
				ci.draw_line(pull, hand + Vector2(11, 0), Color("#f1e8d2"), 1.6, true)
			Paper.poly(ci, Paper.limb(sh, hand, 2.8, 2.2), COAT[team].darkened(0.2))
			Paper.poly(ci, Paper.turn([Vector2(-3, -9), Vector2(3, -9), Vector2(2, 7), Vector2(-2, 7)], Vector2(-9, -29), -0.35), WOOD)

static func _rider(ci: CanvasItem, team: int, step: float, w: float, sw: float) -> void:
	var h: Color = HORSE[team]
	for i in 4:
		var x: float = [-15.0, -10.0, 11.0, 16.0][i]
		var a := sin(w + [0.0, 2.6, 1.3, 3.9][i]) * (8.0 if step != 0.0 else 0.0)
		var knee := Vector2(x + a * 0.6, -11)
		Paper.poly(ci, Paper.limb(Vector2(x, -22), knee, 3.6, 2.4), h.darkened(0.2 if i % 2 == 0 else 0.05))
		Paper.poly(ci, Paper.limb(knee, Vector2(x + a * 0.9 - 1, 0), 2.3, 2.0), h.darkened(0.25))
	Paper.poly(ci, PackedVector2Array([Vector2(-20, -32), Vector2(-28, -26 + step * 2), Vector2(-30, -12), Vector2(-24, -20), Vector2(-19, -26)]), h.darkened(0.35))
	Paper.grad(ci, PackedVector2Array([Vector2(-21, -31), Vector2(-14, -36), Vector2(8, -34), Vector2(15, -37), Vector2(22, -51), Vector2(27, -53), Vector2(29, -49), Vector2(38, -42), Vector2(36, -38), Vector2(27, -40), Vector2(22, -26), Vector2(15, -18), Vector2(-14, -19), Vector2(-21, -23)]), h.lightened(0.15), h.darkened(0.12), 1.5)
	Paper.poly(ci, PackedVector2Array([Vector2(23, -53), Vector2(12, -38), Vector2(17, -36), Vector2(24, -46)]), h.darkened(0.4))
	Paper.grad(ci, PackedVector2Array([Vector2(-13, -36), Vector2(8, -35), Vector2(10, -20), Vector2(5, -16), Vector2(-2, -20), Vector2(-9, -16), Vector2(-14, -20)]), TRIM[team].lightened(0.1), TRIM[team].darkened(0.1))
	Paper.poly(ci, Paper.limb(Vector2(-3, -38), Vector2(5, -20), 4.0, 2.6), DARK[team])
	ci.draw_set_transform(Vector2(-3, -21 - absf(step) * 2.0))
	_torso(ci, team, false)
	_head(ci, Vector2(1, -42), team, true)
	var a2 := -0.25 + sin(sw * PI) * 0.3
	var hand := Vector2(9, -26) + Vector2(sin(sw * PI) * 9.0, 0)
	Paper.poly(ci, Paper.limb(hand - Vector2.from_angle(a2) * 20.0, hand + Vector2.from_angle(a2) * 34.0, 1.4, 1.1), WOOD.lightened(0.2))
	Paper.poly(ci, Paper.turn([Vector2(33, -2.6), Vector2(43, 0), Vector2(33, 2.6)], hand, a2), STEEL.lightened(0.3))
	Paper.poly(ci, Paper.turn([Vector2(30, 0), Vector2(17, 1), Vector2(20, 8), Vector2(29, 4)], hand, a2), COAT[team])
	Paper.poly(ci, Paper.limb(Vector2(3, -32), hand, 3.0, 2.2), COAT[team].darkened(0.2))

static func _catapult(ci: CanvasItem, team: int, w: float, sw: float) -> void:
	Paper.grad(ci, Paper.box(-31, -17, 62, 7), WOOD.lightened(0.15), WOOD.darkened(0.2), 1.5)
	Paper.poly(ci, Paper.limb(Vector2(-10, -14), Vector2(5, -40), 2.6, 2.4), WOOD.darkened(0.15))
	Paper.poly(ci, Paper.limb(Vector2(20, -14), Vector2(5, -40), 2.6, 2.4), WOOD)
	var a := lerpf(-2.75, -1.25, sin(minf(sw * 1.4, 1.0) * PI * 0.5) if sw > 0.0 else 0.0)
	var piv := Vector2(-3, -20)
	var end := piv + Vector2.from_angle(a) * 36.0
	Paper.poly(ci, Paper.limb(piv, end, 3.0, 2.0), WOOD.lightened(0.25))
	Paper.poly(ci, Paper.oval(end, 7, 5, 12), WOOD.darkened(0.3))
	if sw < 0.2:
		Paper.grad(ci, Paper.oval(end - Vector2(0, 5), 6, 5.6, 9), Color("#cfc6b4"), Color("#7e786e"))
	Paper.poly(ci, Paper.box(-7, -24, 9, 8), Color("#9c8558"))
	Paper.poly(ci, PackedVector2Array([Vector2(5, -55), Vector2(5, -41), Vector2(-9, -46), Vector2(-5, -50), Vector2(-10, -54)]), COAT[team])
	ci.draw_line(Vector2(5, -56), Vector2(5, -38), WOOD.darkened(0.3), 1.8, true)
	for x: float in [-21.0, 21.0]:
		Paper.poly(ci, Paper.oval(Vector2(x, -8), 9, 9, 18), WOOD.darkened(0.35), 1.0)
		ci.draw_arc(Vector2(x, -8), 7.5, 0, TAU, 18, STEEL.darkened(0.25), 1.6, true)
		for i in 3:
			var r := Vector2.from_angle(w * 0.6 + i * PI / 3.0) * 7.0
			ci.draw_line(Vector2(x, -8) - r, Vector2(x, -8) + r, WOOD.lightened(0.1), 1.6, true)

static func _kite(ci: CanvasItem, team: int, w: float, dead: float) -> void:
	ci.draw_set_transform(Vector2.ZERO, sin(w * 0.5) * 0.07 + dead * 1.4)
	var tail := PackedVector2Array()
	for i in 12:
		tail.append(Vector2(-24 - i * 5.5, -12 + i * 1.6 + sin(w * 1.4 - i * 0.7) * (1.0 + i * 0.5)))
	ci.draw_polyline(tail, TRIM[team], 2.6, true)
	Paper.grad(ci, PackedVector2Array([Vector2(33, -26), Vector2(0, -42), Vector2(-27, -14), Vector2(4, -17)]), COAT[team].lightened(0.3), COAT[team], 2.0)
	Paper.poly(ci, PackedVector2Array([Vector2(33, -26), Vector2(4, -17), Vector2(-27, -14), Vector2(2, -26)]), TRIM[team])
	ci.draw_line(Vector2(0, -42), Vector2(4, -17), WOOD, 1.6, true)
	ci.draw_line(Vector2(6, -18), Vector2(4, 4), WOOD, 1.2, true)
	Paper.poly(ci, Paper.limb(Vector2(-12, 6), Vector2(4, 1), 3.2, 4.6), COAT[team].darkened(0.2))
	Paper.poly(ci, Paper.limb(Vector2(-12, 6), Vector2(-24, 9), 3.0, 2.0), DARK[team])
	_head(ci, Vector2(9, -1), team, false)
