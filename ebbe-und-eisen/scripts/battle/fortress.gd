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


func setup(b: Node, t: int, health: float) -> void:
	battle = b
	team = t
	max_hp = health
	hp = health
	position = Vector2(130, Tide.EDGE_Y) if team == 0 else Vector2(1150, Tide.EDGE_Y)
	scale.x = 1.0 if team == 0 else -1.0
	_body = FortressBody.new()
	_body.fort = self
	add_child(_body)


func launcher_pos() -> Vector2:
	return position + Vector2(LAUNCHER.x * scale.x, LAUNCHER.y)


func front_x() -> float:
	return position.x + 122.0 * scale.x


func contains(p: Vector2, r := 0.0) -> bool:
	var l := Vector2((p.x - position.x) * scale.x, p.y - position.y)
	for z in ZONES:
		if z.grow(r).has_point(l):
			return true
	return false


func stage() -> int:
	var s := hp / max_hp
	return 0 if s > 0.75 else (1 if s > 0.5 else (2 if s > 0.25 else 3))


func hit(amount: float, at: Vector2) -> void:
	if fallen or amount <= 0.0:
		return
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
	return Color("#c98b5e") if team == 0 else Color("#4b4560")


func step(dt: float) -> void:
	time += dt
	jam_time = maxf(0.0, jam_time - dt)
	jam_guard = maxf(0.0, jam_guard - dt)
	recoil = move_toward(recoil, 0.0, dt * 4.0)
	if repair_left > 0.0 and not fallen:
		var before := stage()
		var amount := minf(repair_left, repair_rate * dt)
		repair_left -= amount
		hp = minf(max_hp, hp + amount)
		if stage() != before:
			_body.queue_redraw()
	if fallen:
		fall_t += dt
		_body.position.y = 190.0 * ease(minf(fall_t / 2.2, 1.0), 2.2)
		_body.rotation = 0.09 * sin(fall_t * 9.0) * maxf(0.0, 1.0 - fall_t / 2.2) + 0.12 * minf(fall_t / 2.2, 1.0)
	queue_redraw()


func _draw() -> void:
	if fallen:
		return
	FortressArt.draw_live(self, self)


class FortressBody extends Node2D:
	var fort: Fortress

	func _ready() -> void:
		show_behind_parent = true

	func _draw() -> void:
		FortressArt.draw_body(self, fort.team, 3 if fort.fallen else fort.stage())
