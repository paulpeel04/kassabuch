class_name Masonry
extends RefCounted
## Mauerwerk, Dächer und Holz mit gemalter Struktur. Nur für einmal gezeichnete Flächen.

## Gemauerter Körper; oben `tw`, unten `bw` breit, Mitte bei cx. `drum` schattiert als Rundturm.
static func wall(ci: CanvasItem, cx: float, top: float, bottom: float, tw: float, bw: float, col: Color, sd: int, drum := false) -> void:
	var g := RandomNumberGenerator.new()
	g.seed = sd
	var h := bottom - top
	ci.draw_colored_polygon(PackedVector2Array([Vector2(cx - tw * 0.5 + 7, top + 4), Vector2(cx + tw * 0.5 + 8, top + 4), Vector2(cx + bw * 0.5 + 9, bottom), Vector2(cx - bw * 0.5, bottom)]), Color(0, 0, 0, 0.35))
	Paper.poly(ci, PackedVector2Array([Vector2(cx - tw * 0.5, top), Vector2(cx + tw * 0.5, top), Vector2(cx + bw * 0.5, bottom), Vector2(cx - bw * 0.5, bottom)]), col.darkened(0.55))
	var y := top
	var row := 0
	while y < bottom - 1.0:
		var rh := minf(g.randf_range(7.5, 10.0), bottom - y)
		var half := lerpf(tw, bw, (y - top) / h) * 0.5
		var x := -half
		if row % 2 == 1:
			x -= 7.0
		while x < half:
			var w := g.randf_range(10, 20)
			var a := maxf(x, -half)
			var b := minf(x + w, half)
			if b - a > 1.5:
				var q := ((a + b) * 0.5 / half + 1.0) * 0.5
				# Licht von links oben
				var light := (0.16 - 0.85 * pow(absf(q - 0.3), 1.35)) if drum else (0.05 - 0.22 * q)
				light += g.randf_range(-0.07, 0.07) - 0.16 * (y - top) / h
				var c := col.lightened(light) if light > 0.0 else col.darkened(-light)
				c = c.lerp(Color("#5f6b45"), g.randf_range(0.0, 0.42) * smoothstep(0.45, 1.0, (y - top) / h))
				ci.draw_rect(Rect2(cx + a + 0.6, y + 0.6, b - a - 1.2, rh - 1.2), c)
				ci.draw_line(Vector2(cx + a + 1, y + 1), Vector2(cx + b - 1, y + 1), Color(1, 0.95, 0.82, 0.13), 1.0)
			x += w
		y += rh
		row += 1

static func battlements(ci: CanvasItem, cx: float, top: float, w: float, col: Color, sd: int, corbels := true) -> void:
	if corbels:
		var n := int(w / 9.0)
		for i in n:
			ci.draw_rect(Rect2(cx - w * 0.5 + (i + 0.25) * w / n, top + 10, w / n * 0.5, 8), col.darkened(0.5))
	wall(ci, cx, top, top + 12, w + 8, w + 8, col.lightened(0.05), sd)
	var m := maxi(3, int((w + 8) / 17.0))
	var step := (w + 8) / (m - 0.42)
	for i in m:
		var x := cx - w * 0.5 - 4 + i * step
		ci.draw_rect(Rect2(x, top - 11, step * 0.58, 12), col.darkened(0.12 + 0.05 * (i % 3)))
		ci.draw_rect(Rect2(x - 1, top - 13, step * 0.58 + 2, 3), col.lightened(0.18))
		ci.draw_rect(Rect2(x + step * 0.46, top - 10, step * 0.12, 11), Color(0, 0, 0, 0.3))

static func slit(ci: CanvasItem, x: float, y: float, lit: Color) -> void:
	ci.draw_rect(Rect2(x - 3.5, y - 10, 7, 22), Color(0, 0, 0, 0.4))
	ci.draw_rect(Rect2(x - 1.6, y - 9, 3.2, 20), lit)
	ci.draw_rect(Rect2(x - 4.5, y - 2.5, 9, 3), lit)

static func arch(ci: CanvasItem, x: float, bottom: float, w: float, h: float, inside: Color, stone: Color) -> void:
	for k in 2:
		var gw := w * 0.5 + (5.0 if k == 0 else 0.0)
		var pts := PackedVector2Array([Vector2(x - gw, bottom), Vector2(x - gw, bottom - h + gw * 0.9), Vector2(x - gw * 0.62, bottom - h + gw * 0.2), Vector2(x, bottom - h - (6.0 if k == 0 else 0.0)), Vector2(x + gw * 0.62, bottom - h + gw * 0.2), Vector2(x + gw, bottom - h + gw * 0.9), Vector2(x + gw, bottom)])
		Paper.poly(ci, pts, stone.lightened(0.12) if k == 0 else inside)

## Schindeldach als Dreieck oder Trapez.
static func roof(ci: CanvasItem, l: Vector2, r: Vector2, tl: Vector2, tr: Vector2, col: Color, sd: int) -> void:
	var g := RandomNumberGenerator.new()
	g.seed = sd
	Paper.poly(ci, PackedVector2Array([l, tl, tr + Vector2(0.1, 0), r]), col.darkened(0.45))
	var rows := int((l.y - minf(tl.y, tr.y)) / 6.0)
	for i in rows:
		var q := float(i) / rows
		var a := l.lerp(tl, q)
		var b := r.lerp(tr, q)
		var n := maxi(1, int((b.x - a.x) / 7.0))
		for k in n:
			var s := a.lerp(b, float(k) / n)
			var w := (b.x - a.x) / n
			var side := absf((k + 0.5) / n - 0.3)
			ci.draw_rect(Rect2(s.x + 0.5, s.y - 6.5, w - 0.8, 6.0), col.darkened(clampf(side * 0.6 + g.randf_range(-0.05, 0.12), 0, 0.7)))
	ci.draw_line(l, tl, col.lightened(0.25), 1.6, true)

static func beam(ci: CanvasItem, a: Vector2, b: Vector2, w: float, col: Color) -> void:
	Paper.poly(ci, Paper.limb(a, b, w, w), col.darkened(0.35))
	Paper.poly(ci, Paper.limb(a, b, w * 0.62, w * 0.62), col)
	ci.draw_line(a.lerp(b, 0.05), b.lerp(a, 0.05), col.darkened(0.3), 1.0, true)
