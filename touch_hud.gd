extends Control
## Landscape touch HUD: virtual joystick (left), run button (right-bottom), look-drag (right side).
## Uses raw multitouch so joystick + run + camera work at the same time.

var player: Node  # needs: move_input, running, add_look(Vector2)

const JOY_RADIUS := 110.0
const KNOB_RADIUS := 46.0
const RUN_RADIUS := 62.0
const LOOK_SENS := 0.0045
const MARGIN := 48.0

var joy_id := -1
var look_id := -1
var run_id := -1
var joy_vec := Vector2.ZERO
var _fps := Label.new()

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fps.position = Vector2(16, 12)
	_fps.add_theme_font_size_override("font_size", 18)
	add_child(_fps)
	get_viewport().size_changed.connect(queue_redraw)

func _safe_rect() -> Rect2:
	# Keeps UI out of notches / rounded corners.
	var win := DisplayServer.window_get_size()
	var safe := DisplayServer.get_display_safe_area()
	var vp := get_viewport_rect().size
	if win.x <= 0 or safe.size.x <= 0:
		return Rect2(Vector2.ZERO, vp)
	var sx := vp.x / float(win.x)
	var sy := vp.y / float(win.y)
	return Rect2(Vector2(safe.position) * Vector2(sx, sy), Vector2(safe.size) * Vector2(sx, sy)).intersection(Rect2(Vector2.ZERO, vp))

func _joy_center() -> Vector2:
	var r := _safe_rect()
	return Vector2(r.position.x + MARGIN + JOY_RADIUS, r.end.y - MARGIN - JOY_RADIUS)

func _run_center() -> Vector2:
	var r := _safe_rect()
	return Vector2(r.end.x - MARGIN - RUN_RADIUS - 10, r.end.y - MARGIN - RUN_RADIUS)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var t := event as InputEventScreenTouch
		var p := _to_canvas(t.position)
		if t.pressed:
			if p.distance_to(_run_center()) <= RUN_RADIUS * 1.25:
				run_id = t.index
			elif p.x < get_viewport_rect().size.x * 0.42 and p.y > get_viewport_rect().size.y * 0.25:
				joy_id = t.index
				_update_joy(p)
			elif p.x >= get_viewport_rect().size.x * 0.42:
				look_id = t.index
		else:
			if t.index == joy_id:
				joy_id = -1
				joy_vec = Vector2.ZERO
			elif t.index == run_id:
				run_id = -1
			elif t.index == look_id:
				look_id = -1
		_push()
	elif event is InputEventScreenDrag:
		var d := event as InputEventScreenDrag
		if d.index == joy_id:
			_update_joy(_to_canvas(d.position))
		elif d.index == look_id:
			player.add_look(d.relative * _canvas_scale() * LOOK_SENS)
		_push()

func _canvas_scale() -> Vector2:
	var win := Vector2(DisplayServer.window_get_size())
	if win.x <= 0: return Vector2.ONE
	return get_viewport_rect().size / win

func _to_canvas(screen_pos: Vector2) -> Vector2:
	return screen_pos * _canvas_scale()

func _update_joy(p: Vector2) -> void:
	var v := (p - _joy_center()) / JOY_RADIUS
	if v.length() > 1.0: v = v.normalized()
	joy_vec = v
	queue_redraw()

func _push() -> void:
	player.move_input = Vector2(joy_vec.x, -joy_vec.y)
	if absf(player.move_input.length()) < 0.12:
		player.move_input = Vector2.ZERO
	player.running = run_id != -1
	queue_redraw()

func _process(_d: float) -> void:
	_fps.text = "%d FPS" % Engine.get_frames_per_second()
	queue_redraw()

func _draw() -> void:
	var jc := _joy_center()
	draw_circle(jc, JOY_RADIUS, Color(1, 1, 1, 0.10))
	draw_arc(jc, JOY_RADIUS, 0, TAU, 48, Color(1, 1, 1, 0.35), 3.0)
	draw_circle(jc + joy_vec * (JOY_RADIUS - KNOB_RADIUS * 0.4), KNOB_RADIUS, Color(1, 1, 1, 0.35 if joy_id == -1 else 0.6))
	var rc := _run_center()
	var on := run_id != -1
	draw_circle(rc, RUN_RADIUS, Color(1, 0.35, 0.25, 0.55 if on else 0.25))
	draw_arc(rc, RUN_RADIUS, 0, TAU, 40, Color(1, 1, 1, 0.5), 3.0)
	var f := ThemeDB.fallback_font
	draw_string(f, rc + Vector2(-26, 8), "RUN", HORIZONTAL_ALIGNMENT_CENTER, 52, 22, Color(1, 1, 1, 0.9))
