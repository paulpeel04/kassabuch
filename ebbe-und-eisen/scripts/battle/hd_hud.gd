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
	if from <= 0.0 and to >= 0.998:   # voller Kreis: ein einfaches Rechteck lässt sich viel schneller zeichnen
		ci.draw_texture_rect(t, Rect2(c.x - r, c.y - r, r * 2.0, r * 2.0), false, col)
		return
	var n := maxi(3, int(48 * (to - from)))
	var p := PackedVector2Array([c])
	var uv := PackedVector2Array([Vector2(0.5, 0.5)])
	for i in n + 1:
		var d := Vector2.from_angle(-PI * 0.5 + TAU * lerpf(from, to, float(i) / n))
		p.append(c + d * r)
		uv.append(Vector2(0.5, 0.5) + d * 0.5)
	ci.draw_colored_polygon(p, col, uv, t)

static func pie(ci: CanvasItem, c: Vector2, r: float, from: float, to: float, col: Color) -> void:
	if to - from < 0.004:
		return
	var p := PackedVector2Array([c]) if to - from < 0.998 else PackedVector2Array()
	var n := maxi(3, int(48 * (to - from)))
	for i in n + (1 if to - from < 0.998 else 0):
		p.append(c + Vector2.from_angle(-PI * 0.5 + TAU * lerpf(from, to, float(i) / n)) * r)
	ci.draw_colored_polygon(p, col)

## Dunkler, runder Grund. lit: weicher Schein beim Fertigladen.
static func button(ci: CanvasItem, c: Vector2, r: float, _ready: float, lit := 0.0) -> void:
	wedge(ci, HdArt.tex("rauch"), c + Vector2(0, 3), r * 1.18, 0, 1, Color(0, 0, 0, 0.45))
	if lit > 0.0:
		wedge(ci, HdArt.tex("rauch"), c, r * 1.5, 0, 1, Color(1.0, 0.86, 0.40, 0.6 * lit))
	wedge(ci, HdArt.tex("knopfgrund"), c, r, 0, 1)

## Grauer Reif; der goldene wächst beim Nachladen im Uhrzeigersinn darüber.
static func rim(ci: CanvasItem, c: Vector2, r: float, ready: float, tint := Color.WHITE) -> void:
	wedge(ci, HdArt.tex("ring_laden"), c, r, 0, 1)
	wedge(ci, HdArt.tex("ring_bereit"), c, r, 0, ready, tint)


## Die Leiste: acht Fähigkeiten links, zwei Plätze frei, fünf Truppen rechts. 13 gleich große Knöpfe in gleichem Abstand
## über die ganze Breite. Maße aus der Bildvorlage (Bildbreite 1206): erster Mittelpunkt 48, Abstand 84,85, Halbmesser 36,5, Mitte 53 über dem Rand.
class Bar extends Control:
	var battle: BattleManager
	var side := 0.0   # Rand für Aussparungen am Telefon
	const WIDE := 1206.0
	var _tip := ""
	var _tip_x := 0.0
	var _tip_t := 0.0
	var _tip_bad := false
	var sheet := Sheet.new()
	var prices := Prices.new()
	var _glow := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _ready() -> void:
		var keys := "QWERTZ"
		for i in battle.weapons.size():
			_put(battle.weapons[i], i, str(i + 1))
		for i in battle.roster.size():
			_put(battle.roster[i], 14 - battle.roster.size() + i, keys[i])
		sheet.ids = battle.weapons + battle.roster
		add_child(sheet)
		prices.bar = self
		add_child(prices)
		resized.connect(_arrange)
		_arrange()

	func _put(id: String, slot: int, key: String) -> void:
		var r := Round.new()
		r.id = id
		r.battle = battle
		r.hotkey = key
		r.slot = slot
		r.bar = self
		r.nr = rounds().size()
		add_child(r)

	func rounds() -> Array:
		return get_children().filter(func(q: Node) -> bool: return q is Round)

	func _arrange() -> void:
		var k := (size.x - 2.0 * side) / WIDE
		var px := get_viewport().get_screen_transform().get_scale().x if is_inside_tree() else 1.0
		sheet.paint(36.5 * k, px)
		for r: Round in rounds():
			r.r = 36.5 * k
			r.size = Vector2(84.85 * k, 90.0 * k)
			r.position = Vector2(side + (48.0 + 84.85 * r.slot) * k, size.y - 53.0 * k) - r.size * 0.5
			r.queue_redraw()
		prices.size = size
		prices.queue_redraw()

	func tell(from: Round, t: String, bad := false) -> void:
		_tip = t
		_tip_bad = bad
		_tip_x = from.position.x + from.size.x * 0.5
		_tip_t = 1.7

	func _process(dt: float) -> void:
		if absf(sheet.scale_px - get_viewport().get_screen_transform().get_scale().x) > 0.001:
			_arrange()   # andere Bildschirmauflösung bei gleicher Größe
		var glow := rounds().any(func(q: Round) -> bool: return q.flash > 0.0)
		if _tip_t > 0.0 or glow or _glow:
			_tip_t -= dt
			queue_redraw()
		_glow = glow

	## Schein beim Fertigladen, darüber Name und Preis kurz über dem berührten Knopf
	func _draw() -> void:
		for q: Round in rounds():
			if q.flash > 0.0:
				HdHud.wedge(self, HdArt.tex("rauch"), q.position + q.size * 0.5, q.r * 1.5, 0, 1, Color(1.0, 0.86, 0.40, 0.75 * q.flash))
		if _tip_t <= 0.0:
			return
		var k := (size.x - 2.0 * side) / WIDE
		var w := HdHud.font().get_string_size(_tip, HORIZONTAL_ALIGNMENT_LEFT, -1, int(17 * k)).x + 8.0
		var x := clampf(_tip_x - w * 0.5, 10.0, size.x - w - 10.0)
		var a := clampf(_tip_t * 3.0, 0.0, 1.0)
		HdHud.words(self, Vector2(x, size.y - 102.0 * k), w, _tip, int(17 * k), Color(Color("#ff9a7c") if _tip_bad else Color("#f3e3b4"), a))


