class_name BattleManager
extends Node2D
## Regelt ein Gefecht. step(dt) enthält die ganze Simulation und läuft auch ohne Bildschirm (Tests).

const STEAL_STAGE := 2
var cfg: Dictionary
var level: Dictionary
var diff: Dictionary
var rng := RandomNumberGenerator.new()
var forts := []
var units: Array[Unit] = []
var projectiles: Array[Projectile] = []
var fires := []
var tide: Tide
var wind := 0.0
var elapsed := 0.0
var economy: EconomyManager
var ai: RefCounted
var effects: Effects
var world: Node2D
var hud: BattleHud
var weapons := []
var roster := []
var cooldowns := {}
var selected := "bolzen"
var aiming := false
var pull := Vector2.ZERO
var over := false
var over_t := 0.0
var won := false
var win_reason := ""
var speed := 1.0
var manual := false
var lantern_away := [0.0, 0.0]
var shake_amount := 0.0
var mirrored := false
## Gerenderte Grafik statt Zeichnung (Umgebung mit "hd" in data/environments.json)
var hd := false
var _layer: Node2D
var _front: BattleFront
var _reload := 1.0
var _drag_from := Vector2.ZERO


func _ready() -> void:
	cfg = GameManager.battle_config
	rng.randomize()
	diff = GameData.difficulties[cfg["difficulty"]]
	level = _level_data()
	wind = level["wind"]
	tide = Tide.new(level["tide"])
	economy = EconomyManager.new(level["gold"], 6.0 * (1.0 + ProgressionManager.fortress_bonus("kasse")))
	weapons = ProgressionManager.unlocked_weapons() if cfg["mode"] != "frei" else GameData.visible_weapons()
	roster = ProgressionManager.unlocked_units() if cfg["mode"] != "frei" else GameData.units.keys()
	hd = GameData.environments[level["env"]].get("hd", false)
	if hd:
		weapons = HdArt.WEAPONS.duplicate()
		roster = HdArt.units()
		for k: String in level["units"].keys():
			if not k in roster:
				level["units"].erase(k)
	for k: String in weapons + roster:
		cooldowns[k] = 0.0
	_reload = 1.0 - ProgressionManager.fortress_bonus("winde")
	mirrored = SaveManager.data["settings"].get("side", "rechts") == "rechts"
	world = Node2D.new()
	add_child(world)
	if hd:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var scene := HdBackdrop.new()
		scene.z_index = -50
		world.add_child(scene)
		scene.setup()
	else:
		var back := Backdrop.new()
		back.z_index = -50
		world.add_child(back)
		back.setup(level["env"])
	_layer = Node2D.new()
	world.add_child(_layer)
	forts = [_fort(0, 400.0 * (1.0 + ProgressionManager.fortress_bonus("mauern")))]
	if cfg["mode"] == "sturmflut":
		ai = WaveController.new(self, diff)
	else:
		forts.append(_fort(1, level["hp"]))
		ai = AIController.new(self, level, diff)
	if hd:
		var sea := HdBackdrop.Water.new()
		sea.z_index = 14
		world.add_child(sea)
		sea.setup(self)
		# Felskanten liegen vor dem Wasser
		for side in 2:
			var edge := HdBackdrop.cliff_edge(side)
			edge.z_index = 15
			world.add_child(edge)
	if hd:
		var bars := HdHud.Bars.new()
		bars.battle = self
		bars.z_index = 18
		world.add_child(bars)
	var hits := HitView.new()
	hits.battle = self
	hits.z_index = 19
	world.add_child(hits)
	_front = BattleFront.new()
	_front.battle = self
	_front.z_index = 15
	world.add_child(_front)
	effects = Effects.new()
	effects.z_index = 20
	effects.hd = hd
	effects.flip = -1.0 if mirrored else 1.0
	world.add_child(effects)
	var ui := CanvasLayer.new()
	add_child(ui)
	hud = BattleHud.new()
	hud.battle = self
	ui.add_child(hud)
	get_viewport().size_changed.connect(_layout)
	_layout()
	AudioManager.music("musik_kampf")


