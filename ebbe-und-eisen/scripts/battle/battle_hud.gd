class_name BattleHud
extends Control
## Anzeigen und Knöpfe im Gefecht, Pause und Ergebnis.

const AIM := {"ziehen": "Ziehen", "freihand": "Freihand +15 %", "tippen": "Tippen"}
var battle: BattleManager
var _taler: Label
var _note: Label
var _note_t := 0.0
var _hint: Label
var _hint_i := 0
var _pause: Control
var _gauge: Control

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	var s := UiKit.safe(self)
	if battle.hd:
		var bar := HdHud.Bar.new()
		bar.battle = battle
		bar.side = maxf(0.0, s.x - 16.0)
		bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(bar)
	var dock := UiKit.box(false, 5)
	dock.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	dock.offset_left = s.x
	dock.offset_right = -s.x
	dock.offset_top = -88.0 - s.y * 0.4
	dock.offset_bottom = -s.y * 0.4
	dock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dock)
	var n := 1
	for id: String in ([] if battle.hd else battle.weapons):
		dock.add_child(_card(id, str(n)))
		n += 1
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dock.add_child(gap)
	for i in (0 if battle.hd else battle.roster.size()):
		dock.add_child(_card(battle.roster[i], "QWERTZ"[i]))
	var top := UiKit.box(false, 10)
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.offset_left = s.x
	top.offset_right = -s.x
	top.offset_top = s.y
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top)
	if battle.hd:
		_round(top, "pause", toggle_pause)
		_round(top, "tempo", func() -> void: battle.speed = 2.0 if battle.speed == 1.0 else 1.0)
		_round(top, "schaden", show_damage)
	else:
		top.add_child(_small("Pause", toggle_pause))
	var fast: Button = _small("1×", func() -> void: pass)
	fast.pressed.connect(func() -> void:
		battle.speed = 2.0 if battle.speed == 1.0 else 1.0
		fast.text = "%d×" % int(battle.speed))
	if battle.hd:
		fast.free()
	else:
		top.add_child(fast)
	var gap2 := Control.new()
	gap2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap2.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(gap2)
	_taler = UiKit.label("", 30, Color("#ffd15c"), UiKit.bold())
	_taler.add_theme_constant_override("outline_size", 8)
	_taler.add_theme_color_override("font_outline_color", Color(UiKit.INK, 0.75))
	top.add_child(_taler)
	if battle.hd:
		_taler.add_theme_font_override("font", HdHud.font())
		_taler.add_theme_color_override("font_color", Color("#e6cf9c"))
		_taler.add_theme_font_size_override("font_size", 27)
		_taler.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_gauge = HdHud.Gauges.new() if battle.hd else Gauge.new()
	_gauge.battle = battle
	_gauge.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_gauge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_gauge)
	_note = UiKit.label("", 46, UiKit.PAPER, UiKit.title_font())
	_hint = UiKit.label("", 22, UiKit.PAPER, UiKit.bold())
	for l: Label in [_note, _hint]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
		l.add_theme_constant_override("outline_size", 10)
		l.add_theme_color_override("font_outline_color", Color(UiKit.INK, 0.8))
		add_child(l)
	if battle.hd:
		_note.add_theme_font_override("font", HdHud.font())
		_note.add_theme_font_size_override("font_size", 40)
	_note.offset_top = 128 if battle.hd else 108
	_hint.offset_top = 172
	add_child(Meter.new())
	announce(battle.level["name"])

func _card(id: String, key: String) -> Control:
	var c := BattleCard.new()
	c.id = id
	c.battle = battle
	c.hotkey = key
	return c

func _round(to: Control, kind: String, f: Callable) -> void:
	var b := HdHud.Menu.new()
	b.kind = kind
	b.battle = battle
	b.action = f
	to.add_child(b)

## Nur im Grafiktest: beide Burgen der Reihe nach in den nächsten Schadenszustand versetzen.
func show_damage() -> void:
	var s := (HdArt.state(battle.forts[1]) + 1) % 3
	for f: Fortress in battle.forts:
		f.hp = f.max_hp * [1.0, 0.6, 0.25][s]
	announce(["Unversehrt", "Beschädigt", "Schwer zerstört"][s])

func _small(t: String, f: Callable) -> Button:
	var b := UiKit.button(t, f, false, 20)
	b.custom_minimum_size = Vector2(64, 46)
	return b

