# LeoBlox production workflow

Read `docs/direction.md`, `docs/look-references.md`, and `examples/elemental-hook.json` before directing a new scene. Use the local brief to ground the draft in the script, timed voice-over, and objects and bones that are present in the source scene. Ask what the audience should understand or feel by the cut and what they can see that conveys it.

Use the first three Golden Pencil parking-lot shots as the current graphics standard, including lighting, shadows, material response, and saturation. Use the Elemental Power hook and plaza examples for action, timing, camera progression, and contact. In a new scene, start from a scene that already matches the approved Golden Pencil look or compare a representative frame to the finished Golden Pencil footage before polishing the animation.

1. Draft the shot JSON with a story change, visible action, emotion, first point of attention, and camera motivation per shot. Reuse the established asset, face, and lighting setup. Keep explicit decisions about what readiness, contact, and reaction look like.
2. Run `validate`, then `audit` on the existing `.blend` to get measurable evidence. Build to a new `.blend` when you have pose, camera, or reach edits. Keep baseline files local. Use real fixture names from `inspect`.
3. Re-audit and compare the look. Render beat frames, then review motion at playback speed. Look at the images or video yourself. A successful command or a centered anchor cannot show whether the performance is readable.
4. Report the shot, frame, and reason for any issue. If you cannot verify an action in the preview, leave it in review. Keep this distinction between the numerical checks and editorial approval in your handoff.
