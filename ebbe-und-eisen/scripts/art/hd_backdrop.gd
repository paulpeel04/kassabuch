class_name HdBackdrop
extends Node2D
## Landschaft in Ebenen: Himmel, ziehende Wolken, Berge, Meer, Steindamm, Klippen.

const L := -520.0
const W := 2320.0
const HORIZON := 506.0

func setup() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_rect("himmel", Rect2(L, HORIZON - 0.80 * 1180.0, W, 1180.0), Color(0.93, 0.91, 0.89))
	var c := Drift.new()
	add_child(c)
	_rect("berge", Rect2(L, HORIZON - 246.0, W, 252.0), Color(0.66, 0.72, 0.80))
	var sea := _rect("wellen", Rect2(L, HORIZON - 1.0, W, 300.0))
	sea.material = shader(SEA)
	sea.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	var mist := Mist.new()
	add_child(mist)
	# Brücke: Kamera x -2..80, z -20..3; Klippe: x -52..30, z -24..2 (je 10 Spieleinheiten)
	_rect("bruecke", Rect2(230, Tide.EDGE_Y - 30, 820, 230))
	_rect("fels", Rect2(-520, Tide.EDGE_Y - 20, 820, 260))
	var r := _rect("fels", Rect2(980, Tide.EDGE_Y - 20, 820, 260), Color(0.93, 0.95, 1.0))
	r.flip_h = true

## Nur das brückenseitige Ende der Klippe, unterhalb der Lauffläche.
static func cliff_edge(side: int) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = HdArt.tex("fels")
	s.centered = false
	s.region_enabled = true
	var k := s.texture.get_width() / 820.0
	s.region_rect = Rect2(700 * k, 38 * k, 120 * k, 222 * k)
	s.scale = Vector2(1, 1) / k
	s.position = Vector2(180.0 if side == 0 else 980.0, Tide.EDGE_Y + 18)
	s.flip_h = side == 1
	if side == 1:
		s.modulate = Color(0.93, 0.95, 1.0)
	return s

func _rect(n: String, at: Rect2, col := Color.WHITE) -> TextureRect:
	var t := TextureRect.new()
	t.texture = HdArt.tex(n)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.position = at.position
	t.size = at.size
	t.modulate = col
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(t)
	return t

static func shader(code: String) -> ShaderMaterial:
	var s := Shader.new()
	s.code = code
	var m := ShaderMaterial.new()
	m.shader = s
	return m

const SEA := "shader_type canvas_item;
void fragment(){
	float d = UV.y + 0.012;
	vec2 p = vec2((UV.x - 0.56) / (d * 1.6 + 0.10), 0.55 / (d + 0.05));
	float a = texture(TEXTURE, p * vec2(1.1, 0.42) + vec2(TIME * 0.010, TIME * 0.022)).r;
	float b = texture(TEXTURE, p * vec2(2.3, 0.95) - vec2(TIME * 0.016, -TIME * 0.030)).r;
	float w = a * 0.6 + b * 0.4;
	vec3 deep = mix(vec3(0.42, 0.45, 0.46), vec3(0.055, 0.105, 0.125), smoothstep(0.0, 0.42, UV.y));
	vec3 c = deep * (0.62 + w * 0.85);
	float sun = exp(-pow((UV.x - 0.56) * (7.0 - UV.y * 3.0), 2.0));
	c += vec3(1.0, 0.80, 0.50) * smoothstep(0.50, 0.74, w) * sun * (0.85 - UV.y * 0.7);
	c += vec3(0.75, 0.70, 0.58) * sun * 0.16 * (1.0 - UV.y);
	COLOR = vec4(c, 1.0);
}"

class Drift extends Node2D:
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		queue_redraw()
	func _draw() -> void:
		for i in 7:
			var w := 420.0 + (i * 137) % 260
			var x := fposmod(i * 391.0 + t * (3.0 + i % 3 * 1.6), 2320.0 + w) - 520.0 - w
			draw_texture_rect(HdArt.tex("wolke"), Rect2(x, 70.0 + (i * 83) % 270, w, w * 0.27), false, Color(0.80, 0.80, 0.82, 0.55))

class Mist extends Node2D:
	func _draw() -> void:
		var c := Color(0.74, 0.72, 0.68)
		draw_polygon(PackedVector2Array([Vector2(-520, 400), Vector2(1800, 400), Vector2(1800, 508), Vector2(-520, 508)]), PackedColorArray([Color(c, 0), Color(c, 0), Color(c, 0.42), Color(c, 0.42)]))
		draw_polygon(PackedVector2Array([Vector2(-520, 508), Vector2(1800, 508), Vector2(1800, 550), Vector2(-520, 550)]), PackedColorArray([Color(c, 0.42), Color(c, 0.42), Color(c, 0), Color(c, 0)]))


## Wasser vor der Brücke. Steigt mit der Flut und spiegelt die Szene.
class Water extends TextureRect:
	var battle: BattleManager
	const CODE := "shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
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
	vec3 refl = textureLod(screen, clamp(r, vec2(0.001), vec2(0.999)), 1.0).rgb;
	vec3 deep = mix(vec3(0.075, 0.120, 0.128), vec3(0.016, 0.034, 0.042), smoothstep(0.0, 0.75, d));
	vec3 c = deep * (0.65 + w * 0.7) + refl * vec3(0.66, 0.74, 0.76) * mix(0.62, 0.26, smoothstep(0.0, 0.9, d)) * (0.55 + w * 0.7);
	c += vec3(0.95, 0.86, 0.68) * smoothstep(0.58, 0.74, w) * 0.30 * (1.0 - d * 0.7);
	float foam = smoothstep(7.0, 0.0, py - top) * smoothstep(0.36, 0.66, b * 0.6 + e * 0.4);
	c = mix(c, vec3(0.72, 0.75, 0.73), foam * 0.8);
	float side = smoothstep(0.0, 0.03, UV.x) * smoothstep(1.0, 0.97, UV.x);
	COLOR = vec4(c, mix(0.74, 0.97, smoothstep(0.0, 0.30, d)) * side);
}"
	func setup(b: BattleManager) -> void:
		battle = b
		texture = HdArt.tex("wellen")
		texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		material = HdBackdrop.shader(CODE)
		position = Vector2(222, 600)
		size = Vector2(836, 190)
	func _process(_dt: float) -> void:
		position.y = battle.tide.water_y - 4.0 + sin(battle.elapsed * 1.1) * 1.2
		var v := get_viewport_rect().size
		(material as ShaderMaterial).set_shader_parameter("line", (battle.world.position.y + position.y * battle.world.scale.y) / v.y)
