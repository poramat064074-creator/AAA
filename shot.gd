extends SceneTree
## Renders the scene (walking + running) and saves screenshots. Needs a display (xvfb ok).
var main: Node; var frame := 0
func _initialize() -> void:
	main = (load("res://scenes/Main.tscn") as PackedScene).instantiate()
	root.add_child(main)
func _process(_d: float) -> bool:
	frame += 1
	var p = main.get_node("Player")
	if frame == 3: p.cam_yaw = 0.6; p.move_input = Vector2(0, 1)
	if frame == 60: _snap("/tmp/shot_walk.png"); p.running = true
	if frame == 120: _snap("/tmp/shot_run.png"); quit()
	return false
func _snap(path: String) -> void:
	var img := root.get_texture().get_image()
	img.save_png(path); print("saved ", path, " ", img.get_size())
