extends Node3D
## NIGHTFALL – Phase 1 sandbox: empty night scene + player + touch HUD.

const PLAYER_SCRIPT := preload("res://scripts/player/player.gd")
const HUD_SCRIPT := preload("res://scripts/ui/touch_hud.gd")
const GROUND_SHADER := preload("res://assets/environment/grid_ground.gdshader")

var player: CharacterBody3D

func _ready() -> void:
	_build_environment()
	_build_ground()
	_build_landmarks()
	player = PLAYER_SCRIPT.new()
	player.name = "Player"
	add_child(player)
	player.position = Vector3(0, 0.05, 0)
	var layer := CanvasLayer.new()
	layer.name = "HUD"
	add_child(layer)
	var hud: Control = HUD_SCRIPT.new()
	hud.player = player
	layer.add_child(hud)

func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.015, 0.02, 0.035)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.25, 0.3, 0.45)
	env.ambient_light_energy = 0.7
	env.fog_enabled = true
	env.fog_light_color = Color(0.04, 0.05, 0.08)
	env.fog_density = 0.035
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.55, 0.65, 1.0)
	moon.light_energy = 0.9
	moon.rotation_degrees = Vector3(-50, 35, 0)
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 18.0
	add_child(moon)

func _build_ground() -> void:
	var body := StaticBody3D.new()
	body.name = "Ground"
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(120, 120)
	mesh.mesh = plane
	var mat := ShaderMaterial.new()
	mat.shader = GROUND_SHADER
	mesh.material_override = mat
	body.add_child(mesh)
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(120, 1, 120)
	col.shape = shape
	col.position.y = -0.5
	body.add_child(col)
	add_child(body)

## A few solid boxes so movement and collision are visible.
func _build_landmarks() -> void:
	var spots := [Vector3(5, 0, -6), Vector3(-6, 0, -3), Vector3(2, 0, 8), Vector3(-9, 0, 7), Vector3(10, 0, 3)]
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.22, 0.17, 0.13)
	mat.roughness = 1.0
	for i in spots.size():
		var b := StaticBody3D.new()
		var size := Vector3(1.6 + i * 0.3, 1.2 + (i % 3) * 0.8, 1.6)
		var m := MeshInstance3D.new()
		var bm := BoxMesh.new(); bm.size = size
		m.mesh = bm; m.material_override = mat
		b.add_child(m)
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new(); s.size = size
		c.shape = s
		b.add_child(c)
		b.position = spots[i] + Vector3(0, size.y * 0.5, 0)
		add_child(b)