## Alle Knöpfe in allen Zuständen, einmal in Bildschirmauflösung gezeichnet. Die Leiste zeigt nur noch Ausschnitte davon;
## so kostet sie einen statt über hundert Zeichenaufrufe je Bild.
class Sheet extends SubViewport:
	## Zeilen: silbern, gewählt (golden), zu teuer, gewählt und zu teuer; danach dieselben vier mit goldenem Reif
	const ROWS := 9
	var ids := []
	var cell := 0
	var r := 0.0
	var scale_px := 0.0
	var _painter := Painter.new()

	class Painter extends Node2D:
		var sheet: Sheet
		func _draw() -> void:
			for i in sheet.ids.size():
				for row in 8:
					var c := (Vector2(i, row) + Vector2(0.5, 0.5)) * sheet.cell
					# Silbern, das gewählte Geschoss golden
					var col := Color(1.12, 0.90, 0.32) if row % 2 == 1 else Color(1.06, 1.06, 1.06)
					if row % 4 >= 2:
						col = Color(col.r * 0.45, col.g * 0.45, col.b * 0.45)
					HdHud.button(self, c, sheet.r, 1.0)
					HdHud.wedge(self, HdArt.tex("symbol_" + sheet.ids[i]), c, sheet.r * 0.76, 0, 1, col)
					HdHud.rim(self, c, sheet.r, 1.0 if row >= 4 else 0.0)
			HdHud.wedge(self, HdArt.tex("ring_bereit"), Vector2(0.5, 8.5) * sheet.cell, sheet.r, 0, 1)

	func _init() -> void:
		transparent_bg = true
		disable_3d = true
		render_target_update_mode = SubViewport.UPDATE_DISABLED
		_painter.sheet = self
		_painter.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		add_child(_painter)

	func paint(radius: float, px: float) -> void:
		scale_px = px
		r = radius * px
		cell = int(ceilf(r * 1.3)) * 2
		size = Vector2i(cell * ids.size(), cell * ROWS)
		_painter.queue_redraw()
		render_target_update_mode = SubViewport.UPDATE_ONCE


## Kleine Zahl unten rechts an den Truppen wie in der Vorlage: der Preis
class Prices extends Control:
	var bar: Bar
	var _seen := []

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_dt: float) -> void:
		var now := bar.rounds().map(func(q: Round) -> bool: return q.rich)
		if now != _seen:
			_seen = now
			queue_redraw()

	func _draw() -> void:
		for q: Round in bar.rounds():
			if GameData.units.has(q.id):
				var c := q.position + q.size * 0.5
				HdHud.words(self, Vector2(c.x + q.r * 1.13 - 80.0, c.y + q.r), 80.0, str(bar.battle.cost_of(q.id)), int(q.r * 0.42), Color("#eeb27c") if q.rich else Color("#d8674e"), HORIZONTAL_ALIGNMENT_RIGHT)


