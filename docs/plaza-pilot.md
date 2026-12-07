# Plaza contact test

This test covers shots 3–7 from the separate plaza file, with the test plan focused on the walk-up and orb touch. The project's look references are documented in [Opening-shot references](look-references.md).

Verified with Blender 5.2.3 on the Part 1 animation-pack version of the Stonevale plaza scene. The plan covers the walk-up and orb touch. Frame 122 is the planned touch and glass tick.

| Check | Source | Candidate |
| --- | --- | --- |
| Wrist-tip proxy to evaluated stone surface at frame 122 | 0.089 Blender units | 0.082 Blender units |
| Framing checks | 4 of 4 pass | 4 of 4 pass |
| Scene look comparison | Baseline | Monitored sections match |

The contact check still requires review against the 0.035-unit threshold. The arm-only solve is bounded because the arm is already almost fully extended. A broader upper-body change moved a rig-linked light and the look guard rejected it. The alternate close-up gives the viewer more of Leo's arm and face. The aura still crosses the contact area, so render review remains necessary even with passing framing checks.

The earlier scene authoring script used the lower-arm tail as its hand anchor. The shipped audit uses the wrist tail because the rig has a wrist bone that extends visibly beyond the lower-arm tail. A wrist-to-surface value is a useful proxy for a target miss. Use the rendered shot to review the apparent contact point and whether the audience can see the reaction.
