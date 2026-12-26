class_name HdArt
extends RefCounted
## Gerenderte Grafiken (assets/hd). Jedes Element ist eine eigene Datei und einzeln austauschbar.
## Erzeugt werden sie mit den Skripten in tools/blender.

const DIR := "res://assets/hd/"
const TEAM := ["blau", "rot"]
const COAT := [Color("#2f4f8f"), Color("#8f2a20")]
## Reihenfolge der Truppenknöpfe: Belagerungsgerät, Fernkampf, Nahkampf
const UNITS := ["katapult", "bogen", "reiter", "axt", "schwert"]
static var _cache := {}
static var _add: CanvasItemMaterial

static func tex(n: String) -> Texture2D:
	if not _cache.has(n):
		_cache[n] = load(DIR + n + ".png")
	return _cache[n]

## Alle Bilder, die im Gefecht vorkommen. Vorab geladen, damit keine neue Figur das Spiel anhält.
static func missing() -> Array:
	_load()
	var all := []
	for f: String in ResourceLoader.list_directory(DIR):
		if f.ends_with(".png") and not _cache.has(f.get_basename()):
			all.append(f.get_basename())
	return all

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

## Einsturz: Die Burgteile sacken nacheinander hinter den Schutt. Ausschnitt (x, oberes und unteres y), Verzögerung, Dauer, Neigung.
const COLLAPSE := [
	[-130.0, -30.0, -150.0, 0.0, 0.25, 1.35, -0.05],
	[36.0, 130.0, -235.0, -62.0, 0.0, 1.0, 0.30],
	[36.0, 130.0, -64.0, 0.0, 0.70, 0.90, 0.04],
	[-30.0, 36.0, -235.0, 0.0, 0.45, 1.55, 0.07],
]

## Verschiebung und Neigung eines Burgteils beim Einsturz
static func _sunk(part: Array, t: float) -> Array:
	var q := clampf((t - part[4]) / part[5], 0.0, 1.0)
	return [q * q * (maxf(0.0, -part[2]) + 6.0), part[6] * q]

static func _draw_collapse(ci: CanvasItem, f: Fortress) -> void:
	var t := tex("burg_%s_2" % TEAM[f.team])
	var solid := clampf((f.fall_t - 0.25) / 0.55, 0.0, 1.0)
	for i in COLLAPSE.size():
		var part: Array = COLLAPSE[i]
		var s := _sunk(part, f.fall_t)
		var low: float = minf(part[3] + s[0], 0.0)   # unter der Bodenlinie ist nichts zu sehen
		var top: float = part[2] + s[0]
		if low - top < 2.0 or part[2] + s[0] >= 0.0:
			continue
		var foot := Vector2((part[0] + part[1]) * 0.5, part[3] + s[0])
		if i == 1 and foot.y < 40.0:   # Das Geschütz stürzt mit seinem Gerüst
			var on := foot + (LAUNCH - Vector2(foot.x, part[3])).rotated(s[1])
			if on.y < -20.0:
				put(ci, "balliste_fuss", on + Vector2(0, 1), Vector2(108, 5), 0.2, s[1])
				put(ci, "balliste_0", on, Vector2(169, 119), 0.2, f.aim_angle + s[1] * 2.0)
		var pivot := Vector2(foot.x, minf(foot.y, 0.0))
		ci.draw_set_transform(pivot, s[1])
		ci.draw_texture_rect_region(t, Rect2(part[0] - pivot.x, top - pivot.y, part[1] - part[0], low - top),
			Rect2((part[0] / 10.0 + 13.0) * 32.0, (part[2] / 10.0 + 23.5) * 32.0, (part[1] - part[0]) * 3.2, (low - top) * 3.2))
		ci.draw_set_transform(Vector2.ZERO)
	# Felsfuß der stehenden Burg geht im Staub in den Schutthaufen über
	if solid < 1.0:
		ci.draw_texture_rect_region(t, Rect2(-130, 0, 260, 25), Rect2(0, 23.5 * 32.0, 832, 80), Color(1, 1, 1, 1.0 - solid * solid))
	if solid > 0.0:
		put(ci, "burg_%s_3" % TEAM[f.team], Vector2.ZERO, Vector2(13.0 * 32, 23.5 * 32), 10.0 / 32.0, 0.0, Color(1, 1, 1, solid))

