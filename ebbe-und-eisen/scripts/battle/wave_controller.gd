class_name WaveController
extends RefCounted
## Modus "Sturmflut": immer größere Wellen aus der Nebelbank, bis die Laternenfeste fällt.

const GAP := 24.0
const ENTRY := {"wattlaeufer": 1, "deichwaechter": 2, "armbruster": 4, "stelzengaenger": 5, "drachenreiter": 7, "sturmramme": 8}

var battle: Node
var diff: Dictionary
var wave := 0
var next_t := 6.0
var queue: Array[String] = []
var spawn_t := 0.0


func _init(b: Node, difficulty: Dictionary) -> void:
	battle = b
	diff = difficulty


func step(dt: float) -> void:
	next_t -= dt
	if next_t <= 0.0:
		_start_wave()
	spawn_t -= dt
	if spawn_t <= 0.0 and not queue.is_empty():
		battle.spawn_unit(queue.pop_front(), 1, 1.0 + 0.05 * (wave - 1))
		spawn_t = maxf(0.35, 1.3 - wave * 0.04)


func _start_wave() -> void:
	wave += 1
	next_t = GAP
	var budget := (70.0 + wave * 34.0) * float(diff["income"])
	var choices: Array = ENTRY.keys().filter(func(k: String) -> bool: return wave >= int(ENTRY[k]))
	while budget >= 40.0:
		var k: String = choices[battle.rng.randi() % choices.size()]
		if float(GameData.units[k]["cost"]) > budget:
			k = "wattlaeufer"
		budget -= float(GameData.units[k]["cost"])
		queue.append(k)
	battle.on_wave(wave)
