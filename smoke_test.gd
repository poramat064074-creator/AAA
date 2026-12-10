extends SceneTree
## godot --headless --path . -s tests/smoke_test.gd
var main: Node
var player: CharacterBody3D
var frame := 0
var start := Vector3.ZERO
var ok := true

func fail(msg: String) -> void:
	print("FAIL: ", msg); ok = false

func _initialize() -> void:
	var scene := load("res://scenes/Main.tscn") as PackedScene
	if scene == null:
		print("FAIL: Main.tscn did not load"); quit(1); return
	main = scene.instantiate()
	root.add_child(main)

func _process(_d: float) -> bool:
	frame += 1
	player = main.get_node_or_null("Player")
	if player == null: fail("no Player node"); quit(1); return true
	if frame == 5:
		start = player.global_position
		print("start ", start, " anim=", player.anim.current_animation, " anims=", player.anim.get_animation_list())
		if not player.is_on_floor(): print("note: not on floor yet")
		player.move_input = Vector2(0, 1); player.running = false
	if frame == 90:
		var d := player.global_position - start
		print("walked ", d, " anim=", player.anim.current_animation)
		if d.length() < 0.8: fail("player did not walk")
		if player.anim.current_animation != "Walk": fail("expected Walk anim")
		player.running = true; start = player.global_position
	if frame == 170:
		var d := player.global_position - start
		print("ran ", d, " anim=", player.anim.current_animation)
		if d.length() < 2.0: fail("player did not run")
		if player.anim.current_animation != "Run": fail("expected Run anim")
		player.move_input = Vector2.ZERO; player.running = false
	if frame == 230:
		print("idle anim=", player.anim.current_animation, " y=", player.global_position.y)
		if player.anim.current_animation != "Idle": fail("expected Idle anim")
		if player.global_position.y < -0.5: fail("fell through ground")
		print("RESULT: ", "PASS" if ok else "FAIL")
		quit(0 if ok else 1)
	return false
