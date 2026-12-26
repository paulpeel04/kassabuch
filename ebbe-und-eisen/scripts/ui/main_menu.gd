extends Control
var _forts := []

func _ready() -> void:
	AudioManager.music("musik_menue")
	var next: Dictionary = GameData.levels[ProgressionManager.next_level_index()]
	var m := UiKit.screen(self, next["env"], 0.0)
	var world: Node2D = get_child(0)
	for t in 2:
		var f := Fortress.new()
		world.add_child(f)
		f.setup(self, t, 100)
		f.position.x = 1120 if t == 0 else 560
		f.scale *= 1.25 if t == 0 else 0.62
		f.position.y = 556 if t == 0 else 524
		f.scale.x = -absf(f.scale.x) if t == 0 else absf(f.scale.x)
		_forts.append(f)
	var fade := TextureRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(UiKit.INK, 0.92), Color(UiKit.INK, 0.0)])
	var tex := GradientTexture2D.new()
	tex.gradient = g
	fade.texture = tex
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade.anchor_right = 0.62
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fade)
	move_child(fade, 1)
	var v := UiKit.box(true, 11)
	v.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.custom_minimum_size.x = 400
	m.add_child(v)
	v.add_child(UiKit.label("Ebbe & Eisen", 88, UiKit.PAPER, UiKit.title_font()))
	v.add_child(UiKit.label("Zwei Festungen, ein Damm, die Flut dazwischen.", 21, Color("#cbbb96")))
	v.add_child(UiKit.button("Neue Grafik testen", func() -> void:
		GameManager.start_battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}), true, 28))
	v.add_child(UiKit.button("Feldzug", func() -> void: GameManager.goto("map")))
	v.add_child(UiKit.button("Sturmflut" + ("  (Rekord: Welle %d)" % SaveManager.data["endless_best"] if int(SaveManager.data["endless_best"]) > 0 else ""), func() -> void:
		GameManager.start_battle({"mode": "sturmflut", "env": GameData.environments["order"].pick_random(), "difficulty": SaveManager.data["difficulty"]})))
	v.add_child(UiKit.button("Freies Gefecht", func() -> void: GameManager.goto("skirmish")))
	v.add_child(UiKit.button("Werkstatt", func() -> void: GameManager.goto("workshop")))
	v.add_child(UiKit.button("Einstellungen", func() -> void: GameManager.goto("settings")))
	if OS.has_feature("windows") or OS.has_feature("linux"):
		v.add_child(UiKit.button("Beenden", func() -> void: get_tree().quit()))

func _process(dt: float) -> void:
	for f: Fortress in _forts:
		f.step(dt)
