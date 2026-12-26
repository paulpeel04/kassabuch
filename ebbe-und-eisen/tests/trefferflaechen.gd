extends Node
## Passen Burgbild und Trefferfläche zusammen? Schießt mit allen Waffen auf beide Burgen und prüft jeden Flugschritt am Bild.
## godot --headless --path . res://tests/trefferflaechen.tscn                          Messung
## godot --fixed-fps 60 --path . res://tests/trefferflaechen.tscn -- bilder <ordner>   Prüfbilder aus dem Spiel
## godot --headless … -- alt <bildordner> [zustand]   dieselbe Messung mit den früheren Burgbildern (1000 x 950)
var origin := Vector2(13.0 * 32, 23.5 * 32)
var scale_px := 32.0 / 10.0
var folder := ""
var pics := {}
var fails := 0


func _ready() -> void:
	SaveManager.path = "user://test.json"
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	var a := OS.get_cmdline_user_args()
	if a.size() > 1 and a[0] == "bilder":
		await _bilder(a[1])
	else:
		if a.size() > 1 and a[0] == "alt":
			folder = a[1]
			origin = Vector2(600, 850)
			scale_px = 2.5
		for state in ([int(a[-1])] if a.size() > 0 and a[-1].is_valid_int() else range(3)):
			_messen(state)
	get_tree().quit(1 if fails else 0)


func _battle() -> BattleManager:
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 5
	b.ai.income = 0.0
	b.ai.budget = 0.0
	b.ai.fire_t = 1e9
	return b


func _pic(team: int, state: int) -> Image:
	var n := "burg_%s_%d.png" % [HdArt.TEAM[team], state]
	if not pics.has(n):
		pics[n] = Image.load_from_file(folder + "/" + n) if folder != "" else (load("res://assets/hd/" + n) as Texture2D).get_image()
	return pics[n]


## Liegt der Punkt sichtbar auf massiver Burg? Das offene Holzgerüst und der Fels unter dem Boden zählen nicht.
func _massive(f: Fortress, p: Vector2, state: int) -> bool:
	var l := Vector2((p.x - f.position.x) * f.scale.x, p.y - f.position.y)
	if l.y > -3.0 or (folder == "" and l.x > 47.0 and l.x < 121.0 and l.y > -147.0 and l.y < -63.0):
		return false
	var q := Vector2i(l * scale_px + origin)
	var img := _pic(f.team, state)
	return q.x >= 0 and q.y >= 0 and q.x < img.get_width() and q.y < img.get_height() and img.get_pixelv(q).a > 0.5


func _messen(state: int) -> void:
	var b := _battle()
	var shots := 0
	var hits := 0
	var through := 0
	var worst := 0.0
	var empty := 0
	var far := 0.0
	for target in 2:
		var f: Fortress = b.forts[target]
		f.max_hp = 1e9
		f.hp = 1e9 * [1.0, 0.6, 0.3][state]
		var from: Vector2 = b.forts[1 - target].launcher_pos()
		for id: String in ["bolzen", "faecher", "glutampel", "muehlstein", "harpune", "donnerfass", "_pfeil", "_brocken"]:
			if not GameData.weapons.has(id):
				continue
			var starts := [from, Vector2(640, 500), Vector2(640 + 260 * f.scale.x * -1.0, 505)] if id.begins_with("_") else [from]
			for wind: float in [-30.0, 25.0]:
				b.wind = wind
				for s: Vector2 in starts:
					for x in range(-122, 123, 13):
						for y in range(-222, 1, 19):
							for deg: float in [20.0, 45.0, 64.0]:
								var goal := f.position + Vector2(x * f.scale.x, y)
								var v := Ballistics.solve(s, goal, wind, deg_to_rad(deg))
								if v == Vector2.ZERO or v.length() > Ballistics.MAX_SPEED:
									continue
								var p := b._shot(id, 1 - target, s, v, 1.0)
								var was := f.hp
								var seen := 0.0
								var last := p.position
								for k in 400:
									p.step(1.0 / 120.0)
									if f.hp < was or p.done or p.rolling or p.stuck > 0.0:
										break
									if _massive(f, p.position, state):
										seen += p.position.distance_to(last)
									last = p.position
								shots += 1
								if f.hp < was:
									hits += 1
									var d := _distance(f, p.position, state)
									far = maxf(far, d)
									empty += int(d > p.radius * 0.5 + 4.0)
								if seen > 6.0:
									through += 1
								worst = maxf(worst, seen)
								b.projectiles.erase(p)
								p.free()
								f.hp = 1e9 * [1.0, 0.6, 0.3][state]
								for e in b.fires:
									if e is Node: e.queue_free()
								b.fires.clear()
	print("Bauzustand %d: %d Schüsse, %d Burgtreffer | sichtbar durch Mauerwerk geflogen: %d (%.1f %%), längste Strecke %.1f Einheiten | Treffer ohne sichtbare Burg: %d, größter Abstand %.1f" % [state, shots, hits, through, 100.0 * through / shots, worst, empty, far])
	fails += through
	b.free()


## Abstand vom Einschlag bis zur nächsten sichtbaren Burgstelle
func _distance(f: Fortress, p: Vector2, state: int) -> float:
	for r in range(0, 60):
		for i in (1 if r == 0 else 16):
			if _massive(f, p + Vector2.from_angle(i * TAU / 16.0) * r, state) or p.y - f.position.y > -4.0:
				return r
	return 60.0


func _bilder(dir: String) -> void:
	RenderingServer.render_loop_enabled = false   # braucht --fixed-fps 60
	for shot in 4:
		var b := _battle()
		HitView.on = shot != 3
		for t in 2:
			var f: Fortress = b.forts[t]
			f.hp = f.max_hp * [1.0, 0.6, 0.3, 1.0][shot]
			for k in 14:
				var goal := f.position + Vector2(b.rng.randf_range(-115, 112) * f.scale.x, b.rng.randf_range(-200, -15))
				var v := Ballistics.aim(b.forts[1 - t].launcher_pos(), goal, b.wind)
				if v != Vector2.ZERO and shot < 3:
					b._shot("bolzen", 1 - t, b.forts[1 - t].launcher_pos(), v, 0.2)
		for k in 170: b.step(1.0 / 60.0)
		b.hud._note_t = 0.0
		for k in 20: await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		for k in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/treffer_%d.png" % [dir, shot])
		RenderingServer.render_loop_enabled = false
		b.free()
	HitView.on = false
