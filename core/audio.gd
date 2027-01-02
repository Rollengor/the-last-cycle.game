extends Node
## Music and ambience that fade from place to place, and sound effects in response to game events,
## from a fixed set of players. Sources are listed in docs/CREDITS.md.

const FOLDER: String = "res://assets/audio/"
const NAMES: Array[String] = ["swing", "hit", "fireball", "burst", "wolf", "pickup", "button", "hurt", "level"]
const VOICES: int = 10
const FADE: float = 1.2
const SILENT_DB: float = -60.0
const MUSIC_DB: float = -6.0
const AMBIENCE_DB: float = -8.0

## The track now playing, or fading in. Empty for silence.
var track: StringName
var _streams: Dictionary[String, AudioStream] = {}
var _voices: Array[AudioStreamPlayer] = []
var _next: int = 0
## The track of the place, to come back to when a fight with a boss ends.
var _place: StringName
var _music: AudioStreamPlayer
var _ambience: AudioStreamPlayer


func _ready() -> void:
	# Music goes on behind menus and while travelling.
	process_mode = Node.PROCESS_MODE_ALWAYS
	for sound: String in NAMES:
		_streams[sound] = load(FOLDER + sound + ".ogg")
	for i: int in VOICES:
		var voice: AudioStreamPlayer = AudioStreamPlayer.new()
		voice.bus = &"Effects"
		add_child(voice)
		_voices.append(voice)
	_ambience = _looping("birds")
	EventBus.boss_engaged.connect(func(b: Enemy) -> void: _play_track((b.data as BossData).music))
	EventBus.epilogue_shown.connect(func(shown: bool) -> void: _play_track(&"ending" if shown else _place))
	EventBus.combatant_died.connect(_on_combatant_died)
	EventBus.attack_struck.connect(_on_attack_struck)
	EventBus.hit_landed.connect(_on_hit_landed)
	EventBus.skill_cast.connect(func(_c: Combatant, _s: SkillData) -> void: play("fireball"))
	EventBus.projectile_burst.connect(func(_p: Vector2, _r: float) -> void: play("burst"))
	EventBus.item_gained.connect(func(_i: ItemData, _n: int) -> void: play("pickup"))
	EventBus.leveled_up.connect(func(_l: int) -> void: play("level"))
	EventBus.area_burst.connect(func(_p: Vector2, _r: float, _c: Color) -> void: play("burst"))
	EventBus.potion_used.connect(func(_c: Combatant) -> void: play("button"))


func _exit_tree() -> void:
	for player: Node in get_children():
		(player as AudioStreamPlayer).stop()
		(player as AudioStreamPlayer).stream = null


## The music of a place, and whether birds are heard there. An empty name is silence.
func enter(music: StringName, birds: bool) -> void:
	_place = music
	_play_track(music)
	if birds and not _ambience.playing:
		_ambience.volume_db = SILENT_DB
		_ambience.play()
		create_tween().tween_property(_ambience, ^"volume_db", AMBIENCE_DB, FADE)
	elif not birds:
		_ambience.stop()


func play(sound: String, volume_db: float = -6.0) -> void:
	var voice: AudioStreamPlayer = _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = _streams[sound]
	voice.volume_db = volume_db
	voice.pitch_scale = randf_range(0.93, 1.07)
	voice.play()


## Fades the old track out while the new one comes in. The same track plays on.
func _play_track(next: StringName) -> void:
	if next == track:
		return
	track = next
	if _music != null:
		var old: AudioStreamPlayer = _music
		var out: Tween = create_tween()
		out.tween_property(old, ^"volume_db", SILENT_DB, FADE)
		out.tween_callback(old.queue_free)
		_music = null
	if next == &"":
		return
	_music = _looping("music_" + next)
	_music.volume_db = SILENT_DB
	_music.play()
	create_tween().tween_property(_music, ^"volume_db", MUSIC_DB, FADE)


func _looping(file: String) -> AudioStreamPlayer:
	var player: AudioStreamPlayer = AudioStreamPlayer.new()
	var stream: AudioStreamOggVorbis = load(FOLDER + file + ".ogg")
	stream.loop = true
	player.stream = stream
	player.bus = &"Music"
	add_child(player)
	return player


func _on_combatant_died(combatant: Combatant) -> void:
	var enemy: Enemy = combatant as Enemy
	if enemy != null and enemy.data is BossData:
		_play_track(_place)


func _on_attack_struck(attacker: Combatant, _attack: AttackData, _aim: Vector2) -> void:
	play("swing" if attacker.team == Combatant.Team.PLAYER else "wolf")


func _on_hit_landed(target: Combatant, _hit: HitInfo) -> void:
	play("hurt" if target.team == Combatant.Team.PLAYER else "hit")
