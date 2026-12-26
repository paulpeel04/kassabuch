extends Node
## Aufruf: godot --headless --path . res://tests/tests.tscn -- [balance ruhig|rau|orkan]
var fails := 0
var count := 0

func ok(cond: bool, what: String) -> void:
	count += 1
	if not cond:
		fails += 1
		print("FEHLER: ", what)

func battle(cfg: Dictionary) -> BattleManager:
	GameManager.battle_config = cfg
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 11
	return b

func quiet(cfg := {"mode": "frei", "env": "morgenwatt", "difficulty": "rau"}) -> BattleManager:
	var b := battle(cfg)
	b.ai.income = 0.0
	b.ai.budget = 0.0
	b.ai.fire_t = 1e9
	b.wind = 0.0
	b.economy.taler = 5000
	return b

func run(b: BattleManager, sec: float) -> void:
	for i in int(sec * 60):
		b.step(1.0 / 60.0)

func _ready() -> void:
	SaveManager.path = "user://test.json"
	SaveManager.data = SaveManager.defaults()
	var args := OS.get_cmdline_user_args()
	if args.size() > 1 and args[0] == "balance":
		balance(args[1])
	else:
		logic()
		print("%d Prüfungen, %d Fehler" % [count, fails])
	get_tree().quit(1 if fails else 0)

