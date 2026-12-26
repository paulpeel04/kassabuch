class_name FortressArt
extends RefCounted
## Laternenfeste (Team 0): quadratischer Bergfried mit Signalfeuer und Halle.
## Rabenklippe (Team 1): schwarzer Rundturm, spitze Kronenzinnen, Palisade. x zeigt zum Gegner.

const OAK := Color("#6d4a2c")
const IRON := Color("#3b3d42")

static func _hole(ci: CanvasItem, at: Vector2, r: float, sd: int) -> void:
	var g := RandomNumberGenerator.new()
	g.seed = sd
	for layer in 3:
		var pts := PackedVector2Array()
		for i in 11:
			pts.append(at + Vector2.from_angle(i * TAU / 11.0) * r * (1.12 - layer * 0.2) * g.randf_range(0.75, 1.15))
		Paper.poly(ci, pts, [Color("#8a8172", 0.7), Color("#2b2623"), Color("#0d0b0c")][layer])
	# Abgeplatzte Steine am Rand statt langer Risse
	for i in 9:
		var q := at + Vector2.from_angle(g.randf_range(0, TAU)) * r * g.randf_range(0.95, 1.3)
		ci.draw_rect(Rect2(q, Vector2(g.randf_range(4, 8), g.randf_range(3, 5))), Color("#1a1614", g.randf_range(0.35, 0.75)))

static func draw_body(ci: CanvasItem, team: int, stage: int) -> void:
	if team == 0:
		_lantern(ci, stage)
	else:
		_raven(ci, stage)
	var spots := [Vector2(-82, -58), Vector2(14, -150), Vector2(80, -34), Vector2(-48, -34), Vector2(0, -98), Vector2(-4, -26)]
	for i in mini(stage * 2, 6):
		_hole(ci, spots[i], 12.0 + i % 3 * 3.0, 40 + i)
	# Schutt am Mauerfuß
	var g := RandomNumberGenerator.new()
	g.seed = 77
	for i in stage * 9:
		var x := g.randf_range(-118, 112)
		Paper.poly(ci, Paper.oval(Vector2(x, -g.randf_range(0, 5)), g.randf_range(3, 8), g.randf_range(3, 6), 6), (Color("#8d8676") if team == 0 else Color("#4a4650")).darkened(g.randf_range(0, 0.3)))

static func _platform(ci: CanvasItem) -> void:
	Masonry.beam(ci, Vector2(57, -60), Vector2(57, -152), 4.5, OAK)
	Masonry.beam(ci, Vector2(111, -60), Vector2(111, -152), 4.5, OAK)
	Masonry.beam(ci, Vector2(58, -72), Vector2(110, -140), 2.8, OAK.darkened(0.15))
	Masonry.beam(ci, Vector2(110, -72), Vector2(58, -140), 2.8, OAK.darkened(0.25))
	Masonry.beam(ci, Vector2(50, -108), Vector2(118, -108), 3.0, OAK.darkened(0.1))
	# Bretterbrüstung
	Masonry.beam(ci, Vector2(44, -154), Vector2(124, -154), 5.0, OAK.lightened(0.12))
	for i in 10:
		ci.draw_rect(Rect2(45 + i * 8, -150, 7, 15 + (i * 5) % 7), OAK.darkened(0.08 + 0.09 * (i % 3)))
	for x: float in [57.0, 111.0]:
		for y: float in [-80.0, -124.0]:
			ci.draw_rect(Rect2(x - 5.5, y, 11, 4), IRON)

static func _gate(ci: CanvasItem, x: float, stage: int, stone: Color) -> void:
	Masonry.arch(ci, x, 0, 30, 43, Color("#130f0d"), stone)
	if stage < 2:
		for i in 5:
			ci.draw_line(Vector2(x - 12 + i * 6, -1), Vector2(x - 12 + i * 6, -36 + absf(i - 2) * 4), IRON.lightened(0.15), 2.2, true)
		for y: float in [-9.0, -18.0, -27.0]:
			ci.draw_line(Vector2(x - 14, y), Vector2(x + 14, y), IRON, 2.0, true)

