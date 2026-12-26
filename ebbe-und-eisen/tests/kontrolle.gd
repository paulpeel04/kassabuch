extends Node
## Bilder für die Qualitätskontrolle einer Truppe im laufenden Spiel:
## godot --fixed-fps 60 --path . res://tests/kontrolle.tscn -- <ordner> <truppe>
## Braucht --fixed-fps 60; gezeichnet wird nur kurz vor jedem Bild.
var dir := ""

func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	SaveManager.path = "user://photo.json"
	SaveManager.data = SaveManager.defaults()
	SaveManager.data["settings"]["music"] = 0.0
	SaveManager.data["settings"]["sfx"] = 0.0
	dir = OS.get_cmdline_user_args()[0]
	var id: String = OS.get_cmdline_user_args()[1]
	# Normale Spielszene: je zwei Kämpfer auf dem Weg
	var b := _battle()
	for t in 2:
		for k in 2:
			b.spawn_unit(id, t).position.x = 640.0 + (170.0 + 70.0 * k) * (-1 if t == 0 else 1)
	for k in 30: b.step(1.0 / 60.0)
	await _shot("normal")
	b.free()
	# Gefecht sechs gegen sechs
	b = _battle()
	for t in 2:
		for k in 6:
			b.spawn_unit(id, t).position.x = 640.0 + (60.0 + 46.0 * k) * (-1 if t == 0 else 1) * (1.6 if id in ["bogen", "reiter"] else 1.0)
	for k in 361:
		b.step(1.0 / 60.0)
		if k % 40 == 0: await _shot("gefecht_%d" % (k / 40))
	b.free()
	# Alle Truppen zugleich
	b = _battle()
	for t in 2:
		var x := 90.0
		for u: String in ["schwert", "axt", "schwert", "reiter", "axt", "bogen", "schwert", "bogen", "katapult"]:
			if not u in HdArt.units(): continue
			b.spawn_unit(u, t).position.x = 640.0 + x * (-1 if t == 0 else 1)
			x += 42.0
	for k in 301:
		b.step(1.0 / 60.0)
		if k % 50 == 0: await _shot("alle_%d" % (k / 50))
	b.free()
	# Bewegungsablauf eines Zweikampfs, zwölf Bilder im Abstand von 1/15 Sekunde ab dem Ausholen
	b = _battle()
	var a := b.spawn_unit(id, 0)
	var e := b.spawn_unit(id, 1)
	a.position.x = 600.0
	e.position.x = {"schwert": 645.0, "axt": 648.0, "reiter": 664.0}.get(id, 720.0)
	e.hp = 14.0 if id == "schwert" else 12.0
	var n := -1
	for k in 400:
		b.step(1.0 / 60.0)
		if n < 0 and a.engaged and a.attack_t < float(HdArt.WINDUP[id]): n = 0
		if n >= 0:
			if n % 5 == 0 and n < 120: await _shot("ablauf_%02d" % (n / 5))
			n += 1
	get_tree().quit()

func _battle() -> BattleManager:
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 11
	b.economy.taler = 400
	return b

func _shot(n: String) -> void:
	for c in get_children():
		if c is BattleManager: c.hud._note_t = 0.0
	RenderingServer.render_loop_enabled = true
	for j in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir + "/" + n + ".png")
	RenderingServer.render_loop_enabled = false
