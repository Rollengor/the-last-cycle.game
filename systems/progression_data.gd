class_name ProgressionData
extends Resource
## Level curve, starting statistics and what each attribute point gives.

@export var id: StringName
@export var max_level: int = 16
@export var xp_base: int = 50
@export var xp_growth: int = 35
@export var attribute_points_per_level: int = 2
@export var skill_points_per_level: int = 1
@export var health_per_level: float = 8.0
@export var mana_per_level: float = 3.0
## Share of damage, added to what the shield blocks.
@export var block_per_level: float
@export var respec_base_cost: int = 20
@export var respec_cost_per_level: int = 10
@export var base_stats: Dictionary[StringName, float] = {}
@export_group("Per attribute point")
@export var strength: Dictionary[StringName, float] = {}
@export var agility: Dictionary[StringName, float] = {}
@export var vitality: Dictionary[StringName, float] = {}
@export var intelligence: Dictionary[StringName, float] = {}