func _fort(team: int, hp: float) -> Fortress:
	var f := Fortress.new()
	f.z_index = -6
	_layer.add_child(f)
	f.setup(self, team, hp)
	return f


func _level_data() -> Dictionary:
	if cfg["mode"] == "feldzug":
		return GameData.level(cfg["level"])
	if GameData.environments[cfg["env"]].get("hd", false) and cfg["mode"] == "frei":
		return {"name": "Rotfels", "env": cfg["env"], "hp": 620, "income": 7.0, "units": {"schwert": 3, "axt": 2, "bogen": 2, "reiter": 2, "katapult": 1}, "weapons": {"bolzen": 3, "faecher": 1, "glutampel": 1}, "fire": 4.6, "error": 66, "wind": rng.randi_range(-18, 18), "tide": {"period": 50, "high": 551, "steady": true}, "gold": 220}
	return {"name": "Sturmflut" if cfg["mode"] == "sturmflut" else "Freies Gefecht", "env": cfg["env"], "hp": 950, "income": 8.0, "units": {"schwert": 3, "axt": 2, "bogen": 2, "reiter": 2, "katapult": 1, "drachenreiter": 1}, "weapons": {"bolzen": 3, "faecher": 1, "harpune": 1, "glutampel": 1}, "fire": 4.3, "error": 62, "wind": rng.randi_range(-25, 25), "tide": {"period": 46, "high": 547}, "gold": 200}


func _layout() -> void:
	var v := get_viewport_rect().size
	var off := Vector2((v.x - 1280.0) * 0.5, v.y - 720.0)
	world.position = off + (Vector2(1280, 0) if mirrored else Vector2.ZERO)
	world.scale.x = -1.0 if mirrored else 1.0
	if hd:
		# Breite Bildschirme rücken näher heran, damit die Szene das Bild füllt.
		var k := clampf(v.x / 1440.0, 0.88, 1.5)
		world.scale = Vector2(-k if mirrored else k, k)
		world.position = Vector2(v.x * 0.5 + (640.0 * k if mirrored else -640.0 * k), v.y - 720.0 * k)


func to_world(screen: Vector2) -> Vector2:
	return (screen - world.position) / world.scale


func _physics_process(dt: float) -> void:
	if not manual:
		step(dt * speed)


func step(dt: float) -> void:
	if over:
		over_t += dt
		if over_t > 2.6 and over_t < 100.0:
			over_t = 100.0
			_finish()
	else:
		elapsed += dt
		tide.step(dt)
		economy.step(dt)
		ai.step(dt)
		for k: String in cooldowns:
			cooldowns[k] = maxf(0.0, cooldowns[k] - dt)
	for f: Fortress in forts:
		f.step(dt)
	var f0: Fortress = forts[0]
	f0.weapon_id = selected
	f0.loaded = 1.0 - clampf(cooldowns.get(selected, 0.0) / cooldown_of(selected), 0.0, 1.0)
	for u in units:
		u.step(dt)
	for p in projectiles:
		p.step(dt)
	_step_fires(dt)
	for i in 2:
		lantern_away[i] = maxf(0.0, lantern_away[i] - dt)
	effects.step(dt)
	_cleanup()
	_check_end()
	shake_amount = move_toward(shake_amount, 0.0, dt * 22.0)
	_layer.position = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake_amount if SaveManager.data["settings"]["shake"] else Vector2.ZERO
	_front.queue_redraw()


func _cleanup() -> void:
	for i in range(units.size() - 1, -1, -1):
		if units[i].dead and units[i].dead_t > 1.6:
			units[i].queue_free()
			units.remove_at(i)
	for i in range(projectiles.size() - 1, -1, -1):
		if projectiles[i].done:
			projectiles[i].queue_free()
			projectiles.remove_at(i)


func _check_end() -> void:
	if over:
		return
	if forts[0].fallen:
		_end(false, "Deine Festung ist gefallen.")
	elif forts.size() > 1 and forts[1].fallen:
		_end(true, "Rotfels liegt in Trümmern." if hd else "Die Rabenklippe liegt in Trümmern.")