## Staubwolken des Einsturzes und dünner Rauch über den Trümmern
static func draw_dust(ci: CanvasItem, f: Fortress, wind: float) -> void:
	var t := f.fall_t
	var tower := _sunk(COLLAPSE[0], t)
	var pole: Vector2 = POLES[2] + Vector2(0, tower[0])
	if pole.y < -34.0:
		flag(ci, pole, f.time, COAT[f.team], 1.0)
	for i in 46:
		var q: float = (t - 0.05 - 1.5 * fposmod(i * 0.618, 1.0)) / (1.5 + 0.9 * fposmod(i * 0.377, 1.0))
		if q <= 0.0 or q >= 1.0:
			continue
		var x := -125.0 + 250.0 * fposmod(i * 0.7549, 1.0)
		var out := (x * 0.45 + wind * f.scale.x * 1.2) * q
		var g := lerpf(0.50, 0.62, fposmod(i * 0.51, 1.0))
		puff(ci, Vector2(x + out, 4.0 - (20.0 + 95.0 * fposmod(i * 0.273, 1.0)) * sqrt(q)), (16.0 + 34.0 * fposmod(i * 0.419, 1.0)) * (0.5 + 1.1 * sqrt(q)), i * 1.3 + q * 0.9, Color(g, g * 0.92, g * 0.80, 0.80 * sin(PI * pow(q, 0.45)) * (1.0 - 0.4 * q)))
	var calm := clampf((t - 1.4) / 1.5, 0.0, 1.0)
	if calm > 0.0:
		for i in EMBERS.size():
			_plume(ci, f, wind, EMBERS[i], 0.62, i, calm)

const LAUNCH := Vector2(86, -176)
const EMBERS := [Vector2(-70, -16), Vector2(10, -24), Vector2(68, -18)]

static func draw_body(ci: CanvasItem, f: Fortress) -> void:
	if f.fallen:
		_draw_collapse(ci, f)
		return
	var at := Fortress.LAUNCHER
	put(ci, "balliste_fuss", at + Vector2(0, 1), Vector2(108, 5), 0.2)
	# Kamera der Burgbilder: x -13..13, z -2,5..23,5 bei 32 Bildpunkten je Einheit (tools/blender/burg.py)
	put(ci, "burg_%s_%d" % [TEAM[f.team], state(f)], Vector2.ZERO, Vector2(13.0 * 32, 23.5 * 32), 10.0 / 32.0)

static func draw_live(ci: CanvasItem, f: Fortress) -> void:
	flag(ci, POLES[state(f)], f.time, COAT[f.team], 1.0)
	var at := Fortress.LAUNCHER
	var a := f.aim_angle + (sin(f.time * 30.0) * 0.06 if f.jam_time > 0.0 else 0.0)
	var o := at - Vector2.from_angle(a) * f.recoil * 9.0
	put(ci, "balliste_%d" % (1 if f.loaded > 0.7 and f.jam_time <= 0.0 else 0), o, Vector2(169, 119), 0.2, a)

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

## Fahnenmast je Bauzustand: auf dem Bergfried, zuletzt auf dem First des Palas
const POLES := [Vector2(3, -216), Vector2(3, -216), Vector2(-88, -136)]
## Brände und Rauch an der beschädigten Burg: (Ort, Größe, ab Zustand). Beide Burgen sind gleich gebaut.
const FIRES := [
	[Vector2(-63, -110), 0.9, 1], [Vector2(-17, -140), 0.8, 1],
	[Vector2(-62, -112), 1.4, 2], [Vector2(-79, -44), 1.0, 2], [Vector2(4, -200), 1.2, 2], [Vector2(18, -92), 0.9, 2], [Vector2(66, -48), 0.9, 2],
]