func announce(t: String) -> void:
	if _note:
		_note.text = t
		_note_t = 2.6

func _hints() -> Array:
	var how := "Ziehe irgendwo im Feld zurück und lass los, um zu schießen."
	if SaveManager.data["settings"].get("aim", "ziehen") == "tippen":
		how = "Tippe auf ein Ziel, um zu schießen."
	return [how, "Rufe rechts unten Truppen für Taler.", "Bei Flut kommen Fußtruppen kaum voran, und Feuer erlischt.", "Ist die Rabenklippe halb zerstört, können deine Truppen ihre Laterne rauben."]

func _process(dt: float) -> void:
	_taler.text = "%d Taler" % int(battle.economy.taler)
	_note_t -= dt
	_note.modulate.a = clampf(_note_t, 0, 1)
	if not battle.hd:
		_gauge.queue_redraw()
	_hint.text = ""
	if battle.cfg.get("level", "") == "l01" and battle.cfg["mode"] == "feldzug" and not battle.over:
		var i := int(battle.elapsed / 9.0)
		if i < 4:
			_hint.text = _hints()[i]

func toggle_pause() -> void:
	if battle.over:
		return
	if _pause:
		_pause.queue_free()
		_pause = null
		get_tree().paused = false
		return
	get_tree().paused = true
	var v := _overlay("Pause")
	_pause = v.get_meta("root")
	v.add_child(UiKit.label("Zielen", 20))
	v.add_child(UiKit.choice(AIM, SaveManager.data["settings"].get("aim", "ziehen"), func(k: String) -> void:
		SaveManager.data["settings"]["aim"] = k
		SaveManager.save_game()))
	v.add_child(UiKit.button("Weiter", toggle_pause, true))
	if battle.hd:
		v.add_child(UiKit.button("Trefferflächen ausblenden" if HitView.on else "Trefferflächen zeigen", func() -> void:
			HitView.on = not HitView.on
			toggle_pause()))
		v.add_child(UiKit.button("Leistung ausblenden" if Meter.on else "Leistung anzeigen", func() -> void:
			Meter.on = not Meter.on
			toggle_pause()))
	v.add_child(UiKit.button("Neu beginnen", func() -> void: GameManager.goto("battle")))
	v.add_child(UiKit.button("Aufgeben", func() -> void: GameManager.goto("map" if battle.cfg["mode"] == "feldzug" else "menu")))

func _overlay(title: String) -> BoxContainer:
	var root := ColorRect.new()
	root.color = Color(UiKit.INK, 0.62)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(c)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UiKit.panel(UiKit.TEAL, 22, 26))
	p.custom_minimum_size.x = 520
	c.add_child(p)
	var v := UiKit.box(true, 12)
	v.set_meta("root", root)
	p.add_child(v)
	var l := UiKit.label(title, 54, UiKit.PAPER, UiKit.title_font())
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	return v

func show_result(r: Dictionary, out: Dictionary, reason: String) -> void:
	var endless: bool = r["mode"] == "sturmflut"
	var v := _overlay(("Welle %d" % r["wave"]) if endless else ("Sieg" if r["won"] else "Niederlage"))
	if int(out["stars"]) > 0:
		var st := StarRow.new()
		st.count = out["stars"]
		v.add_child(st)
	var lines := [reason, "+%d Bernstein für die Werkstatt" % out["amber"]]
	if out["record"]:
		lines.append("Neuer Rekord!")
	for u: String in out["unlocks"]:
		lines.append("Neu: " + String((GameData.weapons[u] if GameData.weapons.has(u) else GameData.units[u])["name"]))
	for t: String in lines:
		var l := UiKit.wrapped(t, 22, Color("#ffd15c") if t.begins_with("Neu") or t.begins_with("+") else UiKit.PAPER)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	var next := GameData.level_index(r["level"]) + 1
	if r["mode"] == "feldzug" and r["won"] and next < GameData.levels.size():
		v.add_child(UiKit.button("Nächstes Gefecht", func() -> void:
			var c := battle.cfg.duplicate()
			c["level"] = GameData.levels[next]["id"]
			GameManager.start_battle(c), true))
	else:
		v.add_child(UiKit.button("Noch einmal", func() -> void: GameManager.goto("battle"), true))
	v.add_child(UiKit.button("Werkstatt", func() -> void: GameManager.goto("workshop")))
	v.add_child(UiKit.button("Seekarte" if r["mode"] == "feldzug" else "Hauptmenü", func() -> void: GameManager.goto("map" if r["mode"] == "feldzug" else "menu")))


