class_name Backdrop
extends Node2D
## Landschaft in Papierschichten. Wird nur einmal gezeichnet, Wolken und Teilchen laufen getrennt.

const L := -520.0
const R := 1800.0
var env: Dictionary
var _clouds: Clouds

func setup(id: String) -> void:
	env = GameData.environments[id]
	_clouds = Clouds.new()
	_clouds.env = env
	add_child(_clouds)
	var hills := Hills.new()
	hills.b = self
	add_child(hills)
	add_child(_haze())
	var motes := Motes.new()
	motes.kind = env["particles"]
	add_child(motes)

## Korn und dunkle Ränder wie auf einem alten Tafelbild.
func _haze() -> ColorRect:
	var r := ColorRect.new()
	r.position = Vector2(L, -900)
	r.size = Vector2(R - L, 1800)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nfloat h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\nvoid fragment(){float g=h(floor(FRAGCOORD.xy/1.5));float v=smoothstep(0.32,0.8,length(SCREEN_UV-0.5));COLOR=vec4(vec3(0.05,0.03,0.02)+g*0.12,v*0.6+g*0.06);}"
	var m := ShaderMaterial.new()
	m.shader = sh
	r.material = m
	return r


func c(k: String) -> Color:
	return moody(Color(String(env[k])))

## Gedämpfte, erdige Töne statt leuchtender Flächen.
static func moody(col: Color) -> Color:
	var g := col.get_luminance()
	return col.lerp(Color(g * 1.02, g * 0.97, g * 0.88), 0.42).darkened(0.2)

func _draw() -> void:
	var s: Array = env["sky"]
	var ys := [-460.0, 230.0, 560.0]
	draw_rect(Rect2(L, -900, R - L, 460), moody(Color(String(s[0]))).darkened(0.25))
	for i in 2:
		var a := moody(Color(String(s[i]))).darkened(0.25 if i == 0 else 0.0)
		var b := moody(Color(String(s[i + 1])))
		draw_polygon(PackedVector2Array([Vector2(L, ys[i]), Vector2(R, ys[i]), Vector2(R, ys[i + 1]), Vector2(L, ys[i + 1])]), PackedColorArray([a, a, b, b]))
	draw_rect(Rect2(L, 560, R - L, 300), moody(Color(String(s[2]))))
	var o: Dictionary = env["orb"]
	var at := Vector2(o["x"], o["y"])
	var col := Color(String(o["color"]))
	Paper.glow(self, at, float(o["r"]) * 4.2, Color(col, 0.45))
	Paper.glow(self, at, float(o["r"]) * 1.9, Color(col, 0.8))
	Paper.poly(self, Paper.oval(at, o["r"], o["r"], 48), col)