func logic() -> void:
	for l: Dictionary in GameData.levels:
		ok(GameData.environments.has(l["env"]), "Umgebung " + l["id"])
		for u: String in l["units"].keys() + l["unlock_units"]: ok(GameData.units.has(u), "Truppe " + u)
		for w: String in l["weapons"].keys() + l["unlock_weapons"]: ok(GameData.weapons.has(w), "Waffe " + w)
	for wind: float in [-40.0, 0.0, 40.0]:
		var v := Ballistics.aim(Vector2(216, 372), Vector2(1100, 480), wind)
		var p := Vector2(216, 372)
		var best := INF
		for i in 400:
			var r := Ballistics.advance(p, v, wind, 1.0 / 60.0)
			p = r[0]; v = r[1]
			best = minf(best, p.distance_to(Vector2(1100, 480)))
		ok(best < 9.0, "Ballistik bei Wind %d: %.1f" % [wind, best])
	# Jede Waffe beschädigt die gegnerische Festung und jede Truppe kommt an
	for id: String in ["bolzen", "faecher", "harpune", "glutampel", "muehlstein", "donnerfass"]:
		var b := quiet()
		b.selected = id
		ok(b.fire(Ballistics.aim(b.forts[0].launcher_pos(), b.forts[1].position + Vector2(-60, -40), 0)), "Schuss " + id)
		run(b, 3.5)
		ok(b.forts[1].hp < b.forts[1].max_hp, id + " trifft Festung")
		ok(not b.is_ready(id) or b.cooldowns[id] == 0.0, id + " lädt")
		b.free()
	for id: String in GameData.units:
		var b := quiet()
		b.use_card(id)
		ok(b.units.size() == 1, id + " erscheint")
		run(b, 75)
		ok(b.forts[1].hp < b.forts[1].max_hp, id + " greift Festung an")
		b.free()
	for id: String in ["bolzen", "faecher", "harpune", "glutampel", "fangnetz", "muehlstein", "donnerfass"]:
		var b := quiet()
		var u := b.spawn_unit("axt", 1)
		u.position.x = 700
		u.rooted = 0.0
		b.selected = id
		b.fire(Ballistics.aim(b.forts[0].launcher_pos(), Vector2(676, Tide.ground_y(676) - 22), 0))
		run(b, 2.4)
		ok(u.hp < u.max_hp, id + " trifft Truppe")
		if id == "fangnetz": ok(u.rooted > 0.0, "Netz hält fest")
		b.free()
	# Flut bremst Fußtruppen, nicht Reiter
	var b := quiet()
	b.use_card("sturmglocke")
	run(b, 1.6)
	var foot := b.spawn_unit("schwert", 0)
	var horse := b.spawn_unit("reiter", 0)
	foot.position.x = 600; horse.position.x = 600
	run(b, 3)
	ok(b.tide.is_flooded(640), "Glocke bringt Flut")
	ok(foot.position.x < 660 and horse.position.x > 750, "Flut bremst nur Fußtruppen")
	b.add_fire(Vector2(640, 570), 0, 10, 50, 5)
	ok(b.fires.is_empty(), "Feuer erlischt im Wasser")
	b.free()
	# Reparatur
	b = quiet()
	b.forts[0].hp = 100
	b.use_card("maurer")
	run(b, 7)
	ok(b.forts[0].hp > 160, "Maurer repariert")
	b.free()
	# Laternenraub
	b = quiet()
	b.use_card("schwert")
	b.units[0].position.x = 1000
	b.forts[1].hp = b.forts[1].max_hp * 0.4
	run(b, 1.5)
	ok(b.units[0].carrying, "Laterne geraubt")
	run(b, 60)
	ok(b.over and b.won, "Raub bringt Sieg")
	b.free()
	# Bogenschütze gegen Drachen
	b = quiet()
	b.spawn_unit("drachenreiter", 1)
	var hp0: float = b.units[0].hp
	for i in 3:
		b.spawn_unit("bogen", 0).position.x = 350
	run(b, 16)
	ok(b.units.is_empty() or b.units[0].team == 0 or b.units[0].hp < hp0, "Bogen trifft Drachen")
	b.free()
	# Niederlage und Sieg durch Zerstörung
	for i in 2:
		b = quiet()
		b.forts[i].hit(99999, Vector2.ZERO)
		run(b, 0.2)
		ok(b.over and b.won == (i == 1), "Ende durch Zerstörung %d" % i)
		b.free()
	# Ziehen als echte Eingabe, für beide Spielerseiten
	for side: String in ["links", "rechts"]:
		SaveManager.data["settings"]["side"] = side
		b = quiet()
		var from := Vector2(600, 300)
		for s: Array in [[true, from], [false, from + Vector2(-150 if side == "links" else 150, 90)]]:
			if not s[0]:
				var mo := InputEventMouseMotion.new()
				mo.position = s[1]
				b._unhandled_input(mo)
			var e := InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = s[0]
			e.position = s[1]
			b._unhandled_input(e)
		ok(b.projectiles.size() == 1 and b.projectiles[0].vel.x > 0 and b.projectiles[0].vel.y < 0, "Ziehen, Seite " + side)
		b.free()
	# Sturmflut
	b = battle({"mode": "sturmflut", "env": "packeis", "difficulty": "ruhig"})
	run(b, 60)
	ok(b.ai.wave == 3 and not b.won, "Sturmflut-Wellen: %d" % b.ai.wave)
	b.free()
	b = battle({"mode": "sturmflut", "env": "packeis", "difficulty": "ruhig"})
	b.forts[0].hp = b.forts[0].max_hp * 0.4
	b.ai.next_t = 1e9
	b.spawn_unit("schwert", 1).position.x = 280
	run(b, 5)
	ok(not b.units[0].carrying and b.forts[0].hp < b.forts[0].max_hp * 0.4, "Kein Laternenraub in der Sturmflut")
	b.free()
	# Neue Grafikszene: gleiche Regeln, drei Bauzustände, Treffer auf der gerenderten Burg
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	ok(b.hd and b.roster == HdArt.UNITS, "Neue Grafik aktiv")
	var still := true
	for k in 600:
		b.tide.step(0.1)
		still = still and b.tide.water_y == Tide.LOW and not b.tide.is_flooded(640.0)
	ok(still, "Wasser steht still")
	for t in 2:
		var f: Fortress = b.forts[t]
		for n in 3:
			f.hp = f.max_hp * [1.0, 0.6, 0.25][n]
			ok(HdArt.state(f) == n and ResourceLoader.exists("res://assets/hd/burg_%s_%d.png" % [HdArt.TEAM[t], n]), "Bauzustand %d/%d" % [t, n])
		f.hp = f.max_hp
		ok(f.contains(f.position + Vector2(-100 * f.scale.x, -120)) and not f.contains(f.position + Vector2(0, -290)), "Trefferfläche %d" % t)
		# Die gezeichnete Burg füllt ihre Trefferflächen und steht nicht darüber hinaus (Bild: 32 Bildpunkte je 10 Einheiten)
		for n in 3:
			var img := (load("res://assets/hd/burg_%s_%d.png" % [HdArt.TEAM[t], n]) as Texture2D).get_image()
			if img.is_compressed():
				img.decompress()
			var full := 0
			var all := 0
			var out := 0
			for y in range(-225, -2, 3):
				for x in range(-126, 126, 3):
					var solid := img.get_pixel(int((13.0 + x / 10.0) * 32.0), int((23.5 + y / 10.0) * 32.0)).a > 0.5
					var inside := Fortress.ZONES.any(func(z: Rect2) -> bool: return z.has_point(Vector2(x, y)))
					all += int(inside)
					full += int(inside and solid)
					# Das offene Balkengerüst unter dem Geschützstand gehört zu keiner Trefferfläche
					out += int(solid and not Fortress.ZONES.any(func(z: Rect2) -> bool: return z.grow(3.0).has_point(Vector2(x, y))) and not Rect2(40, -146, 82, 84).has_point(Vector2(x, y)))
			ok(full > all * 0.98 and out == 0, "Burg %s %d: Trefferfläche zu %.1f %% gefüllt, Überstand %d" % [HdArt.TEAM[t], n, 100.0 * full / all, out])
	for u: String in HdArt.UNITS:
		b.spawn_unit(u, 0)
		b.spawn_unit(u, 1)
	run(b, 40)
	ok(b.forts[0].hp < b.forts[0].max_hp or b.forts[1].hp < b.forts[1].max_hp, "Gefecht in der neuen Szene läuft")
	for u: Unit in b.units:
		ok(not HdArt.ANIM.has(u.id) or HdArt.frame_of(u) >= 0 and HdArt.frame_of(u) < 70, "Bildnummer " + u.id)
	b.free()
	# Knopfleiste: acht Fähigkeiten und fünf Truppen in der Reihenfolge der Bildvorlage, gleich groß, gleicher Abstand
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	ok(b.weapons == ["bolzen", "harpune", "brandpfeil", "faecher", "glutampel", "muehlstein", "donnerfass", "maurer"] and b.roster == ["katapult", "bogen", "reiter", "axt", "schwert"], "Belegung der Leiste")
	ok(b.level["weapons"].keys() == ["bolzen", "faecher", "glutampel"], "Waffen des Computergegners unverändert")
	for id: String in b.weapons + b.roster:
		ok(ResourceLoader.exists("res://assets/hd/symbol_%s.png" % id), "Sinnbild " + id)
	var bar := HdHud.Bar.new()
	bar.battle = b
	add_child(bar)
	for wide: float in [1280.0, 1560.0]:
		bar.size = Vector2(wide, 720)
		var at := bar.get_children().map(func(q: HdHud.Round) -> float: return q.position.x + q.size.x * 0.5)
		var step: float = at[1] - at[0]
		ok(at.size() == 13 and at[0] - bar.get_child(0).r > 0.0 and at[12] + bar.get_child(12).r < wide, "Leiste passt auf %d" % wide)
		ok(range(1, 13).all(func(i: int) -> bool: return absf(at[i] - at[i - 1] - step * (2.0 if i == 8 else 1.0)) < 0.1), "Gleiche Abstände, zwei Plätze Lücke")
	bar.free()
	# Jede Fähigkeit wirkt: Schaden an Truppen und Burg, Preis und Ladezeit; die Reparatur heilt
	for id: String in b.weapons:
		b.free()
		b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
		b.ai.fire_t = 9999.0
		b.ai.budget = -9999.0
		b.wind = 0.0
		b.economy.taler = 200.0
		var before: float = b.economy.taler
		if id == "maurer":
			b.forts[0].hp = b.forts[0].max_hp * 0.5
			b.use_card(id)
			ok(absf(before - b.economy.taler - b.cost_of(id)) < 0.01 and b.cooldowns[id] > 0.0, "Preis und Ladezeit " + id)
			for k in 400: b.step(1.0 / 60.0)
			ok(absf(b.forts[0].hp / b.forts[0].max_hp - 0.68) < 0.005, "Reparatur heilt 18 %")
			continue
		var foe: Unit = b.spawn_unit("axt", 1)
		foe.position.x = 660.0
		foe.rooted = 9.0
		b.use_card(id)
		ok(b.selected == id and b.fire(Ballistics.aim(b.forts[0].launcher_pos(), foe.center(), 0.0)), "Schuss " + id)
		ok(absf(before - b.economy.taler - b.cost_of(id)) < 0.01 and b.cooldowns[id] > 0.0, "Preis und Ladezeit " + id)
		for k in 200: b.step(1.0 / 60.0)
		ok(foe.hp < foe.max_hp, "Treffer auf Truppe " + id)
		var wall: float = b.forts[1].hp
		b.cooldowns[id] = 0.0
		b.economy.taler = 200.0
		b.fire(Ballistics.aim(b.forts[0].launcher_pos(), b.forts[1].position + Vector2(20, -120), 0.0))
		for k in 200: b.step(1.0 / 60.0)
		ok(b.forts[1].hp < wall, "Treffer auf Burg " + id)
	b.free()
	# Schwertkämpfer: alle fünf Bilderfolgen kommen im echten Gefecht vor
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	var a := b.spawn_unit("schwert", 0)
	var e := b.spawn_unit("schwert", 1)
	a.position.x = 600.0
	e.position.x = 680.0
	e.hp = e.max_hp * 0.8
	var seen := {}
	for k in 420:
		if k == 200:
			a.root(2.4)
			a.hit(1.0)
		b.step(1.0 / 60.0)
		for u: Unit in [a, e]:
			if is_instance_valid(u):
				seen[HdArt.frame_of(u)] = true
	b.free()
	# Gedränge sechs gegen sechs: Abstände, Lebensbalken, Aufprallbild, Aussehen
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	for k in 6:
		for t in 2:
			var m := b.spawn_unit("schwert", t)
			m.position.x = 560.0 - 46.0 * k if t == 0 else 720.0 + 46.0 * k
			m.hp *= 0.8
	var near := 999.0
	var beside := 999.0
	var facing := 999.0
	var bars := HdHud.Bars.new()
	bars.battle = b
	var clash := 0
	var most := 0
	var wrong := 0
	var hits := 0
	for k in 900:
		var before := {}
		for u: Unit in b.units:
			before[u] = u.attack_t
		b.step(1.0 / 60.0)
		for u: Unit in b.units:
			if u.dead:
				continue
			if before.has(u) and u.attack_t > before[u] and is_equal_approx(u.attack_t, float(u.d["interval"])):
				hits += 1
				if HdArt.frame_of(u) != 34:
					wrong += 1
			for o: Unit in b.units:
				if o != u and o.team == u.team and not o.dead and absf(o.view.lane - u.view.lane) < UnitView.SAME_LANE:
					near = minf(near, absf(o.view.x() - u.view.x()))
				elif o != u and o.team == u.team and not o.dead:
					beside = minf(beside, absf(o.view.x() - u.view.x()))
				elif o.team != u.team and not o.dead:
					facing = minf(facing, absf(o.view.x() - u.view.x()))
		var r := bars.arrange()
		most = maxi(most, r.size())
		for i in r.size():
			for j in i:
				clash += int((r[i][1] as Rect2).intersects(r[j][1]))
	ok(near > 30.0, "Abstand in einer Reihe: %.1f" % near)
	ok(beside > 20.0 and facing > 30.0, "Abstand zur Nachbarreihe %.1f, zum Gegner %.1f" % [beside, facing])
	ok(clash == 0 and most >= 4, "Lebensbalken frei, höchstens %d zugleich" % most)
	ok(hits >= 15 and wrong == 0, "Schaden auf dem Aufprallbild: %d Hiebe, %d daneben" % [hits, wrong])
	print("Messung: Abstand Reihe %.1f, Nachbarreihe %.1f, Gegner %.1f, Balken zugleich %d, Hiebe %d, daneben %d" % [near, beside, facing, most, hits, wrong])
	bars.free()
	for part: String in ["steh", "lauf", "hieb", "treffer", "tod"]:
		var r: Array = HdArt.ANIM["schwert"][part]
		var n := range(r[0], r[0] + r[1]).filter(func(f: int) -> bool: return seen.has(f)).size()
		ok(n >= ceili(r[1] * 0.5), "Bilderfolge %s: %d von %d" % [part, n, r[1]])
	b.free()
	# Axtkämpfer und Reiter: Schaden auf dem Aufprallbild, alle Bilderfolgen
	for id: String in ["axt", "reiter"]:
		b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
		a = b.spawn_unit(id, 0)
		e = b.spawn_unit(id, 1)
		a.position.x = 580.0
		e.position.x = 700.0 if id == "axt" else 860.0
		for u: Unit in [a, e]:   # zuerst ungestört stehen, damit das Atmen ganz zu sehen ist
			u.root(1.8)
		seen = {}
		hits = 0
		wrong = 0
		for k in 1200:
			if k == 330:
				a.root(2.4)
				a.hit(1.0)
			var was := {}
			for u: Unit in b.units:
				was[u] = u.attack_t
			b.step(1.0 / 60.0)
			for u: Unit in b.units:
				seen[HdArt.frame_of(u)] = true
				if not u.dead and was.has(u) and u.attack_t > was[u] and is_equal_approx(u.attack_t, float(u.d["interval"])):
					hits += 1
					wrong += int(HdArt.frame_of(u) != int(HdArt.ANIM[u.id]["hieb"][0] + HdArt.ANIM[u.id]["hieb"][1] / 2))
		print("Messung %s: %d Hiebe, %d daneben" % [id, hits, wrong])
		ok(hits >= 8 and wrong == 0, "%s, Schaden auf dem Aufprallbild: %d, daneben %d" % [id, hits, wrong])
		for part: String in ["steh", "lauf", "hieb", "treffer", "tod"]:
			var r: Array = HdArt.ANIM[id][part]
			var n := range(r[0], r[0] + r[1]).filter(func(f: int) -> bool: return seen.has(f)).size()
			ok(n >= ceili(r[1] * 0.5), "Bilderfolge %s %s: %d von %d" % [id, part, n, r[1]])
		b.free()
	# Bogenschütze: alle Bilderfolgen, jeder Pfeil fliegt im Bild des Loslassens aus der Bogenhand
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	a = b.spawn_unit("bogen", 0)
	e = b.spawn_unit("bogen", 1)
	a.position.x = 480.0
	e.position.x = 760.0
	seen = {}
	var arrows := 0
	var off := 0
	var known := {}
	for k in 1100:
		b.ai.budget = 0.0
		if k == 260:
			a.root(2.4)
			a.hit(1.0)
		b.step(1.0 / 60.0)
		for u: Unit in [a, e]:
			if is_instance_valid(u):
				seen[HdArt.frame_of(u)] = true
		for p in b.projectiles:
			if p.id == "_pfeil" and not known.has(p):
				known[p] = true
				var from: Unit = a if p.team == 0 else e
				arrows += 1
				if HdArt.frame_of(from) != 38 or (p.position + p.drawn_off).distance_to(from.position + from.drawn_shift() + HdArt.BOW_HAND * Vector2(from.dir, 1)) > 16.0:
					off += 1
	print("Messung Bogen: %d Pfeile, %d daneben" % [arrows, off])
	ok(arrows >= 4 and off == 0, "Pfeil im richtigen Bild: %d, falsch %d" % [arrows, off])
	for part: String in ["steh", "lauf", "hieb", "treffer", "tod"]:
		var r: Array = HdArt.ANIM["bogen"][part]
		var n := range(r[0], r[0] + r[1]).filter(func(f: int) -> bool: return seen.has(f)).size()
		ok(n >= ceili(r[1] * 0.5), "Bilderfolge Bogen %s: %d von %d" % [part, n, r[1]])
	b.free()
	# Katapult: Stein löst sich beim Anschlag des Arms aus der Schale, alle Bilder kommen vor
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	a = b.spawn_unit("katapult", 0)
	e = b.spawn_unit("katapult", 1)
	a.position.x = 420.0
	e.position.x = 860.0
	seen = {}
	known = {}
	arrows = 0
	off = 0
	for k in 3000:
		b.ai.budget = 0.0
		b.step(1.0 / 60.0)
		for u: Unit in [a, e]:
			if is_instance_valid(u):
				seen[HdArt.catapult_frame(u)] = true
		for p in b.projectiles:
			if p.id == "_brocken" and not known.has(p):
				known[p] = true
				var from: Unit = a if p.team == 0 else e
				arrows += 1
				if HdArt.catapult_frame(from) != 14 or (p.position + p.drawn_off).distance_to(from.position + from.drawn_shift() + HdArt.BOWL * Vector2(from.dir, 1)) > 14.0:
					off += 1
	print("Messung Katapult: %d Steine, %d daneben" % [arrows, off])
	ok(arrows >= 4 and off == 0, "Stein im richtigen Bild: %d, falsch %d" % [arrows, off])
	for r: Array in [["Stand", 0, 10], ["Schuss", 10, 8], ["Spannen", 18, 14], ["Laden", 32, 6], ["Zerstörung", 38, 14]]:
		var n := range(r[1], r[1] + r[2]).filter(func(f: int) -> bool: return seen.has(f)).size()
		ok(n >= ceili(r[2] * 0.6), "Bilderfolge Katapult %s: %d von %d" % [r[0], n, r[2]])
	b.free()
	# Alle fünf Truppen zugleich: jede greift an und trifft, Lebensanzeigen überdecken sich nicht
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	var hits5 := {}
	var bars5 := HdHud.Bars.new()
	bars5.battle = b
	var clash5 := 0
	var most5 := 0
	for k in 2400:
		if k % 600 == 0:
			for t in 2:
				var x := 60.0
				for id: String in ["schwert", "axt", "reiter", "bogen", "katapult"]:
					b.spawn_unit(id, t).position.x = 640.0 + x * (-1 if t == 0 else 1)
					x += 60.0
		b.step(1.0 / 60.0)
		most5 = maxi(most5, b.units.filter(func(u: Unit) -> bool: return not u.dead).size())
		for u: Unit in b.units:
			if not u.dead and is_equal_approx(u.attack_t, float(u.d["interval"])):
				hits5[u.id] = int(hits5.get(u.id, 0)) + 1
		var all := bars5.arrange()
		for i in all.size():
			for j in i:
				if (all[i][1] as Rect2).intersects(all[j][1]):
					clash5 += 1
	print("Messung alle fünf: Angriffe %s, höchstens %d zugleich, Balken überdeckt %d" % [hits5, most5, clash5])
	ok(hits5.size() == 5 and hits5.values().min() >= 3, "Alle fünf Truppen greifen an: %s" % hits5)
	ok(clash5 == 0, "Lebensanzeigen überdeckt: %d" % clash5)
	bars5.free()
	b.free()
	_gleiche_werte()
	_gleiche_gruppe()
	_knoepfe_und_gegner()
	# Fortschritt und Speichern
	var out := ProgressionManager.book({"mode": "feldzug", "level": "l01", "difficulty": "ruhig", "won": true, "hp_share": 0.9, "damage_share": 1.0, "wave": 0})
	ok(out["stars"] == 3 and out["amber"] == 60, "Belohnung")
	ok(ProgressionManager.is_unlocked(1) and "axt" in ProgressionManager.unlocked_units(), "Freischaltung")
	ok(ProgressionManager.buy("bolzen") and ProgressionManager.upgrade_level("bolzen") == 1, "Kauf")
	ok(not ProgressionManager.buy("donnerfass"), "Kein Kauf ohne Bernstein")
	SaveManager.load_game()
	ok(int(SaveManager.data["amber"]) == 25 and ProgressionManager.stars("l01") == 3, "Speichern und Laden")

