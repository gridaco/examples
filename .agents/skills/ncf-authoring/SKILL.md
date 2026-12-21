---
name: ncf-authoring
description: Build, revise or verify editable Nothing films and NCF scenes. Use when translating artwork and timing into .nothing drawings, composition.timeline placements or libnothing generators, including retiming, scene reuse and native render checks.
---

# NCF authoring

## Find the editable source

Read the project's build instructions. Trace one visible frame from the timeline placement through the referenced scene to any generator. Make lasting changes in the source that survives a rebuild. Use the project's released toolchain unless the user selects a local build.

## Choose what changes together

- Keep drawing coordinates local to a meaningful pivot. Place the drawing in the shot separately. Reuse a scene for a reflection or close-up when the drawing should change in both views.
- For a repeated gesture, group the tracks that share timing in an `action`. Retime one `play` while unrelated motion continues on the scene clock. For example, delay a second wave while the feet keep marching.
- For changing silhouettes or occlusion, draw the needed poses. If generating cels, keep the pose data and exposure map editable. Let the renderer handle masks, compositing and playback.
- Map a critical edit frame to its scene frame and action time. At 24 fps and normal speed, a `sequence` beginning at frame 0 with `source-start="8s"` shows source frame 210 at frame 18. Account for holds and rate changes. Check that each camera covers the gesture.

## Verify the handoff

Rebuild into a fresh destination. Run the project's CLI check and render with `--strict` just before, on and after the critical frame. Inspect a short native playback across the cut. A valid file can still show a slipping contact.

When testing editability, try one representative revision on a copy. Delay a gesture or reframe a shot. Check that the intended dependent views update and unrelated timing stays put. Report versions tested and any unverified behavior.
