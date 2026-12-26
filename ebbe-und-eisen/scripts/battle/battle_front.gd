class_name BattleFront
extends Node2D
## Alles vor den Truppen: Wasser, Feuerschein, Zielvorschau, Nebelbank.

var battle: BattleManager

func _draw() -> void:
	var b := battle
	var env: Dictionary = GameData.environments[b.level["env"]]
	var sea := Backdrop.moody(Color(String(env["sea"])))
	var foam := Backdrop.moody(Color(String(env["foam"]))).lightened(0.2)
	for f: Dictionary in b.fires:
		Paper.glow(self, Vector2(f["x"], Tide.ground_y(f["x"])), f["r"] * 1.4, Color(1.0, 0.55, 0.2, 0.7))
	if b.hd:
		if b.aiming and b.pull.length() > 22.0:
			_aim()
		return
	var pts := PackedVector2Array()
	var y := b.tide.water_y
	var x := 262.0
	while x <= 1020.0:
		pts.append(Vector2(x, y + sin(x * 0.045 + b.elapsed * 2.0) * 2.4 + sin(x * 0.021 - b.elapsed * 1.3) * 2.0))
		x += 14.0
	var body := pts.duplicate()
	body.append_array([Vector2(1026, 1000), Vector2(256, 1000)])
	var cols := PackedColorArray()
	for p in body:
		cols.append(Color(sea.lightened(0.15), 0.62) if p.y < 700 else Color(sea.darkened(0.55), 0.96))
	draw_polygon(body, cols)
	draw_polyline(pts, Color(foam, 0.9), 2.6, true)
	for k in 3:
		var line := PackedVector2Array()
		for p in pts:
			line.append(p + Vector2(0, 14 + k * 17 + sin(p.x * 0.03 + b.elapsed * (1.2 + k * 0.3) + k) * 3.0))
		draw_polyline(line, Color(foam, 0.2 - k * 0.05), 1.8, true)
	if b.forts.size() == 1:
		for i in 16:
			draw_circle(Vector2(1120 + (i % 4) * 90 + sin(b.elapsed * 0.4 + i) * 22, 250 + i * 21), 95, Color(0.86, 0.9, 0.92, 0.17))
	if b.aiming and b.pull.length() > 22.0:
		_aim()

func _aim() -> void:
	var b := battle
	var share := clampf(b.pull.length() / Ballistics.MAX_PULL, 0, 1)
	var at: Vector2 = b.forts[0].launcher_pos()
	draw_arc(at, 40, -PI * 0.5, -PI * 0.5 + TAU * share, 40, (Color("#d9b46a", 0.85) if b.hd else Color("#ffd15c")) if share < 0.98 else Color("#ff7a59"), 3.0 if b.hd else 5.0, true)
	if SaveManager.data["settings"].get("aim", "ziehen") == "freihand":
		return
	var v := Ballistics.pull_to_velocity(b.pull)
	var p := at
	var time := 1.15 * (1.0 + ProgressionManager.fortress_bonus("fernrohr"))
	var n := int(time / 0.055)
	for i in n:
		var r := Ballistics.advance(p, v, b.wind, 0.055)
		p = r[0]
		v = r[1]
		if p.y > Tide.ground_y(p.x):
			break
		draw_circle(p, 4.2 - 2.4 * i / n, Color(1, 0.96, 0.8, 0.95 - 0.7 * i / n))
