class_name Blossom
extends Node2D
## Flowers strewn over a round patch: a tree crown, a bare tree or the ground of a healed region.

const ART: String = "res://assets/topdown/world/%s%d.png"
const KINDS: int = 3
## Square world pixels to one cluster.
const SPREAD: float = 900.0
const FADE: float = 1.5


## `radius` is in world pixels. The same patch always blooms the same way.
static func create(radius: Vector2, seed_value: int, fade: bool, art: StringName = &"blossom") -> Blossom:
	var node: Blossom = Blossom.new()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = seed_value
	for i: int in maxi(3, roundi(PI * radius.x * radius.y / SPREAD)):
		var sprite: Sprite2D = Sprite2D.new()
		sprite.texture = load(ART % [art, rng.randi_range(0, KINDS - 1)])
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var at: Vector2 = Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * 0.85
		sprite.position = (at * radius).round()
		node.add_child(sprite)
	if fade:
		node.modulate.a = 0.0
		node.ready.connect(func() -> void: node.create_tween().tween_property(node, ^"modulate:a", 1.0, FADE))
	return node
