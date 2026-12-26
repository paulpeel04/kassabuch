extends Node
## Misst, wann das Katapult schießt (katapult) und was ein Bild an Rechenzeit kostet (last).

func _ready() -> void:
	SaveManager.path = "user://test.json"
	SaveManager.data = SaveManager.defaults()
	var a := OS.get_cmdline_user_args()
	if a.has("katapult"):
		_katapult()
		_rollt()
		get_tree().quit()
	elif a.has("last"):
		_last()
	else:
		_stufen()

func _battle() -> BattleManager:
	GameManager.battle_config = {"mode": "frei", "env": "rotfels", "difficulty": "ruhig"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 11
	return b

## Im Browser oder Fenster: Bilder je Sekunde und längster Stillstand, danach dasselbe ohne einzelne Teile der Szene
func _stufen() -> void:
	var t := Time.get_ticks_usec()
	var todo := HdArt.missing()
	for n: String in todo:
		HdArt.tex(n)
	print("LADEN %d Bilder vorab: %.0f ms" % [todo.size(), (Time.get_ticks_usec() - t) / 1000.0])
	t = Time.get_ticks_usec()
	var b := _battle()
	b.ai.budget = -99999.0
	b.ai.fire_t = 99999.0
	b.manual = false
	print("LADEN Gefecht: %.0f ms, Bildfläche %s" % [(Time.get_ticks_usec() - t) / 1000.0, get_window().size])
	await _messen(b, "leer")
	for id: String in HdArt.UNITS:
		for team in 2:
			b.spawn_unit(id, team)
	await _messen(b, "10 neue Truppen")
	for f: Fortress in b.forts:
		f.hp = f.max_hp * 0.3
	await _messen(b, "Burgen brennen")
	var scene: Array = b.world.get_children().filter(func(q: Node) -> bool: return q is HdBackdrop)[0].get_children()
	var water: CanvasItem = b.world.get_children().filter(func(q: Node) -> bool: return q is HdBackdrop.Water)[0]
	var parts := {"Wasser vorn": [water], "Meer": [scene[1]], "Himmel, Wolken, Berge": [scene[0]], "Dunst, Brücke, Felsen": [scene[2]], "Burgen samt Rauch": b.forts, "Truppen": b.units, "Leiste": [b.hud]}
	for k: String in parts:
		for q: CanvasItem in parts[k]:
			q.visible = false
		await _messen(b, "ohne " + k)
		for q: CanvasItem in parts[k]:
			q.visible = true
	print("FERTIG")
	get_tree().quit()

func _messen(b: BattleManager, was: String) -> void:
	var t0 := Time.get_ticks_usec()
	var last := t0
	var worst := 0
	var n := 0
	while last - t0 < 3000000:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		worst = maxi(worst, now - last)
		last = now
		n += 1
	print("STUFE %-24s %4d Punkte breit, %5.1f Bilder/s, längster Stillstand %4.0f ms, Zeichenaufrufe %d" % [was, get_window().size.x, n * 1e6 / (last - t0), worst / 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])

## Volles Gefecht: Rechenzeit der Regeln, Zeichenaufrufe und Bildspeicher
func _last() -> void:
	var b := _battle()
	b.ai.budget = -99999.0
	b.forts[0].hp = b.forts[0].max_hp * 0.3
	b.forts[1].hp = b.forts[1].max_hp * 0.3
	for i in 6:
		for team in 2:
			for id: String in HdArt.UNITS:
				b.spawn_unit(id, team)
	for i in 120:
		b.step(1.0 / 60.0)
	var n := 120
	var t0 := Time.get_ticks_usec()
	var rules := 0
	for i in n:
		var a := Time.get_ticks_usec()
		b.step(1.0 / 60.0)
		rules += Time.get_ticks_usec() - a
		await get_tree().process_frame
	var ms := (Time.get_ticks_usec() - t0) / 1000.0 / n
	print("LAST %d Truppen: Regeln %.2f ms, ganzes Bild %.2f ms, Zeichenaufrufe %d, Objekte %d, Bildspeicher %.0f MB" % [b.units.size(), rules / 1000.0 / n, ms, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1e6])
	get_tree().quit()

## Echte Gefechte: Rollt das Katapult im Bild, während es nach den Regeln steht und schießt?
func _rollt() -> void:
	var steht := 0.0
	var rollt := 0.0
	var versatz := 0.0
	for sd in 8:
		var b := _battle()
		b.rng.seed = 100 + sd
		for t in 60 * 90:
			if t % 600 == 60:
				b.spawn_unit(HdArt.UNITS[(t / 600 + sd) % 5], 0)
			if t % 1500 == 100:
				b.spawn_unit("katapult", 0)
			b.step(1.0 / 60.0)
			for u in b.units:
				if u.id == "katapult" and not u.dead and not u.moving:
					steht += 1.0 / 60.0
					rollt += 1.0 / 60.0 if u.view.walking else 0.0
					versatz = maxf(versatz, u.view.back)
		b.free()
	print("KATAPULT im Gefecht: steht nach den Regeln %.0f s, rollt dabei im Bild %.0f s (%.0f %%), größter Versatz %.0f" % [steht, rollt, 100.0 * rollt / maxf(steht, 0.01), versatz])

func _katapult() -> void:
	for ziel in ["allein", "gegen Schwert im Feld"]:
		var b := _battle()
		b.ai.budget = -99999.0
		b.ai.fire_t = 99999.0
		var u: Unit = b.spawn_unit("katapult", 0)
		if ziel != "allein":
			for i in 3:
				b.spawn_unit("schwert", 1)
		var start := u.position.x
		var last := u.attack_t
		var shots := []
		var t := 0.0
		var stopped := -1.0
		while t < 60.0 and not u.dead:
			b.step(1.0 / 60.0)
			t += 1.0 / 60.0
			if not u.moving and stopped < 0.0:
				stopped = t
			if u.attack_t > last:
				shots.append("%.1f" % t)
			last = u.attack_t
		print("KATAPULT %s: Start x=%.0f, Burgfront x=%.0f, hält nach %.1f s bei x=%.0f, Schüsse bei %s" % [ziel, start, b.enemy_fort(0).front_x(), stopped, u.position.x, ", ".join(shots)])
		b.free()
