# surfingsim

Slow-motion "surfing t'ai chi". Stand in front of your webcam, watch your avatar ride a wave from behind, and mirror the glowing ghost doing each surfing move.

**Play:** https://fushigidane-1.github.io/surfingsim/ (Chrome on a computer with a webcam, about 2.5–3 m back so your feet are in view)

- Body tracking: MediaPipe Pose Landmarker in the browser. No install, and video stays on your machine.
- The game surfs the wave on a set line: bottom turns at the bottom, top turns in the top third, re-entries at the lip in the pocket, pumps down the line, cutbacks and rebounds on the shoulder. You copy the body; scored on joint angles (head, torso, arms, legs).
- Two kinds of wave, as at Snapper Rocks on different days: barrelling (steep face, a lip that throws a tube you can ride in) and crumbly (softer face, crest spills down the front). Each new wave picks one; a button switches.
- Board direction and rail come from the line itself. "New wave" builds a different sequence of moves from the same rules.
- Chase camera behind the board (Kelly Slater's Pro Surfer style), plus a view from the beach.
- v5: wave size, rhythm and body positions matched to Kelly Slater footage at Snapper Rocks (frames every 0.5 s).
- v6: the expert's body positions are measured from that footage with the pose tracker (`poselab.html`), rebuilt on the avatar with feet on the board; default camera is a long lens from the beach, like the footage.
- "Watch an expert" runs without a camera: the avatar matches the ghost exactly, to check the model of good surfing.

Versions: `index.html` is the latest. Older builds are kept as `v1.html` … `v16.html`.

How the surfing and waves were measured from footage: see [ANALYSIS.md](ANALYSIS.md) (method), `data/kelly_snapper_frames.csv` (every frame, labelled and measured) and `tools/` (the analysis code).
