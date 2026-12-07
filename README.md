# LeoBlox Animation Pipeline

Build, direct, and review Roblox-style shots in Blender using your existing R15 rigs, faces, set dressing, and Eevee look. The pipeline combines a local script and timed transcript with a shot plan, applies explicit camera and pose directions on a new `.blend`, and verifies important actions on the evaluated scene.

## Setup

- Python 3.10 or later. Blender 5.2 verified with its bundled NumPy. Use FFmpeg for optional motion previews.
- Assemble the character with the Roblox Avatar Marketplace items and PaintRig-InfEdit face layers. The asset guide lists Leo's exact shirt, pants, and hair IDs and the Golden Pencil face recipe. Pack or resolve the textures in the prepared Blender scene. [Character and expression sources](docs/character-assets.md)
- Use Golden Pencil shots 1–4 for graphics, lighting, actions, camera angles, and expressions. The Elemental Power hook and plaza are additional action references. [Reference guide](docs/look-references.md)

## Preview the Golden Pencil example

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$golden = 'C:/path/to/Golden_Pencil_All_81_Shots_1080p60/scenes_anim'
$catalog = Get-Content -Raw examples/look-references.json | ConvertFrom-Json
$opening = $catalog.reference_sets | Where-Object id -eq 'golden_pencil_opening'
foreach ($shot in $opening.shots) {
    python -m leoblox preview --blender $blender --blend (Join-Path $golden $shot.file) --plan $opening.direction_plan --shot $shot.id --out "build/golden/$($shot.id)"
    if ($LASTEXITCODE -ne 0) { throw "Preview failed for $($shot.id)" }
}
```

The [shot plan](examples/golden-pencil-opening.json) identifies the visible performance and camera choice frame by frame. Use the finished Golden Pencil cut for the approved appearance and sound. The commands render each `.blend` with its saved camera and render engine for an editable-scene review.

## Preview the Elemental Power opening action reference

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$hook = 'C:/path/to/S00 Hook (shots 1-3) V7.blend'
python -m leoblox inspect --blender $blender --blend $hook --out build/elemental-hook/source.json
python -m leoblox preview --blender $blender --blend $hook --plan examples/elemental-hook.json --out build/elemental-hook/review
```

## Run the optional plaza contact test

From the repo root in PowerShell, set `$blender` and `$scene` to your local paths.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$scene = 'C:/path/to/S01 Plaza hook (shots 3-7) ANIM.blend'
$plan = 'examples/plaza.json'

python -m leoblox validate $plan
python -m leoblox inspect --blender $blender --blend $scene --out build/plaza/source.json
python -m leoblox audit --blender $blender --blend $scene --plan $plan --out build/plaza/before.json

python -m leoblox build --blender $blender --blend $scene --plan $plan --out build/plaza/candidate.blend
python -m leoblox compare-look --blender $blender --blend build/plaza/candidate.blend --baseline build/plaza/source.json --out build/plaza/look.json
python -m leoblox audit --blender $blender --blend build/plaza/candidate.blend --plan $plan --out build/plaza/after.json
python -m leoblox preview --blender $blender --blend build/plaza/candidate.blend --plan $plan --out build/plaza/review
```

Review images are indexed by shot, source frame, and beat in `review/index.json`. Add `--motion` to render contiguous PNG frames plus an MP4 per shot at the scene's native frame rate. This review clip is silent. The shot plan keeps the audio cues ready for editorial. All work products are in ignored folders by default.

`audit` returns `2` when an authored check needs review. That is expected on the plaza's original touch. The look comparison returns `2` if a monitored section differs. A successful audit is evidence about the checks you specified. Review the rendered image and motion to approve the shot.

## Research a new design or shot

In Claude Code, run `/visual-research` and describe the effect, prop, location, or reveal. Claude searches for real film, anime, art, or design imagery, opens the relevant frames, and records the visual decisions that apply to your scene. The board keeps Golden Pencil as the graphics baseline and connects outside ideas to your own design and staging.

```powershell
python -m leoblox moodboard examples/portal-moodboard.json --out build/portal/moodboard.md
```

Add `--moodboard <board.json>` when generating a director brief to include that research in the shot-planning context. [Research workflow](docs/visual-research.md) · [Portal example](examples/portal-moodboard.json)

## Start with a new script

```powershell
python -m leoblox transcript local/voiceover.srt build/project/cues.json --fps 30 --first-frame 1
python -m leoblox inspect --blender $blender --blend $scene --out build/project/source.json
python -m leoblox brief --script local/script.txt --cues build/project/cues.json --inventory build/project/source.json --out build/project/director.json
```

Open this repo in Claude Code so it picks up `CLAUDE.md`, then point it at `director.json`, [the directing workflow](docs/direction.md), and [the Golden Pencil opening plan](examples/golden-pencil-opening.json). The brief includes Golden Pencil first for graphics and performance. Attach the finished opening for visual matching. See [research and sources](docs/research.md) and [the plaza contact test](docs/plaza-pilot.md).

## Plan fields and limits

- Shot ranges are `[start, end)` on the Blender timeline. Check windows include both endpoints and support half frames. `beats` name the frames to render and give animation, VFX, and editorial a shared cue.
- Framing checks project an object origin or bone endpoint into the camera. `tolerance` is the fraction of each edge to reserve. Set `occlusion: true` to check for an intervening mesh and give it an `ignore` array for transparent or decorative geometry you have reviewed. Ray tests do not model material transparency, depth of field, or the visibility of an entire silhouette.
- Contact checks compare two anchors, or compare a bone or object anchor to an evaluated prop surface using `surface: true`. A bone anchor can name `head_tail` and an optional bone-local `offset`. Distances are in Blender units. `mode: "any"` suits a single touch in a narrow window. The default checks every sample in the window, which suits a hold. The anchor is a proxy, so a rendered view is part of contact review.
- A `plant` check compares a foot anchor to its position at the start of the authored interval. Use short known planted intervals, not a full walk cycle. This version measures drift and provides a hand-reach solver. It does not auto-lock feet.
- A `reaches` entry takes a contact check label, a `[start, peak, end]` ramp, the FK rotation bones to use, and a per-bone `max_degrees`. It layers a bounded correction onto a baked FK action and keeps the first and last poses. It leaves live IK and active NLA rigs for their native controls. Use `pose_keys` for individually authored channels, with Euler rotations in radians or quaternions in Blender `w,x,y,z` order.
- `camera_keys` describe position, look-at target, and lens per key. A camera override requires the existing shot boundary markers (or the scene end). It creates a new camera in the candidate, using the source camera data as a starting point. Use one key for a locked camera and several for motion. Review focus and lens behavior on the camera copy.
- `build` compares the saved scene's evaluated light values at integer frames, appearance settings, and world, compositor, and material graph snapshots before saving. This guards the settings the tool inspects. Moving a character can still change its shadows or how it catches light. Use baseline/candidate previews to judge the result under the original lighting.