## Ein mittelmäßiger Testspieler spielt den Feldzug der Reihe nach durch.
func balance(difficulty: String) -> void:
	for i in GameData.levels.size():
		var l: Dictionary = GameData.levels[i]
		var line := "%s %-20s" % [l["id"], l["name"]]
		for attempt in 4:
			var b := battle({"mode": "feldzug", "level": l["id"], "difficulty": difficulty})
			b.rng.seed = 100 * i + attempt
			var think := 0.0
			while not b.over and b.elapsed < 600:
				b.step(1.0 / 30.0)
				think -= 1.0 / 30.0
				if think <= 0.0:
					think = 0.45
					bot(b)
			var share: float = b.forts[0].hp / b.forts[0].max_hp
			line += " | %s %3ds %3d%%" % [("Sieg" if b.won else "Verl") + ("*" if b.win_reason.contains("Laterne") else " "), b.elapsed, share * 100]
			var won := b.won
			ProgressionManager.book({"mode": "feldzug", "level": l["id"], "difficulty": difficulty, "won": won, "hp_share": share, "damage_share": 1.0 - b.forts[1].hp / b.forts[1].max_hp, "wave": 0})
			b.free()
			for id: String in ["mauern", "bolzen", "winde", "harpune", "schwert", "kasse", "axt", "reiter", "muehlstein", "donnerfass", "glutampel", "bogen"]:
				ProgressionManager.buy(id)
			if won:
				break
		print(line)
		SaveManager.data["stars"][l["id"]] = maxi(1, ProgressionManager.stars(l["id"]))