static func draw_smoke(ci: CanvasItem, f: Fortress, wind: float) -> void:
	var st := state(f)
	for i in FIRES.size():
		var e: Array = FIRES[i]
		if st < e[2] or (st == 2 and e[2] == 1):
			continue
		_plume(ci, f, wind, e[0], e[1], i, 1.0)

static func _plume(ci: CanvasItem, f: Fortress, wind: float, at: Vector2, size: float, i: int, strong: float) -> void:
	var n := 13
	for j in n:
		var q := fposmod(f.time * 0.16 + float(j) / n + i * 0.37, 1.0)
		var r: float = (9.0 + 46.0 * q) * size
		var p: Vector2 = at + Vector2((wind * f.scale.x * 0.9 + 12.0) * q * q + sin(j * 2.4 + f.time * 0.5) * 9.0 * q, -150.0 * q * size)
		var g := lerpf(0.07, 0.26, q)
		puff(ci, p, r, j * 1.7 + f.time * 0.12, Color(g, g * 0.97, g * 0.94, strong * 0.62 * sin(PI * minf(1.0, q * 1.15 + 0.05)) * (1.0 - q * 0.35)))

static func draw_fire(ci: CanvasItem, f: Fortress) -> void:
	var st := state(f)
	for i in FIRES.size():
		var e: Array = FIRES[i]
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
const LOOKS := 1
## Größenunterschied je Einheit Tiefe: kaum merklich, damit alle Truppen denselben Maßstab haben
const DEPTH := 0.0015
## Bogenhand im Bild des Loslassens, in Spieleinheiten ab dem Fußpunkt
const BOW_HAND := Vector2(20, -49)
## Höhe der Lebensanzeige, wo das Bild höher ist als die Trefferfläche
const TOP := {"reiter": 80.0, "katapult": 76.0}
## Schale des Katapults im Bild des Anschlags
const BOWL := Vector2(23, -81)
## Gleicht Schrittlänge der Bilder (35,0) und Weg im Spiel (32,7 je Schrittfolge) ab: Füße rutschen nicht.
const STRIDE := {"schwert": 1.055, "axt": 1.048, "bogen": 1.16, "reiter": 0.473}
## Weg je Bilderfolge der Katapulträder (Vierteldrehung)
const WHEEL := 23.9
## Reiter und Katapult sind wegen ihrer Größe mit 90 statt 105 Bildpunkten je Meter gerendert.
const ZOOM := {"reiter": 105.0 / 90.0, "katapult": 105.0 / 90.0}
## Die Truppenbögen sind auf zwei Drittel verkleinert (tools/verkleinern.py)
const SHEET := 1.5
static var _frames := {}
static var _sharp: ShaderMaterial

static func _pick(id: String, part: String, share: float) -> int:
	var a: Array = ANIM[id][part]
	return a[0] + clampi(int(share * a[1]), 0, a[1] - 1)

## Welche Bewegung zeigt die Truppe gerade?
static func part_of(u: Unit) -> String:
	var v := u.view
	if u.dead:
		return "tod"
	# Bleibt zwischen zwei Schlägen kaum Zeit, hält die Figur die Deckung, statt kurz zu zucken
	if v.swinging() or v.strike_in < v.windup() or (not v.fresh and v.since() + v.strike_in < float(FOLLOW[u.id]) + float(WINDUP[u.id]) + 0.17):
		return "hieb"
	if v.hurt_t > 0.0 and not v.jolt_only:
		return "treffer"
	return "lauf" if v.gait_on > (0.04 if v._part == "steh" else 0.0) else "steh"

