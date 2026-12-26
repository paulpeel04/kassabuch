extends Node
## Bilder eines echten Zweikampfs: godot --fixed-fps 60 --path . res://tests/figur.tscn -- <ordner>
## Braucht --fixed-fps 60; gezeichnet wird nur kurz vor jedem Bild.
func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	SaveManager.path = "user://photo.json"
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	var dir := OS.get_cmdline_user_args()[0]
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 5
	b.economy.taler = 400
	for x: float in [500.0, 556.0, 608.0]:
		b.spawn_unit("schwert", 0).position.x = x
		b.spawn_unit("schwert", 1).position.x = 1280.0 - x
	b.units[1].hp *= 0.75
	var shots := [20, 48, 60, 66, 74, 100, 140, 175, 200, 215, 230, 250]
	for k in 251:
		b.step(1.0 / 60.0)
		if k in shots:
			b.hud._note_t = 0.0
			RenderingServer.render_loop_enabled = true
			for j in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(dir + "/kampf_%02d.png" % shots.find(k))
			RenderingServer.render_loop_enabled = false
	get_tree().quit()
