class_name HdArt
extends RefCounted
## Gerenderte Grafiken (assets/hd). Jedes Element ist eine eigene Datei und einzeln austauschbar.
## Erzeugt werden sie mit den Skripten in tools/blender.

const DIR := "res://assets/hd/"
const TEAM := ["blau", "rot"]
const COAT := [Color("#2f4f8f"), Color("#8f2a20")]
## Trefferflächen passend zu den gerenderten Burgen (x zeigt zum Gegner).
const ZONES := [
	[Rect2(-164, -200, 108, 200), Rect2(-156, -300, 44, 100), Rect2(-54, -150, 112, 150), Rect2(54, -170, 66, 170)],
	[Rect2(-192, -270, 50, 270), Rect2(-140, -230, 116, 230), Rect2(-150, -80, 206, 80), Rect2(54, -170, 66, 170)],
]
## Reihenfolge der Truppenknöpfe: Belagerungsgerät, Fernkampf, Nahkampf
const UNITS := ["katapult", "bogen", "reiter", "axt", "schwert"]
static var _cache := {}
static var _add: CanvasItemMaterial

static func tex(n: String) -> Texture2D:
	if not _cache.has(n):
		_cache[n] = load(DIR + n + ".png")
	return _cache[n]

static func additive() -> CanvasItemMaterial:
	if _add == null:
		_add = CanvasItemMaterial.new()
		_add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return _add

## Bild so zeichnen, dass Punkt `origin` (Bildpunkte) auf `at` liegt.
static func put(ci: CanvasItem, n: String, at: Vector2, origin: Vector2, k: float, rot := 0.0, col := Color.WHITE) -> void:
	var t := tex(n)
	ci.draw_set_transform(at, rot, Vector2(k, k))
	ci.draw_texture(t, -origin, col)
	ci.draw_set_transform(Vector2.ZERO)

static func puff(ci: CanvasItem, at: Vector2, r: float, rot: float, col: Color) -> void:
	ci.draw_set_transform(at, rot)
	ci.draw_texture_rect(tex("rauch"), Rect2(-r, -r, r * 2, r * 2), false, col)
	ci.draw_set_transform(Vector2.ZERO)

# --- Burg ------------------------------------------------------------------

static func state(f: Fortress) -> int:
	var s := f.hp / f.max_hp
	return 2 if f.fallen or s <= 0.34 else (1 if s <= 0.68 else 0)

static func draw_body(ci: CanvasItem, f: Fortress) -> void:
	var at := Fortress.LAUNCHER
	put(ci, "balliste_fuss", at + Vector2(0, 1), Vector2(120, 48), 0.19)
	# Kamera der Burgbilder: x -24..16, z -4..34 bei 25 Bildpunkten je Einheit
	put(ci, "burg_%s_%d" % [TEAM[f.team], state(f)], Vector2.ZERO, Vector2(24 * 25, 34 * 25), 0.4)

static func draw_live(ci: CanvasItem, f: Fortress) -> void:
	var st := state(f)
	var poles: Array = [[Vector2(-134, -304), Vector2(-134, -304), Vector2(66, -150)], [Vector2(-166, -278), Vector2(-82, -244), Vector2(108, -160)]][f.team]
	flag(ci, poles[st], f.time, COAT[f.team], 1.0)
	var at := Fortress.LAUNCHER
	var a := f.aim_angle + (sin(f.time * 30.0) * 0.06 if f.jam_time > 0.0 else 0.0)
	var o := at - Vector2.from_angle(a) * f.recoil * 9.0
	put(ci, "balliste_%d" % (1 if f.loaded > 0.7 and f.jam_time <= 0.0 else 0), o, Vector2(216, 114), 0.2, a)