static func frame_of(u: Unit) -> int:
	var v := u.view
	match part_of(u):
		"tod":
			return _pick(u.id, "tod", u.dead_t / 0.85)
		"hieb":
			if v.swinging():
				return _pick(u.id, "hieb", 0.5 + 0.5 * v.since() / FOLLOW[u.id])
			if v.strike_in < v.windup():
				return _pick(u.id, "hieb", 0.499 - 0.5 * v.strike_in / WINDUP[u.id])
			return _pick(u.id, "hieb", 1.0)
		"treffer":
			return _pick(u.id, "treffer", 1.0 - v.hurt_t / UnitView.HURT_TIME)
		"lauf":
			return _pick(u.id, "lauf", fposmod(v.way / 32.7 * STRIDE.get(u.id, 0.934), 1.0))
	return _pick(u.id, "steh", fposmod(v.rest_t * 0.6, 1.0))

## Hält kleine Figuren scharf: feinere Bildstufe als üblich und etwas mehr Licht in den Tiefen.
static func sharp() -> ShaderMaterial:
	if _sharp == null:
		_sharp = HdBackdrop.shader("shader_type canvas_item;
varying vec4 tint;
void vertex(){ tint = COLOR; }
void fragment(){
	vec4 c = texture(TEXTURE, UV, -0.6);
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
static func draw_fighter(ci: CanvasItem, at: Vector2, id: String, team: int, look: int, i: int, k: float, jolt := 0.0, alpha := 1.0) -> void:
	_load()
	var n := "%s_%d_%d" % [id, team, look]
	var f: Array = _frames[n][i]
	ci.draw_set_transform(at + Vector2(-2.6 * jolt, 0), -0.055 * jolt, Vector2(k, k) * SHEET)
	ci.draw_texture_rect_region(tex(n), Rect2(f[4], f[5], f[2], f[3]), Rect2(f[0], f[1], f[2], f[3]), Color(1, 1, 1, alpha))
	ci.draw_set_transform(Vector2.ZERO)

static func draw_unit(ci: CanvasItem, u: Unit) -> void:
	var k := 1.0 / Unit.SIZE
	var v := u.view
	var at := v.shift() / Vector2(u.scale.x, u.scale.y)
	shadow(ci, at, 52.0 if u.id == "katapult" else 34.0 if u.id == "reiter" else 17.0)
	if u.id == "katapult":
		draw_catapult(ci, at, u, 0.345 * ZOOM[u.id] * k * (1.0 + v.lane * DEPTH))
	elif ANIM.has(u.id):
		# Treffer mitten im Angriff: kurzer Rückstoß statt eines Bildsprungs
		var jolt := sin(PI * v.hurt_t / UnitView.HURT_TIME) if v.striking() and not u.dead else 0.0
		# Hintere Reihe etwas kleiner, vordere etwas größer
		var size := 0.345 * float(ZOOM.get(u.id, 1.0)) * k * (1.0 + v.lane * DEPTH)
		draw_fighter(ci, at, u.id, u.team, v.look, frame_of(u), size, jolt)
		if v.blend > 0.0 and v.frame_before >= 0:
			draw_fighter(ci, at, u.id, u.team, v.look, v.frame_before, size, jolt, v.blend * v.blend * (3.0 - 2.0 * v.blend))
	if u.carrying:
		puff(ci, at + Vector2(-8, -52), 20, 0, Color(1, 0.7, 0.3, 0.7))

static func shadow(ci: CanvasItem, at: Vector2, r: float) -> void:
	ci.draw_set_transform(at + Vector2(-r * 0.12, 0), 0.0, Vector2(1, 0.17))
	ci.draw_texture_rect(tex("rauch"), Rect2(-r * 1.3, -r * 1.3, r * 2.6, r * 2.6), false, Color(0, 0, 0, 0.62))
	ci.draw_set_transform(Vector2.ZERO)

## Katapult: Gestell mit Arm und die Räder als eigene Ebene, damit es auch während des Spannens rollen kann.
static func draw_catapult(ci: CanvasItem, at: Vector2, u: Unit, k: float) -> void:
	var jolt := sin(PI * u.view.hurt_t / UnitView.HURT_TIME) * 0.5 if not u.dead else 0.0
	draw_fighter(ci, at, "katapult", u.team, 0, catapult_frame(u), k, jolt)
	if not u.dead:
		draw_fighter(ci, at, "katapult", u.team, 0, 52 + int(fposmod(u.view.way / WHEEL, 1.0) * 16.0), k, jolt)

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
	if u.view.strike_in < 0.12:
		return 10 + int((1.0 - u.view.strike_in / 0.12) * 3.99)
	return int(fposmod(u.walk_t * 0.5, 1.0) * 10.0)

# --- Geschosse -------------------------------------------------------------

## Fähigkeiten der Knopfleiste, von links nach rechts
const WEAPONS := ["bolzen", "harpune", "brandpfeil", "faecher", "glutampel", "muehlstein", "donnerfass", "maurer"]
## So heißen drei davon in dieser Szene, passend zum Sinnbild; Werte und Verhalten sind dieselben
const LABEL := {"harpune": "Speer", "muehlstein": "Felsbrocken", "donnerfass": "Bombe"}

static func label(id: String) -> String:
	return LABEL.get(id, (GameData.units[id] if GameData.units.has(id) else GameData.weapons[id])["name"])

## Wo die Maurer gerade arbeiten: wechselnde Stellen auf den Mauern
static func mend_spot(t: float) -> Vector2:
	var n := int(t / 0.16)
	var z: Rect2 = Fortress.ZONES[n % 3]
	return z.position + z.size * Vector2(fposmod(n * 0.618, 0.8) + 0.1, fposmod(n * 0.377, 0.8) + 0.1)

static func draw_projectile(ci: CanvasItem, id: String, a: float, t: float) -> bool:
	match id:
		"bolzen": put(ci, "bolzen", Vector2.ZERO, Vector2(84, 24), 0.27)
		"harpune": put(ci, "speer", Vector2.ZERO, Vector2(88, 28), 0.36)
		"faecher": put(ci, "pfeil", Vector2.ZERO, Vector2(56, 16), 0.30)
		"brandpfeil":
			put(ci, "bolzen", Vector2.ZERO, Vector2(84, 24), 0.27)
			for i in 5:   # Feuerschweif entlang der Flugbahn
				puff(ci, Vector2(10.0 - i * 6.5, sin(t * 31.0 + i * 1.7) * 1.4 * i * 0.5), 6.2 - i * 0.8, t * 5.0 + i, Color(1.0, 0.62 - i * 0.09, 0.16, 0.85 - i * 0.14))
			puff(ci, Vector2(12, 0), 4.0, t * 7.0, Color(1.0, 0.93, 0.62, 0.95))
		"_pfeil":   # so lang und dünn wie der Pfeil auf der Sehne
			ci.draw_texture_rect(tex("pfeil"), Rect2(-15.0, -1.7, 30.0, 3.4), false)
		"_brocken", "_tonbombe": put(ci, "stein", Vector2.ZERO, Vector2(50, 50), 0.20, a)
		"muehlstein": put(ci, "felsbrocken", Vector2.ZERO, Vector2(69, 69), 0.27, a)
		"donnerfass":
			put(ci, "bombe", Vector2.ZERO, Vector2(75, 84), 0.25, a * 0.35)
			var tip := Vector2(5.2, -17.0).rotated(a * 0.35)
			for i in 4:   # die Lunte sprüht
				puff(ci, tip + Vector2.from_angle(t * 19.0 + i * 2.1) * (1.0 + 3.5 * fposmod(t * 6.0 + i * 0.27, 1.0)), 2.6, 0.0, Color(1.0, 0.86, 0.45, 0.9))
			puff(ci, tip, 6.0, t * 9.0, Color(1.0, 0.66, 0.25, 0.75))
		"glutampel":   # drei brennende Töpfe dicht beieinander, ein gemeinsamer Aufprall
			for i in 3:
				var o: Vector2 = [Vector2(-8, 3), Vector2(8, -1), Vector2(0, -9)][i].rotated(a * 0.18)
				put(ci, "bild_glutampel", o, Vector2(128, 128), 0.062, a * 0.25 + i)
				flames(ci, o + Vector2(0, -5), 4.6, t + i * 0.4)
		_: return false
	return true