class Hills extends Node2D:
	var b: Backdrop

	func _draw() -> void:
		var g := RandomNumberGenerator.new()
		g.seed = hash(b.env["name"])
		var kind: String = b.env["kind"]
		var base := [430.0, 478.0, 520.0]
		for i in 3:
			var col := b.c(["far", "mid", "near"][i])
			_ridge(g, kind, i, base[i], col)
			var mist := b.c("cloud")
			draw_polygon(PackedVector2Array([Vector2(L, base[i] + 6), Vector2(R, base[i] + 6), Vector2(R, base[i] + 70), Vector2(L, base[i] + 70)]), PackedColorArray([Color(mist, 0.0), Color(mist, 0.0), Color(mist, 0.34 - i * 0.08), Color(mist, 0.34 - i * 0.08)]))
		_ground(g)

	func _ridge(g: RandomNumberGenerator, kind: String, i: int, base: float, col: Color) -> void:
		var pts := PackedVector2Array([Vector2(L, 760)])
		var x := L
		var amp: float = {"watt": 16.0, "salz": 12.0, "fjord": 150.0, "basalt": 80.0, "herbst": 46.0, "eis": 95.0}[kind] * (1.0 - i * 0.24)
		match kind:
			"basalt":
				while x < R:
					var w := g.randf_range(16, 32)
					var h := base - amp * (0.4 + 0.6 * absf(sin(x * 0.006 + i))) * g.randf_range(0.7, 1.15)
					pts.append_array([Vector2(x, h + 5), Vector2(x + w * 0.5, h), Vector2(x + w, h + 5)])
					x += w
			"fjord", "eis":
				while x < R:
					var w := g.randf_range(70, 150)
					pts.append_array([Vector2(x, base - g.randf_range(0, amp * 0.25)), Vector2(x + w * g.randf_range(0.35, 0.6), base - amp * g.randf_range(0.5, 1.1))])
					x += w
			_:
				while x < R:
					pts.append(Vector2(x, base - amp * (sin(x * 0.007 + i * 2.0) + 0.5 * sin(x * 0.017 + i))))
					x += 24
		pts.append_array([Vector2(R, base), Vector2(R, 760)])
		Paper.grad(self, pts, col.lightened(0.1), col.darkened(0.08), 5.0)
		_props(g, kind, i, base, amp, col)

	func _props(g: RandomNumberGenerator, kind: String, i: int, base: float, amp: float, col: Color) -> void:
		for n in 13 + i * 5:
			var x := g.randf_range(L, R)
			var k := 0.6 + i * 0.35
			var y := base + 6.0
			var tone := col.darkened(g.randf_range(0.08, 0.25))
			match kind:
				"watt":
					if n % 4 == 0:
						Paper.poly(self, PackedVector2Array([Vector2(x - 20 * k, y - 34 * k), Vector2(x, y - 56 * k), Vector2(x + 20 * k, y - 34 * k), Vector2(x + 15 * k, y - 34 * k), Vector2(x + 15 * k, y - 16 * k), Vector2(x - 15 * k, y - 16 * k), Vector2(x - 15 * k, y - 34 * k)]), tone)
						for s: float in [-10.0, 10.0]:
							draw_line(Vector2(x + s * k, y - 17 * k), Vector2(x + s * k, y + 14), tone, 3 * k, true)
					else:
						for s in 5:
							draw_line(Vector2(x + s * 4, y + 6), Vector2(x + s * 5 + 5, y - g.randf_range(10, 26) * k), tone, 1.6, true)
				"salz":
					Paper.grad(self, PackedVector2Array([Vector2(x - 24 * k, y), Vector2(x - 5 * k, y - 30 * k), Vector2(x + 5 * k, y - 30 * k), Vector2(x + 24 * k, y)]), Color("#ffffff"), Color("#e3dccb"))
				"fjord":
					for s in 3:
						var w := (15.0 - s * 4.0) * k
						Paper.poly(self, PackedVector2Array([Vector2(x - w, y + 8 - s * 13 * k), Vector2(x, y - 14 * k - s * 13 * k), Vector2(x + w, y + 8 - s * 13 * k)]), tone)
				"herbst":
					y = base - amp * (sin(x * 0.007 + i * 2.0) + 0.5 * sin(x * 0.017 + i))
					draw_line(Vector2(x, y + 4), Vector2(x, y - 18 * k), tone.darkened(0.3), 3.0 * k, true)
					Paper.grad(self, Paper.oval(Vector2(x, y - 28 * k), 14 * k, 17 * k, 14), Color("#e8964a").lerp(col, 0.35), Color("#b5482f").lerp(col, 0.35))
				"eis":
					if n % 2 == 0:
						Paper.poly(self, PackedVector2Array([Vector2(x - 22 * k, y + 10), Vector2(x - 8 * k, y - 20 * k), Vector2(x + 6 * k, y - 10 * k), Vector2(x + 20 * k, y + 10)]), col.lightened(0.35))

	func _ground(g: RandomNumberGenerator) -> void:
		var sea := b.c("sea")
		draw_polygon(PackedVector2Array([Vector2(L, 548), Vector2(R, 548), Vector2(R, 1000), Vector2(L, 1000)]), PackedColorArray([sea.lightened(0.18), sea.lightened(0.18), sea.darkened(0.5), sea.darkened(0.5)]))
		var ground := b.c("ground")
		var rock := b.c("rock")
		# Bohlenbrücke auf eingerammten Eichenpfählen
		var oak := Color("#5d4229").lerp(ground, 0.18)
		for i in 10:
			var x := 284.0 + i * 79.0
			var y := Tide.ground_y(x)
			for k: float in [-1.0, 1.0]:
				Masonry.beam(self, Vector2(x + k * 9, y + 8), Vector2(x + k * 17, 760), 5.0, oak.darkened(0.15 if k > 0 else 0.3))
			Masonry.beam(self, Vector2(x - 13, y + 52), Vector2(x + 13, y + 34), 3.0, oak.darkened(0.25))
		var x2 := 244.0
		while x2 < 1036.0:
			var y := Tide.ground_y(x2 + 5)
			var c := oak.lightened(g.randf_range(-0.0, 0.2)).darkened(g.randf_range(0, 0.18))
			draw_rect(Rect2(x2, y, 10.4, 11 + g.randf_range(0, 4)), c.darkened(0.3))
			draw_rect(Rect2(x2, y, 10.4, 5), c.lightened(0.14))
			draw_line(Vector2(x2, y), Vector2(x2, y + 12), Color(0.08, 0.05, 0.03, 0.8), 1.2)
			x2 += 11.0
		var rail := PackedVector2Array()
		for i in 27:
			var x := 252.0 + i * 29.9
			rail.append(Vector2(x, Tide.ground_y(x) - (17.0 if i % 3 == 0 else 12.0)))
			if i % 3 == 0:
				Masonry.beam(self, Vector2(x, Tide.ground_y(x) + 2), Vector2(x, Tide.ground_y(x) - 20), 2.4, oak.darkened(0.2))
		draw_polyline(rail, Color("#8d7850"), 2.2, true)
		for side: float in [1.0, -1.0]:
			var ox := 0.0 if side > 0 else 1280.0
			var p := PackedVector2Array([Vector2(ox - 560 * side, 1000), Vector2(ox - 560 * side, 512), Vector2(ox - 220 * side, 524), Vector2(ox - 60 * side, 542), Vector2(ox + 5 * side, 548), Vector2(ox + 256 * side, 548), Vector2(ox + 268 * side, 575), Vector2(ox + 250 * side, 625), Vector2(ox + 272 * side, 690), Vector2(ox + 262 * side, 1000)])
			Paper.grad(self, p, rock.lightened(0.16), rock.darkened(0.6), 7.0)
			for i in 90:
				var q := Vector2(ox + g.randf_range(-540, 232) * side, 566 + pow(g.randf(), 0.8) * 190)
				var w := g.randf_range(16, 48)
				var hh := g.randf_range(8, 22)
				var pc := rock.lightened(g.randf_range(0.0, 0.16)).darkened(clampf((q.y - 560) / 330.0, 0, 0.6))
				draw_colored_polygon(PackedVector2Array([q, q + Vector2(w * 0.4, -hh * 0.5), q + Vector2(w, -hh * 0.2), q + Vector2(w * 0.9, hh * 0.6), q + Vector2(w * 0.3, hh * 0.8)]), pc)
				draw_polyline(PackedVector2Array([q, q + Vector2(w * 0.4, -hh * 0.5), q + Vector2(w, -hh * 0.2)]), Color(rock.lightened(0.35), 0.4), 1.4, true)
			for i in 150:
				var x := g.randf_range(-540, 250)
				var gy := lerpf(512, 548, smoothstep(-560, 0, x)) + 3
				draw_line(Vector2(ox + x * side, gy), Vector2(ox + (x + g.randf_range(-4, 4)) * side, gy - g.randf_range(4, 11)), ground.lerp(Color("#56613a"), 0.6).darkened(g.randf_range(0, 0.35)), 1.5, true)
			draw_polyline(PackedVector2Array([Vector2(ox - 560 * side, 512), Vector2(ox - 220 * side, 524), Vector2(ox - 60 * side, 542), Vector2(ox + 5 * side, 548), Vector2(ox + 256 * side, 548)]), ground.lerp(Color("#56613a"), 0.5), 5.0, true)


