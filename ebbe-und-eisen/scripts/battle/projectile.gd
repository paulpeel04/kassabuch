class_name Projectile
extends Node2D
## Ein Geschoss. Das Verhalten beim Aufprall richtet sich nach "kind" aus data/weapons.json.

var battle: Node
var id := ""
var w: Dictionary
var team := 0
var vel := Vector2.ZERO
var damage := 0.0
var castle_damage := 0.0
var radius := 5.0
var done := false
var rolling := false
var roll_left := 0.0
var spin := 0.0
var age := 0.0
var stuck := 0.0
var target: Unit = null
var _hit := {}
## Nur Darstellung: Abstand der Zeichnung zur Flugbahn, klingt nach dem Abschuss ab
var drawn_off := Vector2.ZERO
var _pic: Node2D = null


func setup(b: Node, weapon_id: String, t: int, from: Vector2, velocity: Vector2, mul: float) -> void:
	battle = b
	id = weapon_id
	w = GameData.weapons[id]
	team = t
	position = from
	vel = velocity
	damage = float(w.get("damage", 0)) * mul
	castle_damage = float(w.get("castle", 0)) * mul
	radius = float(w["radius"])
	z_index = 12


func draw_from(at: Vector2) -> void:
	drawn_off = at - position


func step(dt: float) -> void:
	age += dt
	drawn_off *= exp(-dt * 7.0)
	if stuck > 0.0:
		stuck -= dt
		done = stuck <= 0.0
		modulate.a = clampf(stuck, 0.0, 1.0)
		if w["kind"] == "ember":
			queue_redraw()   # der steckende Pfeil brennt weiter
		return
	if rolling:
		_step_rolling(dt)
	else:
		_step_flying(dt)
	queue_redraw()


func _step_flying(dt: float) -> void:
	var n := maxi(1, int(ceil(vel.length() * dt / 9.0)))
	for i in n:
		var r := Ballistics.advance(position, vel, battle.wind, dt / n)
		position = r[0]
		vel = r[1]
		if _check_hits():
			return
	rotation = vel.angle()
	spin += dt * 9.0 * signf(vel.x)
	if position.x < -260.0 or position.x > 1540.0 or position.y > 760.0:
		done = true


func _check_hits() -> bool:
	for u: Unit in battle.units:
		if u.team == team or u.dead or _hit.has(u):
			continue
		if u.hitbox().grow(radius).has_point(position):
			_hit[u] = true
			if _hit_unit(u):
				return true
	var fort: Fortress = battle.enemy_fort(team)
	if fort != null and not fort.fallen and fort.contains(position, radius * 0.5):
		_impact(fort)
		return true
	var gy := Tide.ground_y(position.x)
	if battle.tide.water_y < gy - 4.0 and position.y >= battle.tide.water_y and vel.y > 0.0 and w["kind"] != "keg":
		if w["kind"] in ["dart", "fan", "pierce", "fire", "ember"]:
			battle.effects.splash(position, 7)
			battle.sound("platsch", 0.5)
			done = true
			return true
	if position.y >= gy - radius * 0.6:
		position.y = gy - radius * 0.6
		_impact(null)
		return true
	return false


## true, wenn das Geschoss hier endet
func _hit_unit(u: Unit) -> bool:
	match w["kind"]:
		"pierce":
			u.hit(damage, true)
			battle.sound("treffer")
			return false
		"boulder":
			u.hit(damage)
			battle.sound("treffer")
			vel.x *= 0.85
			return false
		"fire", "net", "keg":
			_impact(null)
			return true
		"ember":
			u.hit(damage, true)
			_impact(null)
			stuck = 0.0
			done = true
			return true
	u.hit(damage, true)
	battle.effects.debris(position + u.drawn_shift(), (Color("#5b5045") if battle.hd else UnitArt.coat(u.team)), 4, 80.0)
	battle.sound("treffer", 0.7)
	done = true
	return true


func _impact(fort: Fortress) -> void:
	if fort != null:
		fort.hit(castle_damage, position)
		battle.effects.debris(position, fort.stone_color(), 4 + int(castle_damage * 0.5), 130.0)
	match w["kind"]:
		"dart", "fan", "pierce":
			battle.sound("mauer" if fort != null else "treffer", 0.7)
			stuck = 1.6
		"fire":
			battle.sound("feuer")
			battle.add_fire(position, team, float(w["dps"]) * damage / float(w["damage"]), float(w["patch"]), float(w["duration"]))
			if fort != null:
				battle.effects.burn(position, 2.5)
			done = true
		"ember":
			battle.sound("feuer", 0.7)
			battle.add_fire(position, team, float(w["dps"]) * damage / float(w["damage"]), float(w["patch"]), float(w["duration"]))
			if fort != null:
				battle.effects.burn(position, 1.4)
			stuck = 1.6
		"net":
			battle.sound("netz")
			battle.cast_net(position, team, float(w["blast"]), float(w["duration"]), damage)
			done = true
		"keg":
			battle.explode(position, team, float(w["blast"]), damage)
			done = true
		"boulder":
			battle.shake(5.0)
			battle.sound("mauer")
			if fort != null:
				done = true
			else:
				rolling = true
				roll_left = float(w["roll"])
				rotation = 0.0
				vel = Vector2(signf(vel.x) * maxf(150.0, absf(vel.x) * 0.6), 0.0)


func _step_rolling(dt: float) -> void:
	var dx := vel.x * dt
	if battle.tide.is_flooded(position.x):
		dx *= 0.5
		roll_left -= absf(dx)
	position.x += dx
	position.y = Tide.ground_y(position.x) - radius
	spin += dx / radius
	roll_left -= absf(dx)
	if int(age * 60.0) % 34 == 0:
		battle.sound("rollen", 0.7)
	for u: Unit in battle.units:
		if u.team != team and not u.dead and not u.is_flying() and not _hit.has(u) and u.hitbox().grow(radius).has_point(position):
			_hit[u] = true
			u.hit(damage)
			battle.sound("treffer")
	var fort: Fortress = battle.enemy_fort(team)
	if fort != null and (fort.front_x() - position.x) * signf(vel.x) <= radius:
		fort.hit(castle_damage * 0.7, position)
		battle.sound("mauer")
		roll_left = 0.0
	if roll_left <= 0.0:
		battle.effects.debris(position, Color("#cbbfa6"), 9, 110.0)
		done = true


func _draw() -> void:
	if battle.hd:
		if _pic == null and drawn_off != Vector2.ZERO:
			_pic = Node2D.new()
			_pic.draw.connect(func() -> void: HdArt.draw_projectile(_pic, id, spin - rotation, age))
			add_child(_pic)
		if _pic != null:
			_pic.position = drawn_off.rotated(-rotation)
			_pic.queue_redraw()
			return
		if HdArt.draw_projectile(self, id, spin if rolling else spin - rotation, age):
			return
	WeaponArt.draw_projectile(self, id, spin if rolling else spin - rotation)
