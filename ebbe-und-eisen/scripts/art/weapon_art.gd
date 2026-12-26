class_name WeaponArt
extends RefCounted
## Geschosse im Flug und Symbole für die Karten.

const IRON := Color("#a9b0b4")
const WOOD := Color("#7d5735")

static func _shaft(ci: CanvasItem, l: float, w: float, tip: Color) -> void:
	Paper.poly(ci, Paper.box(-l, -w * 0.5, l * 1.6, w), WOOD.lightened(0.25))
	Paper.poly(ci, PackedVector2Array([Vector2(l * 0.55, -w * 1.6), Vector2(l, 0), Vector2(l * 0.55, w * 1.6)]), tip)
	Paper.poly(ci, PackedVector2Array([Vector2(-l, -w * 1.8), Vector2(-l * 0.6, 0), Vector2(-l, w * 1.8), Vector2(-l * 1.15, 0)]), Color("#f0e4c8"))

static func draw_projectile(ci: CanvasItem, id: String, spin: float) -> void:
	match id:
		"bolzen": _shaft(ci, 15, 2.6, IRON)
		"faecher": _shaft(ci, 10, 1.8, Color("#c9a24a"))
		"_pfeil": _shaft(ci, 9, 1.6, IRON)
		"harpune":
			_shaft(ci, 23, 3.4, IRON.lightened(0.2))
			ci.draw_polyline(PackedVector2Array([Vector2(8, -7), Vector2(15, 0), Vector2(8, 7)]), IRON, 2.0, true)
		"glutampel":
			Paper.glow(ci, Vector2.ZERO, 26, Color("#ff9a3d"))
			Paper.poly(ci, Paper.turn([Vector2(-6, -8), Vector2(6, -8), Vector2(8, 4), Vector2(0, 10), Vector2(-8, 4)], Vector2.ZERO, spin), Color("#b5482f"))
			ci.draw_circle(Vector2.ZERO, 4.5, Color("#ffe08a"))
		"fangnetz":
			for i in 4:
				var v := Vector2.from_angle(spin + i * PI / 4.0) * 13.0
				ci.draw_line(-v, v, Color("#efe3c4"), 1.6, true)
			for r: float in [6.0, 12.0]:
				ci.draw_arc(Vector2.ZERO, r, 0, TAU, 10, Color("#efe3c4"), 1.6, true)
		"muehlstein":
			Paper.grad(ci, Paper.oval(Vector2.ZERO, 14, 14, 22), Color("#d8cdb7"), Color("#8b8274"), 1.0)
			for i in 4:
				var v := Vector2.from_angle(spin + i * PI / 4.0) * 11.0
				ci.draw_line(-v, v, Color("#776e61"), 1.5, true)
			ci.draw_circle(Vector2.ZERO, 3.6, Color("#4b453d"))
		"donnerfass":
			Paper.poly(ci, Paper.turn([Vector2(-8, -12), Vector2(8, -12), Vector2(11, 0), Vector2(8, 12), Vector2(-8, 12), Vector2(-11, 0)], Vector2.ZERO, spin), WOOD.darkened(0.1))
			for y: float in [-6.0, 6.0]:
				ci.draw_polyline(Paper.turn([Vector2(-10, y), Vector2(10, y)], Vector2.ZERO, spin), Color("#3a3432"), 2.4, true)
			var f := Vector2.from_angle(spin - 1.57) * 17.0
			Paper.glow(ci, f, 12, Color("#ffc45a"))
			ci.draw_circle(f, 2.6, Color("#fff3c4"))
		"_brocken":
			Paper.grad(ci, Paper.turn([Vector2(-8, -3), Vector2(-2, -9), Vector2(7, -6), Vector2(9, 3), Vector2(1, 9), Vector2(-7, 6)], Vector2.ZERO, spin), Color("#c9c0ae"), Color("#7b7468"))
		"_tonbombe":
			Paper.poly(ci, Paper.oval(Vector2.ZERO, 7, 8, 14), Color("#a8553a"))

static func icon(ci: CanvasItem, id: String, at: Vector2, k := 1.0) -> void:
	match id:
		"sturmglocke":
			ci.draw_set_transform(at, 0.0, Vector2(k, k))
			Paper.grad(ci, PackedVector2Array([Vector2(-5, -14), Vector2(5, -14), Vector2(9, 4), Vector2(14, 10), Vector2(-14, 10), Vector2(-9, 4)]), Color("#ffd98a"), Color("#c08530"))
			ci.draw_circle(Vector2(0, 13), 4, Color("#8d5e22"))
		"maurer":
			ci.draw_set_transform(at, -0.6, Vector2(k, k))
			Paper.poly(ci, Paper.box(-2, -6, 4, 24), WOOD)
			Paper.grad(ci, Paper.box(-12, -14, 24, 10), IRON.lightened(0.2), IRON.darkened(0.3))
		"faecher":
			for i in 3:
				ci.draw_set_transform(at, -0.6 + (i - 1) * 0.35, Vector2(k, k) * 1.3)
				_shaft(ci, 10, 1.8, Color("#c9a24a"))
		"bolzen", "harpune":
			ci.draw_set_transform(at, -0.6, Vector2(k, k) * (1.2 if id == "bolzen" else 0.95))
			draw_projectile(ci, id, 0.0)
		"fangnetz":
			ci.draw_set_transform(at, 0.0, Vector2(k, k))
			ci.draw_circle(Vector2.ZERO, 16.0, Color("#4a3726"))
			draw_projectile(ci, id, 0.3)
		_:
			ci.draw_set_transform(at, 0.0, Vector2(k, k))
			draw_projectile(ci, id, 0.3)
	ci.draw_set_transform(Vector2.ZERO)
