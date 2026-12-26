class_name BattleCard
extends Control
## Karte für Waffe, Fähigkeit oder Truppe mit Preis und Nachladeanzeige.

var id := ""
var battle: BattleManager
var hotkey := ""

func _init() -> void:
	custom_minimum_size = Vector2(66, 80)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		battle.use_card(id)
		accept_event()

func _process(_dt: float) -> void:
	queue_redraw()

func _draw() -> void:
	var cd: float = battle.cooldowns[id] / battle.cooldown_of(id)
	var cost := battle.cost_of(id)
	var rich := battle.economy.can_afford(cost)
	var on := battle.selected == id
	var lift := -7.0 if on else 0.0
	draw_set_transform(Vector2(0, lift))
	var w := size.x
	Paper.poly(self, Paper.box(0, 0, w, 80), Color("#3b2a1c"), 3.0)
	var shape := Paper.box(3, 3, w - 6, 75)
	if on:
		Paper.poly(self, Paper.box(-4, -4, w + 8, 88), UiKit.AMBER, 3.0)
	var unit := GameData.units.has(id)
	Paper.grad(self, shape, Color("#e3d1a2"), Color("#b39a68") if unit else Color("#a89874"), 3.0)
	if unit:
		var k := 0.62 if id in ["reiter", "katapult", "drachenreiter"] else 0.92
		draw_set_transform(Vector2(w * 0.5 - (3 if id != "drachenreiter" else -4), (56 if id != "drachenreiter" else 38) + lift), 0, Vector2(k, k))
		_unit_icon(k, lift)
	else:
		WeaponArt.icon(self, id, Vector2(w * 0.5, 32 + lift), 1.05)
	draw_set_transform(Vector2(0, lift))
	if cd > 0.0:
		draw_rect(Rect2(3, 4, w - 6, 73 * cd), Color(UiKit.INK, 0.6))
	elif not rich:
		draw_colored_polygon(shape, Color(0.3, 0.33, 0.34, 0.5))
	draw_rect(Rect2(3, 59, w - 6, 18), UiKit.INK)
	draw_string(UiKit.bold(), Vector2(3, 74), str(cost) if cost > 0 else "frei", HORIZONTAL_ALIGNMENT_CENTER, w - 6, 16, Color("#ffd15c") if rich else Color("#ff9a85"))
	if not OS.has_feature("mobile") and not DisplayServer.is_touchscreen_available():
		draw_string(UiKit.bold(), Vector2(8, 17), hotkey, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(UiKit.INK, 0.6))

## UnitArt setzt eigene Transformationen, deshalb zeichnet ein Kindknoten die Figur.
func _unit_icon(k: float, lift: float) -> void:
	var c: UnitIcon = get_child(0) if get_child_count() > 0 else null
	if c == null:
		c = UnitIcon.new()
		c.id = id
		c.show_behind_parent = false
		add_child(c)
	c.scale = Vector2(k, k)
	c.position = Vector2(size.x * 0.5 - (3 if id != "drachenreiter" else -4), (56 if id != "drachenreiter" else 38) + lift)
	c.modulate = Color(1, 1, 1, 0.45) if battle.cooldowns[id] > 0.0 or not battle.economy.can_afford(battle.cost_of(id)) else Color.WHITE


class UnitIcon extends Node2D:
	var id := ""
	var team := 0
	func _draw() -> void:
		UnitArt.draw(self, id, team, {})