static func flag(ci: CanvasItem, pole: Vector2, time: float, col: Color, k: float) -> void:
	ci.draw_line(pole + Vector2(0, 6), pole + Vector2(0, -40) * k, Color("#2a2119"), 2.6 * k, true)
	ci.draw_circle(pole + Vector2(0, -41) * k, 2.4 * k, Color("#9c7a35"))
	var n := 12
	var top := PackedVector2Array()
	var low := PackedVector2Array()
	for i in n:
		var q := [float(i) / n, float(i + 1) / n]
		var p := []
		var sh := []
		for j in 2:
			var w: float = q[j]
			var y := sin(time * 4.2 - w * 6.5) * w * 5.0 + w * w * 5.0
			var h := lerpf(20.0, 11.0, w)
			p.append(pole + Vector2(-w * 46.0, -39 + y) * k)
			p.append(pole + Vector2(-w * 46.0, -39 + y + h) * k)
			sh.append(0.72 + 0.34 * cos(time * 4.2 - w * 6.5))
		top.append(p[0])
		low.append(p[1])
		if i == n - 1:
			top.append_array([p[2], p[3]])
		var c0 := Color(col.r * sh[0], col.g * sh[0], col.b * sh[0])
		var c1 := Color(col.r * sh[1], col.g * sh[1], col.b * sh[1])
		ci.draw_polygon(PackedVector2Array([p[0], p[2], p[3], p[1]]), PackedColorArray([c0, c1, c1.darkened(0.3), c0.darkened(0.3)]))
	low.append(top[-1])
	ci.draw_polyline(top, col.darkened(0.12), 1.3 * k, true)
	ci.draw_polyline(low, col.darkened(0.35), 1.3 * k, true)

## Brände und Rauch an der beschädigten Burg: (Ort, Größe, ab Zustand)
const FIRES := [
	[[Vector2(-78, -186), 0.9, 1], [Vector2(16, -132), 0.8, 1], [Vector2(-104, -128), 1.3, 2], [Vector2(20, -112), 1.4, 2], [Vector2(40, -18), 0.9, 2]],
	[[Vector2(-178, -232), 0.9, 1], [Vector2(-48, -176), 0.9, 1], [Vector2(-168, -86), 1.1, 2], [Vector2(-92, -138), 1.5, 2], [Vector2(18, -20), 0.9, 2]],
]

static func draw_smoke(ci: CanvasItem, f: Fortress, wind: float) -> void:
	var st := state(f)
	for i in FIRES[f.team].size():
		var e: Array = FIRES[f.team][i]
		if st < e[2] or (st == 2 and e[2] == 1):
			continue
		var n := 13
		for j in n:
			var q := fposmod(f.time * 0.16 + float(j) / n + i * 0.37, 1.0)
			var r: float = (9.0 + 46.0 * q) * e[1]
			var p: Vector2 = e[0] + Vector2((wind * f.scale.x * 0.9 + 12.0) * q * q + sin(j * 2.4 + f.time * 0.5) * 9.0 * q, -150.0 * q * e[1])
			var g := lerpf(0.07, 0.26, q)
			puff(ci, p, r, j * 1.7 + f.time * 0.12, Color(g, g * 0.97, g * 0.94, 0.62 * sin(PI * minf(1.0, q * 1.15 + 0.05)) * (1.0 - q * 0.35)))

static func draw_fire(ci: CanvasItem, f: Fortress) -> void:
	var st := state(f)
	for i in FIRES[f.team].size():
		var e: Array = FIRES[f.team][i]
		if st >= e[2] and not (st == 2 and e[2] == 1):
			flames(ci, e[0], 15.0 * e[1], f.time + i * 3.1)

static func flames(ci: CanvasItem, at: Vector2, s: float, t: float) -> void:
	puff(ci, at, s * 2.6, 0.0, Color(0.55, 0.17, 0.03, 0.30 + 0.05 * sin(t * 13.0)))
	for j in 14:
		var q := fposmod(t * 1.25 + j * 0.0714 + sin(j * 7.0) * 0.1, 1.0)
		var x := sin(j * 4.7) * s * 0.75 * (1.0 - q * 0.75) + sin(t * 7.0 + j) * s * 0.1
		var c := Color(1.0, 0.62, 0.20).lerp(Color(0.75, 0.10, 0.01), q)
		puff(ci, at + Vector2(x, s * 0.35 - q * s * 2.3), s * (0.80 - 0.58 * q), j + t * 2.0, Color(c, 0.75 * (1.0 - q)))

# --- Einheiten -------------------------------------------------------------

