extends Node
## Lokaler Spielstand (user://spielstand.json). Schreibt erst in eine Nebendatei,
## damit ein Absturz beim Speichern den alten Stand nicht zerstört.

const VERSION := 1
var path := "user://spielstand.json"
var data: Dictionary


func _init() -> void:
	load_game()


func defaults() -> Dictionary:
	return {
		"version": VERSION, "amber": 0, "stars": {}, "upgrades": {}, "endless_best": 0,
		"difficulty": "ruhig", "hints_seen": false,
		"settings": {"music": 0.7, "sfx": 0.9, "shake": true},
	}


func load_game() -> void:
	data = defaults()
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		push_warning("Spielstand unlesbar, starte neu.")
		return
	for key: String in data:
		if parsed.has(key) and typeof(parsed[key]) == typeof(data[key]) or (data[key] is int and parsed.get(key) is float):
			if key == "settings":
				data[key].merge(parsed[key], true)
			else:
				data[key] = parsed[key]


func save_game() -> void:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_warning("Speichern nicht möglich.")
		return
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	DirAccess.rename_absolute(tmp, path)


func reset() -> void:
	var settings: Dictionary = data["settings"]
	data = defaults()
	data["settings"] = settings
	save_game()
