class_name Unit
extends Node2D
## Eine Truppe. Läuft zum Gegner, kämpft gegen das nächste Ziel, belagert dann die Festung.

const WADE_FACTOR := 0.32
const AIR_RANGE := 330.0
## Zeichengröße; die Trefferfläche wächst mit.
const SIZE := 1.35
## So lange zeigt die Figur, dass sie getroffen wurde. Nur Darstellung.
const HURT_TIME := 0.26

var battle: Node
var id := ""
var team := 0
var d: Dictionary
var hp := 1.0
var max_hp := 1.0
var damage := 1.0
var castle_damage := 1.0
var dir := 1.0
var walk_t := 0.0
var attack_t := 0.0
var swing := 0.0
var rooted := 0.0
var burning := 0.0
var lane := 0.0
var lane_goal := 0.0
## Reihenordnung ist nur Darstellung: So weit stünde die Figur nach den Regeln vor ihrem gezeichneten Platz.
## Reichweite und Angriff rechnen mit dieser Stelle, deshalb kämpfen wie im alten Zeichenstil alle mit.
var lead := 0.0
var dead := false
var dead_t := 0.0
var moving := false
var fly_y := 0.0
var flash := 0.0
var hurt_t := 0.0
## Aussehen innerhalb der eigenen Seite (Helm, Gesicht, Schild)
var look := 0
## Steht in Reichweite eines Ziels und kämpft (nur gerenderte Grafik)
var engaged := false
## Hat seit dem Anhalten noch nicht zugeschlagen
var fresh := false
var carrying := false


func setup(b: Node, unit_id: String, t: int, hp_mul: float, dmg_mul: float) -> void:
	battle = b
	id = unit_id
	team = t
	d = GameData.units[id]
	max_hp = float(d["hp"]) * hp_mul
	hp = max_hp
	damage = float(d["damage"]) * dmg_mul
	castle_damage = float(d["castle"]) * dmg_mul
	dir = 1.0 if team == 0 else -1.0
	scale = Vector2(dir * SIZE, SIZE)
	lane = battle.rng.randf_range(-4.0, 9.0)
	if _formed():
		# Drei Reihen in der Tiefe, reihum besetzt
		var n: int = battle.count_spawn(team, id)
		lane = [1.0, -9.0, 10.0][n % 3]
		lane_goal = lane
		look = (n + n / 3) % 3
		material = HdArt.sharp()
	walk_t = battle.rng.randf() * TAU
	attack_t = float(d["interval"]) * 0.4
	fly_y = 262.0 + battle.rng.randf_range(-34.0, 34.0)
	position.x = 205.0 if team == 0 else 1075.0
	_place()


func is_flying() -> bool:
	return d.get("flying", false) and rooted <= 0.0 and not dead


func _place() -> void:
	if d.get("flying", false) and not dead:
		var target := fly_y + sin(walk_t * 0.7) * 10.0
		if rooted > 0.0:
			target = Tide.ground_y(position.x)
		position.y = move_toward(position.y if position.y > 0.0 else 470.0, target, 4.0 if rooted > 0.0 else 1.3)
	else:
		position.y = Tide.ground_y(position.x) + lane
	z_index = -8 if dead and battle.hd else int(lane)


func hitbox() -> Rect2:
	var s: Array = d["size"]
	if d.get("flying", false):
		return Rect2(position.x - s[0] * SIZE * 0.5, position.y - s[1] * SIZE * 0.62, s[0] * SIZE, s[1] * SIZE)
	return Rect2(position.x - s[0] * SIZE * 0.5, position.y - s[1] * SIZE, s[0] * SIZE, s[1] * SIZE)


func center() -> Vector2:
	return hitbox().get_center()


func hit(amount: float, missile := false) -> void:
	if dead:
		return
	if hurt_t <= 0.0:
		hurt_t = HURT_TIME
	if missile:
		amount *= float(d["armor"])
	hp -= amount
	flash = 1.0
	if hp <= 0.0:
		dead = true
		battle.on_unit_killed(self)