class Clouds extends Node2D:
	var env: Dictionary
	var t := 0.0
	var list := []

	func _ready() -> void:
		var g := RandomNumberGenerator.new()
		g.seed = 5
		for i in 17:
			var pts := PackedVector2Array()
			var w := g.randf_range(90, 210)
			var bumps := 5
			var tall := g.randf_range(22, 44)
			for k in 41:
				var q := k / 40.0
				pts.append(Vector2(-w + 2.0 * w * q, -0.5 - tall * sin(PI * q) * (0.55 + 0.45 * absf(sin(PI * q * bumps + i)))))
			for k in 20:
				var q := 1.0 - k / 19.0
				pts.append(Vector2((-w + 2.0 * w * q) * 0.98, 1.0 + 6.0 * sin(PI * q)))
			list.append({"p": Vector2(g.randf_range(L, R), g.randf_range(-120, 330)), "v": g.randf_range(3, 11), "pts": pts, "a": g.randf_range(0.25, 0.6)})

	func _process(dt: float) -> void:
		t += dt
		for c: Dictionary in list:
			c["p"].x += c["v"] * dt
			if c["p"].x > R + 200:
				c["p"].x = L - 200
		queue_redraw()

	func _draw() -> void:
		var col := Backdrop.moody(Color(String(env["cloud"])))
		if env["particles"] == "aurora":
			for k in 3:
				var up := PackedVector2Array()
				var cols := PackedColorArray()
				for i in 24:
					var x := L + i * 101.0
					up.append(Vector2(x, 40 + k * 46 + sin(i * 0.6 + t * 0.3 + k) * 42))
					cols.append(Color(["#5cf0b0", "#5ad0e8", "#a78bfa"][k], 0.05 + 0.24 * absf(sin(i * 0.4 + t * 0.22 + k))))
				for i in 23:
					draw_polygon(PackedVector2Array([up[i], up[i + 1], up[i + 1] + Vector2(0, 190), up[i] + Vector2(0, 190)]), PackedColorArray([cols[i], cols[i + 1], Color(cols[i + 1], 0), Color(cols[i], 0)]))
		for c: Dictionary in list:
			for k in 3:
				draw_set_transform(c["p"] + Vector2(k * 16 - 10, k * 9), 0.0, Vector2(1.7 - k * 0.28, 1.5 - k * 0.2))
				draw_colored_polygon(c["pts"], Color(col.darkened(0.42 - k * 0.2), c["a"] * 0.62))
		draw_set_transform(Vector2.ZERO)


