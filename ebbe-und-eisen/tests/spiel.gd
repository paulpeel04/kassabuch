extends Node
## Automatischer Spieler: kauft, zielt und schießt wie ein Mensch und prüft dabei jeden Rechenschritt auf Fehler.
## godot --headless --path . res://tests/spiel.tscn -- masse <teil> <teile>   viele ganze Gefechte in allen Spielarten
## godot --fixed-fps 60 --path . res://tests/spiel.tscn -- waffen <ordner>   jede Fähigkeit im Flug und beim Einschlag
## godot --fixed-fps 60 --path . res://tests/spiel.tscn -- ende <ordner>   Bilder vom Einsturz beider Burgen und von beiden Ergebnisfenstern
## godot --fixed-fps 30 --write-movie film.avi --path . res://tests/spiel.tscn -- film <nummer>   ein Spiel vom Menü bis zum Ergebnis,
## bedient über echte Tipp- und Ziehbewegungen, mit Ton
var probleme := {}
var stats := {}
var last := {}
var pairs := {}


func melde(what: String, detail := "") -> void:
	if not probleme.has(what):
		probleme[what] = [0, detail]
	probleme[what][0] += 1


func zahl(k: String, v: float) -> void:
	if not stats.has(k):
		stats[k] = [0, 0.0, 0.0]
	stats[k][0] += 1
	stats[k][1] += v
	stats[k][2] = maxf(stats[k][2], v)


func _ready() -> void:
	SaveManager.path = "user://spiel_%d.json" % OS.get_process_id()
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	var a := OS.get_cmdline_user_args()
	if a[0] == "waffen":
		_waffen(a[1])
		return
	if a[0] == "ende":
		_ende(a[1])
		return
	if a[0] == "film":
		_film(int(a[1]))
		return
	var teil := int(a[1])
	var teile := int(a[2])
	var liste := []
	for k in 14:
		liste.append({"mode": "frei", "env": "rotfels", "difficulty": ["ruhig", "ruhig", "rau", "orkan"][k % 4]})
	for l: Dictionary in GameData.levels:
		liste.append({"mode": "feldzug", "level": l["id"], "env": l["env"], "difficulty": "ruhig"})
	for e: String in GameData.environments["order"]:
		liste.append({"mode": "frei", "env": e, "difficulty": "rau"})
		if liste.size() % 2 == 0:
			liste.append({"mode": "sturmflut", "env": e, "difficulty": "ruhig"})
	for i in liste.size():
		if i % teile == teil:
			_gefecht(liste[i], 100 + i)
	for k: String in probleme:
		print("PROBLEM %6d x %s | z. B. %s" % [probleme[k][0], k, probleme[k][1]])
	for k: String in stats:
		print("WERT %s: Mittel %.2f, höchstens %.2f (%d)" % [k, stats[k][1] / stats[k][0], stats[k][2], stats[k][0]])
	var order := pairs.keys()
	order.sort_custom(func(x: String, y: String) -> bool: return pairs[x] > pairs[y])
	for k: String in order.slice(0, 40):
		print("SPRUNG %5d x %s" % [pairs[k], k])
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveManager.path))
	get_tree().quit()


# --- Ein ganzes Spiel über die Oberfläche ------------------------------------

var finger: Finger

