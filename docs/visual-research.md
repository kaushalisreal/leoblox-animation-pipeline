# Visual research and moodboards

Before blocking a new design or a key reveal, research the specific problem the scene needs to solve. For a portal, search separately for the silhouette, the activation motion, and camera staging that makes somebody crossing it readable. For a location, costume, or action insert, look for images that solve the relevant scale, shape, material, or composition problem.

In Claude Code, use `/visual-research` with a short description of the scene. The project's directing instructions also point Claude to the skill when it introduces a new design. Web search finds candidates. Claude needs an image-capable browser or viewing tool to inspect the source still or clip. If a visual is unavailable, use an accessible alternate and identify where evidence is missing.

## What to capture

| Field | Example for a portal |
| --- | --- |
| Story intent | Show an ordinary place changing and a character making the decision to cross. |
| Source and visual | Record an attributed source page plus the exact still or clip, with a caption location or timecode. |
| Visual observation | The small character gives the opening scale, the floor gap clarifies blocking, or the bright edge keeps the silhouette readable. |
| Shot application | Use a three-quarter wide to establish the opening and distance, then use a close angle for the eye reaction. |
| Original design | Choose the new silhouette, color and material, activation, light, and staging from ideas that fit the scene. Keep Golden Pencil as the baseline for graphics, character acting, camera angles, and expressions. |
| Review question | At phone size, can you see the character, what changed, and where the action happens? |

## Record and hand off the research

Start with the [portal example](../examples/portal-moodboard.json). It uses a *Solo Leveling* gate for scale, a *Monsters, Inc.* vault still for a readable threshold, and an *Avengers: Endgame* VFX still for the bright edge. The result is a squared corridor seam with its own materials, activation, and crossing beats.

```powershell
python -m leoblox moodboard examples/portal-moodboard.json --out build/portal/moodboard.md
python -m leoblox brief --script local/script.txt --cues build/project/cues.json --inventory build/project/source.json --out build/project/director.json --moodboard examples/portal-moodboard.json
```

The review board links to the source imagery. The brief carries the observations and selected design into shot planning. Translate its proposed beats into the project's actual shot IDs, camera moves, action, expression, and frame timings. The CLI verifies the board structure, linked reference IDs, and graphics baseline. The agent verifies the visual evidence and fit for the story before it writes the Blender directions.
