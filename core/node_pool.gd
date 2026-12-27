class_name NodePool
extends RefCounted
## Reuses nodes so that combat does not create or free any.

var _create: Callable
var _parent: Node
var _free: Array[CanvasItem] = []
var created: int = 0


func _init(parent: Node, create: Callable, prewarm: int) -> void:
	_parent = parent
	_create = create
	for i: int in prewarm:
		release(_make())


func take() -> CanvasItem:
	var node: CanvasItem = _make() if _free.is_empty() else _free.pop_back()
	node.show()
	node.process_mode = Node.PROCESS_MODE_INHERIT
	return node


func release(node: CanvasItem) -> void:
	node.hide()
	node.process_mode = Node.PROCESS_MODE_DISABLED
	_free.append(node)


func _make() -> CanvasItem:
	var node: CanvasItem = _create.call()
	_parent.add_child(node)
	created += 1
	return node
