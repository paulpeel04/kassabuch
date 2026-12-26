class_name Fortress
extends Node2D
## Festung mit Trefferzonen, Schadensstufen und Geschützplattform.
## Lokale Koordinaten: x zeigt immer zum Gegner, y=0 ist der Boden.

const ZONES: Array[Rect2] = [
	Rect2(-118, -138, 96, 138), Rect2(-30, -218, 66, 218), Rect2(-22, -64, 138, 64), Rect2(48, -164, 72, 18),
]
const LAUNCHER := Vector2(86, -176)

var battle: Node
var team := 0
var hp := 400.0
var max_hp := 400.0
var repair_left := 0.0
var _mend_t := 0.0
var repair_rate := 0.0
var jam_time := 0.0
var jam_guard := 0.0
var fallen := false
var fall_t := 0.0
var aim_angle := -0.5
var recoil := 0.0
var loaded := 1.0
var weapon_id := "bolzen"
var time := 0.0
var _body: Node2D
var hd := false
var _fire: Node2D
var _state := 0
## Letzte Einschläge, nur für die Prüfansicht (hit_view.gd)
var marks := []


func setup(b: Node, t: int, health: float) -> void:
	battle = b
	team = t
	max_hp = health
	hp = health
	position = Vector2(130, Tide.EDGE_Y) if team == 0 else Vector2(1150, Tide.EDGE_Y)
	scale.x = 1.0 if team == 0 else -1.0
	hd = b is BattleManager and b.hd
	_body = FortressBody.new()
	_body.fort = self
	add_child(_body)
	if hd:
		_fire = FortressFire.new()
		_fire.fort = self
		_fire.material = HdArt.additive()
		add_child(_fire)


func launcher_pos() -> Vector2:
	return position + Vector2(LAUNCHER.x * scale.x, LAUNCHER.y)


func front_x() -> float:
	return position.x + 122.0 * scale.x


func contains(p: Vector2, r := 0.0) -> bool:
	var l := Vector2((p.x - position.x) * scale.x, p.y - position.y)
	for z: Rect2 in ZONES:
		if z.grow(r).has_point(l):
			return true
	return false


func stage() -> int:
	var s := hp / max_hp
	return 0 if s > 0.75 else (1 if s > 0.5 else (2 if s > 0.25 else 3))


func hit(amount: float, at: Vector2) -> void:
	if fallen or amount <= 0.0:
		return
	if HitView.on:
		marks.append(at)
		if marks.size() > 60:
			marks.pop_front()
	var before := stage()
	hp = maxf(0.0, hp - amount)
	if amount >= 4.0 and jam_guard <= 0.0 and at.distance_to(launcher_pos()) < 30.0:
		jam_time = 2.5
		jam_guard = 9.0
		battle.effects.text(at + Vector2(0, -26), "Geschütz klemmt!", Color("#fff0c2"), 20)
		battle.sound("klemmt")
	if stage() != before:
		battle.effects.debris(position + Vector2(0, -120), stone_color(), 26, 210.0)
		battle.shake(7.0)
		_body.queue_redraw()
	if hp <= 0.0:
		fallen = true


func start_repair(share: float, duration: float) -> void:
	repair_left = share * max_hp
	repair_rate = repair_left / duration


func stone_color() -> Color:
	return Color("#9c917c") if team == 0 else Color("#5a5562")


func step(dt: float) -> void:
	time += dt
	jam_time = maxf(0.0, jam_time - dt)
	jam_guard = maxf(0.0, jam_guard - dt)
	recoil = move_toward(recoil, 0.0, dt * 4.0)
	if repair_left > 0.0 and not fallen:
		if hd:
			_mend_t -= dt
			if _mend_t <= 0.0:   # Maurer bei der Arbeit: Mörtelstaub und kleine Steine an wechselnden Stellen
				_mend_t = 0.16
				battle.effects.mend(position + HdArt.mend_spot(time) * Vector2(scale.x, 1), stone_color())
		var before := stage()
		var amount := minf(repair_left, repair_rate * dt)
		repair_left -= amount
		hp = minf(max_hp, hp + amount)
		if stage() != before:
			_body.queue_redraw()
	if hd and HdArt.state(self) != _state:
		var worse := HdArt.state(self) > _state
		_state = HdArt.state(self)
		_body.queue_redraw()
		if worse:
			battle.effects.collapse(position + Vector2(-30.0 * scale.x, -90))
			battle.shake(9.0)
			battle.sound("explosion")
	if hd:
		_fire.queue_redraw()
	if fallen:
		fall_t += dt
		if hd:
			_body.queue_redraw()   # die neue Burg stürzt in Teilen ein (HdArt)
			queue_redraw()
			return
		_body.position.y = 190.0 * ease(minf(fall_t / 2.2, 1.0), 2.2)
		_body.rotation = 0.09 * sin(fall_t * 9.0) * maxf(0.0, 1.0 - fall_t / 2.2) + 0.12 * minf(fall_t / 2.2, 1.0)
	queue_redraw()


func _draw() -> void:
	if fallen:
		if hd:
			HdArt.draw_dust(self, self, battle.wind)
		return
	if hd:
		HdArt.draw_live(self, self)
		HdArt.draw_smoke(self, self, battle.wind)
		return
	FortressArt.draw_live(self, self)


class FortressBody extends Node2D:
	var fort: Fortress

	func _ready() -> void:
		show_behind_parent = true

	func _draw() -> void:
		if fort.hd:
			HdArt.draw_body(self, fort)
			return
		FortressArt.draw_body(self, fort.team, 3 if fort.fallen else fort.stage())


class FortressFire extends Node2D:
	var fort: Fortress

	func _draw() -> void:
		if not fort.fallen:
			HdArt.draw_fire(self, fort)
