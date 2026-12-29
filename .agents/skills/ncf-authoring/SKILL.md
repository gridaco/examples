---
name: ncf-authoring
description: Build, revise or verify editable Nothing films and NCF scenes. Use when translating artwork and timing into .nothing drawings, composition.timeline placements or libnothing generators, including retiming, scene reuse and native render checks.
---

# NCF authoring

In Nothing, you can animate vector artwork and text, rig characters, move cameras, composite layers with masks and WGSL shaders, and edit scenes alongside video and audio.

## Find the editable source

Follow the project's build instructions. Use released tools unless the user selects a local build.

Trace one frame from its `.timeline` placement through the `.nothing` scene to any generator. Edit the source that survives a rebuild.

Check the project's installed `libnothing` SDK first. In Python, run `import nothing` then `print(nothing.__doc__)`. For placement timing, try `help(nothing.Scene.sequence)`. In JavaScript or TypeScript, consult the package README and `.d.ts` files.

## Choose what changes together

- Keep drawing coordinates local to a meaningful pivot. Place the drawing in the shot separately.
- Share artwork across views. Keep shot-specific effects on the placement. Ripples keyed on a reflection’s parent clock keep moving while the source holds.
- Group tracks that share timing in an `action`. Retime one `play` to delay a second wave while the feet keep marching on the scene clock.
- Draw the poses needed for changes in silhouette or occlusion. When generating cels, keep the pose data and exposure map editable.
- Map edit frames to source and action time. At 24 fps, starting eight seconds in and advancing 18 frames at normal speed gives source frame 210. Account for holds and rate changes.

## Verify the handoff

Rebuild in a fresh destination. Run the CLI check and render with `--strict` before, on and after the critical frame. Watch the cut at speed for slipping contacts or cropped gestures.

On a copy, delay a gesture or reframe a shot. Check that dependent views update and unrelated timing stays fixed. Report versions tested and any unverified behavior.
