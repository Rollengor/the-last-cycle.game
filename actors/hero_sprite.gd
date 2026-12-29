class_name HeroSprite
extends SheetSprite
## The hero, built from the layers drawn by tools/pixel/hero.py. When the equipment changes, the
## armor, sword and shield are put together into one texture, so only what is worn takes video
## memory. This sprite shows the body; its children show the shadow and the effects.

const SHADOW_OFFSET: Vector2 = Vector2(5.0, 7.0)
const SHADOW_COLOR: Color = Color(0.0, 0.0, 0.02, 0.5)
const TINT: Color = Color(0.9, 0.2, 0.16)
const ATLAS_WIDTH: int = 1024
## Frames of the eight-frame swing for the six that attacks count.
const SWING: Array[int] = [0, 1, 3, 4, 6, 7]

## The last hero put together, kept because every zone makes a new one.
static var _cached_key: String
static var _cached_texture: Texture2D
static var _cached_cells: Dictionary[StringName, Array]

var armor: String = "ranger"
var sword: String = "steel"
var shield: String = "round"

## Animation to rows of directions of frames, each [region, offset] in the composed atlas.
var _cells: Dictionary[StringName, Array] = {}
var _shadow: Sprite2D
var _fx: Sprite2D


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	centered = false
	region_enabled = true
	_shadow = _child()
	_shadow.modulate = SHADOW_COLOR
	_fx = _child()
	_fx.texture = load(_folder() + "fx.png")
	_compose()
	play(&"idle")


## Puts on a set of equipment, named as in the files of tools/pixel/hero.py.
func equip(new_armor: String, new_sword: String, new_shield: String) -> void:
	if new_armor == armor and new_sword == sword and new_shield == shield:
		return
	armor = new_armor
	sword = new_sword
	shield = new_shield
	if is_node_ready():
		_compose()
		_apply()


func show_frame(name_of_animation: StringName, index: int) -> void:
	var known: StringName = _known(name_of_animation)
	super(known, SWING[mini(index, SWING.size() - 1)] if known == &"attack" else index)


func _count(name_of_animation: StringName) -> int:
	return (_meta["animations"][String(name_of_animation)]["frames"][0] as Array).size()


func _apply() -> void:
	if animation == &"" or not _cells.has(animation):
		return
	var cell: Array = _cells[animation][row][_index]
	region_rect = cell[0]
	offset = cell[1]
	_shadow.texture = texture
	_shadow.region_rect = region_rect
	_shadow.offset = offset + SHADOW_OFFSET
	var entry: Dictionary = _meta["animations"][String(animation)]["frames"][row][_index]
	_fx.visible = entry.get("fx") != null
	if _fx.visible:
		var fx: Array = entry["fx"]
		_fx.region_rect = Rect2(fx[0], fx[1], fx[2], fx[3])
		_fx.offset = Vector2(fx[4], fx[5])
		_fx.show_behind_parent = not entry["fx_above"]


## Draws every frame of the hero as now equipped into one atlas.
func _compose() -> void:
	var key: String = "%s|%s|%s" % [armor, sword, shield]
	if key != _cached_key:
		_cached_texture = _draw_atlas()
		_cached_cells = _cells
		_cached_key = key
	texture = _cached_texture
	_cells = _cached_cells


func _draw_atlas() -> Texture2D:
	_cells = {}
	var body: Image = _image("armor_" + armor)
	var rects: Dictionary = _read("armor_" + armor)
	var blade: Image = _image("sword_" + sword)
	var guard: Image = _image("shield_" + shield)
	var cell: int = int(_meta["gear_cell"])
	var frames: Array[Array] = []
	var at: Vector2i = Vector2i.ZERO
	var row_height: int = 0
	for name_of_animation: String in _meta["animations"]:
		var directions: Array = _meta["animations"][name_of_animation]["frames"]
		var cells: Array = []
		for direction: int in directions.size():
			var line: Array = []
			for i: int in (directions[direction] as Array).size():
				var entry: Dictionary = directions[direction][i]
				var pieces: Array[Array] = []
				var under: Variant = rects[name_of_animation][direction][i][0]
				var over: Variant = rects[name_of_animation][direction][i][1]
				var held: Array = _gear(blade, entry["sword"], cell)
				var carried: Array = _gear(guard, entry["shield"], cell)
				# Fallen, the gear lies under the body; standing, the body wraps the sword hand.
				if entry["below"]:
					pieces.append_array([held, carried, _piece(body, under)])
				else:
					pieces.append_array([_piece(body, under), held, _piece(body, over), carried])
				var bounds: Rect2i = Rect2i()
				for piece: Array in pieces:
					if not piece.is_empty():
						var area: Rect2i = Rect2i(piece[2], (piece[1] as Rect2i).size)
						bounds = area if bounds.size == Vector2i.ZERO else bounds.merge(area)
				if at.x + bounds.size.x > ATLAS_WIDTH:
					at = Vector2i(0, at.y + row_height + 1)
					row_height = 0
				line.append([Rect2(at, bounds.size), Vector2(bounds.position)])
				frames.append([pieces, at - bounds.position, Rect2i(at, bounds.size), entry.get("tint", 0.0)])
				at.x += bounds.size.x + 1
				row_height = maxi(row_height, bounds.size.y)
			cells.append(line)
		_cells[StringName(name_of_animation)] = cells
	var atlas: Image = Image.create_empty(ATLAS_WIDTH, at.y + row_height, false, Image.FORMAT_RGBA8)
	for frame: Array in frames:
		for piece: Array in frame[0]:
			if not piece.is_empty():
				atlas.blend_rect(piece[0], piece[1], (frame[1] as Vector2i) + (piece[2] as Vector2i))
		if frame[3] > 0.0:
			_tint(atlas, frame[2], frame[3])
	return ImageTexture.create_from_image(atlas)


## [image, the part of it, where it goes from the anchor], or nothing.
func _piece(image: Image, rect: Variant) -> Array:
	if rect == null:
		return []
	return [image, Rect2i(rect[0], rect[1], rect[2], rect[3]), Vector2i(rect[4], rect[5])]


func _gear(image: Image, place: Array, cell: int) -> Array:
	var step: int = int(place[2])
	@warning_ignore("integer_division")
	var from: Rect2i = Rect2i(step % 8 * cell, step / 8 * cell, cell, cell)
	var used: Rect2i = image.get_region(from).get_used_rect()
	@warning_ignore("integer_division")
	var middle: Vector2i = Vector2i(cell / 2, cell / 2)
	return [image, Rect2i(from.position + used.position, used.size), Vector2i(int(place[0]), int(place[1])) + used.position - middle]


func _tint(atlas: Image, area: Rect2i, amount: float) -> void:
	for y: int in range(area.position.y, area.end.y):
		for x: int in range(area.position.x, area.end.x):
			var color: Color = atlas.get_pixel(x, y)
			if color.a > 0.0:
				atlas.set_pixel(x, y, Color(color.lerp(TINT, amount), color.a))


func _child() -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.centered = false
	sprite.region_enabled = true
	sprite.show_behind_parent = true
	add_child(sprite)
	return sprite


func _folder() -> String:
	return sheet_path.get_base_dir() + "/"


func _image(file: String) -> Image:
	var image: Image = (load(_folder() + file + ".png") as Texture2D).get_image()
	image.convert(Image.FORMAT_RGBA8)
	return image


func _read(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(_folder() + file + ".json"))