func bot(b: BattleManager) -> void:
	var foe := b.most_advanced(1)
	var order := ["donnerfass", "muehlstein", "harpune", "glutampel", "faecher", "bolzen"] if b.economy.taler > 130 else ["harpune", "faecher", "bolzen"]
	for w: String in order:
		if w in b.weapons and b.is_ready(w):
			b.selected = w
			var goal: Vector2 = b.forts[1].position + Vector2(-20, -70)
			if foe and (foe.position.x < 720 or w in ["faecher", "glutampel"]):
				goal = foe.center() + Vector2(foe.dir * float(foe.d["speed"]) * (0.9 if foe.moving else 0.0), 0)
			goal += Vector2(b.rng.randfn(0, 26), b.rng.randfn(0, 14))
			b.fire(Ballistics.aim(b.forts[0].launcher_pos(), goal, b.wind))
			break
	if b.forts[0].hp < b.forts[0].max_hp * 0.6 and "maurer" in b.weapons and b.is_ready("maurer"):
		b.use_card("maurer")
	var u: String = b.roster[b.rng.randi() % b.roster.size()]
	if b.is_ready(u) and b.economy.taler > b.cost_of(u) + 15:
		b.use_card(u)


## Eine Truppe allein gegen ein festgehaltenes Ziel: Preis, Leben, Tempo, Reichweite, Schaden und Takt in alter und neuer Grafik
func _gleiche_werte() -> void:
	for id: String in HdArt.UNITS:
		var got := []
		for env: String in ["herbstmuendung", "rotfels"]:
			var b := battle({"mode": "frei", "env": env, "difficulty": "ruhig"})
			b.tide.steady = true
			b.wind = 0
			b.level["units"] = {}
			b.level["weapons"] = {}
			var a: Unit = b.spawn_unit(id, 0)
			a.position.x = 380.0
			var e: Unit = b.spawn_unit("schwert", 1)
			e.position.x = 820.0
			e.max_hp = 100000.0
			e.hp = e.max_hp
			var way := a.position.x
			var first := -1.0
			var hits := 0
			var speed := 0.0
			for k in 60 * 40:
				e.position.x = 820.0
				e.attack_t = 9.0
				b.ai.budget = 0.0
				b.ai.fire_t = 9.0
				a.hp = a.max_hp
				b.step(1.0 / 60.0)
				if k == 30:
					speed = (a.position.x - way) * 2.0
				if is_equal_approx(a.attack_t, float(a.d["interval"])):
					hits += 1
					if first < 0.0:
						first = e.position.x - a.position.x
			got.append([b.cost_of(id), a.max_hp, a.damage, a.castle_damage, snappedf(speed, 0.5), roundf(first), hits])
			b.free()
		print("Messung Werte %s [Preis, Leben, Schaden, Burgschaden, Tempo, Abstand beim Angriff, Angriffe in 40 s]: alt %s, neu %s" % [id, got[0], got[1]])
		ok(got[0].slice(0, 5) == got[1].slice(0, 5) and absf(got[0][5] - got[1][5]) <= 2.0 and absi(got[0][6] - got[1][6]) <= 1, "Werte %s gleich: %s / %s" % [id, got[0], got[1]])


