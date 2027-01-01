# under-load-render

Python scenes that draw animated engine models in Blender, and the workflow that renders them.

- `scenes/engine.py` and `scenes/engine_fire.py`: engines (`i4`, `i6`, `v8`, `v10`, `v12`) with moving cranks, pistons and valves.
- `scenes/valves_anim.py`: a valve closed by a spring, a springless (desmodromic) valve and a straight eight that uses them; geometry in `cams.py`, `desmo.py` and `m196.py`.
- `scenes/kit.py`: shared shapes, materials, lights and render settings.
- `scenes/v12_exhaust/`: a V12 with twelve separate exhaust pipes that meet in one outlet. `shots.py` renders its animated shots.
- `scenes/cooling/`: how engine cooling works, in cutaway: `engine.py` shows a four-cylinder engine with water in its walls, `parts.py` shows the water pump, radiator, fan, thermostat and pressure cap.
- `jobs.json`: the shots to render. Each has a `name` and a `cmd` whose last argument is a frame range, such as `0:24`.

Pushing a change to `jobs.json` starts the workflow "Render 3D shots", one machine per entry. The frames stay on the run's page for 1 day.

To render on a computer: `pip install bpy==5.2.6 --extra-index-url https://download.blender.org/pypi/`, then run a `cmd` from this folder.

All shapes are built in code. No third-party models are included.
