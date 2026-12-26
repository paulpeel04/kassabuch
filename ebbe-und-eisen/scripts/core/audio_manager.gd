extends Node
## Spielt Effekte aus einem kleinen Stimmenpool und blendet die Musik über.

const NAMES := ["schuss", "treffer", "mauer", "explosion", "platsch", "feuer", "netz", "rollen", "glocke",
	"taler", "klick", "horn", "aufstellen", "hammer", "faellt", "klemmt", "sieg", "niederlage"]
var _sounds := {}
var _voices: Array[AudioStreamPlayer] = []
var _last := {}
var _music: AudioStreamPlayer
var _track := ""


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n: String in NAMES:
		_sounds[n] = load("res://assets/audio/%s.ogg" % n)
	for i in 12:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	_music = AudioStreamPlayer.new()
	add_child(_music)


func play(n: String, volume := 1.0, pitch_spread := 0.07) -> void:
	var now := Time.get_ticks_msec()
	if now - int(_last.get(n, -1000)) < 45:
		return
	_last[n] = now
	var level: float = SaveManager.data["settings"]["sfx"] * volume
	if level <= 0.01:
		return
	for v in _voices:
		if not v.playing:
			v.stream = _sounds[n]
			v.volume_db = linear_to_db(level)
			v.pitch_scale = randf_range(1.0 - pitch_spread, 1.0 + pitch_spread)
			v.play()
			return


func music(track: String) -> void:
	if track == _track:
		return
	_track = track
	var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % track)
	s.loop = true
	_music.stream = s
	apply_volume()
	_music.play()


func apply_volume() -> void:
	var level: float = SaveManager.data["settings"]["music"]
	_music.volume_db = linear_to_db(maxf(level * 0.75, 0.0001))
