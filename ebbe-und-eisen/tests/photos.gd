extends Node
## Bildschirmfotos für die Sichtprüfung: xvfb-run godot --path . res://tests/photos.tscn -- <ordner>
func _ready() -> void:
	SaveManager.path = "user://photo.json"
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	SaveManager.data["amber"] = 240
	var dir := OS.get_cmdline_user_args()[0]
	for i in 7: SaveManager.data["stars"][GameData.levels[i]["id"]] = 1 + i % 3
	for s: String in ["main_menu", "level_selection", "workshop", "skirmish", "settings"]:
		var n: Node = load("res://scenes/%s/%s.tscn" % [s, s]).instantiate()
		add_child(n)
		await shot(dir + "/" + s)
		n.free()
	var i := 0
	for env: String in GameData.environments["order"]:
		GameManager.battle_config = {"mode": "frei", "env": env, "difficulty": "rau"}
		var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
		b.manual = true
		add_child(b)
		b.rng.seed = 5 + i
		b.economy.taler = 900
		var x := 330.0
		for u: String in GameData.units:
			var p := b.spawn_unit(u, 0)
			p.position.x = x
			b.spawn_unit(u, 1).position.x = 1290.0 - x - 40
			x += 52
		if i == 1: b.tide.time = 20.0
		b.forts[0].hp *= [1.0, 0.6, 0.4, 0.9, 0.2, 1.0][i]
		b.forts[1].hp *= [1.0, 0.45, 0.7, 0.2, 0.6, 1.0][i]
		for f: Fortress in b.forts: f._body.queue_redraw()
		for k in 80:
			if k == 20: b.launch(0, "faecher", Ballistics.aim(b.forts[0].launcher_pos(), Vector2(900, 540), b.wind))
			if k == 40: b.launch(1, "glutampel", Ballistics.aim(b.forts[1].launcher_pos(), Vector2(420, 540), b.wind))
			if k == 66: b.explode(Vector2(760, 545), 0, 80, 5)
			b.step(1.0 / 60.0)
		b.aiming = i % 2 == 0
		b.pull = Vector2(150, -90)
		b.forts[0].aim_angle = b.pull.angle()
		await shot(dir + "/battle_" + env)
		if i == 5:
			b.hud.show_result({"mode": "feldzug", "level": "l02", "won": true, "wave": 0}, {"amber": 63, "stars": 2, "unlocks": ["bogen"], "record": false}, "Die Rabenklippe liegt in Trümmern.")
			await shot(dir + "/result")
		b.free()
		i += 1
	get_tree().quit()

func shot(path: String) -> void:
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path + ".png")