## Jeder Truppenknopf ruft seine Truppe zum richtigen Preis; der Computer setzt verschiedene Truppen ein
func _knoepfe_und_gegner() -> void:
	var b := battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	ok(b.roster == ["katapult", "bogen", "reiter", "axt", "schwert"], "Knopfreihenfolge: %s" % [b.roster])
	for id: String in b.roster:
		b.economy.taler = 500.0
		var n := b.units.size()
		b.use_card(id)
		ok(b.units.size() == n + 1 and b.units[-1].id == id and b.units[-1].team == 0 and is_equal_approx(b.economy.taler, 500.0 - float(GameData.units[id]["cost"])), "Knopf %s" % id)
		b.use_card(id)
		ok(b.units.size() == n + 1, "Knopf %s lädt nach" % id)
	b.economy.taler = 0.0
	b.cooldowns["schwert"] = 0.0
	var m := b.units.size()
	b.use_card("schwert")
	ok(b.units.size() == m, "Ohne Taler keine Truppe")
	b.free()
	b = battle({"mode": "frei", "env": "rotfels", "difficulty": "ruhig"})
	b.forts[0].hp = 1000000.0
	b.forts[0].max_hp = 1000000.0
	var kinds := {}
	for k in 60 * 240:
		b.step(1.0 / 60.0)
		for u: Unit in b.units:
			if u.team == 1:
				kinds[u.id] = true
	print("Messung Computergegner: Truppen in 240 s %s" % [kinds.keys()])
	ok(kinds.size() >= 4, "Computer setzt verschiedene Truppen ein: %s" % [kinds.keys()])
	b.free()