func _film(sd: int) -> void:
	SaveManager.data["settings"]["music"] = 0.55
	SaveManager.data["settings"]["sfx"] = 0.8
	AudioManager.apply_volume()
	seed(sd)
	RenderingServer.render_loop_enabled = OS.has_feature("movie")   # ohne Film nur rechnen; braucht --fixed-fps
	process_mode = Node.PROCESS_MODE_ALWAYS
	var layer := CanvasLayer.new()
	layer.layer = 120
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	finger = Finger.new()
	layer.add_child(finger)
	await get_tree().process_frame
	reparent(get_tree().root)
	get_tree().current_scene = null   # sonst räumt der Szenenwechsel den Spieler mit weg
	get_tree().change_scene_to_file("res://scenes/main_menu/main_menu.tscn")
	await _sec(1.6)
	await _tap_text("Neue Grafik testen")
	await _sec(1.0)
	var b := get_tree().current_scene as BattleManager
	if b == null:
		print("PROBLEM Gefecht startet nicht über das Menü, Szene: ", get_tree().current_scene)
		get_tree().quit(1)
		return
	b.rng.seed = sd
	var bot := Bot.new(b, sd)
	bot.siege = true
	var shown := false
	var t0 := b.elapsed
	while not b.over and b.elapsed < 200.0:
		await _sec(bot.rng.randf_range(0.15, 0.45))
		if b.over:
			break
		if not shown and b.elapsed - t0 > 24.0:   # Prüfansicht einmal zeigen
			shown = true
			await _menu("Trefferflächen zeigen")
		elif shown and HitView.on and b.elapsed - t0 > 33.0:
			await _menu("Trefferflächen ausblenden")
		var p := bot.plan()
		if p.is_empty():
			continue
		if p[0] == "schuss":
			await _zieh(b, p[1])
			bot.shots += 1
		else:
			var before: float = b.economy.taler
			var card := _find(b, func(c: Node) -> bool: return c is HdHud.Round and c.id == p[1])
			if card == null:
				print("PROBLEM Knopf fehlt: ", p[1])
				continue
			await _tap(card)
			if p[0] == "kaufen":
				bot.buys += 1
				if b.cooldowns[p[1]] <= 0.0:
					print("PROBLEM Kauf über den Knopf ohne Wirkung: ", p[1], " Taler ", before, " → ", b.economy.taler)
			elif not GameData.weapons[p[1]].get("ability", false) and b.selected != p[1]:
				print("PROBLEM Waffenknopf ohne Wirkung: ", p[1])
	print("FILM Gefecht %d: %s nach %.0f s, Burgen %.0f / %.0f, %d Schüsse, %d Käufe" % [sd, b.win_reason, b.elapsed, b.forts[0].hp, b.forts[1].hp, bot.shots, bot.buys])
	await _sec(5.5)
	if _find(b, func(c: Node) -> bool: return c is Button and c.text == "Hauptmenü") == null:
		print("PROBLEM Ergebnisfenster fehlt")
	await _tap_text("Hauptmenü")
	await _sec(1.2)
	print("FILM Ende in Szene ", get_tree().current_scene.name)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SaveManager.path))
	get_tree().quit()