func root(seconds: float) -> void:
	rooted = maxf(rooted, seconds)


func step(dt: float) -> void:
	flash = move_toward(flash, 0.0, dt * 5.0)
	hurt_t = maxf(0.0, hurt_t - dt)
	swing = move_toward(swing, 0.0, dt * 3.2)
	if dead:
		dead_t += dt
		if d.get("flying", false):
			position.y = minf(position.y + (60.0 + dead_t * 420.0) * dt, Tide.ground_y(position.x))
		queue_redraw()
		return
	walk_t += dt * (float(d["speed"]) / 5.2 if moving else 1.2)
	attack_t -= dt
	moving = false
	if rooted > 0.0:
		rooted -= dt
		engaged = false
	elif d.get("flying", false):
		_step_flying(dt)
	else:
		_step_ground(dt)
	_place()
	queue_redraw()


## Kämpft diese Figur in der Reihenordnung der gerenderten Grafik?
func _formed() -> bool:
	return battle is BattleManager and battle.hd and HdArt.ANIM.has(id)


## Abstand, den ein nachrückender Kamerad halten muss: in derselben Reihe zwei Körperbreiten, sonst eine.
func _spacing(o: Unit) -> float:
	return float(d["size"][0]) * SIZE * (1.95 if absf(o.lane - lane) < 5.0 else 0.7 if id == "reiter" else 1.1)


func _blocked() -> bool:
	for o: Unit in battle.units:
		if o == self or o.team != team or o.dead or o.carrying:
			continue
		# Andere Truppen halten nur auf, wenn sie im Nahkampf stehen; Schützen werden umgangen.
		if o.id != id and (not o.engaged or o.d.get("ranged", false)):
			continue
		var ahead := (o.position.x - position.x) * dir
		if ahead > 0.0 and ahead < _spacing(o):
			return true
	return false


## Geht einem stehenden oder langsameren Kameraden in eine freie Reihe aus dem Weg.
func _sidestep(dt: float) -> void:
	var clear := {1.0: true, -9.0: true, 10.0: true}
	for o: Unit in battle.units:
		if o == self or o.team != team or o.dead or o.id == id or not HdArt.ANIM.has(o.id):
			continue
		var ahead := (o.position.x - position.x) * dir
		if ahead > -20.0 and ahead < 80.0:
			for y: float in clear:
				if absf(o.lane - y) < 5.0:
					clear[y] = false
	if not clear.get(lane_goal, true):
		for y: float in clear:
			if clear[y]:
				lane_goal = y
				break
	lane = move_toward(lane, lane_goal, dt * 32.0)


## Erster Schlag erst nach dem Ausholen: Der Schaden fällt auf das Aufprallbild.
func _engage() -> void:
	if _formed() and not engaged:
		engaged = true
		fresh = true
		# Leicht versetzt, damit zwei Gegner nicht im Gleichtakt schlagen
		attack_t = maxf(attack_t, float(HdArt.READY[id]) + battle.rng.randf_range(0.0, 0.4))


func _step_ground(dt: float) -> void:
	if carrying:
		_carry_home(dt)
		return
	if _formed() and engaged and float(d["interval"]) - attack_t < float(HdArt.FOLLOW[id]):
		return  # Schwung zu Ende führen, auch wenn der Gegner schon gefallen ist
	var target: Unit = battle.nearest_enemy(self, AIR_RANGE)
	var reach := float(d["range"])
	var at_x := position.x + lead * dir
	if target != null:
		var gap := (target.position.x - at_x) * dir if lead > 0.0 else absf(target.position.x - at_x)
		gap -= float(target.d["size"][0]) * SIZE * 0.3
		if gap <= (AIR_RANGE if target.is_flying() else reach):
			_engage()
			_attack_unit(target)
			_close_up(dt)
			return
	var fort: Fortress = battle.enemy_fort(team)
	if fort != null and (fort.front_x() - at_x) * dir <= reach:
		if d.get("thief", false) and battle.try_steal(self):
			return
		_engage()
		if attack_t <= 0.0:
			_strike()
			if d.get("ranged", false):
				battle.shoot_arrow(self, Vector2(fort.position.x + 40.0 * fort.scale.x, fort.position.y - 80.0), damage, castle_damage)
			else:
				var at := Vector2(fort.front_x(), position.y - 24.0)
				fort.hit(castle_damage, at)
				battle.effects.debris(at, fort.stone_color(), 5, 90.0)
				battle.sound("mauer", 0.6)
		_close_up(dt)
		return
	engaged = false
	if _formed() and _blocked():
		lead += _ground_speed() * dt
		return
	moving = true
	if _formed():
		_sidestep(dt)
	position.x += dir * _ground_speed() * dt


