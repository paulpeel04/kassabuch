class_name Paper
extends RefCounted
static var _glow: GradientTexture2D
## Zeichenhilfen für den Papierschnitt-Stil: Schatten, Verlauf, geglättete Kante.

static func smooth(ci: CanvasItem, pts: PackedVector2Array, col: Color, w := 1.0) -> void:
	var c := pts.duplicate()
	c.append(pts[0])
	ci.draw_polyline(c, col, w, true)

static func poly(ci: CanvasItem, pts: PackedVector2Array, col: Color, shadow := 0.0) -> void:
	if shadow > 0.0:
		var sh := PackedVector2Array()
		for p in pts:
			sh.append(p + Vector2(shadow * 0.6, shadow))
		ci.draw_colored_polygon(sh, Color(0.03, 0.06, 0.09, 0.25))
	ci.draw_colored_polygon(pts, col)
	smooth(ci, pts, col)

## Senkrechter Verlauf, oben hell, unten dunkel.
static func grad(ci: CanvasItem, pts: PackedVector2Array, top: Color, bottom: Color, shadow := 0.0) -> void:
	var lo := INF
	var hi := -INF
	for p in pts:
		lo = minf(lo, p.y)
		hi = maxf(hi, p.y)
	if shadow > 0.0:
		var sh := PackedVector2Array()
		for p in pts:
			sh.append(p + Vector2(shadow, shadow * 0.8))
		ci.draw_colored_polygon(sh, Color(0.03, 0.06, 0.09, 0.28))
	var cols := PackedColorArray()
	for p in pts:
		cols.append(top.lerp(bottom, (p.y - lo) / maxf(hi - lo, 0.01)))
	ci.draw_polygon(pts, cols)
	smooth(ci, pts, top.lerp(bottom, 0.4))

static func box(x: float, y: float, w: float, h: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(x, y), Vector2(x + w, y), Vector2(x + w, y + h), Vector2(x, y + h)])

static func oval(c: Vector2, rx: float, ry: float, n := 20, from := 0.0, to := TAU) -> PackedVector2Array:
	var out := PackedVector2Array()
	var steps := n if to - from > 6.2 else n + 1
	for i in steps:
		var a := from + (to - from) * i / n
		out.append(c + Vector2(cos(a) * rx, sin(a) * ry))
	return out

## Zwischen zwei Punkten verjüngter Streifen (Gliedmaßen, Balken).
static func limb(a: Vector2, b: Vector2, wa: float, wb: float) -> PackedVector2Array:
	var n := (b - a).normalized().orthogonal()
	return PackedVector2Array([a + n * wa, b + n * wb, b - n * wb, a - n * wa])

static func turn(pts: Array, at: Vector2, angle: float) -> PackedVector2Array:
	return Transform2D(angle, at) * PackedVector2Array(pts)

static func glow(ci: CanvasItem, at: Vector2, r: float, col: Color) -> void:
	if _glow == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.25, 0.55, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 0.85), Color(1, 1, 1, 0.45), Color(1, 1, 1, 0.13), Color(1, 1, 1, 0)])
		_glow = GradientTexture2D.new()
		_glow.gradient = g
		_glow.fill = GradientTexture2D.FILL_RADIAL
		_glow.fill_from = Vector2(0.5, 0.5)
		_glow.fill_to = Vector2(1.0, 0.5)
		_glow.width = 128
		_glow.height = 128
	ci.draw_texture_rect(_glow, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, col)
