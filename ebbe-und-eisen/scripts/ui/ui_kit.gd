class_name UiKit
extends RefCounted
## Farben, Schriften und Bausteine der Oberfläche.

const INK := Color("#1d140e")
const TEAL := Color("#33231a")
const PAPER := Color("#eadbb4")
const AMBER := Color("#c9922f")
const CORAL := Color("#a63a24")

static var _fonts := {}

## Schriften bleiben geladen: Eine freigegebene Schrift, die ein Textfeld noch benutzt, löst Fehler aus.
static func _font(n: String) -> Font:
	if not _fonts.has(n):
		_fonts[n] = load("res://assets/fonts/%s.woff2" % n)
	return _fonts[n]

static func title_font() -> Font: return _font("titel")
static func text_font() -> Font: return _font("text")
static func bold() -> Font: return _font("text_fett")

static func panel(col: Color, cut := 14, pad := 18) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = col
	s.set_corner_radius_all(mini(cut, 5))
	s.set_border_width_all(3)
	s.border_color = Color("#8c6a35") if col.get_luminance() < 0.3 else Color("#4a3420")
	s.border_blend = true
	s.set_content_margin_all(pad)
	s.shadow_color = Color(0.02, 0.06, 0.08, 0.4)
	s.shadow_size = 7
	s.shadow_offset = Vector2(3, 5)
	return s

static func label(text: String, size := 20, col := PAPER, font: Font = null) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font if font else text_font())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func wrapped(text: String, size := 20, col := PAPER) -> Label:
	var l := label(text, size, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l

static func button(text: String, action: Callable, main := false, size := 24) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 56)
	b.add_theme_font_override("font", bold())
	b.add_theme_font_size_override("font_size", size)
	var base := AMBER if main else PAPER
	for st: Array in [["normal", base], ["hover", base.lightened(0.2)], ["pressed", base.darkened(0.15)], ["disabled", Color(0.55, 0.6, 0.6, 0.55)]]:
		b.add_theme_stylebox_override(st[0], panel(st[1], 11, 12))
	for c: String in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(c, INK)
	b.add_theme_color_override("font_disabled_color", Color(INK, 0.6))
	b.pressed.connect(func() -> void:
		AudioManager.play("klick")
		action.call())
	return b

## Ränder für Notch und Home-Balken, in Spielkoordinaten.
static func safe(c: CanvasItem) -> Vector2:
	if not OS.has_feature("mobile"):
		return Vector2(16, 10)
	var win := Vector2(DisplayServer.window_get_size())
	var area := DisplayServer.get_display_safe_area()
	var k := c.get_viewport_rect().size.x / maxf(win.x, 1)
	return Vector2(maxf(16, maxf(area.position.x, win.x - area.end.x) * k), 14)

## Vollbild-Rahmen mit Landschaft im Hintergrund für alle Menüs.
static func screen(root: Control, env: String, dim := 0.35) -> MarginContainer:
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var holder := Node2D.new()
	root.add_child(holder)
	var b := Backdrop.new()
	holder.add_child(b)
	b.setup(env)
	var fit := func() -> void:
		var v := root.get_viewport_rect().size
		holder.position = Vector2((v.x - 1280) * 0.5, v.y - 720)
	root.resized.connect(fit)
	fit.call()
	var shade := ColorRect.new()
	shade.color = Color(INK, dim)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(shade)
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var s := safe(root)
	for side: String in ["left", "right"]:
		m.add_theme_constant_override("margin_" + side, int(s.x) + 24)
	for side: String in ["top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, int(s.y) + 14)
	root.add_child(m)
	return m

static func header(text: String, back := "menu") -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 22)
	h.add_child(button("Zurück", func() -> void: GameManager.goto(back)))
	h.add_child(label(text, 50, PAPER, title_font()))
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(gap)
	h.add_child(label("Bernstein  %d" % int(SaveManager.data["amber"]), 26, Color("#ffd15c"), bold()))
	return h

static func box(vertical: bool, gap := 14) -> BoxContainer:
	var b := BoxContainer.new()
	b.vertical = vertical
	b.add_theme_constant_override("separation", gap)
	return b

## Gewählt: Messing mit dunkler Schrift. Nicht gewählt: Eiche mit heller Schrift.
static func _paint(b: Button, on: bool) -> void:
	for st: String in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(st, panel(AMBER if on else Color("#33231a"), 11, 12))
	for c: String in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(c, INK if on else PAPER)

## Reihe aus Umschaltknöpfen; ruft action(schlüssel) auf.
static func choice(options: Dictionary, current: String, action: Callable) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	for k: String in options:
		var b := button(options[k], func() -> void:
			action.call(k)
			for c in h.get_children():
				_paint(c, c.get_meta("k") == k), true, 19)
		b.set_meta("k", k)
		_paint(b, k == current)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(b)
	return h
