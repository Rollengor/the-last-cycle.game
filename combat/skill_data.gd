class_name SkillData
extends Resource
## An active skill that fires a projectile which bursts on impact.

@export var id: StringName
@export var name_key: String
@export var icon: Texture2D
@export var mana_cost: float = 10.0
@export var cooldown: float = 1.5
## Cast timing, and the damage and radius (reach) of the burst.
@export var attack: AttackData
@export_group("Projectile")
@export var speed: float = 11.0
@export var travel: float = 9.0
@export var radius: float = 0.25