func _bild(datei: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false


func _waffen(ordner: String) -> void:
	DirAccess.make_dir_recursive_absolute(ordner)
	RenderingServer.render_loop_enabled = false   # nur für die Bilder zeichnen; braucht --fixed-fps
	for id: String in HdArt.WEAPONS:
		GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
		seed(4)
		var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
		b.manual = true
		add_child(b)
		b.rng.seed = 4
		b.wind = 0.0
		b.economy.taler = 400
		for x: float in [0.0, 46.0, 92.0]:
			b.spawn_unit("schwert", 1).position.x = 640.0 + x
		if id == "maurer":
			b.forts[0].hp = b.forts[0].max_hp * 0.5
		for i in 20:
			b.step(1.0 / 60.0)
		b.hud._note_t = 0.0
		var knopf := _find(b, func(c: Node) -> bool: return c is HdHud.Round and c.id == id)
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = true
		knopf._gui_input(e)
		if id != "maurer":
			if not b.fire(Ballistics.aim(b.forts[0].launcher_pos(), Vector2(650, 540), b.wind)):
				print("PROBLEM %s schießt nicht" % id)
			for i in 40:
				b.step(1.0 / 60.0)
			await _bild("%s/%s_1.png" % [ordner, id])
			while b.projectiles.any(func(p: Projectile) -> bool: return p.team == 0 and p.stuck <= 0.0 and not p.rolling):
				b.step(1.0 / 60.0)
			for i in 10:
				b.step(1.0 / 60.0)
			await _bild("%s/%s_2.png" % [ordner, id])
		else:
			for i in 60:
				b.step(1.0 / 60.0)
			await _bild("%s/%s_1.png" % [ordner, id])
			for i in 330:
				b.step(1.0 / 60.0)
			await _bild("%s/%s_2.png" % [ordner, id])
		b.free()
	get_tree().quit()


func _ende(ordner: String) -> void:
	DirAccess.make_dir_recursive_absolute(ordner)
	var film := OS.has_feature("movie")   # mit --write-movie: Einsturz von Rotfels als Film
	RenderingServer.render_loop_enabled = film   # sonst nur für die Bilder zeichnen; braucht --fixed-fps
	for verlierer in ([1] if film else [1, 0]):
		GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
		seed(4)
		var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
		add_child(b)
		for id: String in ["schwert", "reiter", "axt", "bogen"]:
			b.spawn_unit(id, 0)
			b.spawn_unit(id, 1)
		await _sec(3.0)
		var f: Fortress = b.forts[verlierer]
		f.hp = f.max_hp * 0.3
		await _sec(1.0)
		f.hit(f.max_hp, f.position + Vector2(60 * f.scale.x, -120))
		var t := 0.0
		for z: float in [0.1, 0.5, 1.0, 1.8, 3.0, 5.0]:
			await _sec(z - t)
			t = z
			if film:
				continue
			RenderingServer.render_loop_enabled = true
			for i in 4:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/ende_%d_%d.png" % [ordner, verlierer, int(z * 10)])
			RenderingServer.render_loop_enabled = false
		b.free()
	get_tree().quit()


func _sec(t: float) -> void:
	await get_tree().create_timer(t, true).timeout


func _find(from: Node, test: Callable) -> Control:
	for c in from.get_children():
		if c is Control and (c as Control).is_visible_in_tree() and test.call(c):
			return c
		var o := _find(c, test)
		if o != null:
			return o
	return null


func _event(at: Vector2, kind: int) -> void:   # 1 drücken, 2 bewegen, 0 loslassen
	finger.to(at, kind != 0)
	if kind == 2:
		var m := InputEventMouseMotion.new()
		m.position = at
		m.global_position = at
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		Input.parse_input_event(m)
		return
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = kind == 1
	e.position = at
	e.global_position = at
	Input.parse_input_event(e)


func _tap(c: Control) -> void:
	var at := c.get_global_rect().get_center()
	_event(at, 1)
	await _sec(0.08)
	_event(at, 0)
	await _sec(0.08)


func _tap_text(t: String) -> void:
	var c := _find(get_tree().current_scene, func(n: Node) -> bool: return n is Button and n.text.begins_with(t))
	if c == null:
		print("PROBLEM Knopf nicht gefunden: ", t)
		return
	await _tap(c)


func _menu(t: String) -> void:
	await _tap(_find(get_tree().current_scene, func(c: Node) -> bool: return c is HdHud.Menu and c.kind == "pause"))
	await _sec(0.7)
	await _tap_text(t)
	await _sec(0.2)


## Zielen wie mit dem Finger: drücken, zurückziehen, loslassen
func _zieh(b: BattleManager, v: Vector2) -> void:
	var share := clampf((v.length() - Ballistics.MIN_SPEED) / (Ballistics.MAX_SPEED - Ballistics.MIN_SPEED), 0.0, 1.0)
	var pull := v.normalized() * maxf(24.0, share * Ballistics.MAX_PULL)
	var from := get_viewport().get_visible_rect().size * Vector2(0.60, 0.42)
	_event(from, 1)
	for i in 9:
		await get_tree().process_frame
		_event(from - pull * b.world.scale * smoothstep(0.0, 1.0, (i + 1) / 9.0), 2)
	await _sec(0.12)
	_event(from - pull * b.world.scale, 0)


class Finger extends Node2D:
	var down := false
	var fade := 0.0
	func to(at: Vector2, on: bool) -> void:
		position = at
		down = on
		fade = 1.0
	func _process(dt: float) -> void:
		if not down:
			fade = maxf(0.0, fade - dt * 4.0)
		queue_redraw()
	func _draw() -> void:
		draw_circle(Vector2.ZERO, 17.0, Color(1, 1, 1, 0.28 * fade))
		draw_arc(Vector2.ZERO, 17.0, 0, TAU, 32, Color(1, 1, 1, 0.75 * fade), 2.0, true)


func _gefecht(cfg: Dictionary, sd: int) -> void:
	GameManager.battle_config = cfg
	seed(sd)
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = sd
	var bot := Bot.new(b, sd)
	var bars := HdHud.Bars.new()
	bars.battle = b
	last.clear()
	var name_ := "%s %s %s" % [cfg["mode"], cfg.get("level", cfg["env"]), cfg["difficulty"]]
	var k := 0
	while not b.over and k < 60 * (300 if cfg["mode"] == "sturmflut" else 480):
		bot.step(1.0 / 60.0)
		b.step(1.0 / 60.0)
		_pruefe(b, name_)
		if b.hd:
			_pruefe_bild(b, name_, bars, k)
		k += 1
	for j in 60 * 4:
		b.step(1.0 / 60.0)
	if not b.over and cfg["mode"] != "sturmflut":   # die Sturmflut hat kein Ende
		melde("Gefecht nach 480 s nicht entschieden", name_)
	var ende := "Sieg" if b.won else "Niederlage" if b.over else "offen"
	print("GEFECHT %-32s %-10s %5.1f s  Burgen %4.0f / %4.0f  Schüsse %3d  Käufe %2d  %s" % [name_, ende, b.elapsed, b.forts[0].hp, b.forts[1].hp if b.forts.size() > 1 else 0.0, bot.shots, bot.buys, ("Welle %d" % b.ai.wave) if b.ai is WaveController else b.win_reason])
	bars.free()
	b.free()


func _pruefe(b: BattleManager, n: String) -> void:
	for u: Unit in b.units:
		var w := "%s, %s Seite %d bei %.0f, %.1f s" % [n, u.id, u.team, u.position.x, b.elapsed]
		if not u.position.is_finite():
			melde("Position ungültig", w)
		if u.dead:
			continue
		if u.position.x < 0.0 or u.position.x > 1280.0:
			if not u.has_meta("fort"):   # je Truppe einmal
				u.set_meta("fort", true)
				melde("Truppe verlässt das Feld" + (" (Sturmflut, ursprüngliche Regel)" if b.forts.size() < 2 else ""), w)
		if u.hp > u.max_hp + 0.01 or u.hp <= 0.0:
			melde("Leben außerhalb der Grenzen", w)
		var m: Dictionary = last.get_or_add(u.get_instance_id(), {"idle": 0.0, "at": u.attack_t, "x": 0.0, "frame": -1, "anim": "", "t": 99.0})
		if u.moving or u.attack_t > m["at"] or u.rooted > 0.0 or u.carrying:
			m["idle"] = 0.0
		else:
			m["idle"] += 1.0 / 60.0
		m["at"] = u.attack_t
		if m["idle"] > float(u.d["interval"]) + 1.5:
			melde("Truppe steht untätig herum", w)
			m["idle"] = 0.0
	for p: Projectile in b.projectiles:
		if not p.position.is_finite():
			melde("Geschoss ungültig", n + " " + p.id)
		if p.age > 14.0:
			melde("Geschoss lebt zu lange", "%s %s %s" % [n, p.id, p.position])
	if b.economy.taler < -0.01:
		melde("Taler negativ", n)
	for f: Fortress in b.forts:
		if f.hp < 0.0 or f.hp > f.max_hp + 0.01:
			melde("Burgleben außerhalb der Grenzen", n)


func _pruefe_bild(b: BattleManager, n: String, bars: Node2D, k: int) -> void:
	for u: Unit in b.units:
		var v := u.view
		if v == null:
			melde("Truppe ohne neue Darstellung", u.id)
			continue
		var m: Dictionary = last.get_or_add(u.get_instance_id(), {"idle": 0.0, "at": 0.0, "x": 0.0, "frame": -1, "anim": "", "t": 99.0})
		var fr := HdArt.catapult_frame(u) if u.id == "katapult" else HdArt.frame_of(u)
		var w := "%s, %s Seite %d, %.1f s" % [n, u.id, u.team, b.elapsed]
		if fr < 0 or fr >= (HdArt._frames["%s_%d_0" % [u.id, u.team]] as Array).size():
			melde("Bildnummer ungültig", w)
		var anim := ""
		if HdArt.ANIM.has(u.id):
			for part: String in HdArt.ANIM[u.id]:
				var r: Array = HdArt.ANIM[u.id][part]
				if fr >= r[0] and fr < r[0] + r[1]:
					anim = part
			m["t"] += 1.0 / 60.0
			if anim != m["anim"] and m["anim"] != "":
				var key := "%s: %s[%d] → %s[%d]%s" % [u.id, m["anim"], m["frame"] - HdArt.ANIM[u.id][m["anim"]][0], anim, fr - HdArt.ANIM[u.id][anim][0], "  nach nur %.2f s" % m["t"] if m["t"] < 0.1 else ""]
				pairs[key] = pairs.get(key, 0) + 1
				if m["t"] < 0.1 and m["anim"] in ["lauf", "steh"] and anim in ["lauf", "steh"]:
					melde("Animation flackert (%s nach unter 0,1 s verlassen)" % m["anim"], w + " " + key)
				m["t"] = 0.0
			m["anim"] = anim
		if m["frame"] >= 0 and not u.dead and not u.carrying and not b.over:
			var dx: float = absf(v.x() - m["x"])
			if dx > 0.12 and not v.walking:
				melde("Figur rutscht, ohne zu gehen: " + u.id, "%s %.2f" % [w, dx])
			if dx < 0.01 and v.walking:
				melde("Figur geht auf der Stelle: " + u.id, w)
			if dx > 6.0:
				melde("Figur springt: " + u.id, "%s %.1f" % [w, dx])
		m["frame"] = fr
		m["x"] = v.x()
		if not u.dead and k % 6 == 0:
			zahl("Versatz " + u.id, v.back)
			zahl("Versatz über halbe Trefferbreite (Anteil) " + u.id, float(v.back > float(u.d["size"][0]) * Unit.SIZE * 0.5))
	if k % 6 != 0:
		return
	var r: Array = bars.arrange()
	for i in r.size():
		for j in i:
			if (r[i][1] as Rect2).intersects(r[j][1]):
				melde("Lebensbalken überdecken sich", n)
		for o: Unit in b.units:
			if not o.dead and HdHud.Bars.figure(o).any(func(q: Rect2) -> bool: return q.intersects(r[i][1])):
				melde("Lebensbalken vor einem Kopf", "%s: Balken %s vor %s" % [n, r[i][0].id, o.id])
	var foot := 0.0
	for u: Unit in b.units:
		if u.dead or not u.id in ["reiter", "katapult"]:
			continue
		for o: Unit in b.units:
			if o == u or o.dead or o.team != u.team:
				continue
			var half: float = {"reiter": 34.0, "katapult": 50.0}[u.id] + {"reiter": 34.0, "katapult": 50.0}.get(o.id, 10.0)
			var d := absf(o.view.x() - u.view.x())
			zahl("Überdeckung %s mit %s (Anteil der Zeit, die beide leben)" % [u.id, o.id], float(d < half * 0.7))


class Bot:
	var b: BattleManager
	var rng := RandomNumberGenerator.new()
	var wait := 1.0
	var siege := false   # im Film: Burg niederschießen, statt die Laterne zu rauben
	var shots := 0
	var buys := 0

	func _init(battle: BattleManager, sd: int) -> void:
		b = battle
		rng.seed = sd

	## Nächste Handlung: ["kaufen", id], ["waffe", id], ["schuss", Geschwindigkeit] oder []
	func plan() -> Array:
		var have := {}
		for u: Unit in b.units:
			if u.team == 0 and not u.dead:
				have[u.id] = int(have.get(u.id, 0)) + 1
		var wish: Array = b.roster.duplicate()
		if siege and b.forts.size() > 1 and b.forts[1].hp < b.forts[1].max_hp * 0.80:   # Schwert, Axt und Reiter würden die Laterne rauben
			wish = wish.filter(func(x: String) -> bool: return x in ["bogen", "katapult"])
		wish.sort_custom(func(x: String, y: String) -> bool: return int(have.get(x, 0)) * 1000 - b.cost_of(x) < int(have.get(y, 0)) * 1000 - b.cost_of(y))
		var foe := b.most_advanced(1)
		var danger: bool = foe != null and absf(foe.position.x - b.forts[0].position.x) < 420.0
		if danger and "schwert" in wish and b.is_ready("schwert") and rng.randf() < 0.5:
			return ["kaufen", "schwert"]
		if not wish.is_empty() and b.is_ready(wish[0]):
			return ["kaufen", wish[0]]
		for id: String in ["maurer", "sturmglocke"]:
			if id in b.weapons and b.is_ready(id) and rng.randf() < 0.04 and (id != "maurer" or b.forts[0].hp < b.forts[0].max_hp * 0.6):
				return ["waffe", id]
		var guns := b.weapons.filter(func(id: String) -> bool: return b.is_ready(id) and not id in ["maurer", "sturmglocke"])
		if guns.is_empty() or b.forts[0].jam_time > 0.0:
			return []
		var gun: String = guns[rng.randi() % guns.size()] if rng.randf() < 0.35 else "bolzen" if "bolzen" in guns else guns[0]
		if gun != b.selected:
			return ["waffe", gun]
		var goal := Vector2.ZERO
		if foe != null and (b.forts.size() < 2 or rng.randf() < 0.55):
			goal = foe.center() + foe.drawn_shift() * 0.5
			if foe.moving:
				goal.x += foe.dir * float(foe.d["speed"]) * 0.9
		elif b.forts.size() > 1:
			goal = b.forts[1].position + Vector2(rng.randf_range(-20, 100), rng.randf_range(-200, -20))
		else:
			return []
		goal += Vector2(rng.randfn(0.0, 16.0), rng.randfn(0.0, 10.0))
		var v := Ballistics.aim(b.forts[0].launcher_pos(), goal, b.wind)
		return ["schuss", v] if v != Vector2.ZERO else []

	func step(dt: float) -> void:
		wait -= dt
		if wait > 0.0 or b.over:
			return
		wait = rng.randf_range(0.25, 0.7)
		var p := plan()
		if p.is_empty():
			return
		match p[0]:
			"kaufen":
				b.use_card(p[1])
				buys += 1
			"waffe":
				b.use_card(p[1])
			"schuss":
				shots += int(b.fire(p[1]))
