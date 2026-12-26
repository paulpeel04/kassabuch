class_name HdBackdrop
extends Node2D
## Landschaft von Rotfels: ein gemaltes Bild mit Himmel, Bergen, Felsen und Brücke (tools/szene_paket.py).

## Lage des Bildes in der Welt. Rot steht im Bild links, in der Welt rechts: deshalb gespiegelt.
const PLACE := Rect2(-90.0, -368.0, 1460.0, 1726.0 / 1.5)
const FRONT_Y := 582.0
var _far: Still

func setup() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_far = Still.new()
	add_child(_far)
	_rect(_far.root, "hintergrund", PLACE).flip_h = true

## Eine Ebene, die sich nie bewegt: Sie wird in Bildschirmauflösung einmal gezeichnet und danach nur noch als fertiges
## Bild gezeigt. Neu gezeichnet wird sie, wenn sich Fenstergröße oder Lage der Welt ändern.
class Still extends Node2D:
	var root := Node2D.new()
	## Ausschnitt in der Höhe (Welt), in dem die Ebene etwas enthält
	var span := Vector2(-1000.0, 1000.0)
	var clear := false
	var _view := SubViewport.new()
	var _seen := Transform2D()
	var _px := Vector2i.ZERO

	func _init() -> void:
		_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_view.disable_3d = true
		add_child(_view)
		root.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_view.add_child(root)

	func _ready() -> void:
		_view.transparent_bg = clear
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		if clear:
			var m := CanvasItemMaterial.new()
			m.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
			material = m

	func _process(_dt: float) -> void:
		var px := get_window().size
		var at := get_viewport().get_screen_transform() * get_global_transform_with_canvas()
		if px == _px and at.is_equal_approx(_seen) or px.x < 8 or px.y < 8:
			return
		_px = px
		_seen = at
		_view.size = px
		root.transform = at
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE
		queue_redraw()

	func _draw() -> void:
		if _px == Vector2i.ZERO:
			return
		# Auf ganze Bildpunkte zugeschnitten, damit das Bild unverändert übernommen wird
		var from := floorf(clampf((_seen * Vector2(0, span.x)).y, 0.0, _px.y))
		var to := ceilf(clampf((_seen * Vector2(0, span.y)).y, 0.0, _px.y))
		draw_set_transform_matrix(_seen.affine_inverse())
		draw_texture_rect_region(_view.get_texture(), Rect2(0, from, _px.x, to - from), Rect2(0, from, _px.x, to - from))

## Klippen und Brückenpfeiler, die vor dem Wasser liegen
static func front() -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = HdArt.tex("vorn")
	s.centered = false
	s.flip_h = true
	s.position = Vector2(PLACE.position.x, FRONT_Y)
	s.scale = Vector2.ONE * PLACE.size.x / s.texture.get_width()
	return s

func _rect(to: Node, n: String, at: Rect2, col := Color.WHITE) -> TextureRect:
	var t := TextureRect.new()
	t.texture = HdArt.tex(n)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.position = at.position
	t.size = at.size
	t.modulate = col
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	to.add_child(t)
	return t

static func shader(code: String) -> ShaderMaterial:
	var s := Shader.new()
	s.code = code
	var m := ShaderMaterial.new()
	m.shader = s
	return m

## Wasser vor der Brücke. Steht still auf fester Höhe, schimmert leicht und spiegelt die Szene.
class Water extends TextureRect:
	var battle: BattleManager
	const CODE := "shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float line = 0.8;
uniform float zoom = 1.0;
void fragment(){
	float d = UV.y;
	float px = UV.x * 836.0, py = d * 190.0;
	float depth = pow(d + 0.02, 0.72);
	float a = texture(TEXTURE, vec2(px / 330.0 + TIME * 0.020, depth * 3.4 - TIME * 0.030)).r;
	float b = texture(TEXTURE, vec2(px / 150.0 - TIME * 0.032, depth * 6.2 - TIME * 0.045)).r;
	float e = texture(TEXTURE, vec2(px / 70.0 + TIME * 0.05, depth * 11.0 - TIME * 0.06)).r;
	float w = a * 0.42 + b * 0.34 + e * 0.24;
	float top = 3.0 + (a - 0.5) * 9.0;
	if (py < top) discard;
	float s = 2.0 * line - SCREEN_UV.y;
	vec2 r = vec2(SCREEN_UV.x + (w - 0.5) * 0.05 * (0.3 + d), s + (b - 0.5) * 0.045);
	r = clamp(r, vec2(0.001), vec2(0.999));
	vec2 e2 = SCREEN_PIXEL_SIZE * 0.9;   // zwei weiche Abgriffe statt einer Unschärfe über das ganze Bild
	vec3 refl = (texture(screen, r + e2).rgb + texture(screen, r - e2).rgb) * 0.5;
	vec3 deep = mix(vec3(0.075, 0.120, 0.128), vec3(0.016, 0.034, 0.042), smoothstep(0.0, 0.75, d));
	vec3 c = deep * (0.65 + w * 0.7) + refl * vec3(0.66, 0.74, 0.76) * mix(0.62, 0.26, smoothstep(0.0, 0.9, d)) * (0.55 + w * 0.7);
	c += vec3(0.95, 0.86, 0.68) * smoothstep(0.58, 0.74, w) * 0.30 * (1.0 - d * 0.7);
	float foam = smoothstep(7.0, 0.0, py - top) * smoothstep(0.36, 0.66, b * 0.6 + e * 0.4);
	c = mix(c, vec3(0.72, 0.75, 0.73), foam * 0.8);
	float side = smoothstep(0.0, 0.03, UV.x) * smoothstep(1.0, 0.97, UV.x);
	COLOR = vec4(c, mix(0.74, 0.97, smoothstep(0.0, 0.30, d)) * side);
}"
	var copy := BackBufferCopy.new()

	func setup(b: BattleManager) -> void:
		battle = b
		texture = HdArt.tex("wellen")
		texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		material = HdBackdrop.shader(CODE)
		position = Vector2(222, 600)
		size = Vector2(836, 190)
		# Nur der Bildteil über der Wasserlinie, der sich spiegelt, wird kopiert. Muss im Baum vor dem Wasser stehen.
		copy.copy_mode = BackBufferCopy.COPY_MODE_RECT
		copy.z_index = z_index
		get_parent().add_child(copy)
		get_parent().move_child(copy, get_index())
	func _process(_dt: float) -> void:
		position.y = battle.tide.water_y - 4.0
		# Die Kopie rechnet in Bildpunkten des Fensters, nicht in Spieleinheiten
		copy.rect = (get_viewport().get_screen_transform() * get_global_transform_with_canvas() * Rect2(-60, -215, 956, 235)).abs()
		var v := get_viewport_rect().size
		(material as ShaderMaterial).set_shader_parameter("line", (battle.world.position.y + position.y * battle.world.scale.y) / v.y)
