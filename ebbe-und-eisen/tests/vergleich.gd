extends Node
## Direkter Regelvergleich: spielt feste Gefechte und schreibt den ganzen Spielstand jedes Rechenschritts mit.
## godot --headless --path . res://tests/vergleich.tscn -- <ausgabe> <alt|neu> <teil 0-2>
## Läuft unverändert auch in der ursprünglichen Fassung (Commit f14dc7d). tools/regelvergleich.sh vergleicht die Ausgaben.
const TYPES := ["katapult", "bogen", "reiter", "axt", "schwert"]
var hd := false
var out: FileAccess

func _ready() -> void:
	var arg := OS.get_cmdline_user_args()
	out = FileAccess.open(arg[0], FileAccess.WRITE)
	hd = arg[1] == "neu"
	SaveManager.path = "user://vergleich_%s_%s.json" % [arg[1], arg[2]]
	SaveManager.data = SaveManager.defaults()
	if hd:
		for k: String in GameData.environments:
			if GameData.environments[k] is Dictionary:
				GameData.environments[k]["hd"] = true
		# Regeln hängen nicht davon ab, ob schon alle Bilder gepackt sind
		var art: Script = load("res://scripts/art/hd_art.gd")
		art._load()
		for id: String in TYPES:
			if not art._frames.has(id + "_0_0"): art._frames[id + "_0_0"] = []
	match int(arg[2]):
		0: groups()
		1: blasts()
		2: battles()
	out.close()
	get_tree().quit()

func start(level: String) -> BattleManager:
	GameManager.battle_config = {"mode": "feldzug", "level": level, "difficulty": "rau"}
	var b: BattleManager = load("res://scenes/battle/battle.tscn").instantiate()
	b.manual = true
	add_child(b)
	b.rng.seed = 4711
	return b

## Ganzer Spielstand als Text, ohne gerundete Werte
func state(b: BattleManager) -> String:
	var s := PackedStringArray([str(b.elapsed), str(b.economy.taler), str(b.wind), str(b.tide.water_y), str(b.over), str(b.rng.state)])
	for f: Fortress in b.forts: s.append(str(f.hp))
	for u: Unit in b.units: s.append("%s%d %s %s %s %s %s %s" % [u.id, u.team, u.position.x, u.position.y, u.hp, u.attack_t, u.moving, u.dead])
	for p: Projectile in b.projectiles: s.append("%s%d %s %s %s" % [p.id, p.team, p.position, p.vel, p.done])
	return "|".join(s)

func run(b: BattleManager, n: String, seconds: float, silent: bool, script: Callable) -> Dictionary:
	# Ohne aktive neue Darstellung wäre der Vergleich wertlos
	if hd and (not b.get("hd") or b.units.any(func(u: Unit) -> bool: return u.get("view") == null)):
		out.store_line("UNGUELTIG " + n)
	var first := -1.0
	var strikes := 0
	var who := {}
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	for k in int(seconds * 60):
		if silent:
			b.ai.budget = 0.0
			b.ai.fire_t = 99.0
		script.call(b, k)
		b.step(1.0 / 60.0)
		for u: Unit in b.units:
			if u.team == 0 and not u.dead and is_equal_approx(u.attack_t, float(u.d["interval"])):
				strikes += 1
				who[u.get_instance_id()] = true
				if first < 0.0: first = (k + 1) / 60.0
		ctx.update(state(b).to_utf8_buffer())
	var dead := [0, 0]
	for u: Unit in b.units:
		if u.dead: dead[u.team] += 1
	return {"n": n, "erster": first, "angriffe": strikes, "kaempfer": who.size(), "burg": b.forts[1].hp if b.forts.size() > 1 else 0.0, "hash": ctx.finish().hex_encode()}

func write(r: Dictionary) -> void:
	out.store_line(JSON.stringify(r))

## Jede Truppe in fünf Gruppengrößen: gegen Truppen und gegen die Burg
func groups() -> void:
	for id: String in TYPES:
		for n: int in [1, 2, 3, 5, 8]:
			for foe: String in ["schwert", "bogen", ""]:
				var b := start("l01")
				for q in n: b.spawn_unit(id, 0).position.x = (500.0 if foe != "" else 700.0) - q * 24.0
				if foe != "":
					for q in 4: b.spawn_unit(foe, 1).position.x = 800.0 + q * 30.0
				var sum := [0.0, 0.0]
				var r := run(b, "%s x%d gegen %s" % [id, n, foe if foe != "" else "Burg"], 25.0, true, func(_b: BattleManager, _k: int) -> void: pass)
				for u: Unit in b.units:
					if not u.dead: sum[u.team] += u.hp
				r["leben"] = sum
				write(r)
				b.free()

## Explosionen und Geschosse in dichte Gruppen: Wer wird getroffen, wie viel Schaden?
func blasts() -> void:
	for id: String in TYPES:
		for n: int in [1, 2, 3, 5, 8]:
			for w: String in ["donnerfass", "glutampel", "muehlstein", "faecher", "harpune", "fangnetz", "bolzen"]:
				var b := start("l01")
				for q in n:
					var u := b.spawn_unit(id, 1)
					u.position.x = 760.0 + q * 16.0
				var tank := b.spawn_unit("axt", 0)
				tank.position.x = 640.0
				tank.max_hp = 100000.0
				tank.hp = tank.max_hp
				var hit := {}
				var old := {}
				for u: Unit in b.units: old[u] = u.hp
				var r := run(b, "%s auf %s x%d" % [w, id, n], 9.0, true, func(bb: BattleManager, k: int) -> void:
					if k == 240:
						var goal := 700.0
						for u: Unit in bb.units:
							if u.team == 1 and not u.dead:
								goal = u.position.x
								break
						bb.launch(0, w, Ballistics.aim(bb.forts[0].launcher_pos(), Vector2(goal, 530), bb.wind))
					for u: Unit in bb.units:
						if u.team == 1 and u.hp < old.get(u, u.hp): hit[u] = true)
				var lost := 0.0
				for u: Unit in b.units:
					if u.team == 1 and is_instance_valid(u): lost += u.max_hp - maxf(0.0, u.hp)
				r["getroffen"] = hit.size()
				r["schaden"] = lost
				write(r)
				b.free()

## Ganze Gefechte mit Computergegner, Flut, Wind und allen Waffen
func battles() -> void:
	for level: String in ["l04", "l05", "l07", "l08", "l10"]:
		var b := start(level)
		var r := run(b, "Gefecht " + level, 150.0, false, func(bb: BattleManager, k: int) -> void:
			if bb.over: return
			if k % 200 == 100: bb.spawn_unit(TYPES[(k / 200) % 5], 0)
			if k % 150 == 60: bb.launch(0, ["bolzen", "faecher", "harpune", "glutampel", "fangnetz", "muehlstein", "donnerfass"][(k / 150) % 7], Ballistics.aim(bb.forts[0].launcher_pos(), Vector2(620.0 + (k * 7) % 520, 520), bb.wind)))
		r["ende"] = state(b).sha256_text()
		write(r)
		b.free()
