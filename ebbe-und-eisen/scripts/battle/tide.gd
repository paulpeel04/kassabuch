class_name Tide
extends RefCounted
## Ebbe und Flut. Der Damm hängt in der Mitte durch und wird dort zuerst überspült.

const LOW := 622.0
const EDGE_Y := 548.0
const SAG := 26.0
const LEFT := 250.0
const RIGHT := 1030.0
const WADE_DEPTH := 7.0

var period := 50.0
var high := 548.0
var time := 0.0
var bell_time := 0.0
## Wasser bleibt auf fester Höhe, der Damm wird nie überspült.
var steady := false
var water_y := LOW


func _init(cfg: Dictionary) -> void:
	period = cfg["period"]
	high = cfg["high"]
	steady = cfg.get("steady", false)


static func ground_y(x: float) -> float:
	if x <= LEFT or x >= RIGHT:
		return EDGE_Y
	return EDGE_Y + SAG * sin(PI * (x - LEFT) / (RIGHT - LEFT))


## 0 = tiefste Ebbe, 1 = höchste Flut
func natural_level(at: float) -> float:
	if steady:
		return 0.0
	var s := 0.5 - 0.5 * cos(TAU * at / period)
	return smoothstep(0.42, 0.86, s)


func step(dt: float) -> void:
	time += dt
	bell_time = maxf(0.0, bell_time - dt)
	var target := lerpf(LOW, high, 1.0 if bell_time > 0.0 else natural_level(time))
	water_y = move_toward(water_y, target, 60.0 * dt)


func ring_bell(duration: float) -> void:
	bell_time = duration


func share() -> float:
	return clampf(inverse_lerp(LOW, high, water_y), 0.0, 1.0)


func depth(x: float) -> float:
	return ground_y(x) - water_y


func is_flooded(x: float) -> bool:
	return depth(x) > WADE_DEPTH


## Sekunden bis zum nächsten Wechsel zwischen trockenem und überspültem Damm.
func seconds_to_change() -> float:
	var now := natural_level(time) > 0.7
	var s := 0.0
	while s < period:
		s += 0.5
		if (natural_level(time + s) > 0.7) != now:
			return s
	return period