func _end(victory: bool, reason: String) -> void:
	over = true
	won = victory
	win_reason = reason
	aiming = false
	sound("explosion" if not won or forts.back().fallen else "glocke")
	shake(12.0)


func _finish() -> void:
	sound("sieg" if won else "niederlage")
	var dmg := 0.0
	if forts.size() > 1:
		dmg = 1.0 - forts[1].hp / forts[1].max_hp
	var result := {"mode": cfg["mode"], "level": cfg.get("level", ""), "difficulty": cfg["difficulty"], "won": won, "hp_share": forts[0].hp / forts[0].max_hp, "damage_share": dmg, "wave": ai.wave if ai is WaveController else 0}
	if manual:
		return
	hud.show_result(result, ProgressionManager.book(result), win_reason)


# --- Abfragen für Truppen, Geschosse und KI --------------------------------

func enemy_fort(team: int) -> Fortress:
	return forts[1 - team] if forts.size() > 1 - team else null


var _spawned := {}

## Laufende Nummer je Seite und Truppe
func count_spawn(team: int, id: String) -> int:
	var k := "%d%s" % [team, id]
	_spawned[k] = int(_spawned.get(k, -1)) + 1
	return _spawned[k]


func nearest_enemy(u: Unit, reach: float, below := false) -> Unit:
	var best: Unit = null
	var best_d := reach + 30.0
	for o in units:
		if o.team == u.team or o.dead:
			continue
		var flying: bool = o.is_flying()
		if flying and (below or not u.d.get("antiair", false)):
			continue
		var dx := (o.position.x - u.position.x) * u.dir
		if not below and dx < -18.0:
			continue
		if absf(dx) < best_d:
			best_d = absf(dx)
			best = o
	return best


func most_advanced(team: int) -> Unit:
	var best: Unit = null
	for u in units:
		if u.team == team and not u.dead and (best == null or u.position.x * u.dir > best.position.x * u.dir):
			best = u
	return best


func sound(n: String, volume := 1.0) -> void:
	if not manual:
		AudioManager.play(n, volume)


func shake(amount: float) -> void:
	shake_amount = maxf(shake_amount, amount)


func on_wave(n: int) -> void:
	sound("horn")
	if hud:
		hud.announce("Welle %d" % n)


# --- Aktionen --------------------------------------------------------------

func power(id: String) -> float:
	var per: float = GameData.upgrades["weapon"]["damage"] if GameData.weapons.has(id) else GameData.upgrades["unit"]["damage"]
	return 1.0 + per * ProgressionManager.upgrade_level(id)


func cooldown_of(id: String) -> float:
	if GameData.units.has(id):
		return GameData.units[id]["cooldown"]
	return float(GameData.weapons[id]["cooldown"]) * _reload * (1.0 + float(GameData.upgrades["weapon"]["cooldown"]) * ProgressionManager.upgrade_level(id))


func cost_of(id: String) -> int:
	return int(GameData.units[id]["cost"] if GameData.units.has(id) else GameData.weapons[id]["cost"])


func is_ready(id: String) -> bool:
	return not over and cooldowns.get(id, 1.0) <= 0.0 and economy.can_afford(cost_of(id))


## Tippen auf eine Karte: Waffe wählen, Fähigkeit auslösen oder Truppe rufen.
func use_card(id: String) -> void:
	if over:
		return
	if GameData.units.has(id):
		if is_ready(id):
			economy.spend(cost_of(id))
			cooldowns[id] = cooldown_of(id)
			spawn_unit(id, 0)
		else:
			sound("klemmt", 0.4)
	elif GameData.weapons[id].get("ability", false):
		if not is_ready(id):
			sound("klemmt", 0.4)
			return
		economy.spend(cost_of(id))
		cooldowns[id] = cooldown_of(id)
		if id == "sturmglocke":
			tide.ring_bell(GameData.weapons[id]["duration"])
			sound("glocke")
		else:
			forts[0].start_repair(GameData.weapons[id]["heal"], GameData.weapons[id]["duration"])
			sound("hammer")
	else:
		selected = id
		sound("klick", 0.6)


