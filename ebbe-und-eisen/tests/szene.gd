extends Node
## Bilder der neuen Grafikszene in drei Schadenszuständen: godot --path . res://tests/szene.tscn -- <ordner>
func _ready() -> void:
	# Braucht --fixed-fps 60; Zeichnen nur kurz vor jedem Bild (keine GPU im Prüfrechner)
	RenderingServer.render_loop_enabled = false
	SaveManager.path = "user://photo.json"
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	var dir := OS.get_cmdline_user_args()[0]
	for i in 3:
		GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
		var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
		b.manual = true
		add_child(b)
		b.rng.seed = 5
		b.economy.taler = 400
		var x := 0.0
		for u: String in ["schwert", "schwert", "bogen", "katapult", "bogen"]:
			b.spawn_unit(u, 0).position.x = 560.0 - x
			b.spawn_unit(u, 1).position.x = 700.0 + x
			x += [44, 60, 66, 70, 0][int(x / 44) if x < 100 else 3]
		b.forts[0].hp *= [1.0, 0.6, 0.25][i]
		b.forts[1].hp *= [1.0, 0.6, 0.25][i]
		if i == 2: b.tide.time = 21.0
		for k in 260:
			if k == 190: b.launch(0, "faecher", Ballistics.aim(b.forts[0].launcher_pos(), Vector2(800, 540), b.wind))
			if k == 215: b.launch(1, "glutampel", Ballistics.aim(b.forts[1].launcher_pos(), Vector2(520, 540), b.wind))
			if k == 246 and i == 1: b.explode(Vector2(690, 545), 0, 60, 60)
			b.step(1.0 / 60.0)
		b.cooldowns["faecher"] = b.cooldown_of("faecher") * 0.4
		b.cooldowns["schwert"] = b.cooldown_of("schwert") * 0.65
		b.aiming = i == 0
		b.pull = Vector2(150, -90)
		b.hud._note_t = 0.0
		for k in 30: await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		for k in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir + "/szene_%d.png" % i)
		RenderingServer.render_loop_enabled = false
		b.free()
	get_tree().quit()
