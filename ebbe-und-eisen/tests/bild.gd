extends Node
## Ein ruhiges Standbild von Rotfels, für Bildvergleiche: bild.tscn -- <datei.png>
func _ready() -> void:
	SaveManager.path = "user://test.json"
	SaveManager.data = SaveManager.defaults()
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 5
	b.wind = 10.0
	b.ai.budget = -9999.0
	b.ai.fire_t = 9999.0
	for id: String in HdArt.UNITS:
		var u := b.spawn_unit(id, 0)
		u.position.x = 560.0 + 70.0 * HdArt.UNITS.find(id)
	for i in 20:
		b.step(1.0 / 60.0)
	for i in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	get_tree().quit()
