extends Node
## Bilder für die Qualitätskontrolle einer Truppe im laufenden Spiel:
## godot --fixed-fps 60 --path . res://tests/kontrolle.tscn -- <ordner> <truppe>
## Mit „schlacht“ statt einer Truppe: echtes Gefecht. Käufe laufen über die Knopffunktion, Rot spielt der Computer.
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
	if id == "schlacht":
		await _schlacht()
		return
	if id == "alle":
		await _alle()
		get_tree().quit()
		return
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
		if n < 0 and a.view.strike_in < a.view.windup(): n = 0
		if n >= 0:
			if n % 5 == 0 and n < 120: await _shot("ablauf_%02d" % (n / 5))
			n += 1
	get_tree().quit()

## Beide Armeen treten vollständig an; ab dann rechnet das Spiel allein weiter.
func _alle() -> void:
	var b := _battle()
	for t in 2:
		var x := 46.0
		for u: String in ["schwert", "axt", "reiter", "schwert", "axt", "bogen", "reiter", "schwert", "bogen", "bogen", "katapult"]:
			b.spawn_unit(u, t).position.x = 640.0 + x * (-1 if t == 0 else 1)
			x += 30.0
	for k in 421:
		b.step(1.0 / 60.0)
		if k % 30 == 0: await _shot("alle_%02d" % (k / 30))
	b.free()

func _schlacht() -> void:
	var arg := OS.get_cmdline_user_args()
	var seeds := [int(arg[2])] if arg.size() > 2 else range(1, 17)
	for number: int in seeds:
		await _eine_schlacht(number, arg.size() > 2)
	get_tree().quit()

## Ohne Nummer: sucht nur, in welchem Gefecht die meisten Truppenarten zugleich stehen. Mit Nummer: Bilder.
func _eine_schlacht(number: int, photo: bool) -> void:
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = number
	var last := -999
	var shots := 0
	var best := 0
	var best_at := 0.0
	for k in 60 * 170:
		# Kauft immer die Truppe, die gerade fehlt, die teuerste zuerst
		var have := {}
		for u: Unit in b.units:
			if u.team == 0 and not u.dead: have[u.id] = int(have.get(u.id, 0)) + 1
		for want: String in ["katapult", "reiter", "bogen", "axt", "schwert"]:
			if not have.has(want):
				if b.is_ready(want): b.use_card(want)
				break
		if have.size() == 5 and b.is_ready("schwert") and b.economy.taler > 150.0: b.use_card("schwert")
		b.step(1.0 / 60.0)
		if b.over: break
		var kinds := [{}, {}]
		for u: Unit in b.units:
			if not u.dead: kinds[u.team][u.id] = int(kinds[u.team].get(u.id, 0)) + 1
		var score: int = kinds[0].size() + kinds[1].size()
		if score > best and kinds[0].size() == 5:
			best = score
			best_at = k / 60.0
		if photo and kinds[0].size() == 5 and score >= int(OS.get_cmdline_user_args()[3]) and k - last > 45 and shots < 16:
			print("Schlacht %02d bei %.1f s: Blau %s, Rot %s" % [shots, k / 60.0, kinds[0], kinds[1]])
			await _shot("schlacht_%02d" % shots)
			last = k
			shots += 1
	print("Schlacht %d: höchstens %d Truppenarten zugleich bei %.1f s, Burgen %d / %d" % [number, best, best_at, b.forts[0].hp, b.forts[1].hp])
	b.free()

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
