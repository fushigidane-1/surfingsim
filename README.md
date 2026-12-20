# surfingsim

Slow-motion "surfing t'ai chi". Stand in front of your webcam, watch your avatar ride a wave from behind, and mirror the glowing ghost doing each surfing move.

**Play:** https://fushigidane-1.github.io/surfingsim/ (Chrome on a computer with a webcam, about 2.5–3 m back so your feet are in view)

- Body tracking: MediaPipe Pose Landmarker in the browser. No install, and video stays on your machine.
- Drill: stance → compress → bottom turn → extend → top turn → reset, scored on joint angles (head, torso, arms, legs).
- Chase camera behind the board, in the style of Kelly Slater's Pro Surfer. Your shoulders and hips turn the board.
- "Watch an expert" runs without a camera: the avatar matches the ghost exactly, to check the model of good surfing.

Versions: `index.html` is the latest. Older builds are kept as `v1.html`, `v2.html`, `v3.html`.
