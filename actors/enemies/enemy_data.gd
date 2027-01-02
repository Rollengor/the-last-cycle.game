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
## Above zero, it lies as a heap until an opponent is this close. Its sheets need a rise animation.
@export var wake_range: float = 0.0
@export_group("Attack")
@export var attack: AttackData
@export var attack_range: float = 3.0
@export var attack_cooldown: float = 1.4
## Distance kept while waiting for a turn to attack.
@export var circle_range: float = 2.8
## Used instead when the target is within close_range.
@export var close_attack: AttackData
@export var close_range: float = 0.0
## Struck right after the attack, at where the target is by then.
@export var follow_up: AttackData
## Seconds it draws back after striking.
@export var retreat_time: float = 0.0
## Its strike is its end: it dies of it, and gives nothing.
@export var bursts: bool = false
## If set, the attack launches this instead of striking.
@export var shot: SkillData
@export_group("Shield")
## The share of a hit from ahead that is stopped while it is not striking.
@export_range(0.0, 1.0) var guard: float = 0.0
@export var guard_degrees: float = 140.0
@export_group("Ward")
## Above zero, others of its kind standing this close, in metres, are shielded by its light. It does
## not shield itself, nor another that gives light.
@export var ward_radius: float = 0.0
## The share of a hit on a shielded one that is stopped.
@export_range(0.0, 1.0) var ward: float = 0.0
@export_group("Death")
## Left on the ground where it falls.
@export var death_hazard: HazardData
## False for a rare monster, which returns only when its zone is entered again.
@export var respawns: bool = true
@export_group("Look")
## Pixels from the feet to its health bar.
@export var bar_height: float = 40.0
@export_group("Reactions")
@export var hit_stun: float = 0.28
## Time after a stagger during which hits no longer interrupt it.
@export var stagger_immunity: float = 1.2
## Hits neither interrupt nor push it.
@export var unstoppable: bool = false
