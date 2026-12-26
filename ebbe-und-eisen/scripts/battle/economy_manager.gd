class_name EconomyManager
extends RefCounted
## Taler-Kasse des Spielers während eines Gefechts.

var taler := 0.0
var income := 6.0
var earned := 0.0


func _init(start: float, rate: float) -> void:
	taler = start
	income = rate


func step(dt: float) -> void:
	add(income * dt)


func add(amount: float) -> void:
	taler += amount
	earned += amount


func can_afford(cost: float) -> bool:
	return taler >= cost


func spend(cost: float) -> bool:
	if taler < cost:
		return false
	taler -= cost
	return true
