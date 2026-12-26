extends Control
var _pick := 0
var _info: BoxContainer
var _map: SeaMap

func _ready() -> void:
	AudioManager.music("musik_menue")
	_pick = ProgressionManager.next_level_index()
	var m := UiKit.screen(self, "salzgaerten", 0.62)
	var v := UiKit.box(true)
	m.add_child(v)
	v.add_child(UiKit.header("Seekarte"))
	var h := UiKit.box(false, 20)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	_map = SeaMap.new()
	_map.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_map.picked.connect(func(i: int) -> void:
		_pick = i
		AudioManager.play("klick")
		_refresh())
	h.add_child(_map)
	var p := PanelContainer.new()
	p.custom_minimum_size.x = 410
	p.add_theme_stylebox_override("panel", UiKit.panel(UiKit.TEAL, 20, 22))
	h.add_child(p)
	_info = UiKit.box(true, 12)
	p.add_child(_info)
	_refresh()

func _refresh() -> void:
	_map.pick = _pick
	_map.queue_redraw()
	for c in _info.get_children():
		c.queue_free()
	var l: Dictionary = GameData.levels[_pick]
	_info.add_child(UiKit.label(l["name"], 38, UiKit.PAPER, UiKit.title_font()))
	_info.add_child(UiKit.label(GameData.environments[l["env"]]["name"], 18, Color("#e2b04a"), UiKit.bold()))
	_info.add_child(UiKit.wrapped(l["text"], 20))
	var names := PackedStringArray()
	for u: String in l["units"]:
		names.append(GameData.units[u]["name"])
	_info.add_child(UiKit.wrapped("Gegner: " + ", ".join(names), 17, Color("#cbbb96")))
	var gain := PackedStringArray()
	for u: String in l["unlock_units"] + l["unlock_weapons"]:
		gain.append((GameData.weapons[u] if GameData.weapons.has(u) else GameData.units[u])["name"])
	if gain.size() > 0:
		_info.add_child(UiKit.wrapped("Schaltet frei: " + ", ".join(gain), 17, Color("#e2b04a")))
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_info.add_child(gap)
	var d := {}
	for k: String in GameData.difficulties["order"]:
		d[k] = GameData.difficulties[k]["name"]
	_info.add_child(UiKit.choice(d, SaveManager.data["difficulty"], func(k: String) -> void:
		SaveManager.data["difficulty"] = k
		SaveManager.save_game()))
	_info.add_child(UiKit.button("Ins Gefecht", func() -> void:
		GameManager.start_battle({"mode": "feldzug", "level": GameData.levels[_pick]["id"], "difficulty": SaveManager.data["difficulty"]}), true, 28))


class SeaMap extends Control:
	signal picked(i: int)
	var pick := 0

	func _at(i: int) -> Vector2:
		var p: Array = GameData.levels[i]["map"]
		return Vector2(remap(p[0], 60, 860, 40, size.x - 40), remap(p[1], 100, 540, 50, size.y - 50))

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			for i in GameData.levels.size():
				if ProgressionManager.is_unlocked(i) and e.position.distance_to(_at(i)) < 38:
					picked.emit(i)

	func _draw() -> void:
		draw_style_box(UiKit.panel(Color("#cdb685"), 20, 0), Rect2(Vector2.ZERO, size))
		var g := RandomNumberGenerator.new()
		g.seed = 4
		for i in 30:
			var p := Vector2(g.randf_range(30, size.x - 60), g.randf_range(30, size.y - 30))
			draw_polyline(PackedVector2Array([p, p + Vector2(8, -4), p + Vector2(16, 0), p + Vector2(24, -4), p + Vector2(32, 0)]), Color("#5a4a30", 0.45), 2.0, true)
		for i in GameData.levels.size():
			var col := Color(String(GameData.environments[GameData.levels[i]["env"]]["ground"])).lerp(Color("#c7a873"), 0.3)
			var pts := PackedVector2Array()
			for k in 14:
				pts.append(_at(i) + Vector2.from_angle(k * TAU / 14) * Vector2(1.25, 0.85) * g.randf_range(34, 48))
			Paper.poly(self, pts, col, 5.0)
		for i in GameData.levels.size() - 1:
			var a := _at(i)
			var b := _at(i + 1)
			draw_dashed_line(a, b, Color("#8c3f30", 0.9 if ProgressionManager.is_unlocked(i + 1) else 0.3), 3.5, 11.0)
		for i in GameData.levels.size():
			var open := ProgressionManager.is_unlocked(i)
			var at := _at(i)
			if i == pick:
				draw_circle(at, 29, UiKit.INK)
			draw_circle(at, 23, UiKit.AMBER if open else Color("#9d9684"))
			draw_string(UiKit.bold(), at + Vector2(-25, 8), str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, 50, 24, UiKit.INK if open else Color(UiKit.INK, 0.45))
			for s in ProgressionManager.stars(GameData.levels[i]["id"]):
				var pts := PackedVector2Array()
				for k in 10:
					pts.append(at + Vector2((s - 1) * 17, 36) + Vector2.from_angle(-PI / 2 + k * PI / 5) * (9.0 if k % 2 == 0 else 4.0))
				Paper.poly(self, pts, Color("#b5482f"))