func fire(v: Vector2) -> bool:
	if v == Vector2.ZERO or not is_ready(selected) or forts[0].jam_time > 0.0:
		sound("klemmt", 0.4)
		return false
	economy.spend(cost_of(selected))
	cooldowns[selected] = cooldown_of(selected)
	launch(0, selected, v)
	return true


func launch(team: int, id: String, v: Vector2) -> void:
	var f: Fortress = forts[team]
	f.aim_angle = Vector2(absf(v.x), v.y).angle()
	f.weapon_id = id
	f.recoil = 1.0
	var w: Dictionary = GameData.weapons[id]
	var mul: float = power(id) if team == 0 else float(diff["damage"])
	var n := int(w.get("count", 1))
	for i in n:
		_shot(id, team, f.launcher_pos(), v.rotated((i - (n - 1) * 0.5) * float(w.get("spread", 0.0))), mul)
	sound("schuss")


func _shot(id: String, team: int, from: Vector2, v: Vector2, mul: float) -> Projectile:
	var p := Projectile.new()
	_layer.add_child(p)
	p.setup(self, id, team, from, v, mul)
	projectiles.append(p)
	return p


func shoot_arrow(u: Unit, goal: Vector2, dmg: float, castle: float) -> void:
	var from := u.position + Vector2(8.0 * u.dir, -42)
	goal.x += rng.randf_range(-8, 8)
	var v := Ballistics.aim(from, goal, wind)
	if v == Vector2.ZERO:
		return
	var p := _shot(u.d["shot"], u.team, from, v, 1.0)
	p.damage = dmg
	p.castle_damage = castle
	if u.view != null:   # gezeichnet wird der Schuss aus Bogenhand oder Katapultschale
		p.draw_from(u.position + u.drawn_shift() + (HdArt.BOWL if u.id == "katapult" else HdArt.BOW_HAND) * Vector2(u.dir, 1))
	sound("schuss", 0.35)


func drop_bomb(u: Unit) -> void:
	var p := _shot("_tonbombe", u.team, u.position + Vector2(0, 8), Vector2(12.0 * u.dir, 30), 1.0)
	p.damage = u.damage
	p.castle_damage = u.castle_damage


func spawn_unit(id: String, team: int, hp_mul := 1.0) -> Unit:
	var u := Unit.new()
	_layer.add_child(u)
	var lv := ProgressionManager.upgrade_level(id) if team == 0 else 0
	u.setup(self, id, team, hp_mul * (1.0 + float(GameData.upgrades["unit"]["hp"]) * lv), power(id) if team == 0 else float(diff["damage"]))
	units.append(u)
	sound("aufstellen", 0.7 if team == 0 else 0.35)
	return u


func bounty_factor() -> float:
	return 1.15 if SaveManager.data["settings"].get("aim", "ziehen") == "freihand" else 1.0


func on_unit_killed(u: Unit) -> void:
	sound("faellt", 0.6)
	if u.carrying:
		u.carrying = false
		effects.text(u.center() + Vector2(0, -40), "Laterne zurück!", Color("#ffe9ad"))
	if u.team == 1:
		var b := int(round(float(u.d["bounty"]) * bounty_factor()))
		economy.add(b)
		effects.text(u.center() + Vector2(0, -30), "+%d" % b, Color("#ffd15c"))
		sound("taler", 0.45)


## Ab halb zerstörter Festung steht das Tor offen und die Laterne kann geraubt werden.
func try_steal(u: Unit) -> bool:
	var f := enemy_fort(u.team)
	# In der Sturmflut hat der Gegner keine Festung, in die er sie tragen könnte.
	if over or f == null or forts.size() < 2 or f.stage() < STEAL_STAGE or lantern_away[1 - u.team] > 0.0:
		return false
	for o in units:
		if o.carrying and o.team == u.team:
			return false
	u.carrying = true
	effects.text(u.center() + Vector2(0, -40), "Laterne erbeutet!", Color("#ffe9ad"), 22)
	sound("horn", 0.7)
	return true


