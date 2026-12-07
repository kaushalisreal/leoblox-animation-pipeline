# LeoBlox production workflow

Read `docs/direction.md`, `docs/look-references.md`, and `examples/golden-pencil-opening.json` before directing a new scene. Use the local brief to ground the draft in the script, timed voice-over, and objects and bones that are present in the source scene. Ask what the audience should understand or feel by the cut and what they can see that conveys it.

Use Golden Pencil shots 1–4 as the primary reference for graphics, lighting, actions, camera angles, and expressions. Study the progression from presenting the pencil to Leo's smile, the drawing insert, and the car impact with a visible reaction. Use the Elemental Power hook or plaza examples as additional references when the story calls for their specific actions. Compare a representative frame to the finished Golden Pencil footage before polishing the animation.

Read `docs/character-assets.md` when preparing characters or directing expressions. Reuse the established LeoBlox look for returning characters. Source new avatar items from the Roblox Avatar Marketplace and compose new face textures from PaintRig-InfEdit where the prepared scene needs them.

When adding a new hero effect, prop, setting, costume, or reveal, use `docs/visual-research.md` to research actual images or frames before finalizing the design and blocking. Record what you saw, what to adapt, and how to review the resulting shot. Keep the visual sources in the director brief when they inform the shot.

1. Draft the shot JSON with a story change, visible action, emotion, first point of attention, and camera motivation per shot. Reuse the established asset, face, and lighting setup. Keep explicit decisions about what readiness, contact, and reaction look like.
2. Run `validate`, then `audit` on the existing `.blend` to get measurable evidence. Build to a new `.blend` when you have pose, camera, or reach edits. Keep baseline files local. Use real fixture names from `inspect`.
3. Re-audit and compare the look. Render beat frames, then review motion at playback speed. Look at the images or video yourself. A successful command or a centered anchor cannot show whether the performance is readable.
4. Report the shot, frame, and reason for any issue. If you cannot verify an action in the preview, leave it in review. Keep this distinction between the numerical checks and editorial approval in your handoff.
