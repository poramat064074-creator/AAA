extends CharacterBody3D
## Third-person player: movement relative to camera, Idle/Walk/Run from freya.glb.

const MODEL := preload("res://assets/characters/player/freya.glb")
const WALK_SPEED := 1.7
const RUN_SPEED := 4.2
const ACCEL := 14.0
const TURN_SPEED := 10.0
const GRAVITY := 20.0
const CAM_DIST := 3.4
const CAM_HEIGHT := 1.45
const PITCH_MIN := deg_to_rad(-60.0)
const PITCH_MAX := deg_to_rad(30.0)

## Set by the touch HUD (or the keyboard fallback). x = right, y = forward (-1..1).
var move_input := Vector2.ZERO
var running := false
var cam_yaw := 0.0
var cam_pitch := deg_to_rad(-12.0)

var model: Node3D
var anim: AnimationPlayer
var pivot: Node3D
var arm: SpringArm3D
var camera: Camera3D
var _current_anim := ""

func _ready() -> void:
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.7
	col.shape = cap
	col.position.y = 0.85
	add_child(col)

	model = MODEL.instantiate()
	add_child(model)
	anim = model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	for n in anim.get_animation_list():
		anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	anim.playback_default_blend_time = 0.2
	_play("Idle")

	pivot = Node3D.new()
	pivot.position.y = CAM_HEIGHT
	pivot.top_level = true
	add_child(pivot)
	arm = SpringArm3D.new()
	arm.spring_length = CAM_DIST
	arm.margin = 0.2
	arm.shape = SphereShape3D.new()
	(arm.shape as SphereShape3D).radius = 0.2
	arm.add_excluded_object(get_rid())
	pivot.add_child(arm)
	camera = Camera3D.new()
	camera.fov = 65.0
	camera.near = 0.1
	camera.far = 80.0
	arm.add_child(camera)
	camera.make_current()
	_update_camera()

func add_look(rel: Vector2) -> void:
	cam_yaw -= rel.x
	cam_pitch = clampf(cam_pitch - rel.y, PITCH_MIN, PITCH_MAX)

func _keyboard_input() -> Vector2:
	return Input.get_vector("ui_left", "ui_right", "ui_down", "ui_up")

func _physics_process(delta: float) -> void:
	var inp := move_input
	var run := running
	if inp == Vector2.ZERO:
		inp = _keyboard_input()
		run = run or Input.is_key_pressed(KEY_SHIFT)
	var yaw_basis := Basis(Vector3.UP, cam_yaw)
	var dir := (yaw_basis * Vector3(inp.x, 0, -inp.y))
	var strength := minf(inp.length(), 1.0)
	var target_speed := (RUN_SPEED if run else WALK_SPEED) * strength
	var target := dir.normalized() * target_speed if dir.length() > 0.01 else Vector3.ZERO
	velocity.x = move_toward(velocity.x, target.x, ACCEL * delta)
	velocity.z = move_toward(velocity.z, target.z, ACCEL * delta)
	velocity.y = 0.0 if is_on_floor() else velocity.y - GRAVITY * delta
	move_and_slide()

	var horiz := Vector2(velocity.x, velocity.z)
	if horiz.length() > 0.2:
		var want := atan2(velocity.x, velocity.z)  # glTF model faces +Z
		model.rotation.y = lerp_angle(model.rotation.y, want, clampf(TURN_SPEED * delta, 0.0, 1.0))
	if horiz.length() < 0.15:
		_play("Idle", 1.0)
	elif run and horiz.length() > WALK_SPEED * 1.3:
		_play("Run", clampf(horiz.length() / 3.8, 0.7, 1.3))
	else:
		_play("Walk", clampf(horiz.length() / 1.2, 0.6, 1.5))

func _process(_delta: float) -> void:
	_update_camera()

func _update_camera() -> void:
	pivot.global_position = global_position + Vector3(0, CAM_HEIGHT, 0)
	pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)

func _play(name: StringName, speed := 1.0) -> void:
	if _current_anim != name:
		_current_anim = name
		anim.play(name)
	anim.speed_scale = speed