## Bilderfolgen je Figur: [erstes Bild, Anzahl]. Der Aufprall liegt immer in der Mitte von "hieb".
const ANIM := {
	"schwert": {"steh": [0, 10], "lauf": [10, 16], "hieb": [26, 16], "treffer": [42, 6], "tod": [48, 14]},
	"bogen": {"steh": [0, 10], "lauf": [10, 16], "hieb": [26, 24], "treffer": [50, 6], "tod": [56, 14]},
	"axt": {"steh": [0, 10], "lauf": [10, 16], "hieb": [26, 20], "treffer": [46, 6], "tod": [52, 14]},
	"reiter": {"steh": [0, 10], "lauf": [10, 16], "hieb": [26, 16], "treffer": [42, 6], "tod": [48, 14]},
}
## Sekunden vom Ausholen bis zum Aufprall und vom Aufprall bis zurück in die Deckung
const WINDUP := {"schwert": 0.34, "bogen": 1.1, "axt": 0.5, "reiter": 0.45}
const FOLLOW := {"schwert": 0.30, "bogen": 0.55, "axt": 0.42, "reiter": 0.38}
## Rest des Ausholens beim ersten Angriff: Der Bogenschütze trägt den ersten Pfeil schon in der Hand.
const READY := {"schwert": 0.34, "bogen": 0.53, "axt": 0.5, "reiter": 0.45}
const LOOKS := 3
## Bogenhand im Bild des Loslassens, in Spieleinheiten ab dem Fußpunkt
const BOW_HAND := Vector2(24, -53)
## Höhe der Lebensanzeige, wo das Bild höher ist als die Trefferfläche
const TOP := {"reiter": 84.0, "katapult": 92.0}
## Schale des Katapults im Bild des Anschlags
const BOWL := Vector2(2, -86)
## Gleicht Schrittlänge der Bilder (35,0) und Weg im Spiel (32,7 je Schrittfolge) ab: Füße rutschen nicht.
const STRIDE := {"reiter": 0.473}
## Weg je Bilderfolge der Katapulträder (Vierteldrehung)
const WHEEL := 23.9
## Reiter und Katapult sind wegen ihrer Größe mit 90 statt 105 Bildpunkten je Meter gerendert.
const ZOOM := {"reiter": 105.0 / 90.0, "katapult": 105.0 / 90.0}
static var _frames := {}
static var _sharp: ShaderMaterial

static func _pick(id: String, part: String, share: float) -> int:
	var a: Array = ANIM[id][part]
	return a[0] + clampi(int(share * a[1]), 0, a[1] - 1)

static func frame_of(u: Unit) -> int:
	if u.dead:
		return _pick(u.id, "tod", u.dead_t / 0.85)
	if u.engaged:
		var since := float(u.d["interval"]) - u.attack_t
		if since < FOLLOW[u.id]:
			return _pick(u.id, "hieb", 0.5 + 0.5 * since / FOLLOW[u.id])
		if u.attack_t < (READY if u.fresh else WINDUP)[u.id]:
			return _pick(u.id, "hieb", 0.499 - 0.5 * u.attack_t / WINDUP[u.id])
	if u.hurt_t > 0.0:
		return _pick(u.id, "treffer", 1.0 - u.hurt_t / Unit.HURT_TIME)
	if u.moving:
		return _pick(u.id, "lauf", fposmod(u.walk_t / TAU * STRIDE.get(u.id, 0.934), 1.0))
	return _pick(u.id, "steh", fposmod(u.walk_t * 0.5, 1.0))

