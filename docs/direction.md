# Directing from the script and voice-over

Use the voice-over transcript with production timings. Keep the Hindi or English wording verbatim and plan visual beats around the spoken emphasis and pauses. The script establishes the story. The timing tells you when the viewer can process the action. Treat inferred emotion as an editorial decision and express it through something the audience can see.

## Turn each beat into a shot

1. Identify what changed and what the character wants. Decide which detail the viewer must see to understand the change. Write the change as a cause and effect, such as Leo touches the stone, so the stone reacts.
2. Choose a pose that expresses intention, a pose for the action, and a reaction the cut has time to show. Use the existing facial expression library, head direction, weight, and timing. Keep the number of competing motions low during the key action. For a dialogue beat, decide whether the audience needs the speaker, the listener, or what they are looking at.
3. Use a wider shot to establish positions, a medium shot for gesture or relationships, and an insert when a small detail changes the story. Identify the preferred eye target before and after the cut. Preserve screen direction and eyelines across the action. Motivate a camera move with a reveal, a change in perspective, or a subject it must follow. For precise contact, test a locked camera first.
4. Enter named beats at actual scene frames. Plan the sound at each event. For a new sound edit, resolve the timing against the final VO. Preserve the scene's native frame clock. Keep stronger effects away from the center of attention until the action that triggers them has read.
5. Select checkpoints for automatic checks and separate frames or clips for judgment. For unavoidable choices, draft two modest framing candidates and keep the version that makes the action easiest to understand.

## Review at three stages

| Stage | What to look for |
| --- | --- |
| Blocking | Watch the rough poses on the cut timeline. At thumbnail size and with sound off, can you tell who acts, what changed, and what the character feels? Does the setup make the impact understandable? |
| Motion | Play it twice, once silently and once with VO. Check held contacts, foot plants, elbow flips, pop-through between keys, weight shifts, facial changes, and continuity through the cut. Scrub any suspicious frame and the adjacent frames. |
| Render | Use the existing Eevee scene as the appearance source. Compare the baseline and candidate for the same beat. Check that the hand stays readable through the aura, the audience can see where it touches, and the reaction holds long enough to register. |

## Prompt for Claude

Supply the generated local brief, this document, and `examples/golden-pencil-opening.json`. Use this prompt with the assistant you use for directing.

> Use the attached brief to draft one valid shot plan as JSON in the example's format. Every shot must have one primary story change and a visible proof of it. Infer the character's intention from the surrounding script, then show it in an observable pose, look, motion, or reaction. Time the action against the actual VO cues. Specify the cut, focal subject, framing, reason for camera movement, screen direction across the cut, and sound beats. Favor clarity when multiple things happen on one voice line. Use only rig, object, and camera names in the inventory. Propose a check for each vital contact or framing beat. For a first pass, preserve existing scene cameras and keep pose, camera, and reach overrides absent until you have audit or preview evidence. Return the JSON and a short explanation of which moments need visual review.

For revision, attach the report and actual preview frames or motion clip. Ask for the smallest change that solves the visible problem. Numeric checks report geometry or projection. An agent reviewing the actual image still needs to judge acting, readability, and aesthetics.
