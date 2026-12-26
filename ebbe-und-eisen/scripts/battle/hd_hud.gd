class_name HdHud
extends RefCounted
## Runde Knöpfe und Anzeigen für die neue Grafik.

static var _font: Font

static func font() -> Font:
	if _font == null:
		_font = load("res://assets/fonts/cinzel_fett.ttf")
	return _font

static func words(ci: CanvasItem, at: Vector2, w: float, t: String, size: int, col := Color("#e6cf9c"), align := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	ci.draw_string_outline(font(), at + Vector2(0, 1.5), t, align, w, size, 4 if size > 17 else 3, Color(0.05, 0.035, 0.02, 0.85))
	ci.draw_string(font(), at, t, align, w, size, col)

## Kreisausschnitt eines Bildes, im Uhrzeigersinn ab oben.
static func wedge(ci: CanvasItem, t: Texture2D, c: Vector2, r: float, from: float, to: float, col := Color.WHITE) -> void:
	if to - from < 0.002:
		return
	var n := maxi(3, int(48 * (to - from)))
	var p := PackedVector2Array([c])
	var uv := PackedVector2Array([Vector2(0.5, 0.5)])
	for i in n + 1:
		var d := Vector2.from_angle(-PI * 0.5 + TAU * lerpf(from, to, float(i) / n))
		p.append(c + d * r)
		uv.append(Vector2(0.5, 0.5) + d * 0.5)
	if to - from > 0.998:
		p.remove_at(0)
		uv.remove_at(0)
		p.remove_at(p.size() - 1)
		uv.remove_at(uv.size() - 1)
	ci.draw_colored_polygon(p, col, uv, t)

static func pie(ci: CanvasItem, c: Vector2, r: float, from: float, to: float, col: Color) -> void:
	if to - from < 0.004:
		return
	var p := PackedVector2Array([c]) if to - from < 0.998 else PackedVector2Array()
	var n := maxi(3, int(48 * (to - from)))
	for i in n + (1 if to - from < 0.998 else 0):
		p.append(c + Vector2.from_angle(-PI * 0.5 + TAU * lerpf(from, to, float(i) / n)) * r)
	ci.draw_colored_polygon(p, col)

## Steinscheibe mit Metallreif. ready 0..1: der Messingreif wächst beim Nachladen.
static func button(ci: CanvasItem, c: Vector2, r: float, ready: float, lit := false) -> void:
	wedge(ci, HdArt.tex("rauch"), c + Vector2(0, 4), r * 1.25, 0, 1, Color(0, 0, 0, 0.55))
	if lit:
		wedge(ci, HdArt.tex("rauch"), c, r * 1.62, 0, 1, Color(1.0, 0.72, 0.28, 0.75))
	wedge(ci, HdArt.tex("knopfstein"), c, r, 0, 1)

static func rim(ci: CanvasItem, c: Vector2, r: float, ready: float, tint := Color.WHITE) -> void:
	wedge(ci, HdArt.tex("ring_laden"), c, r, 0, 1)
	wedge(ci, HdArt.tex("ring_bereit"), c, r, 0, ready, tint)


class Round extends Control:
	var id := ""
	var battle: BattleManager
	var hotkey := ""
	var _flash := 0.0
	var _was := 1.0
	const R := 41.0

	func _init() -> void:
		custom_minimum_size = Vector2(88, 104)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			battle.use_card(id)
			accept_event()

	func _process(dt: float) -> void:
		_flash = move_toward(_flash, 0.0, dt * 2.2)
		queue_redraw()

	func _draw() -> void:
		var ready := 1.0 - clampf(battle.cooldowns[id] / battle.cooldown_of(id), 0.0, 1.0)
		if ready >= 1.0 and _was < 1.0:
			_flash = 1.0
		_was = ready
		var cost := battle.cost_of(id)
		var rich := battle.economy.can_afford(cost)
		var on := battle.selected == id
		var c := Vector2(44, 46)
		HdHud.button(self, c, R, ready, on or _flash > 0.0)
		var dim := Color(1.45, 1.4, 1.3) if ready >= 1.0 and rich else Color(0.75, 0.75, 0.8)
		HdHud.wedge(self, HdArt.tex("bild_" + id), c, R * 0.72, 0, 1, dim)
		if id == "glutampel":
			HdArt.flames(self, c + Vector2(0, -17), 6.5, Time.get_ticks_msec() * 0.001)
		if ready < 1.0:
			HdHud.pie(self, c, R * 0.73, ready, 1.0, Color(0.02, 0.02, 0.03, 0.55))
		HdHud.rim(self, c, R, ready if rich else 0.0, Color(1.25, 1.2, 1.05) if on else Color.WHITE)
		if _flash > 0.0:
			draw_arc(c, R * (1.0 + (1.0 - _flash) * 0.35), 0, TAU, 40, Color(1.0, 0.85, 0.5, _flash * 0.8), 3.0, true)
		HdHud.words(self, Vector2(0, 99), 88, str(cost) if cost > 0 else "frei", 19, Color("#f0d48c") if rich else Color("#d8674e"))


class Menu extends Control:
	var kind := ""
	var action: Callable
	var battle: BattleManager
	const R := 29.0

	func _init() -> void:
		custom_minimum_size = Vector2(64, 64)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			AudioManager.play("klick")
			action.call()
			accept_event()
			queue_redraw()

	func _draw() -> void:
		var c := Vector2(32, 32)
		HdHud.button(self, c, R, 0.0)
		HdHud.rim(self, c, R, 0.0)
		var m := Color("#d8c9a4")
		match kind:
			"pause":
				for x: float in [-6.5, 1.5]:
					draw_rect(Rect2(c + Vector2(x, -9), Vector2(5, 18)), m)
			"tempo":
				for x: float in ([-8.0, 1.0] if battle.speed > 1.0 else [-4.0]):
					draw_colored_polygon(PackedVector2Array([c + Vector2(x, -9), c + Vector2(x + 10, 0), c + Vector2(x, 9)]), m)
			"schaden":
				draw_colored_polygon(PackedVector2Array([c + Vector2(-9, 9), c + Vector2(-9, -9), c + Vector2(-5, -9), c + Vector2(-5, -5), c + Vector2(-2, -5), c + Vector2(-2, -9), c + Vector2(2, -9), c + Vector2(-1, 0), c + Vector2(3, 3), c + Vector2(0, 9)]), m)
				draw_colored_polygon(PackedVector2Array([c + Vector2(5, 9), c + Vector2(7, 3), c + Vector2(3, -1), c + Vector2(5, -9), c + Vector2(10, -9), c + Vector2(10, 9)]), m)


## Runde Anzeigen oben: beide Burgen und die Gezeitenuhr.
class Gauges extends Control:
	var battle: BattleManager
	var _shown := [1.0, 1.0]

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _process(dt: float) -> void:
		for i in battle.forts.size():
			_shown[i] = move_toward(_shown[i], battle.forts[i].hp / battle.forts[i].max_hp, dt * 0.35)

	func _life(c: Vector2, i: int, title: String, left: bool) -> void:
		var f: Fortress = battle.forts[i]
		var k: float = f.hp / f.max_hp
		var col: Color = HdArt.COAT[i]
		HdHud.button(self, c, 40, 1.0)
		HdHud.pie(self, c, 31, 0, 1, Color(0.03, 0.03, 0.035, 0.6))
		HdHud.pie(self, c, 31, 0, _shown[i], Color("#d9b46a", 0.8))
		HdHud.pie(self, c, 31, 0, k, col.lightened(0.12))
		HdHud.wedge(self, HdArt.tex("knopfstein"), c, 23, 0, 1)
		HdHud.rim(self, c, 40, 1.0 if k > 0.34 else 0.0)
		HdHud.words(self, c + Vector2(-30, 7), 60, str(int(ceil(k * 100.0))), 20)
		HdHud.words(self, c + (Vector2(-196, 8) if left else Vector2(46, 8)), 150, title, 17, Color("#e6cf9c"), HORIZONTAL_ALIGNMENT_RIGHT if left else HORIZONTAL_ALIGNMENT_LEFT)

	func _draw() -> void:
		var c := size.x * 0.5
		_life(Vector2(c + (100 if battle.mirrored else -100), 48), 0, "Deine Burg", not battle.mirrored)
		if battle.forts.size() > 1:
			_life(Vector2(c + (-100 if battle.mirrored else 100), 48), 1, "Rotfels", battle.mirrored)
		var at := Vector2(c, 50)
		HdHud.button(self, at, 46, 1.0)
		var h := lerpf(20.0, -24.0, battle.tide.share())
		var a := asin(clampf(h / 35.0, -1, 1))
		draw_circle(at, 35, Color("#3d4247"))
		draw_colored_polygon(Paper.oval(at, 35, 35, 28, a, PI - a), Color("#2d6572"))
		draw_line(at + Vector2(-35 * cos(a), h), at + Vector2(35 * cos(a), h), Color("#b9d3d0", 0.8), 2.0, true)
		HdHud.rim(self, at, 46, 1.0)
		HdHud.words(self, at + Vector2(-35, 9), 70, "%d" % ceil(battle.tide.seconds_to_change()), 25, Color("#f3e6c4"))
		var up := battle.tide.natural_level(battle.tide.time) <= 0.7
		HdHud.words(self, Vector2(c - 60, 116), 120, "Flut in" if up else "Ebbe in", 15)
		var wd := battle.wind * (-1.0 if battle.mirrored else 1.0)
		if absf(wd) > 4.0:
			var o := Vector2(c + 78 * signf(wd), 110)
			var l := signf(wd) * (13.0 + absf(wd) * 0.5)
			var col := Color("#e6cf9c")
			draw_line(o - Vector2(l, 0), o + Vector2(l, 0), col, 2.6, true)
			draw_colored_polygon(PackedVector2Array([o + Vector2(l + signf(wd) * 9, 0), o + Vector2(l, -6), o + Vector2(l, 6)]), col)