class Round extends Control:
	var id := ""
	var battle: BattleManager
	var bar: Bar
	var hotkey := ""
	var slot := 0
	var nr := 0
	var r := 44.0
	var flash := 0.0
	var rich := true
	var _ready_share := 1.0
	var _seen := []
	static var _blend: CanvasItemMaterial

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		if _blend == null:
			_blend = CanvasItemMaterial.new()
			_blend.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
		material = _blend

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			var cost := battle.cost_of(id)
			var poor := not battle.economy.can_afford(cost)
			var loading: bool = battle.cooldowns[id] > 0.0
			var t := HdArt.label(id) + (" · %d Taler" % cost if cost > 0 else "")
			if poor:
				t += " – zu wenig Taler"
			elif loading and (GameData.units.has(id) or GameData.weapons[id].get("ability", false)):
				t += " – lädt noch"
				poor = true
			bar.tell(self, t, poor)
			battle.use_card(id)
			accept_event()

	func _process(dt: float) -> void:
		var ready := 1.0 - clampf(battle.cooldowns[id] / battle.cooldown_of(id), 0.0, 1.0)
		flash = 1.0 if ready >= 1.0 and _ready_share < 1.0 else move_toward(flash, 0.0, dt * 2.2)
		_ready_share = ready
		rich = battle.economy.can_afford(battle.cost_of(id))
		# Nur neu zeichnen, wenn sich etwas Sichtbares geändert hat
		var now := [int(ready * 240.0), rich, battle.selected == id]
		if now != _seen:
			_seen = now
			queue_redraw()

	func _draw() -> void:
		var s := bar.sheet
		if s.cell == 0:
			return
		var row := (1 if battle.selected == id else 0) + (0 if rich else 2)
		var full := rich and _ready_share >= 0.998
		var h := s.cell / s.scale_px
		# Auf ganze Bildpunkte gelegt, damit die fertigen Knöpfe scharf bleiben
		var c := ((position + size * 0.5) * s.scale_px).round() / s.scale_px - position.round()   # Godot rundet die Lage des Knopfes selbst
		draw_texture_rect_region(s.get_texture(), Rect2(c.x - h * 0.5, c.y - h * 0.5, h, h), Rect2(nr * s.cell, (row + (4 if full else 0)) * s.cell, s.cell, s.cell))
		if rich and not full and _ready_share > 0.004:
			# Der goldene Reif wächst beim Nachladen im Uhrzeigersinn über den grauen
			var n := maxi(3, int(48 * _ready_share))
			var p := PackedVector2Array([c])
			var mid := Vector2(0.5, 8.5) * s.cell
			var uv := PackedVector2Array([mid / Vector2(s.size)])
			for i in n + 1:
				var d := Vector2.from_angle(-PI * 0.5 + TAU * _ready_share * float(i) / n) * r * 1.02
				p.append(c + d)
				uv.append((mid + d * s.scale_px) / Vector2(s.size))
			draw_colored_polygon(p, Color.WHITE, uv, s.get_texture())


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
		var m := Color("#dcdcda")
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


## Runde Anzeigen oben: beide Burgen, darunter der Wind.
class Gauges extends Control:
	var battle: BattleManager
	var _shown := [1.0, 1.0]

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	var _seen := []

	func _process(dt: float) -> void:
		var now := [size, battle.wind, battle.mirrored]
		for i in battle.forts.size():
			var k: float = battle.forts[i].hp / battle.forts[i].max_hp
			_shown[i] = move_toward(_shown[i], k, dt * 0.35)
			now.append_array([k, _shown[i]])
		if now != _seen:
			_seen = now
			queue_redraw()

	func _life(c: Vector2, i: int, title: String, left: bool) -> void:
		var f: Fortress = battle.forts[i]
		var k: float = f.hp / f.max_hp
		var col: Color = HdArt.COAT[i]
		HdHud.button(self, c, 40, 1.0)
		HdHud.pie(self, c, 31, 0, 1, Color(0.03, 0.03, 0.035, 0.6))
		HdHud.pie(self, c, 31, 0, _shown[i], Color("#d9b46a", 0.8))
		HdHud.pie(self, c, 31, 0, k, col.lightened(0.12))
		HdHud.wedge(self, HdArt.tex("knopfgrund"), c, 26, 0, 1)
		HdHud.rim(self, c, 40, 1.0 if k > 0.34 else 0.0)
		HdHud.words(self, c + Vector2(-30, 7), 60, str(int(ceil(k * 100.0))), 20)
		HdHud.words(self, c + (Vector2(-196, 8) if left else Vector2(46, 8)), 150, title, 17, Color("#e6cf9c"), HORIZONTAL_ALIGNMENT_RIGHT if left else HORIZONTAL_ALIGNMENT_LEFT)

	func _draw() -> void:
		var c := size.x * 0.5
		_life(Vector2(c + (50 if battle.mirrored else -50), 48), 0, "Deine Burg", not battle.mirrored)
		if battle.forts.size() > 1:
			_life(Vector2(c + (-50 if battle.mirrored else 50), 48), 1, "Rotfels", battle.mirrored)
		var wd := battle.wind * (-1.0 if battle.mirrored else 1.0)
		if absf(wd) > 4.0:
			var o := Vector2(c, 110)
			var l := signf(wd) * (13.0 + absf(wd) * 0.5)
			var d := signf(wd)
			var tip := PackedVector2Array([o + Vector2(l + d * 10, 0), o + Vector2(l, -7), o + Vector2(l, 7)])
			var dark := Color(0.05, 0.035, 0.02, 0.85)
			draw_line(o - Vector2(l, 0), o + Vector2(l, 0), dark, 7.0, true)
			draw_polyline(PackedVector2Array([tip[0], tip[1], tip[2], tip[0]]), dark, 5.0, true)
			draw_line(o - Vector2(l, 0), o + Vector2(l, 0), Color("#e6cf9c"), 3.0, true)
			draw_colored_polygon(tip, Color("#e6cf9c"))


