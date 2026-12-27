class_name EnemyData
extends Resource

@export var id: StringName
@export var name_key: String
@export var sheet_path: String
@export var max_health: float = 45.0
@export var radius: float = 0.4
@export var experience: int = 10
@export var loot: LootTable
@export_group("Movement")
@export var roam_speed: float = 1.2
@export var chase_speed: float = 3.6
@export var roam_radius: float = 2.5
@export var notice_range: float = 6.5
## Gives up when the target is farther than this.
@export var forget_range: float = 13.0
@export_group("Attack")
@export var attack: AttackData
@export var attack_range: float = 3.0
@export var attack_cooldown: float = 1.4
## Distance kept while waiting for a turn to attack.
@export var circle_range: float = 2.8
@export_group("Reactions")
@export var hit_stun: float = 0.28
## Time after a stagger during which hits no longer interrupt it.
@export var stagger_immunity: float = 1.2
