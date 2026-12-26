class_name Ballistics
extends RefCounted
## Wurfparabel mit Schwerkraft und Seitenwind – von Spieler, Vorschau und KI gemeinsam genutzt.

const GRAVITY := 520.0
const MIN_SPEED := 260.0
const MAX_SPEED := 880.0
const MAX_PULL := 230.0


static func advance(pos: Vector2, vel: Vector2, wind: float, dt: float) -> Array[Vector2]:
	var acc := Vector2(wind, GRAVITY)
	return [pos + vel * dt + acc * (0.5 * dt * dt), vel + acc * dt]


static func pull_to_velocity(pull: Vector2) -> Vector2:
	var share := clampf(pull.length() / MAX_PULL, 0.0, 1.0)
	return pull.normalized() * lerpf(MIN_SPEED, MAX_SPEED, share)


## Startgeschwindigkeit, um von `from` unter `angle` (Bogenmaß über der Horizontalen)
## genau `to` zu treffen. Vector2.ZERO, wenn der Winkel nicht reicht.
static func solve(from: Vector2, to: Vector2, wind: float, angle: float) -> Vector2:
	var d := to - from
	var u := Vector2(cos(angle) * signf(d.x), -sin(angle))
	var m := u.y / u.x
	var denom := 0.5 * (GRAVITY - m * wind)
	if denom <= 0.0:
		return Vector2.ZERO
	var t2 := (d.y - m * d.x) / denom
	if t2 <= 0.0001:
		return Vector2.ZERO
	var t := sqrt(t2)
	return u * ((d.x - 0.5 * wind * t2) / u.x / t)


## Wie solve(), sucht aber den flachsten Winkel, den das Geschütz schafft.
static func aim(from: Vector2, to: Vector2, wind: float, max_speed := MAX_SPEED) -> Vector2:
	for deg: float in [18.0, 26.0, 34.0, 42.0, 50.0, 58.0, 66.0]:
		var v := solve(from, to, wind, deg_to_rad(deg))
		if v != Vector2.ZERO and v.length() <= max_speed:
			return v
	return Vector2.ZERO
