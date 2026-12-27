class_name SkillData
extends Resource
## One skill of the three branches. Passive skills only add modifiers.

enum Branch { WARRIOR, HUNTER, MAGE }
enum Kind { PASSIVE, PROJECTILE, MELEE, AREA, BUFF }

@export var id: StringName
@export var name_key: String
@export var desc_key: String
@export var icon: Texture2D
@export var branch: Branch
@export var kind: Kind
@export var max_rank: int = 3
## Added per rank by passive skills, and while active by buffs.
@export var modifiers: Dictionary[StringName, float] = {}
@export_group("Active")
@export var mana_cost: float = 10.0
@export var cooldown: float = 1.5
## Cast timing, and the shape and damage of the effect.
@export var attack: AttackData
## Damage added by each rank after the first, as a share.
@export var damage_per_rank: float = 0.25
@export var duration: float = 0.0
@export var slow: float = 0.0
@export var slow_time: float = 0.0
@export_group("Projectile")
@export var speed: float = 11.0
@export var travel: float = 9.0
@export var radius: float = 0.25
## Empty means the fireball.
@export var projectile_texture: Texture2D
@export var trail_color: Color = Color(1.0, 0.55, 0.2, 0.7)


func is_active() -> bool:
	return kind != Kind.PASSIVE


## Magic skills scale with magic power, the rest with physical power.
func power_stat() -> StringName:
	return &"magic_power" if branch == Branch.MAGE else &"physical_power"
