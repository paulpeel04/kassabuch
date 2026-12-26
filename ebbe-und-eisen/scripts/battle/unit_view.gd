class_name UnitView
extends RefCounted
## Darstellung einer Truppe in der gerenderten Grafik. Liest das Gefecht nur und ändert nie eine Regel:
## Leben, Platz, Reichweite, Schaden und Takt stehen allein in unit.gd und laufen wie im alten Zeichenstil.
## Die Figur darf neben oder hinter ihrem Platz gezeichnet werden, damit sich Kämpfer nicht überdecken.

const HURT_TIME := 0.26
## So weit darf eine Figur höchstens hinter ihrem Platz gezeichnet werden
const MAX_BACK := {"reiter": 100.0, "katapult": 150.0}
## Reihen in der Tiefe: Fußtruppen vorn, Reiter und Geräte dahinter
## Alle Reihen liegen auf dem Pflaster der Brücke (landschaft.py: Fahrbahn von +4 bis -16)
const LANES := [1.0, -3.0, -6.5]
const LANES_BIG := [-10.0, -13.0]
## So nah liegen zwei Figuren in derselben Reihe
const SAME_LANE := 1.8
## Überblendung zwischen zwei Bewegungen, damit keine Haltung springt
const BLEND_TIME := 0.09

var u: Unit
## Gezeichnete Reihe in der Tiefe und ihr Ziel
var lane := 0.0
var lane_goal := 0.0
## Aussehen innerhalb der eigenen Seite (Helm, Gesicht, Schild)
var look := 0
## Rückstand der Zeichnung hinter dem Platz nach den Regeln
var back := 0.0
## Zurückgelegter gezeichneter Weg, treibt Beine und Räder an
var way := 0.0
var walking := false
var hurt_t := 0.0
## Treffer während eines Hiebs: nur ein Rückstoß, der Hieb läuft weiter
var jolt_only := false
## Dauer des Gehens und der letzten Unterbrechung, damit kurze Stopper nicht flackern
var gait_on := 0.0
var gait_off := 1.0
## Hat seit dem letzten Gehen noch nicht zugeschlagen
var fresh := true
## Sekunden bis zum nächsten Schlag; vor der Ankunft beim Gegner vorausgerechnet
var strike_in := 99.0
## Zeit seit der letzten anderen Bewegung; das Stehen beginnt immer in der Grundhaltung
var rest_t := 0.0
## Voriges Bild und Rest der Überblendung (1 bis 0)
var frame := -1
var frame_before := -1
var blend := 0.0
## Gezeichnete Höhe des Lebensbalkens, gleitet dem Ziel nach
var bar_y := INF
var _part := ""
var _hp := 0.0


func _init(unit: Unit) -> void:
	u = unit
	_hp = u.hp
	# Drei Reihen in der Tiefe, reihum besetzt
	var n: int = u.battle.count_spawn(u.team, u.id)
	lane = LANES_BIG[n % 2] if big() else LANES[n % 3]
	lane_goal = lane
	look = (n + n / 3) % HdArt.LOOKS
	way = n * 7.0


func big() -> bool:
	return u.id in ["reiter", "katapult"]


func x() -> float:
	return u.position.x - back * u.dir


## Verschiebung der Zeichnung gegenüber dem Platz nach den Regeln
func shift() -> Vector2:
	return Vector2(-back * u.dir, Tide.ground_y(x()) + lane - u.position.y)


func since() -> float:
	return float(u.d["interval"]) - u.attack_t


func swinging() -> bool:
	return not fresh and since() < float(HdArt.FOLLOW.get(u.id, 0.0))


func windup() -> float:
	return float((HdArt.READY if fresh else HdArt.WINDUP).get(u.id, 0.12))


func striking() -> bool:
	return swinging() or strike_in < windup()


## Läuft nach jedem Rechenschritt der Truppe. moved = Weg nach den Regeln in diesem Schritt.
func step(dt: float, moved: float) -> void:
	_place(dt, moved)
	if u.id == "katapult":
		return
	if walking and gait_on <= 0.0 and _part == "steh":   # der erste Schritt beginnt mit dem Bild, das der Grundhaltung am nächsten ist
		way = 32.7 / float(HdArt.STRIDE.get(u.id, 0.934)) * 0.07
	gait_on = gait_on + dt if walking or gait_off < 0.07 and gait_on > 0.0 else 0.0
	gait_off = 0.0 if walking else gait_off + dt
	# Bild wählen und beim Wechsel der Bewegung kurz überblenden
	blend = maxf(0.0, blend - dt / BLEND_TIME)
	var part := HdArt.part_of(u)
	rest_t = rest_t + dt if part == "steh" else 0.0
	var now := HdArt.frame_of(u)
	if part != _part and _part != "":
		frame_before = frame
		blend = 1.0
	_part = part
	frame = now


