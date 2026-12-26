extends Control

func _ready() -> void:
	AudioManager.music("musik_menue")
	var s: Dictionary = SaveManager.data["settings"]
	var m := UiKit.screen(self, "kiefernfjord", 0.55)
	var v := UiKit.box(true, 14)
	m.add_child(v)
	v.add_child(UiKit.header("Einstellungen"))
	var set_key := func(key: String, val: Variant) -> void:
		s[key] = val
		SaveManager.save_game()
		AudioManager.apply_volume()
	for row: Array in [["Musik", "music"], ["Klänge", "sfx"]]:
		var h := UiKit.box(false, 20)
		var l := UiKit.label(row[0], 23)
		l.custom_minimum_size.x = 230
		h.add_child(l)
		var sl := HSlider.new()
		sl.max_value = 1.0
		sl.step = 0.05
		sl.value = s[row[1]]
		sl.custom_minimum_size = Vector2(420, 48)
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.value_changed.connect(func(x: float) -> void: set_key.call(row[1], x))
		sl.drag_ended.connect(func(_c: bool) -> void: AudioManager.play("treffer"))
		h.add_child(sl)
		v.add_child(h)
	for row: Array in [["Deine Seite", "side", {"links": "Links", "rechts": "Rechts"}, "rechts"], ["Zielen", "aim", BattleHud.AIM, "ziehen"]]:
		var h := UiKit.box(false, 20)
		var l := UiKit.label(row[0], 23)
		l.custom_minimum_size.x = 230
		h.add_child(l)
		var c := UiKit.choice(row[2], s.get(row[1], row[3]), func(k: String) -> void: set_key.call(row[1], k))
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(c)
		v.add_child(h)
	var h2 := UiKit.box(false, 20)
	var l2 := UiKit.label("Wackeln bei Treffern", 23)
	l2.custom_minimum_size.x = 230
	h2.add_child(l2)
	var c2 := UiKit.choice({"an": "An", "aus": "Aus"}, "an" if s["shake"] else "aus", func(k: String) -> void: set_key.call("shake", k == "an"))
	c2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h2.add_child(c2)
	v.add_child(h2)
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	var armed := [false]
	var b := UiKit.button("Spielstand löschen", func() -> void: pass)
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.pressed.connect(func() -> void:
		if armed[0]:
			SaveManager.reset()
			GameManager.goto("menu")
		else:
			armed[0] = true
			b.text = "Wirklich löschen? Noch einmal tippen")
	v.add_child(b)
