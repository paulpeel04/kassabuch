class_name HitView
extends Node2D
## Prüfansicht: legt die echten Trefferflächen (Fortress.ZONES) farbig über die Burgen und markiert Einschläge.
## Zeichnet nur, ändert nichts. Im Spiel: Pause, „Trefferflächen“, oder Taste F3.

static var on := false
var battle: BattleManager
var labels := false


func _process(_dt: float) -> void:
	visible = on
	if on:
		queue_redraw()


func _draw() -> void:
	for f: Fortress in battle.forts:
		if f.fallen:
			continue
		draw_set_transform(f.position, 0.0, f.scale)
		for z: Rect2 in Fortress.ZONES:
			draw_rect(z, Color(0.25, 1.0, 0.4, 0.26))
		for z: Rect2 in Fortress.ZONES:
			draw_rect(z, Color(0.55, 1.0, 0.6, 0.95), false, 1.6)
	draw_set_transform(Vector2.ZERO)
	for f: Fortress in battle.forts:
		for p: Vector2 in f.marks:
			draw_circle(p, 3.4, Color(0.05, 0.03, 0.02, 0.9))
			draw_circle(p, 2.3, Color(1.0, 0.85, 0.2))