## Rückt zwischen zwei Schlägen auf, sobald vorn Platz ist.
func _close_up(dt: float) -> void:
	if lead <= 0.0 or not _formed() or attack_t < float(HdArt.WINDUP[id]) + 0.05 or float(d["interval"]) - attack_t < float(HdArt.FOLLOW[id]) or _blocked():
		return
	var way := minf(lead, _ground_speed() * dt)
	moving = true
	lead -= way
	_sidestep(dt)
	position.x += dir * way


func _ground_speed() -> float:
	var speed := float(d["speed"])
	if not d.get("stilts", false) and battle.tide.is_flooded(position.x):
		speed *= WADE_FACTOR
	return speed


## Mit der erbeuteten Laterne zurück zur eigenen Festung.
func _carry_home(dt: float) -> void:
	moving = true
	lead = 0.0
	scale.x = -dir * SIZE
	position.x -= dir * _ground_speed() * 0.8 * dt
	if (position.x - battle.forts[team].front_x()) * dir <= 0.0:
		battle.lantern_home(self)


func _attack_unit(target: Unit) -> void:
	if attack_t > 0.0:
		return
	_strike()
	if d.get("ranged", false):
		battle.shoot_arrow(self, target.center(), damage, castle_damage)
	else:
		target.hit(damage)
		battle.effects.debris(target.center(), Color("#c9b48a") if battle.hd else UnitArt.coat(target.team), 3, 60.0)
		battle.sound("treffer", 0.5)


func _strike() -> void:
	attack_t = float(d["interval"])
	swing = 1.0
	fresh = false


func _step_flying(dt: float) -> void:
	var fort: Fortress = battle.enemy_fort(team)
	var goal: float = (fort.position.x + 26.0 * fort.scale.x) if fort != null else (1000.0 if team == 0 else 280.0)
	goal += sin(walk_t * 0.23) * 22.0
	if absf(goal - position.x) > 6.0:
		moving = true
		var push: float = battle.wind * dir * 0.35
		position.x += signf(goal - position.x) * (float(d["speed"]) + push) * dt
	if attack_t > 0.0:
		return
	var over_fort: bool = fort != null and absf(fort.position.x - position.x) < 95.0
	var below: Unit = battle.nearest_enemy(self, 34.0, true)
	if over_fort or below != null:
		_strike()
		battle.drop_bomb(self)


func _draw() -> void:
	var fade := 1.0
	if dead:
		fade = clampf((1.6 - dead_t) * (2.5 if battle.hd else 1.0), 0.0, 1.0)
	self_modulate = Color(1, 1, 1, fade)
	if battle.hd and id in HdArt.UNITS:
		HdArt.draw_unit(self, self)
	else:
		UnitArt.draw(self, id, team, {"walk": walk_t, "moving": moving, "swing": swing, "dead": minf(dead_t * 3.2, 1.0) if dead else 0.0, "flash": flash, "rooted": rooted > 0.0, "carrying": carrying})
	if not dead and hp < max_hp and not battle.hd:
		var w := 30.0
		var y := -float(d["size"][1]) - 12.0
		draw_rect(Rect2(-w * 0.5 - 1, y - 1, w + 2, 6), Color("#1d140e"))
		draw_rect(Rect2(-w * 0.5, y, w * hp / max_hp, 4), Color("#f0a63a") if team == 0 else Color("#e9e0cf"))
