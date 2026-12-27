extends Node
## Plays sound effects in response to game events, from a fixed set of players.

const FOLDER: String = "res://assets/placeholders/audio/"
const NAMES: Array[String] = ["swing", "hit", "fireball", "burst", "wolf", "pickup", "button", "hurt", "level"]
const VOICES: int = 10

var _streams: Dictionary[String, AudioStream] = {}
var _voices: Array[AudioStreamPlayer] = []
var _next: int = 0


func _ready() -> void:
	for sound: String in NAMES:
		_streams[sound] = load(FOLDER + sound + ".wav")
	for i: int in VOICES:
		var voice: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	EventBus.attack_struck.connect(_on_attack_struck)
	EventBus.hit_landed.connect(_on_hit_landed)
	EventBus.skill_cast.connect(func(_c: Combatant, _s: SkillData) -> void: play("fireball"))
	EventBus.projectile_burst.connect(func(_p: Vector2, _r: float) -> void: play("burst"))
	EventBus.item_gained.connect(func(_i: ItemData, _n: int) -> void: play("pickup"))
	EventBus.leveled_up.connect(func(_l: int) -> void: play("level"))
	EventBus.area_burst.connect(func(_p: Vector2, _r: float, _c: Color) -> void: play("burst"))
	EventBus.potion_used.connect(func(_c: Combatant) -> void: play("button"))


func _exit_tree() -> void:
	for voice: AudioStreamPlayer in _voices:
		voice.stop()
		voice.stream = null


func play(sound: String, volume_db: float = -6.0) -> void:
	var voice: AudioStreamPlayer = _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = _streams[sound]
	voice.volume_db = volume_db
	voice.pitch_scale = randf_range(0.93, 1.07)
	voice.play()


func _on_attack_struck(attacker: Combatant, _attack: AttackData, _aim: Vector2) -> void:
	play("swing" if attacker.team == Combatant.Team.PLAYER else "wolf")


func _on_hit_landed(target: Combatant, _hit: HitInfo) -> void:
	play("hurt" if target.team == Combatant.Team.PLAYER else "hit")