static func _lantern(ci: CanvasItem, stage: int) -> void:
	var stone := Color("#a89c86")
	var lit := Color("#ffb850") if stage < 3 else Color("#120e0d")
	# Halle mit steilem Schindeldach und Strebepfeilern
	Masonry.wall(ci, -69, -88, 0, 96, 100, stone.darkened(0.1), 3)
	if stage < 2:
		Masonry.roof(ci, Vector2(-125, -84), Vector2(-14, -84), Vector2(-100, -140), Vector2(-38, -140), Color("#7a4632"), 4)
	else:
		Masonry.roof(ci, Vector2(-125, -84), Vector2(-76, -84), Vector2(-102, -132), Vector2(-88, -124), Color("#5f3a2c"), 4)
		for i in 4:
			Masonry.beam(ci, Vector2(-70 + i * 15, -84), Vector2(-64 + i * 10, -128 + i * 9), 2.0, Color("#2c211b"))
	Masonry.beam(ci, Vector2(-126, -84), Vector2(-14, -84), 3.0, OAK.darkened(0.2))
	for x: float in [-114.0, -84.0, -54.0]:
		Masonry.wall(ci, x, -62, 0, 9, 15, stone, int(x) + 300)
	for x: float in [-99.0, -69.0, -38.0]:
		if lit.r > 0.5:
			Paper.glow(ci, Vector2(x, -46), 24, Color(lit, 0.55))
		Masonry.arch(ci, x, -32, 9, 25, lit, stone)
		ci.draw_line(Vector2(x, -32), Vector2(x, -56), Color("#2a1f18"), 1.4)
	# Bergfried
	Masonry.wall(ci, 3, -190, 0, 54, 66, stone, 8)
	Masonry.battlements(ci, 3, -196, 56, stone, 9)
	for p: Vector2 in [Vector2(-9, -158), Vector2(15, -128), Vector2(-9, -98)]:
		Masonry.slit(ci, p.x, p.y, lit if p.y < -120 else Color("#120e0d"))
	# Eiserner Feuerkorb
	ci.draw_line(Vector2(3, -198), Vector2(3, -216), IRON, 3.0, true)
	Paper.poly(ci, PackedVector2Array([Vector2(-11, -228), Vector2(17, -228), Vector2(11, -215), Vector2(-5, -215)]), IRON)
	for i in 5:
		ci.draw_line(Vector2(-10 + i * 6.5, -230), Vector2(-5 + i * 4, -215), IRON.lightened(0.2), 1.6, true)
	# Wehrmauer mit Tor
	Masonry.wall(ci, 47, -54, 0, 138, 142, stone.lightened(0.07), 12)
	Masonry.battlements(ci, 47, -60, 132, stone.lightened(0.07), 13, false)
	_gate(ci, 26, stage, stone)
	for x: float in [-6.0, 62.0, 100.0]:
		Masonry.slit(ci, x, -28, Color("#120e0d"))
	_ivy(ci, Vector2(-26, 0), 70, 21)
	_ivy(ci, Vector2(110, 0), 40, 22)
	_platform(ci)

static func _ivy(ci: CanvasItem, at: Vector2, h: float, sd: int) -> void:
	var g := RandomNumberGenerator.new()
	g.seed = sd
	for i in int(h * 1.5):
		var y := g.randf_range(0, h)
		ci.draw_circle(at + Vector2(g.randfn(0, 7) * (1.0 - y / h * 0.6), -y), g.randf_range(1.4, 3.2), Color("#4b5a32").lightened(g.randf_range(-0.0, 0.18)).darkened(g.randf_range(0, 0.4)))

static func _raven(ci: CanvasItem, stage: int) -> void:
	var stone := Color("#66616e")
	var lit := Color("#d9482b") if stage < 3 else Color("#0c0a0c")
	# Rundturm mit hohem Schieferhelm
	Masonry.wall(ci, -72, -104, 0, 78, 92, stone.darkened(0.08), 31, true)
	if stage < 2:
		Masonry.roof(ci, Vector2(-119, -106), Vector2(-25, -106), Vector2(-72, -196), Vector2(-72, -196), Color("#3d4150"), 32)
	else:
		Masonry.battlements(ci, -72, -110, 80, stone, 33)
		Masonry.beam(ci, Vector2(-98, -112), Vector2(-76, -148), 2.2, Color("#241d1b"))
		Masonry.beam(ci, Vector2(-46, -112), Vector2(-70, -152), 2.2, Color("#241d1b"))
	for p: Vector2 in [Vector2(-88, -72), Vector2(-60, -48)]:
		Paper.glow(ci, p, 18, Color(lit, 0.5))
		Masonry.slit(ci, p.x, p.y, lit)
	# Schmaler Hauptturm mit Hornzinnen
	Masonry.wall(ci, 4, -196, 0, 46, 66, stone, 35)
	Masonry.battlements(ci, 4, -196, 46, stone, 36)
	if stage < 3:
		for k: float in [-1.0, -0.34, 0.34, 1.0]:
			Paper.poly(ci, PackedVector2Array([Vector2(4 + k * 26 - 5, -204), Vector2(4 + k * 33, -234), Vector2(4 + k * 26 + 5, -204)]), stone.darkened(0.25))
			ci.draw_line(Vector2(4 + k * 26 - 4, -205), Vector2(4 + k * 33, -233), stone.lightened(0.2), 1.3, true)
	for p: Vector2 in [Vector2(4, -160), Vector2(4, -116)]:
		Paper.glow(ci, p, 20, Color(lit, 0.55))
		Masonry.slit(ci, p.x, p.y, lit)
	# Mauer mit angespitzter Palisade
	for i in 15:
		var x := -16.0 + i * 9.2
		var t := -72.0 - (i * 7) % 11
		Paper.poly(ci, PackedVector2Array([Vector2(x - 4, -30), Vector2(x - 4, t + 9), Vector2(x, t), Vector2(x + 4, t + 9), Vector2(x + 4, -30)]), Color("#4c3a2c").darkened(0.1 * (i % 3)))
		ci.draw_line(Vector2(x - 2.4, t + 9), Vector2(x - 2.4, -40), Color("#7b614a", 0.6), 1.2)
	Masonry.wall(ci, 47, -48, 0, 138, 144, stone.lightened(0.05), 38)
	_gate(ci, 28, stage, stone)
	for x: float in [66.0, 98.0]:
		Masonry.slit(ci, x, -24, Color("#0c0a0c"))
	_platform(ci)

