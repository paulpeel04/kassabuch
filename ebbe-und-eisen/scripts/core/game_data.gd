extends Node
## Lädt alle Spielwerte aus data/*.json. Kein Balancing-Wert steht im Code.

var units: Dictionary
var weapons: Dictionary
var upgrades: Dictionary
var difficulties: Dictionary
var environments: Dictionary
var levels: Array
var start_weapons: Array
var start_units: Array


func _init() -> void:
	units = _load("units")
	weapons = _load("weapons")
	upgrades = _load("upgrades")
	difficulties = _load("difficulties")
	environments = _load("environments")
	var l := _load("levels")
	levels = l["levels"]
	start_weapons = l["start_weapons"]
	start_units = l["start_units"]


func _load(file: String) -> Dictionary:
	var text := FileAccess.get_file_as_string("res://data/%s.json" % file)
	var parsed: Variant = JSON.parse_string(text)
	assert(parsed is Dictionary, "Datendatei fehlt oder ist defekt: " + file)
	return parsed


func level(id: String) -> Dictionary:
	for l: Dictionary in levels:
		if l["id"] == id:
			return l
	return {}


func level_index(id: String) -> int:
	for i in levels.size():
		if levels[i]["id"] == id:
			return i
	return -1


func visible_weapons() -> Array:
	return weapons.keys().filter(func(k: String) -> bool: return not weapons[k].get("hidden", false))
