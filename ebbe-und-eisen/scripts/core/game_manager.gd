extends CanvasLayer
## Szenenwechsel mit Blende und Übergabe der Gefechtseinstellungen.

const SCENES := {
	"menu": "res://scenes/main_menu/main_menu.tscn",
	"map": "res://scenes/level_selection/level_selection.tscn",
	"battle": "res://scenes/battle/battle.tscn",
	"workshop": "res://scenes/workshop/workshop.tscn",
	"skirmish": "res://scenes/skirmish/skirmish.tscn",
	"settings": "res://scenes/settings/settings.tscn",
}
var battle_config := {"mode": "feldzug", "level": "l01", "env": "morgenwatt", "difficulty": "ruhig"}
var _fade: ColorRect
var _busy := false


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_fade = ColorRect.new()
	_fade.color = Color("#0d262b", 0.0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fade)


func goto(scene: String) -> void:
	if _busy:
		return
	_busy = true
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, 0.18)
	await tw.finished
	get_tree().paused = false
	get_tree().change_scene_to_file(SCENES[scene])
	await get_tree().process_frame
	await get_tree().process_frame
	tw = create_tween()
	tw.tween_property(_fade, "color:a", 0.0, 0.25)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false


func start_battle(config: Dictionary) -> void:
	battle_config = config
	goto("battle")