## Bewegliche Teile: Feuer, Banner, Geschütz.
static func draw_live(ci: CanvasItem, f: Fortress) -> void:
	if f.team == 0 and f.stage() < 3:
		var at := Vector2(3, -232)
		Paper.glow(ci, at, 74.0 + sin(f.time * 9.0) * 4.0, Color("#ff9a3a", 0.75))
		for i in 7:
			var q := fposmod(f.time * 1.7 + i * 0.143, 1.0)
			ci.draw_circle(at + Vector2(sin(f.time * 6.0 + i * 2.1) * 6.0 * (1.0 - q), 6.0 - q * 27.0), 7.5 * (1.0 - q) + 0.5, Color("#ffd35e").lerp(Color("#d8401c"), q))
	# Langes Banner an der Hallen- bzw. Turmspitze
	var pole := Vector2(-69, -138) if f.team == 0 else Vector2(-72, -194)
	if f.stage() >= 2:
		pole = Vector2(-104, -88)
	ci.draw_line(pole, pole + Vector2(0, -34), Color("#2a1f18"), 2.6, true)
	var top := PackedVector2Array()
	var low := PackedVector2Array()
	for i in 8:
		var y := sin(f.time * 3.6 - i * 0.8) * i * 0.7
		top.append(pole + Vector2(-i * 5.0, -33 + y))
		low.append(pole + Vector2(-i * 5.0, -17 + y - (5.0 if i == 6 else 0.0)))
	low.reverse()
	top.append_array(low)
	Paper.poly(ci, top, UnitArt.COAT[f.team])
	ci.draw_circle(pole + Vector2(-14, -25 + sin(f.time * 3.6 - 2.2) * 2.0), 4.0, UnitArt.TRIM[f.team])
	# Wappentuch an der Wehrmauer
	var sway := sin(f.time * 1.3) * 1.5
	Paper.poly(ci, PackedVector2Array([Vector2(74, -50), Vector2(90, -50), Vector2(90 + sway, -14), Vector2(82 + sway, -6), Vector2(74 + sway, -14)]), UnitArt.COAT[f.team].darkened(0.08))
	Paper.poly(ci, PackedVector2Array([Vector2(82, -40), Vector2(87, -31), Vector2(82, -22), Vector2(77, -31)]), UnitArt.TRIM[f.team])
	_launcher(ci, f)

static func _launcher(ci: CanvasItem, f: Fortress) -> void:
	var at := Fortress.LAUNCHER
	Masonry.beam(ci, at + Vector2(0, 2), at + Vector2(-14, 18), 2.8, OAK)
	Masonry.beam(ci, at + Vector2(0, 2), at + Vector2(14, 18), 2.8, OAK)
	var a := f.aim_angle + (sin(f.time * 30.0) * 0.06 if f.jam_time > 0.0 else 0.0)
	var o := at - Vector2.from_angle(a) * f.recoil * 7.0
	var pull := lerpf(6.0, -20.0, f.loaded)
	for k: float in [-1.0, 1.0]:
		var tip := Vector2(4.0 - f.loaded * 5.0, k * 26)
		Paper.poly(ci, Transform2D(a, o) * Paper.limb(Vector2(13, 0), tip, 3.8, 1.8), OAK.lightened(0.18))
		ci.draw_polyline(Paper.turn([tip, Vector2(pull, 0)], o, a), Color("#d9ccb0"), 1.5, true)
	Paper.grad(ci, Paper.turn([Vector2(-27, -4.4), Vector2(24, -3.6), Vector2(24, 3.6), Vector2(-27, 4.4)], o, a), OAK.lightened(0.2), OAK.darkened(0.3))
	for x: float in [-18.0, 2.0, 15.0]:
		Paper.poly(ci, Paper.turn([Vector2(x, -5), Vector2(x + 3, -5), Vector2(x + 3, 5), Vector2(x, 5)], o, a), IRON)
	if f.loaded > 0.95 and f.jam_time <= 0.0:
		ci.draw_set_transform(o + Vector2.from_angle(a) * 8.0, a)
		WeaponArt.draw_projectile(ci, f.weapon_id, 0.0)
		ci.draw_set_transform(Vector2.ZERO)
	ci.draw_circle(at, 4.5, IRON)
