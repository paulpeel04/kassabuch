class_name Meter
extends Label
## Leistungsanzeige für die Fehlersuche: Bilder je Sekunde, längster Stillstand, Auflösung und Grafikkarte.
## Im Spiel: Pause, „Leistung anzeigen“, oder Taste F4.

static var on := false
var _t := 0.0
var _n := 0
var _worst := 0.0
var _last := 0


static func card() -> String:
	if OS.has_feature("web"):   # die Engine kennt im Browser nur „WebGL“, die Ladeseite den echten Namen
		var o: JavaScriptObject = JavaScriptBridge.get_interface("ebbeKarte")
		if o != null:
			return str(o.name)
	return RenderingServer.get_video_adapter_name()


func _init() -> void:
	position = Vector2(20, 92)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_theme_font_size_override("font_size", 15)
	add_theme_color_override("font_color", Color("#f3e3b4"))
	add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	add_theme_constant_override("outline_size", 6)


func _process(_dt: float) -> void:
	visible = on
	var now := Time.get_ticks_usec()
	var took := (now - _last) / 1000.0
	_last = now
	if not on or took > 5000.0:
		return
	_n += 1
	_t += took
	_worst = maxf(_worst, took)
	if _t >= 1000.0:
		var px := get_window().size
		text = "%d Bilder/s, längster Stillstand %d ms\n%d × %d Bildpunkte\n%s" % [roundi(_n * 1000.0 / _t), roundi(_worst), px.x, px.y, card()]
		_n = 0
		_t = 0.0
		_worst = 0.0
