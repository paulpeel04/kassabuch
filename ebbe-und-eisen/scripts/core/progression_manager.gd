extends Node
## Freischaltungen, Sterne, Bernstein und Werkstatt-Stufen.


func stars(id: String) -> int:
	return int(SaveManager.data["stars"].get(id, 0))


func is_unlocked(index: int) -> bool:
	return index == 0 or stars(GameData.levels[index - 1]["id"]) > 0


func next_level_index() -> int:
	for i in GameData.levels.size():
		if stars(GameData.levels[i]["id"]) == 0:
			return i
	return GameData.levels.size() - 1


func campaign_done() -> bool:
	return stars(GameData.levels[-1]["id"]) > 0


func unlocked_weapons() -> Array:
	return _unlocked(GameData.start_weapons, "unlock_weapons", GameData.visible_weapons())


func unlocked_units() -> Array:
	return _unlocked(GameData.start_units, "unlock_units", GameData.units.keys())


func _unlocked(start: Array, field: String, order: Array) -> Array:
	var have := start.duplicate()
	for l: Dictionary in GameData.levels:
		if stars(l["id"]) > 0:
			have.append_array(l[field])
	return order.filter(func(k: String) -> bool: return k in have)


func unlock_level_name(id: String) -> String:
	for l: Dictionary in GameData.levels:
		if id in l["unlock_weapons"] or id in l["unlock_units"]:
			return l["name"]
	return ""


# --- Werkstatt -------------------------------------------------------------

func upgrade_level(id: String) -> int:
	return int(SaveManager.data["upgrades"].get(id, 0))


func base_cost(id: String) -> int:
	var u := GameData.upgrades
	if u["fortress"].has(id):
		return int(u["fortress"][id]["base_cost"])
	return int(u["weapon_cost"].get(id, u["unit_cost"].get(id, 0)))


## Preis der nächsten Stufe oder -1, wenn voll ausgebaut.
func next_cost(id: String) -> int:
	var lv := upgrade_level(id)
	if lv >= int(GameData.upgrades["max_level"]) or base_cost(id) == 0:
		return -1
	return int(round(base_cost(id) * float(GameData.upgrades["cost_factors"][lv]) / 5.0) * 5.0)


func buy(id: String) -> bool:
	var cost := next_cost(id)
	if cost < 0 or int(SaveManager.data["amber"]) < cost:
		return false
	SaveManager.data["amber"] = int(SaveManager.data["amber"]) - cost
	SaveManager.data["upgrades"][id] = upgrade_level(id) + 1
	SaveManager.save_game()
	return true


func fortress_bonus(id: String) -> float:
	return upgrade_level(id) * float(GameData.upgrades["fortress"][id]["step"])


# --- Belohnung -------------------------------------------------------------

func stars_for(hp_share: float) -> int:
	return 3 if hp_share >= 0.7 else (2 if hp_share >= 0.35 else 1)


## Verbucht ein Gefecht und liefert, was der Ergebnisbildschirm zeigt.
func book(result: Dictionary) -> Dictionary:
	var diff: Dictionary = GameData.difficulties[result["difficulty"]]
	var out := {"amber": 0, "stars": 0, "unlocks": [], "record": false}
	match result["mode"]:
		"feldzug":
			var l := GameData.level(result["level"])
			if result["won"]:
				var first := stars(l["id"]) == 0
				out["stars"] = stars_for(result["hp_share"])
				var f := (0.7 + 0.1 * int(out["stars"])) * (1.0 if first else 0.4)
				out["amber"] = int(l["reward"] * f * diff["reward"])
				if first:
					out["unlocks"] = l["unlock_weapons"] + l["unlock_units"]
				SaveManager.data["stars"][l["id"]] = maxi(stars(l["id"]), out["stars"])
			else:
				out["amber"] = int(l["reward"] * 0.22 * float(result["damage_share"]) * diff["reward"])
		"sturmflut":
			out["amber"] = int(int(result["wave"]) * 7 * diff["reward"])
			if int(result["wave"]) > int(SaveManager.data["endless_best"]):
				SaveManager.data["endless_best"] = int(result["wave"])
				out["record"] = true
		"frei":
			if result["won"]:
				out["stars"] = stars_for(result["hp_share"])
				out["amber"] = int(45 * diff["reward"])
	SaveManager.data["amber"] = int(SaveManager.data["amber"]) + int(out["amber"])
	SaveManager.save_game()
	return out