func _place(dt: float, moved: float) -> void:
	hurt_t = maxf(0.0, hurt_t - dt)
	if u.hp < _hp and hurt_t <= 0.0:
		hurt_t = HURT_TIME
		jolt_only = striking()
	_hp = u.hp
	if u.dead:
		return
	if u.attack_t >= float(u.d["interval"]) - 0.0001:
		fresh = false
	elif u.moving and not swinging():
		fresh = true
	strike_in = _forecast()
	walking = false
	if u.carrying:
		back = move_toward(back, 0.0, dt * 60.0)
		walking = true
		way += absf(moved)
		return
	back += maxf(0.0, moved * u.dir)
	var most: float = MAX_BACK.get(u.id, 75.0)
	# Ein begonnener Schlag wird im Stand gezeichnet; ein Schütze zielt im Stand, Nahkämpfer gehen in den Schlag hinein
	var hold: bool = swinging() or (striking() and u.d.get("ranged", false))
	if not hold and not u.moving and _yields():
		# Pferd tritt zurück und macht dem Fußkämpfer Platz
		if back < most:
			var r := minf(most - back, 34.0 * dt)
			back += r
			way -= r
			walking = true
	elif not u.moving and gait_on <= 0.0 and back < 4.0:
		pass   # wegen eines halben Schritts setzt sich niemand in Bewegung
	elif back > most or not (hold or _blocked()):
		var step_x := minf(back, float(u.d["speed"]) * (1.0 if back < 2.0 else 1.35) * dt)
		if back - step_x > most:
			step_x = back - most
		back -= step_x
		way += step_x
		walking = step_x > 0.01
	if walking and not big():
		_sidestep()
	lane = move_toward(lane, lane_goal, dt * 16.0)


## Wann schlägt die Truppe zu? Nötig, damit das Ausholen genau beim Treffer endet, ohne ihn zu verzögern.
func _forecast() -> float:
	if u.rooted > 0.0 or u.carrying:
		return 99.0
	var t := maxf(0.0, u.attack_t)
	var reach := float(u.d["range"])
	var wait := 99.0
	var foe: Unit = u.battle.nearest_enemy(u, Unit.AIR_RANGE)
	if foe != null:
		var gap := absf(foe.position.x - u.position.x) - float(foe.d["size"][0]) * Unit.SIZE * 0.3 - (Unit.AIR_RANGE if foe.is_flying() else reach)
		wait = maxf(0.0, gap) / (float(u.d["speed"]) + (float(foe.d["speed"]) if foe.moving else 0.0))
	var fort: Fortress = u.battle.enemy_fort(u.team)
	if fort != null:
		wait = minf(wait, maxf(0.0, (fort.front_x() - u.position.x) * u.dir - reach) / float(u.d["speed"]))
	return maxf(t, wait)


## Abstand zum Vordermann: in derselben Reihe zwei Körperbreiten, sonst eine.
func _spacing(o: UnitView) -> float:
	var near: bool = absf(o.lane - lane) < SAME_LANE
	if big():
		return float(u.d["size"][0]) * Unit.SIZE * (1.3 if near else 0.6)
	return float(u.d["size"][0]) * Unit.SIZE * (1.95 if near else 1.0)


func _blocked() -> bool:
	for o: Unit in u.battle.units:
		# Zwei Reiter halten so viel Abstand, dass sich die Pferdeköpfe nicht berühren
		if o.team != u.team and big() and not u.moving and o.view != null and not o.dead and o.view.big():
			var room := (o.view.x() - x()) * u.dir
			if room > 0.0 and room < 88.0:
				return true
		if o == u or o.team != u.team or o.dead or o.carrying or o.view == null:
			continue
		# Andere Truppen halten nur auf, wenn sie im Nahkampf stehen; Schützen und Geräte werden umgangen.
		if o.id != u.id and (o.moving or o.d.get("ranged", false) or u.d.get("ranged", false)):
			continue
		# Fußkämpfer gehen an stehenden Pferden vorbei nach vorn, das Pferd macht Platz
		if o.view.big() and not big():
			continue
		var ahead := (o.view.x() - x()) * u.dir
		if (ahead > 0.0 or (ahead == 0.0 and u.get_index() > o.get_index())) and ahead < _spacing(o.view):
			return true
	return false


## Steht ein eigener Fußkämpfer neben oder vor dem Pferdeleib?
func _yields() -> bool:
	if u.id != "reiter":
		return false
	for o: Unit in u.battle.units:
		if o.team != u.team or o.dead or o.moving or o.view == null or o.view.big() or o.d.get("ranged", false):
			continue
		var ahead := (o.view.x() - x()) * u.dir
		if ahead > -12.0 and ahead < 38.0:
			return true
	return false


## Geht einem stehenden oder langsameren Kameraden in eine freie Reihe aus dem Weg.
func _sidestep() -> void:
	var clear := {}
	for y: float in LANES:
		clear[y] = true
	for o: Unit in u.battle.units:
		if o == u or o.team != u.team or o.dead or o.id == u.id or o.view == null or o.view.big():
			continue
		var ahead := (o.view.x() - x()) * u.dir
		if ahead > -20.0 and ahead < 80.0:
			for y: float in clear:
				if absf(o.view.lane - y) < SAME_LANE:
					clear[y] = false
	if not clear.get(lane_goal, true):
		for y: float in clear:
			if clear[y]:
				lane_goal = y
				break
