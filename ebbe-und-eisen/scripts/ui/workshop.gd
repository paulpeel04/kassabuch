extends Control
## Werkstatt: alle Verbesserungen auf einer Tafel. Oben die Festung, darunter Truppen und Waffen;
## ein Sinnbild antippen, unten stehen Wirkung und Preis. Preise und Wirkungen stehen in data/upgrades.json.

const SIZE := Vector2(1000, 1000.0 / 1.5)
## Reihenfolge wie auf der Knopfleiste im Gefecht
const TROOPS := ["katapult", "bogen", "reiter", "axt", "schwert", "drachenreiter"]
const SYMBOL := {"drachenreiter": "helm"}
var _picked := "mauern"
var _board: Control
var _name: Label
var _text: Label
var _amber: Label
var _buy: Plate
var _big: Icon


func _ready() -> void:
	AudioManager.music("musik_menue")
	UiKit.screen(self, "herbstmuendung", 0.72)
	_board = Control.new()
	_board.size = SIZE
	_board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_board)
	var wood := TextureRect.new()
	wood.texture = HdArt.tex("werkstatt_tafel")
	wood.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	wood.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wood.size = SIZE
	_board.add_child(wood)
	_label("Werkstatt", 44, Rect2(200, 44, 600, 52), HORIZONTAL_ALIGNMENT_CENTER)
	var field := Plate.new()
	field.pic = "werkstatt_feld"
	field.position = Vector2(395, 98)
	field.size = Vector2(210, 38)
	_board.add_child(field)
	_amber = _label("", 21, Rect2(395, 98, 210, 38), HORIZONTAL_ALIGNMENT_CENTER, Color("#ffd98a"))
	var up := GameData.upgrades
	_row(up["fortress"].keys(), 188.0, 104.0)
	_row(TROOPS, 276.0, 104.0)
	_row(up["weapon_cost"].keys(), 364.0, 104.0)
	_big = Icon.new()
	_big.shop = self
	_big.show_only = true
	_big.size = Vector2(108, 108)
	_big.position = Vector2(78, 428)
	_board.add_child(_big)
	_name = _label("", 25, Rect2(205, 424, 715, 34))
	_text = _label("", 20, Rect2(205, 460, 715, 80), HORIZONTAL_ALIGNMENT_LEFT, UiKit.PAPER)
	_text.add_theme_font_override("font", UiKit.text_font())
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	_plate("Zurück", 74.0, func() -> void: GameManager.goto("menu"))
	_buy = _plate("Kaufen", 516.0, _on_buy)
	resized.connect(_fit)
	_fit()
	_pick(_picked)


func _fit() -> void:
	var v := get_viewport_rect().size
	var side := UiKit.safe(self).x
	var k := minf((v.y - 12.0) / SIZE.y, (v.x - 2.0 * side) / SIZE.x)
	_board.scale = Vector2(k, k)
	_board.position = (v - SIZE * k) * 0.5


func _label(t: String, size_: int, at: Rect2, align := HORIZONTAL_ALIGNMENT_LEFT, col := Color("#e9c98a")) -> Label:
	var l := UiKit.label(t, size_, col, HdHud.font())
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_color_override("font_outline_color", Color(0.05, 0.02, 0.01, 0.85))
	l.position = at.position
	l.size = at.size
	l.horizontal_alignment = align
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_board.add_child(l)
	return l


func _row(ids: Array, y: float, step: float) -> void:
	for i in ids.size():
		var c := Icon.new()
		c.shop = self
		c.id = ids[i]
		c.size = Vector2(82, 86)
		c.position = Vector2(500.0 + (i - (ids.size() - 1) * 0.5) * step, y) - Vector2(41, 41)
		_board.add_child(c)


func _plate(t: String, x: float, f: Callable) -> Plate:
	var p := Plate.new()
	p.text = t
	p.action = f
	p.position = Vector2(x, 575)
	p.size = Vector2(410, 58)
	_board.add_child(p)
	return p


