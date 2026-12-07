---
name: visual-research
description: Research real film, anime, Disney or Pixar, art, and real-world visual references for a new LeoBlox prop, effect, location, costume, or shot. Use when planning a moodboard, inventing a portal or hero visual, designing a reveal, or choosing camera framing inspired by existing work.
argument-hint: "[effect, prop, scene, or shot brief]"
---

# Research a visual idea before blocking

Use `$ARGUMENTS` and the active shot brief. Read `docs/visual-research.md` for the workflow and `examples/portal-moodboard.json` for the output format.

1. Identify the story beat, the intended emotion, the one thing the audience must see, and the parts to research. If a portal appears, those might include silhouette, how it opens, how far the actor stands from it, and the reveal angle. Use the script and timed VO when available.
2. Search the internet for image references and specific clips. Try the subject plus the design or staging problem, then search different sources such as an anime gate, a Pixar or Disney threshold, a live-action VFX breakdown, or a real doorway. A user-provided screenshot of search results is a starting point. Open the individual sources.
3. Inspect the actual image, still, or relevant video frame with an image-capable browser or tool. Use web search and source pages to locate material, then zoom or step through the specific moment if needed. Captions and summaries alone give context. If you cannot access a visual in this session, open another result or report the missing evidence and mark any design idea provisional. Record only visually inspected references in the validated board.
4. Keep the strongest distinct references. For each, record the title, source link, direct still or clip link, frame or image location, your visual observation, and exactly how the idea changes this shot. Prefer official galleries, studio clips, or VFX breakdowns, then attributed editorial stills. Use fan art as an attributed concept reference when it adds a distinct idea. Link research images rather than committing copies of them.
5. Develop an original design from those principles. Choose a silhouette, materials and color, activation motion, local light treatment, and staging. Golden Pencil shots 1–4 remain the baseline for the lighting and materials and a primary reference for action, camera angles, and expressions. Adapt the ideas to the approved blocky characters and the scene's own story, palette, and scale.
6. Write the board JSON under `local/` or `build/`. Validate and export a review copy with `python -m leoblox moodboard <board.json> --out <board.md>`. Use `brief --moodboard <board.json>` to carry the research into the director handoff. Carry the selected design and reference IDs into the real shot plan with the camera, action, and frame ranges from the project.
7. Review the blocked shot at phone size. Check the focal subject, character expression, contact or crossing, and effect readability. Call out which reference-driven choice changed the shot and what still needs a visual check.