## Hält kleine Figuren scharf: feinere Bildstufe als üblich und etwas mehr Licht in den Tiefen.
static func sharp() -> ShaderMaterial:
	if _sharp == null:
		_sharp = HdBackdrop.shader("shader_type canvas_item;
varying vec4 tint;
void vertex(){ tint = COLOR; }
void fragment(){
	vec4 c = texture(TEXTURE, UV, -0.9);
	c.rgb = pow(c.rgb, vec3(0.86)) * 1.06;
	COLOR = c * tint;
}")
	return _sharp

static func _load() -> void:
	if _frames.is_empty():
		_frames = JSON.parse_string(FileAccess.get_file_as_string("res://data/figuren.json"))

## Truppen, deren Bilder vorliegen, in Knopfreihenfolge
static func units() -> Array:
	_load()
	return UNITS.filter(func(id: String) -> bool: return _frames.has(id + "_0_0"))

## Ein Bild aus dem dicht gepackten Bogen: [x, y, Breite, Höhe, Abstand zum Fußpunkt x, y]
static func draw_fighter(ci: CanvasItem, id: String, team: int, look: int, i: int, k: float, jolt := 0.0) -> void:
	_load()
	var n := "%s_%d_%d" % [id, team, look]
	var f: Array = _frames[n][i]
	ci.draw_set_transform(Vector2(-2.6 * jolt, 0), -0.055 * jolt, Vector2(k, k))
	ci.draw_texture_rect_region(tex(n), Rect2(f[4], f[5], f[2], f[3]), Rect2(f[0], f[1], f[2], f[3]))
	ci.draw_set_transform(Vector2.ZERO)

static func draw_unit(ci: CanvasItem, u: Unit) -> void:
	var k := 1.0 / Unit.SIZE
	shadow(ci, 52.0 if u.id == "katapult" else 34.0 if u.id == "reiter" else 17.0)
	if u.id == "katapult":
		draw_catapult(ci, u, 0.345 * ZOOM[u.id] * k)
	elif ANIM.has(u.id):
		# Treffer mitten im Angriff: kurzer Rückstoß statt eines Bildsprungs
		var jolt := sin(PI * u.hurt_t / Unit.HURT_TIME) if u.engaged and not u.dead else 0.0
		# Hintere Reihe etwas kleiner, vordere etwas größer
		draw_fighter(ci, u.id, u.team, u.look, frame_of(u), 0.345 * ZOOM.get(u.id, 1.0) * k * (1.0 + u.lane * 0.005), jolt)
	if u.carrying:
		puff(ci, Vector2(-8, -52), 20, 0, Color(1, 0.7, 0.3, 0.7))

static func shadow(ci: CanvasItem, r: float) -> void:
	ci.draw_set_transform(Vector2(-r * 0.12, 0), 0.0, Vector2(1, 0.17))
	ci.draw_texture_rect(tex("rauch"), Rect2(-r * 1.3, -r * 1.3, r * 2.6, r * 2.6), false, Color(0, 0, 0, 0.62))
	ci.draw_set_transform(Vector2.ZERO)

## Katapult: Gestell mit Arm und die Räder als eigene Ebene, damit es auch während des Spannens rollen kann.
static func draw_catapult(ci: CanvasItem, u: Unit, k: float) -> void:
	var jolt := sin(PI * u.hurt_t / Unit.HURT_TIME) * 0.5 if not u.dead else 0.0
	draw_fighter(ci, "katapult", u.team, 0, catapult_frame(u), k, jolt)
	if not u.dead:
		draw_fighter(ci, "katapult", u.team, 0, 52 + int(fposmod(u.position.x * u.dir / WHEEL, 1.0) * 16.0), k, jolt)

## 0–9 geladen, 10–13 Arm schnellt hoch, 14–17 Anschlag, 18–31 Spannen, 32–37 Stein rollt in die Schale, 38–51 Zerstörung
static func catapult_frame(u: Unit) -> int:
	if u.dead:
		return 38 + mini(13, int(u.dead_t / 0.85 * 14.0))
	var since := float(u.d["interval"]) - u.attack_t
	if since < 0.32:
		return 14 + int(since / 0.0801)
	if since < 1.9:
		return 18 + int((since - 0.32) / 1.5801 * 14.0)
	if since < 2.4:
		return 32 + int((since - 1.9) / 0.5001 * 6.0)
	if not u.moving and u.attack_t > 0.0 and u.attack_t < 0.12:
		return 10 + int((1.0 - u.attack_t / 0.12) * 3.99)
	return int(fposmod(u.walk_t * 0.5, 1.0) * 10.0)

# --- Geschosse -------------------------------------------------------------

static func draw_projectile(ci: CanvasItem, id: String, a: float, t: float) -> bool:
	match id:
		"bolzen", "harpune": put(ci, "bolzen", Vector2.ZERO, Vector2(84, 24), 0.27)
		"faecher": put(ci, "pfeil", Vector2.ZERO, Vector2(56, 16), 0.30)
		"_pfeil":   # so lang und dünn wie der Pfeil auf der Sehne
			ci.draw_texture_rect(tex("pfeil"), Rect2(-15.0, -1.7, 30.0, 3.4), false)
		"muehlstein", "_brocken", "_tonbombe": put(ci, "stein" if id != "muehlstein" else "bild_muehlstein", Vector2.ZERO, Vector2(50, 50) if id != "muehlstein" else Vector2(128, 128), 0.20 if id != "muehlstein" else 0.13, a)
		"glutampel":
			put(ci, "bild_glutampel", Vector2.ZERO, Vector2(128, 128), 0.10, a * 0.25)
			flames(ci, Vector2(0, -9).rotated(a * 0.25), 7.0, t)
		_: return false
	return true