func lantern_home(u: Unit) -> void:
	u.carrying = false
	u.scale.x = u.dir * Unit.SIZE
	if u.team == 0:
		economy.add(100)
		_end(true, "Ihre Sturmlaterne brennt jetzt in deiner Festung.")
	else:
		# Raub durch den Gegner schmerzt, beendet das Gefecht aber nicht sofort.
		lantern_away[0] = 25.0
		forts[0].hit(forts[0].max_hp * 0.2, forts[0].position + Vector2(0, -60))
		if hud:
			hud.announce("Deine Laterne wurde geraubt!")


func add_fire(at: Vector2, team: int, dps: float, r: float, duration: float) -> void:
	if tide.is_flooded(at.x):
		effects.smoke(at, 6, Color("#dfeeee"))
		return
	fires.append({"x": at.x, "team": team, "dps": dps, "r": r, "t": duration})


func _step_fires(dt: float) -> void:
	for f: Dictionary in fires:
		f["t"] -= dt
		if tide.is_flooded(f["x"]):
			f["t"] = 0.0
			effects.smoke(Vector2(f["x"], tide.water_y), 8, Color("#dfeeee"))
		for u in units:
			if u.team != f["team"] and not u.dead and not u.is_flying() and absf(u.position.x - f["x"]) < f["r"]:
				u.hit(f["dps"] * dt)
		if randf() < dt * 26.0:
			var x: float = f["x"] + randf_range(-0.85, 0.85) * f["r"]
			effects.burn(Vector2(x, Tide.ground_y(x)), 0.2)
	fires = fires.filter(func(f: Dictionary) -> bool: return f["t"] > 0.0)


func cast_net(at: Vector2, team: int, r: float, duration: float, dmg: float) -> void:
	for u in units:
		if u.team != team and not u.dead and u.center().distance_to(at) < r:
			u.root(duration)
			u.hit(dmg)
	effects.debris(at, Color("#efe3c4"), 10, 120.0)


func explode(at: Vector2, team: int, r: float, dmg: float) -> void:
	for u in units:
		var dist := u.center().distance_to(at)
		if u.team != team and not u.dead and dist < r + 14.0:
			u.hit(dmg * lerpf(1.0, 0.45, clampf(dist / r, 0, 1)))
	effects.blast(at, r)
	shake(clampf(r * 0.08, 2.0, 8.0))
	sound("explosion", clampf(r / 90.0, 0.4, 1.0))


# --- Eingabe ---------------------------------------------------------------

func _unhandled_input(e: InputEvent) -> void:
	if over or get_tree().paused:
		return
	var mode: String = SaveManager.data["settings"].get("aim", "ziehen")
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if mode == "tippen":
			if e.pressed:
				fire(Ballistics.aim(forts[0].launcher_pos(), to_world(e.position), wind))
		elif e.pressed:
			aiming = true
			_drag_from = to_world(e.position)
			pull = Vector2.ZERO
		elif aiming:
			aiming = false
			if pull.length() > 22.0:
				fire(Ballistics.pull_to_velocity(pull))
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
		aiming = false
	elif e is InputEventMouseMotion and aiming:
		pull = _drag_from - to_world(e.position)
		pull.x = maxf(pull.x, 2.0)
		forts[0].aim_angle = pull.angle()
	elif e is InputEventKey and e.pressed and not e.echo:
		var shots := weapons
		var i: int = e.keycode - KEY_1
		if i >= 0 and i < shots.size():
			use_card(shots[i])
		var j := [KEY_Q, KEY_W, KEY_E, KEY_R, KEY_T, KEY_Z].find(e.keycode)
		if j >= 0 and j < roster.size():
			use_card(roster[j])
		if e.keycode == KEY_F3:
			HitView.on = not HitView.on
		if e.keycode == KEY_F4:
			Meter.on = not Meter.on
		if e.keycode in [KEY_ESCAPE, KEY_SPACE]:
			hud.toggle_pause()
