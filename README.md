# NIGHTFALL (Phase 1 – sandbox)
Godot 4.3 (GL Compatibility). Landscape Android.

Current state: empty night scene, player (Freya) with Idle/Walk/Run, virtual joystick (left),
RUN button (bottom-right), drag right side to rotate camera.

- Open `project.godot` in Godot 4.3 and press Play (desktop: arrow keys + Shift, no camera drag).
- Test: `godot --headless --path . -s tests/smoke_test.gd`
- Android APK: push to GitHub, run the "Build Android APK" workflow, download artifact `NIGHTFALL-apk`.
- Character pipeline: `tools/process_freya.py` (Blender 4.0) reduces Freya.blend and generates the
  Idle/Walk/Run animations -> `assets/characters/player/freya.glb`.