func open(id: String) -> bool:
	return GameData.upgrades["fortress"].has(id) or id in ProgressionManager.unlocked_weapons() or id in ProgressionManager.unlocked_units()


func affordable(id: String) -> bool:
	var cost := ProgressionManager.next_cost(id)
	return open(id) and cost >= 0 and int(SaveManager.data["amber"]) >= cost


func _pick(id: String) -> void:
	_picked = id
	var info: Dictionary = GameData.upgrades["fortress"].get(id, GameData.weapons.get(id, GameData.units.get(id, {})))
	var lv := ProgressionManager.upgrade_level(id)
	var cost := ProgressionManager.next_cost(id)
	_amber.text = "Bernstein  %d" % int(SaveManager.data["amber"])
	_name.text = info["name"]
	_text.text = info["text"]
	if not open(id):
		_text.text += "\nKommt nach „%s“." % ProgressionManager.unlock_level_name(id)
	elif cost < 0:
		_text.text += "\nVoll ausgebaut."
	else:
		_name.text += " · Stufe %d" % (lv + 1)
		_text.text += "\nKostet %d Bernstein.%s" % [cost, "" if affordable(id) else " Dafür reicht es noch nicht."]
	_buy.off = not affordable(id)
	_buy.queue_redraw()
	_big.id = id
	for c in _board.get_children():
		if c is Icon:
			c.queue_redraw()


func _on_buy() -> void:
	if ProgressionManager.buy(_picked):
		AudioManager.play("hammer")
	_pick(_picked)


class Icon extends Control:
	var shop: Control
	var id := ""
	var show_only := false

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _gui_input(e: InputEvent) -> void:
		if not show_only and e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			AudioManager.play("klick")
			shop._pick(id)
			accept_event()

	func _draw() -> void:
		if id == "":
			return
		var r := size.x * 0.5
		var c := Vector2(r, r)
		var is_open: bool = shop.open(id)
		var picked: bool = shop._picked == id and not show_only
		HdHud.wedge(self, HdArt.tex("rauch"), c + Vector2(0, 3), r * 1.2, 0, 1, Color(0, 0, 0, 0.6))
		if picked:
			HdHud.wedge(self, HdArt.tex("rauch"), c, r * 1.55, 0, 1, Color(1.0, 0.78, 0.30, 0.85))
		HdHud.wedge(self, HdArt.tex("symbol_" + SYMBOL.get(id, id)), c, r, 0, 1, Color(1.08, 1.08, 1.08) if is_open else Color(0.36, 0.36, 0.38))
		HdHud.wedge(self, HdArt.tex("ring_bereit" if picked or shop.affordable(id) else "ring_laden"), c, r, 0, 1, Color.WHITE if is_open else Color(0.6, 0.6, 0.6))
		# Vier Punkte für die Ausbaustufen
		var lv := ProgressionManager.upgrade_level(id)
		for i in 4:
			var at := c + Vector2.from_angle(PI * 0.5 + (1.5 - i) * 0.30) * r * 0.89
			draw_circle(at, r * 0.088, Color(0.05, 0.03, 0.02))
			draw_circle(at, r * 0.062, Color("#ffcf5a") if i < lv else Color("#4b443c"))


class Plate extends Control:
	var pic := "werkstatt_knopf"
	var text := ""
	var off := false
	var action: Callable

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _ready() -> void:
		if not action.is_valid():
			mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _gui_input(e: InputEvent) -> void:
		if not off and e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			AudioManager.play("klick")
			action.call()
			accept_event()

	func _draw() -> void:
		draw_texture_rect(HdArt.tex(pic), Rect2(Vector2.ZERO, size), false, Color(0.55, 0.55, 0.55) if off else Color.WHITE)
		if text != "":
			HdHud.words(self, Vector2(0, size.y * 0.5 + 10), size.x, text, 27, Color("#8f8069") if off else Color("#f0cf8c"))
