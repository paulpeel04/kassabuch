extends Control
var _env := "morgenwatt"

func _ready() -> void:
	AudioManager.music("musik_menue")
	_env = get_meta("env", _env)
	var m := UiKit.screen(self, _env, 0.3)
	var v := UiKit.box(true, 16)
	m.add_child(v)
	v.add_child(UiKit.header("Freies Gefecht"))
	v.add_child(UiKit.wrapped("Alle Waffen und Truppen sind verfügbar. Wähle Schauplatz und Seegang.", 21))
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	var o := {}
	for k: String in GameData.environments["order"]:
		o[k] = GameData.environments[k]["name"]
	v.add_child(UiKit.choice(o, _env, func(k: String) -> void:
		set_meta("env", k)
		for c in get_children():
			c.queue_free()
		_ready.call_deferred()))
	var d := {}
	for k: String in GameData.difficulties["order"]:
		d[k] = GameData.difficulties[k]["name"]
	v.add_child(UiKit.choice(d, SaveManager.data["difficulty"], func(k: String) -> void:
		SaveManager.data["difficulty"] = k
		SaveManager.save_game()))
	v.add_child(UiKit.button("Ins Gefecht", func() -> void:
		GameManager.start_battle({"mode": "frei", "env": _env, "difficulty": SaveManager.data["difficulty"]}), true, 28))
