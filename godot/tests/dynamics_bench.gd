extends SceneTree

const ExerciseScript = preload("res://godot/scripts/lab_exercise.gd")
var selected := 1


func _initialize() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--hz="):
			Engine.physics_ticks_per_second = int(argument.trim_prefix("--hz="))
		if argument.begins_with("--exercise="):
			selected = int(argument.trim_prefix("--exercise="))
	if Engine.physics_ticks_per_second not in [60, 120, 240] or selected not in range(1, 8):
		quit(2)
		return
	call_deferred("run_bench")


func run_bench() -> void:
	var scenario = ExerciseScript.new()
	scenario.exercise = selected
	scenario.record_telemetry = false
	root.add_child(scenario)
	while not scenario.finished:
		await physics_frame
	var result: Dictionary = scenario.metrics()
	print("DYNAMICS ENGINE BENCH: ", JSON.stringify(result))
	quit(0 if result.finite else 1)