class Motes extends Node2D:
	var kind := ""
	var t := 0.0
	var seeds := []

	func _ready() -> void:
		var g := RandomNumberGenerator.new()
		g.seed = 8
		for i in {"gulls": 7, "fireflies": 34, "aurora": 60, "leaves": 26, "snow": 90}[kind]:
			seeds.append([g.randf(), g.randf(), g.randf()])

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _draw() -> void:
		for s: Array in seeds:
			match kind:
				"gulls":
					var p := Vector2(fposmod(s[0] * 2300 + t * (18 + s[2] * 22), 2300.0) + L, 90 + s[1] * 230 + sin(t + s[0] * 9) * 9)
					var f := sin(t * 5 + s[2] * 7) * 5.0
					draw_polyline(PackedVector2Array([p + Vector2(-11, -f), p + Vector2(-4, -3), p, p + Vector2(4, -3), p + Vector2(11, -f)]), Color(1, 1, 1, 0.8), 1.8, true)
				"fireflies":
					var p := Vector2(L + s[0] * 2300 + sin(t * 0.6 + s[1] * 9) * 30, 400 + s[1] * 150 + cos(t * 0.8 + s[0] * 9) * 14)
					draw_circle(p, 2.2, Color(1, 0.95, 0.55, 0.15 + 0.75 * absf(sin(t * 1.3 + s[2] * 20))))
				"aurora":
					draw_circle(Vector2(L + s[0] * 2300, -200 + s[1] * 560), 0.8 + s[2] * 1.1, Color(1, 1, 1, 0.3 + 0.5 * absf(sin(t + s[2] * 30))))
				"leaves":
					var p := Vector2(L + fposmod(s[0] * 2300 + t * (40 + 40 * s[2]), 2300.0), fposmod(s[1] * 700 + t * 26, 700.0) - 80)
					var a: float = t * 2.0 + s[2] * 9
					draw_colored_polygon(Paper.turn([Vector2(-6, 0), Vector2(0, -2.8), Vector2(6, 0), Vector2(0, 2.8)], p, a), Color("#e58a3c", 0.85))
				"snow":
					draw_circle(Vector2(L + fposmod(s[0] * 2300 + sin(t + s[1] * 9) * 22 + t * 14, 2300.0), fposmod(s[1] * 900 + t * (30 + 40 * s[2]), 900.0) - 200), 1.2 + s[2] * 2.0, Color(1, 1, 1, 0.75))
