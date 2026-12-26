extends Control

func _ready() -> void:
	AudioManager.music("musik_menue")
	_build()

func _build() -> void:
	for c in get_children():
		c.free()
	var m := UiKit.screen(self, "herbstmuendung", 0.6)
	var v := UiKit.box(true)
	m.add_child(v)
	v.add_child(UiKit.header("Werkstatt"))
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	var list := UiKit.box(true, 10)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(list)
	var up := GameData.upgrades
	var have := ProgressionManager.unlocked_weapons() + ProgressionManager.unlocked_units()
	for sec: Array in [["Festung", up["fortress"].keys()], ["Waffen", up["weapon_cost"].keys()], ["Truppen", up["unit_cost"].keys()]]:
		list.add_child(UiKit.label(sec[0], 32, UiKit.PAPER, UiKit.title_font()))
		var grid := GridContainer.new()
		grid.columns = 4 if get_viewport_rect().size.x > 1200 else 3
		grid.add_theme_constant_override("h_separation", 12)
		grid.add_theme_constant_override("v_separation", 12)
		list.add_child(grid)
		for id: String in sec[1]:
			grid.add_child(_card(id, up["fortress"].has(id) or id in have))
	sc.set_deferred("scroll_vertical", get_meta("scroll", 0))
	set_meta("sc", sc)

func _card(id: String, open: bool) -> Control:
	var up := GameData.upgrades
	var info: Dictionary = up["fortress"].get(id, GameData.weapons.get(id, GameData.units.get(id, {})))
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", UiKit.panel(UiKit.TEAL if open else Color("#241c17"), 14, 14))
	var v := UiKit.box(true, 6)
	p.add_child(v)
	var h := UiKit.box(false, 10)
	v.add_child(h)
	if not up["fortress"].has(id):
		var ic := Pic.new()
		ic.id = id
		h.add_child(ic)
	h.add_child(UiKit.label(info["name"], 21, UiKit.PAPER, UiKit.bold()))
	if not open:
		v.add_child(UiKit.wrapped("Kommt nach „%s“." % ProgressionManager.unlock_level_name(id), 17, Color("#96886c")))
		return p
	var t := UiKit.wrapped(info["text"], 16, Color("#cbbb96"))
	t.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(t)
	var lv := ProgressionManager.upgrade_level(id)
	var pips := Pips.new()
	pips.n = lv
	v.add_child(pips)
	var cost := ProgressionManager.next_cost(id)
	var b := UiKit.button("Voll ausgebaut" if cost < 0 else "%d Bernstein" % cost, func() -> void:
		if ProgressionManager.buy(id):
			AudioManager.play("hammer")
			set_meta("scroll", (get_meta("sc") as ScrollContainer).scroll_vertical)
			_build.call_deferred(), true, 18)
	b.custom_minimum_size.y = 46
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.disabled = cost < 0 or int(SaveManager.data["amber"]) < cost
	v.add_child(b)
	return p


class Pips extends Control:
	var n := 0
	func _init() -> void:
		custom_minimum_size = Vector2(100, 14)
	func _draw() -> void:
		for i in 4:
			draw_rect(Rect2(i * 30, 2, 25, 9), UiKit.AMBER if i < n else Color(0, 0, 0, 0.35))


class Pic extends Control:
	var id := ""
	func _init() -> void:
		custom_minimum_size = Vector2(48, 44)
	func _ready() -> void:
		if GameData.units.has(id):
			var c := BattleCard.UnitIcon.new()
			c.id = id
			c.position = Vector2(24, 42) if id != "drachenreiter" else Vector2(30, 30)
			c.scale = Vector2.ONE * (0.55 if id in ["reiter", "katapult", "drachenreiter"] else 0.8)
			add_child(c)
	func _draw() -> void:
		if GameData.weapons.has(id):
			WeaponArt.icon(self, id, Vector2(24, 24), 0.95)
