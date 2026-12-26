class_name AIController
extends RefCounted
## Gegner: spart Taler für Truppen, wartet auf Ebbe und schießt sich auf Ziele ein.

var battle: Node
var income := 5.0
var budget := 30.0
var unit_table: Dictionary
var weapon_table: Dictionary
var fire_interval := 5.0
var error := 80.0
var clever := false
var fire_t := 4.0
var plan := ""
var zeroing := 1.0
var last_kind := ""
var pause_t := 0.0


func _init(b: Node, cfg: Dictionary, diff: Dictionary) -> void:
	battle = b
	income = float(cfg["income"]) * float(diff["income"])
	unit_table = cfg["units"]
	weapon_table = cfg["weapons"]
	fire_interval = cfg["fire"]
	error = float(cfg["error"]) * float(diff["error"])
	clever = diff["clever"]


func pick(table: Dictionary) -> String:
	var total := 0.0
	for k: String in table:
		total += float(table[k])
	var r: float = battle.rng.randf() * total
	for k: String in table:
		r -= float(table[k])
		if r <= 0.0:
			return k
	return table.keys()[-1]


func step(dt: float) -> void:
	# Das Einkommen wächst langsam, damit kein Gefecht endlos dauert.
	budget += income * (1.0 + battle.elapsed / 240.0) * dt
	pause_t -= dt
	if plan == "":
		plan = pick(unit_table)
	if pause_t <= 0.0 and budget >= float(GameData.units[plan]["cost"]) and not _wait_for_tide():
		budget -= float(GameData.units[plan]["cost"])
		battle.spawn_unit(plan, 1)
		plan = ""
		pause_t = battle.rng.randf_range(0.8, 2.4)
	var fort: Fortress = battle.forts[1]
	fort.loaded = clampf(1.0 - fire_t / fire_interval, 0.0, 1.0)
	if fort.jam_time <= 0.0:
		fire_t -= dt
	if fire_t <= 0.0 and not fort.fallen:
		_fire(fort)
		fire_t = fire_interval * battle.rng.randf_range(0.8, 1.25)


func _wait_for_tide() -> bool:
	if not clever or GameData.units[plan].get("flying", false) or GameData.units[plan].get("stilts", false):
		return false
	# Ein Läufer braucht einige Sekunden bis zur Senke: nicht kurz vor der Flut losschicken.
	var ahead: float = battle.tide.natural_level(battle.tide.time + 7.0)
	return ahead > 0.75 and budget < 260.0


func _fire(fort: Fortress) -> void:
	var from := fort.launcher_pos()
	var victim: Unit = battle.most_advanced(0)
	var kind := "burg"
	var player: Fortress = battle.forts[0]
	var goal := Vector2(player.position.x + battle.rng.randf_range(-70.0, 80.0), player.position.y - 80.0)
	if victim != null and battle.rng.randf() < 0.5:
		kind = "truppe"
		goal = victim.center()
		if victim.moving:
			goal.x += victim.dir * float(victim.d["speed"]) * 1.0
	zeroing = maxf(0.4, zeroing * 0.82) if kind == last_kind else 1.0
	last_kind = kind
	goal.x += battle.rng.randfn(0.0, 1.0) * error * zeroing
	var v := Ballistics.aim(from, goal, battle.wind)
	if v == Vector2.ZERO:
		return
	battle.launch(1, pick(weapon_table), v)