## Festungsleben, Gezeiten und Wind.
class Gauge extends Control:
	var battle: BattleManager

	func _bar(x: float, w: float, f: Fortress, col: Color, title: String, right: bool) -> void:
		var k := f.hp / f.max_hp
		draw_string_outline(UiKit.bold(), Vector2(x, 26), title, HORIZONTAL_ALIGNMENT_RIGHT if right else HORIZONTAL_ALIGNMENT_LEFT, w, 17, 6, Color(UiKit.INK, 0.8))
		draw_string(UiKit.bold(), Vector2(x, 26), title, HORIZONTAL_ALIGNMENT_RIGHT if right else HORIZONTAL_ALIGNMENT_LEFT, w, 17, UiKit.PAPER)
		Paper.poly(self, Paper.box(x - 3, 32, w + 6, 18), UiKit.INK, 2.0)
		if k > 0.0:
			Paper.grad(self, Paper.box(x + (w * (1 - k) if right else 0.0), 35, w * k, 12), col.lightened(0.25), col)

	func _draw() -> void:
		var c := size.x * 0.5
		var mine: float = c + 74 if battle.mirrored else c - 294
		var theirs: float = c - 294 if battle.mirrored else c + 74
		_bar(mine, 220, battle.forts[0], UnitArt.COAT[0], "Laternenfeste", not battle.mirrored)
		if battle.forts.size() > 1:
			_bar(theirs, 220, battle.forts[1], Color("#8a4468"), "Rabenklippe", battle.mirrored)
		else:
			draw_string(UiKit.bold(), Vector2(theirs, 46), "Welle %d" % battle.ai.wave, HORIZONTAL_ALIGNMENT_CENTER, 220, 26, UiKit.PAPER)
		# Gezeitenuhr
		var at := Vector2(c, 46)
		draw_circle(at, 37, UiKit.INK)
		var h := lerpf(24.0, -22.0, battle.tide.share())
		var a := asin(clampf(h / 32.0, -1, 1))
		Paper.poly(self, Paper.oval(at, 32, 32, 28), Color("#d8c48f"))
		Paper.poly(self, Paper.oval(at, 32, 32, 24, a, PI - a), Color("#4d7480"))
		var sec := battle.tide.seconds_to_change()
		var up := battle.tide.natural_level(battle.tide.time) <= 0.7
		draw_string(UiKit.bold(), at + Vector2(-32, 7), "%d" % ceil(sec), HORIZONTAL_ALIGNMENT_CENTER, 64, 22, UiKit.INK)
		var cap := "Flut in" if up else "Ebbe in"
		draw_string_outline(UiKit.bold(), Vector2(c - 60, 100), cap, HORIZONTAL_ALIGNMENT_CENTER, 120, 15, 5, Color(UiKit.INK, 0.8))
		draw_string(UiKit.bold(), Vector2(c - 60, 100), cap, HORIZONTAL_ALIGNMENT_CENTER, 120, 15, UiKit.PAPER)
		var wd := battle.wind * (-1.0 if battle.mirrored else 1.0)
		if absf(wd) > 4.0:
			var o := Vector2(c + 190, 70)
			var l := signf(wd) * (16.0 + absf(wd) * 0.7)
			draw_line(o - Vector2(l, 0), o + Vector2(l, 0), UiKit.PAPER, 3.0, true)
			draw_polyline(PackedVector2Array([o + Vector2(l - signf(wd) * 9, -7), o + Vector2(l, 0), o + Vector2(l - signf(wd) * 9, 7)]), UiKit.PAPER, 3.0, true)
			draw_string(UiKit.bold(), o + Vector2(-110, 5), "Wind", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, UiKit.PAPER)


class StarRow extends Control:
	var count := 0
	var r := 24.0
	func _init() -> void:
		custom_minimum_size = Vector2(170, 58)
	func _draw() -> void:
		for i in 3:
			var pts := PackedVector2Array()
			for k in 10:
				pts.append(Vector2(size.x * 0.5 + (i - 1) * r * 2.4, size.y * 0.5) + Vector2.from_angle(-PI / 2 + k * PI / 5) * r * (1.0 if k % 2 == 0 else 0.48))
			Paper.poly(self, pts, Color("#ffc94f") if i < count else Color(0, 0, 0, 0.3))