## Lebensbalken aller verwundeten Truppen. Überschneiden sich zwei, rückt einer nach oben.
class Bars extends Node2D:
	var battle: BattleManager
	const W := 24.0
	const H := 3.0
	const STEP := 6.5

	func _process(_dt: float) -> void:
		queue_redraw()

	## Liefert [Truppe, Rechteck]; vorn stehende Kämpfer behalten den untersten Platz.
	func _x(u: Unit) -> float:
		return u.position.x + u.drawn_shift().x

	## Kopf und Oberkörper einer Figur; davor darf kein Balken liegen
	static func figure(u: Unit) -> Array:
		if u.view == null:
			return []
		var at := u.position + u.drawn_shift()
		match u.id:
			"reiter": return [Rect2(at.x - 13.0, at.y - 90.0, 26.0, 52.0), Rect2(at.x + (16.0 if u.dir > 0.0 else -42.0), at.y - 66.0, 26.0, 30.0)]
			"katapult": return [Rect2(at.x - 26.0, at.y - 66.0, 52.0, 40.0)]
		return [Rect2(at.x - 10.0, at.y - 66.0, 20.0, 44.0)]

	func arrange() -> Array:
		var hurt := battle.units.filter(func(u: Unit) -> bool: return not u.dead and u.hp < u.max_hp)
		# Fußtruppen zuerst: Ihre Balken bleiben unten, die der Reiter und Geräte rücken darüber
		hurt.sort_custom(func(a: Unit, b: Unit) -> bool:
			var ta := float(HdArt.TOP.get(a.id, 0.0))
			var tb := float(HdArt.TOP.get(b.id, 0.0))
			return ta < tb if ta != tb else _x(a) * a.dir > _x(b) * b.dir)
		var solid := []
		for u: Unit in battle.units:
			if not u.dead:
				solid.append_array(figure(u))
		var out := []
		for u: Unit in hurt:
			var r := Rect2(_x(u) - W * 0.5, Tide.ground_y(_x(u)) - HdArt.TOP.get(u.id, float(u.d["size"][1])) * Unit.SIZE - 17.0 if not u.is_flying() else u.position.y - 60.0, W, H)
			var free := false
			while not free:
				free = true
				for o: Array in out:
					if (o[1] as Rect2).grow_individual(2, 2, 2, 1).intersects(r):
						r.position.y = (o[1] as Rect2).position.y - STEP
						free = false
				for f: Rect2 in solid:
					if f.grow(1.5).intersects(r):
						r.position.y = f.position.y - STEP
						free = false
			out.append([u, r])
		return out

	func _draw() -> void:
		var dt := get_process_delta_time() * (battle.speed if battle else 1.0)
		for e: Array in arrange():
			var u: Unit = e[0]
			var r: Rect2 = e[1]
			if u.view != null:   # gleitet auf seinen Platz, statt zu springen
				u.view.bar_y = r.position.y if u.view.bar_y == INF or battle.manual else lerpf(u.view.bar_y, r.position.y, 1.0 - exp(-dt * 16.0))
				r.position.y = u.view.bar_y
			var part := r.size.x * clampf(u.hp / u.max_hp, 0.0, 1.0)
			draw_rect(r.grow(1.0), Color(0.05, 0.04, 0.03, 0.85))
			# Auf dem Bildschirm immer von links nach rechts gefüllt
			draw_rect(Rect2(r.end.x - part if battle.mirrored else r.position.x, r.position.y, part, r.size.y), Color("#7ea6f2") if u.team == 0 else Color("#e2573f"))