## Fünf gleiche Truppen gegen ein festes Ziel: In alter und neuer Grafik greifen gleich viele an
func _gleiche_gruppe() -> void:
	for id: String in HdArt.UNITS:
		var got := []
		for env: String in ["herbstmuendung", "rotfels"]:
			var b := battle({"mode": "frei", "env": env, "difficulty": "ruhig"})
			b.tide.steady = true
			b.wind = 0
			var us := []
			for q in 5:
				var a: Unit = b.spawn_unit(id, 0)
				a.position.x = 540.0 - q * 40.0
				us.append(a)
			var e: Unit = b.spawn_unit("schwert", 1)
			e.max_hp = 1000000.0
			e.hp = e.max_hp
			var n := 0
			var who := {}
			for k in 60 * 34:
				e.position.x = 820.0
				e.attack_t = 9.0
				b.ai.budget = 0.0
				b.ai.fire_t = 9.0
				for a: Unit in us:
					a.hp = a.max_hp
				b.step(1.0 / 60.0)
				if k >= 60 * 14:
					for a: Unit in us:
						if is_equal_approx(a.attack_t, float(a.d["interval"])):
							n += 1
							who[a] = true
			got.append([n, who.size()])
			b.free()
		print("Messung Gruppe %s, fünf Mann [Angriffe in 20 s, wie viele kämpfen]: alt %s, neu %s" % [id, got[0], got[1]])
		ok(got[0][1] == got[1][1] and absf(got[0][0] - got[1][0]) <= maxf(5.0, got[0][0] * 0.06), "Gruppe %s kämpft gleich: %s / %s" % [id, got[0], got[1]])
