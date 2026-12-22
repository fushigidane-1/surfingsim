# How Kelly Slater's surfing was measured

This file records how the body positions, wave positions and wave shapes in the game were measured from real footage, so the analysis can be repeated, checked or extended.

## Source

- **Video:** "Kelly Slater | Surfing at Snapper Rocks, Australia." by Dan Scott, YouTube, `https://www.youtube.com/watch?v=rXczo_g_YgA`. It is 171 s of 1080p footage, filmed mostly from the beach with a long lens, with some close-ups and a short clip filmed from the water.
- **Surfer:** Kelly Slater rides regular foot (left foot forward). Snapper is a right-hander, so he surfs frontside. From the beach he mostly travels to the left of the picture, with the breaking part of the wave to his right.
- **Wave photos:** the barrel lip was checked against Wikimedia Commons photos of barrelling waves (search "barrel wave surfing tube"), especially the ones looking into the tube from down the line.

## Tools

| Part | What it does |
|---|---|
| `poselab.html` (in this repo, served by GitHub Pages) | Loads Google MediaPipe Tasks Vision 0.10.14 `PoseLandmarker` with the **heavy** model. It receives a video frame by `postMessage`, runs the tracker on the full frame and then again on a 2× crop around the person, and sends back the 33 landmarks. |
| The browser tab with the YouTube video | Holds the video. A small helper script seeks the `<video>` element, draws the frame to a canvas and sends it to the lab. |

Why it's set up this way: YouTube's security policy blocks loading MediaPipe into the YouTube page itself, and pop-up windows are blocked. So `poselab.html` runs in an `<iframe>` inside the YouTube tab, and frames go across by `postMessage`.

Each frame result is stored as `poses[t] = {t, ok, img, world}`:
- `img`: the 33 landmarks in video pixels (1920×1080), each `[x, y, visibility]`.
- `world`: the same landmarks in metres, centred on the hips, in the tracker's own camera-aligned frame. The tracker's y points down and its z points away from the camera. Everything below flips both: x stays, up = −y, towards the camera = −z.

Landmark numbers used: nose 0, ears 7/8, shoulders 11/12, elbows 13/14, wrists 15/16, hips 23/24, knees 25/26, ankles 27/28. Odd numbers are the subject's **left**.

## Step 1: Sample the whole video

- **Every 0.5 s from 8 s to 170 s,** 325 frames in all. The first passes used 0.5 s near the moves being studied and 1 s elsewhere; the gaps were filled later.
- **Tracked:** the tracker found a person in 277 frames.

## Step 2: Label every frame by eye

- **Contact sheets:** I made sheets of 24 frames, each cropped to a square around the tracked hips (half the frame height), with the time printed on it.
- **Labels:** I looked at every sheet and gave each frame one label.

| Label | Meaning | Frames |
|---|---|---|
| T | Trim or pumping along the face, including riding tall in the foam | 88 |
| B | Bottom turn: from the crouch at the bottom to driving back up the face | 45 |
| S | Top turn or snap at the lip | 47 |
| L | Landing or riding out of a turn, compressed, often in the foam | 61 |
| C | Cutback, carving back towards the foam (127–129.5 s) | 6 |
| BR | Barrel, partly hidden by the lip (95, 96 s) | 2 |
| F | Filmed from the water in front (158.5–164.5 s); left out because the camera is on a different side | 13 |
| X | Not Kelly, or not surfing: a bystander on the rocks (110.5–112.5 s), other surfers (62, 62.5, 124, 124.5, 126, 131 s), paddling (81.5, 82 s), or nobody visible (36.5, 95.5 s) | 15 |

The exact frame lists for each label are in the code that builds the poses (`CAPTURED` in the game file, `frames:` on each entry).

**Lesson:** in earlier versions, the bystander frames at 110.5–112.5 s were mixed into "whole video" statistics. Always label before averaging.

## Step 3: Put each frame into the board's frame

The camera sees Kelly from many angles: back to the camera on the face, chest to the camera at the top of a turn. A position measured in the camera's frame therefore mixes his body shape with which way the board happens to point. In v6–v14, each move was copied from one frame in the camera's frame, and that is what produced the weird top turn arms in v14.

So every frame is turned into the **board's frame**, worked out from his ankles:
- **Origin:** halfway between the ankles.
- **Nose direction:** from the right (back) ankle to the left (front) ankle, flattened to horizontal.
- **Axes:**
  - **+X** points to the back foot, so the nose is −X.
  - **+Y** is up.
  - **+Z** is his heel side, so he faces −Z, which is up the wave face when riding normally.
- **Scale:** every frame is scaled so that Kelly's leg length (hip to knee to ankle, average of both legs) equals the avatar's (0.87 m). Then the ankle height (0.08 m) is added so +Y is measured from the soles.
- **Frames left out:**
  - Frames where any hip, knee or ankle has visibility under 0.5 can't define the board, so they're dropped. For top turns and snaps the limit is 0.3, and for cutbacks 0.2; those moves have few frames, and the feet are often in spray.
  - Frames where the ankles end up closer than 0.35 m apart (after scaling) are also dropped. That happens when the camera looks along the board, so one ankle hides behind the other and the nose direction is guesswork. Examples are 91 and 107 s, the two deepest bottom turns, which came out as leaning "90° towards the heels" when the picture plainly shows him leaning towards the nose.
  - Frames where the hips come out lower than 0.3 m are dropped as failed fits (for example 11.5 s).

**Limitations:**
- **Depth:** one camera judges depth poorly, so the nose direction from the ankles is only roughly right. Averaging many frames helps.
- **Rail tilt:** the ankles show the board's direction but not how far it's tipped on its rail. In bottom turns, landings and cutbacks, the board is well over on its rail, so the upper body's lean towards the toes or heels includes that tilt. The game tilts the rider with the board separately. To avoid counting the tilt twice, the toe-to-heel offset of the head, shoulders and arms from the hips is reduced: to 60% for the drop and 50% for the bottom turn, landing and cutback.
- **Head:** from the beach the tracker can't see his face (he usually faces away), so head and eye direction are not taken from it. They are set by `placeHead()` from coaching, limited to a neck that can't break (see v9).

## Step 4: Group frames by move and take medians

- **Groups:** labelled frames are grouped by the pose the game needs. The thresholds use knee angle, the angle at the knee between thigh and shin (180° = straight).

| Game pose | Frames used (usable after the filters) |
|---|---|
| `trim` | all T (31) |
| `tall`, `pumpUp` | T with knees at least 155° (12) |
| `ride`, `exit` | T with knees under 148° (14) |
| `drop` | all B (7) |
| `bottom` | B with knees at or below the B median, 119° (4: 65.5, 74.5, 85.5, 132 s) |
| `project` | B with knees above that (3: 18.5, 26.5, 139.5 s) |
| `top` | S frames that are top turns, picked by eye from 42, 58.5, 88, 92, 100.5, 104, 116.5, 123, 133, 137, 140 s (5 usable: 42, 88, 100.5, 137, 140 s) |
| `snap` | S frames that are snaps or re-entries, picked by eye (6 usable: 8, 30.5, 54.5, 65, 108.5, 143.5 s) |
| `land` | all L (10) |
| `carve` (cutback) | C (2 usable: 127.5, 128.5 s) |

The exact frame list behind each pose is in its `frames:` field in `CAPTURED`.

- **Medians:** for each pose, each joint's position is the **median** of that joint across the group's frames, taken separately for x, y and z. Medians ignore the odd frame where the tracker gets an arm badly wrong.
- **Corrections after the medians** (each is noted on its `CAPTURED` entry):
  - **Rail tilt:** for `drop`, `land` and `carve`, the toe-to-heel offset of the head, shoulders and arms from the hips is halved, so the game doesn't count the board's tilt twice (see Step 3).
  - **Top turn hip height:** `top` is lifted 0.15 m. At the top the board is pitched up, so his hips measure low relative to his ankles (0.47 of leg length). All S frames have a median of 0.62, and the lift brings `top` to 0.64.
  - **Bottom turn lean:** in `bottom`, the trunk is turned to lean 50° towards the nose. The usable bottom turns measure about 34°. The two deepest ones (91 and 107 s) can't be put in the board frame, but their lean from upright doesn't depend on it and is 76–83°. 50° sits between them. In v11, Luke found 70°+ too bent over in the game.
  - **Lean limit:** to allow that lean, the lean limit in `anatomical()` now allows up to 20° more bent than typical for the hip height, instead of 8°.

## Step 5: Fit the measured pose onto the avatar

`SHAPE` in the game turns each measured pose into the avatar's pose:
1. **Hips:** they are centred over the board (side to side within ±0.12 m, front to back to 25% of the measured offset). This removes the remaining depth error but keeps his shape.
2. **Trunk limits (`anatomical()`):** hip turn −20° to 65°, hip tilt ±12°, twist between hips and shoulders −35° to 45°, shoulder tilt ±25°. The arms turn with the shoulders.
3. **Trunk lean:** this follows how low the hips are, as Kelly's does (from v11): about 46° from upright in a deep crouch (hips at 0.64 of leg length), 33° at medium height (0.77), and 22° standing tall (0.92). It may be 10° more upright or 8° more bent than that.
4. **Feet and knees:** the feet are pinned on the board at a 0.6 m stance, with the front foot turned about 35° and the back foot about 12°. The knees are re-solved to keep the legs the right length, with the front knee towards the nose and the back knee pinched in.
5. **Segment directions:** every body segment keeps Kelly's measured direction but takes the avatar's length.

## Step 6: Check against the footage

- **Same measurements on the game:** `window.__shapes()` (game file) and `__feat` (`tools/feat.js`) compute the same measurements on the game's poses as on the footage. These are: knee angle, hip height as a fraction of leg length, trunk lean, which way the shoulders and hips point relative to the board, shoulder tilt, each hand relative to its shoulder, and stance width. Compare them with the table below.
- **By eye:** render each pose in the free camera next to footage frames from its group.

### Kelly's medians by move, compared with the game (v16)

Per-frame numbers for every frame are in `data/kelly_snapper_frames.csv`. These are the label, whether the legs are visible, whether the board frame worked, knee angle, hip height, trunk lean, which way the shoulders and hips point, and stance.

Knee angle: 180° = straight. Hip height: hips above the soles as a fraction of leg length. Lean: trunk angle from upright.

| Pose | Kelly: hip height | Game v15 | Game v16 | Kelly: lean | Game v15 | Game v16 |
|---|---|---|---|---|---|---|
| Trim | 0.88 | 0.78 | 0.88 | 27° | 41° | 27° |
| Bottom turn | 0.69 | 0.50 | 0.69 | 34–83° | 36° | 50° |
| Top turn | 0.62 (all S) | 0.43 | 0.64 | 31° | 36° | 36° |
| Landing | 0.60 | 0.72 | 0.60 | 36° | 46° | 36° |

The biggest change: v15 had the expert crouched much too low everywhere (knees about 115° in trim against Kelly's about 145°), with hips turned to the limit (65°) against Kelly's 33°.

Knee angles in the game come out about 10° more bent than Kelly's at the same hip height. The game uses a fixed 0.6 m stance, a little wider than Kelly's measured median (about 0.57 m scaled), and the tracker tends to read legs straighter than they are.

## The turn at the lip, at 0.1 s (v17)

Luke pointed out that at half-second sampling the top turns were being missed. At around 15 s, for example, Kelly's front arm turns about 180° and his whole upper body opens to face the beach, and this happens three times in the first 20 s. A half-second grid catches at most one frame of a movement that takes under a second.

**Sampling:**
- **Events:** every frame labelled S (top turn or snap) was grouped into events (S frames less than 1 s apart count as one): 31 events.
- **Frames:** each event was tracked every **0.1 s**, from 1.2 s before its first S frame to 0.8 s after its last. That's 739 frames, of which 655 were tracked.
- **Cuts:** the video cuts between camera shots, and a pose must not be averaged across a cut. Each frame was shrunk to 32×18 grey pixels. A jump of more than 22 grey levels (out of 255) between consecutive frames marks a cut. Only the shot containing the S frame is used.
- **Glitch to avoid:** during one run YouTube autoplayed the next video in the same tab and the video changed under the script. Fix: switch off autoplay. Save the results to `localStorage` as you go, so they survive a reload. Afterwards, re-check every sampled frame's thumbnail against the right video; none had changed.

**Measuring in the camera's frame:**
- **Why:** in turns the feet are usually lost in spray, so the board frame often can't be built. The beach camera, though, looks roughly straight at the wave.
- **Axes:** x is to the right of the picture, which is towards the breaking part since he travels left. y is up. z is towards the camera, which is the beach.
- **Angles measured:**
  - **Chest direction:** the horizontal direction his chest faces, worked out from the shoulders and hips. 0° = facing the beach, 180° = facing the wave, +90° = facing down the line.
  - **Arm direction:** for each arm, which way it points (wrist relative to shoulder) and how far it is raised or lowered.
- **Lining up the turns:** τ = 0 is the first frame where his chest comes within 45° of facing the beach, having faced the wave (over 100°) within the previous 1.3 s. 22 events qualify. Angles are combined per 0.1 s step with a circular median.

**Kelly's median top turn (22 turns):**

| τ (s) | Chest | Front arm | Back arm |
|---|---|---|---|
| −0.8 | 155° (faces the wave) | down the line, 14° below level | back towards the breaking part, 15° below level |
| −0.5 | 139° | starting to swing across, 28° below level | swinging forward |
| −0.3 | 92° (faces down the line) | swinging across, low (71° below level) | forward down the line, level |
| −0.1 | 55° | now pointing back towards the breaking part, 64° below level | forward, 5° below level |
| 0 | 36° | towards the breaking part, 47° below level | forward, 15° below level |
| +0.2 | 0° (faces the beach) | towards the breaking part, level | towards the beach, 27° below level |
| +0.3/+0.4 | about 0° | towards the breaking part, **raised 17–18°** | down by his side, about 30° below level |
| +0.6 | about 0° | towards the breaking part, 23° below level | 33° below level |

So over about 0.7 s his chest swings about 160°, from facing the wave to facing the beach. The front arm sweeps low across his body and comes up behind him, pointing back at the breaking part. The back arm comes forward and then drops to his side.

**What the board does:** in frames where the ankles are visible, the board's nose points down the line until τ ≈ −0.3 (about 90°). It's side-on to the camera at τ ≈ 0, and points back at the breaking part (−55° to −98°) from τ = +0.1 to +0.5. The board turns about 180°, and the body turns with it.

**How v17 does it:**
- **Board swing:** the game used to set the board's direction purely from the direction it travels, so it could never point back at the breaking part (that needs it to move back faster than the wave peels, 6 m/s). Each step of a move can now carry a `spin`, an extra swing of the board about the face's normal. For the top turn, spin is 80° at the turn and 150° just after, then 100°. For the re-entry, it's 90°, 150° and 115°.
- **Three new poses:** `reach` (τ −0.9 to −0.5), `turn` (τ −0.1 to +0.1) and `follow` (τ +0.2 to +0.4). Each is the median of the board-frame poses of the 0.1 s frames in that window. `turn` is lifted 0.15 m, as `top` is. In `follow`, the toe-to-heel lean is halved, and the back arm is set from the camera-frame result above because the joint median left it hanging.
- **Timing:** top turns and re-entries now run project → reach (0.4 s) → turn (0.35 s, the key moment) → follow (0.3 s) → land (0.4 s) → exit.
- **Check:** `tools/turn_profile.py` puts the game's chest and arm angles through a turn into the same camera frame, for the same τ steps. v17 matches Kelly's profile within about 20° at every step from −0.6 to +0.6 s, and the front arm rises above level at +0.2 to +0.3 s as his does.

## Motion over the water, and the body leading the board (v18)

Luke's notes on v17: the surfer seemed to go from moving forwards over the water to moving backwards, especially in the barrel stall and the re-entry. The stall also looked to be in the wrong place. And the torso didn't twist as much as Kelly's.

**What was wrong:**
1. **The water was stuck to the wave.** The scene is drawn in the wave's frame: the wave mesh stands still and the surfer moves relative to the curl. But the water's surface texture was fixed to the wave too. In reality the wave peels along the beach through water that stays put. So whenever the surfer slowed relative to the wave, he appeared to slide backwards over the water.
2. **The board could slide backwards.** v17 swung the board round at the lip (`spin`) without the board then travelling the way it pointed. For ~0.5 s it moved tail-first.
3. **Barrel stall:** before the barrel, the path rose to the top of the bottom turn and fell back with almost no speed along the wave. The board's direction comes from its velocity, so it swung to point at the beach, at about 1 m/s.

**What the footage shows:**
- **Method:** I measured how fast Kelly moves over the water, in the 0.1 s frames of the 22 turns. For each pair of frames 0.2 s apart, the code found a patch of water beside him and below his feet. It used patch matching (sum of absolute differences, ±40 px at 480×270) to find how far the water moved in the picture, which is the camera's pan. It took his own movement in the picture, measured at the midpoint between hips and shoulders, and subtracted the pan. The result was turned into metres using his trunk length (0.5 m). Patches with more than 15% whitewater, poor matches, and pairs across a camera cut were dropped.
- **Result:** this is noisy, with only 2–13 usable pairs per 0.1 s step. The median movement along the wave goes from moving down the line (about −4 m/s at τ −0.8) to roughly 0 at the lip, then +1 to +3 m/s **back towards the breaking part** from τ +0.1 to +0.8. He stays slow (under about 3 m/s along the wave) through the whole turn.
- **Board direction:** together with the board directions from the 0.1 s analysis (the nose points back at the breaking part from τ +0.1 to +0.5), this says the board really does travel back towards the breaking part after the turn, nose first. Because the wave peels at about 6 m/s, that carries him 3–5 m back into the foam, which matches the footage (he lands in the whitewater).

**What changed in v18:**
- **Water texture:** the ripples, flow lines and old foam now stream through the wave's frame at the peel speed (6 m/s), towards the breaking part. Only the whitewater itself stays with the wave.
- **Board direction:** this again comes only from the direction of travel, so it can't slide tail-first. It's averaged over the surrounding ~0.4 s, weighted by speed, so the pivot at the lip is spread out.
- **Top turn and re-entry paths:** rebuilt so the board rotates the way Kelly's does: down the line, then facing the beach, then back towards the breaking part. The peak of the turn comes just before the board stops moving down the line. Then the surfer moves back towards the breaking part at about 7 m/s relative to the wave (about +1 m/s over the water) while coming down the face. Then he races out.
  - **Where the turn happens:** the turn now happens 1.6–2.2 m ahead of the breaking part, since the turn carries him back into it. Top turns are 3–4.6 m ahead.
- **Front of the whitewater:** a low bore that builds up behind, so the surfer landing in it stays visible.
- **Barrel:** the surfer stalls high on the face with the nose still down the line, settles under the lip, and races out. When falling back relative to the wave, the run-in to any move is now limited to 3 m/s. The board always keeps moving forward over the water at 3 m/s or more, except at the lip of a turn.
- **Check (`tools/motion_check.py`):** over a whole ride on both waves, the board's nose is never more than 60° off its direction of travel. Speed over the water drops below 2.5 m/s only at the lip of top turns and re-entries.

**Torso twist:**
- **Twist between shoulders and hips:** measured from the footage (shoulder line against hip line, from the side), Kelly's twist goes from −17° before the turn to +20° after it. The game's already matched or exceeded that.
- **Body against board:** what was missing was his whole upper body turning **ahead of the board**. In the frames at τ −0.2 to 0 (for example 15.6–15.8, 103.8–104.0, 136.9–137.1 s), his chest and hips face the beach while the board still points down the line.
- **Fix:** the trunk (hips 80%, shoulders, arms and head 100%) now turns towards where the board will point 0.2 s later, by up to 45°. The feet stay planted and the knees adapt. The head turns 1.2× as far.
- **Result:** with this, the game's chest direction at τ −0.2/−0.1 is 112°/92°, against Kelly's 74°/55°; it was 145°/132° before.

## Where on the wave each move happens (v12)

- **Measurement:** for each tracked frame, the code scanned from Kelly's feet towards the breaking part of the wave (to the right of the picture) for the first column that is more than 35% whitewater. Whitewater means pixels with all colour channels above 175 and little colour difference between them, sampled from hip height down to the feet. Image distance was turned into metres using his leg length.
- **Results:** bottom turns happen 0–0.5 m ahead of the whitewater (median 0.3 m), snaps and lip hits 0.2–1.5 m ahead (median 0.9 m), and riding 0.1–1.3 m ahead (median 0.5 m).
- **Caveats:** spray from his own turns counts as whitewater, and frames with no whitewater in shot are dropped, so these distances lean short.
- **In the game:** distances are measured from the front of the breaking section. That is the start of the foam on a crumbling wave and where the lip starts to fall on a barrelling one (`EDGE`, `SPOT` in the game file).

## Wave shape (v8, v13)

- **Barrelling vs crumbling:** barrelling and crumbling waves are built from different cross-sections. Barrelling waves have a steeper face and a lip that throws. Crumbling waves have a lip that spills down the face.
- **Barrel lip (v13, from photos looking into the tube):**
  - The lip leaves the crest in one round curve and comes down to the flat water in front of the face, making a round-to-oval tube.
  - As the lip throws, it grows along that same curve, so its tip stays outside the tube.
  - The foam pile sits at the back of the tube.

## Repeating the analysis

1. Open the YouTube video in a browser tab and add an `<iframe>` with `poselab.html` to the page.
2. For each time, seek the video, draw the frame to a canvas, and `postMessage({type:'frame', t, url: canvas.toDataURL('image/jpeg', .92)})` to the iframe. Wait for its `{type:'done', t, res}` reply and store it.
3. Make contact sheets, label the frames, and run the board-frame and median steps above. The code for steps 3–4 is `tools/board_frame.js`.
4. Paste the resulting entries into `CAPTURED` in the game file, then check them with `tools/feat.js` and screenshots.


## Surf spots: Angourie Point (v20)

The game can now model more than one surf spot. Snapper Rocks stays as it was. Angourie Point is the first "digital twin".

**Sources:**
- **Satellite imagery:** Google Maps satellite view around 29.483° S, 153.366° E.
- **Drone and water footage:** "Australia has 21 Surfing Reserves, this is no. 2." by Raw Surfing (YouTube `gjm_fLT4Sao`), sampled every 4.5 s. Frames 7.5 s and 66 s are aerial shots of the whole point; 34.5 s, 70.5–84 s and 93 s show the wave from close up.
- **Surf guides:** Surfline, Wikipedia, NSW Government (Visit NSW), Beachsafe, Wannasurf and surf-forecast.com.

**What the spot is:**
- **The break:** a right-hand point break. It wraps round the tip of a small east-south-east-facing rocky headland, joined to the coast by a thin sandy neck, and peels north-west along the headland's boulder-lined north edge into a small, steep sandy bay. A rock shelf runs north towards Spookys.
- **Swell and wind:** it works on north-east to south-east swells, and is fast and hollow on east to north-east swells. Offshore winds are from the south-west. It is good at head high to double overhead and holds about 3–4 m.

**What the satellite image shows:**
- The surf line runs about 230 m from the tip of the point to the bay, following the rock edge about 15–40 m off it.
- The crests bend round the tip (refraction) and then lie roughly parallel to the headland's north edge.
- A shallow boulder and reef shelf sits between the breaking line and the land.
- At the 100 m scale bar, the headland is about 200 m across.

**What the footage shows:**
- The waves peel along a curved line that follows the boulders, so the breaking line is concave towards the land.
- Sets wrap round the tip in concentric arcs.
- On the day filmed, faces were about 1.5–2× a crouched surfer's height, steep and throwing, with thick lips and barrel sections.
- The headland is a low grassy knoll with a boulder apron and pandanus.

**How v20 builds it:**
- **Spots:** each spot (`SPOTS` in the game file) has a bend radius `R`, a height scale `hs`, a peel speed `C` and its own land.
- **Bend:** the wave is still built straight. Then every vertex of the wave, foam, lip curtain, rider position, board normal and peel direction is bent round a centre `R` metres towards the shore (`bendV`). Further down the line, the breaking line curves towards the land, as it does on a point. The rider's motion, the board's direction over the water and the peel all use the bent surface, so the physics and the expert's line still hold.
- **Angourie values:** `R` = 140 m (fitted by eye to the curve in the satellite image and drone shots), `hs` = 1.2 (faces about 3 m, a bit bigger than the Snapper day), `C` = 7 m/s (it is a fast point). The wave is barrelling by default (east to north-east swell).
- **The land, laid out in the wave's straight frame and bent with it:**
  - a boulder shelf just inside the trough along the headland;
  - a rock face climbing about 9 m to a grassy plateau with scattered clumps;
  - the tip of the point running out across where the wave starts, so the whitewater runs back to it;
  - the rocks giving way down the line (more than about 25–50 m from the breaking part) to a sandy bay backed by dunes and bush.
  - There are about 900 boulders (instanced) and about 400 bushes.
- **Whitewater:** on a point, it runs 40 m back towards the tip, against 26 m at Snapper.
- **Camera:** the long-lens camera stands up on the shore, 34 m high, looking down over the rocks.
- **Choosing a spot:** use the "Spot" button, or open the page with `#angourie`.

**Not modelled yet:**
- several waves per set;
- the inside "life and death" rock section at the end of the ride;
- Spookys;
- the left on the south side of the point;
- tide;
- how the wave's shape changes with swell direction, which is more hollow the more northerly the swell.

## Angourie rebuilt: the wave travels along the coast (v21)

**What was wrong in v20:** the land was laid out in the wave's frame and bent with it, so it travelled along with the breaking section. Only the water texture streamed. In reality the wave sweeps along a fixed coast at the peel speed, so seen from the rider the rocks slide past at about 7 m/s. The v20 point was also the wrong shape: a single curve of radius 140 m with a 9 m rock face, which is not what Angourie looks like.

**New sources:**
- **Shore footage:** "Angourie Point 03 January 2023" by Surfing Pills (YouTube `y_Tvia8J8eo`, 4 min 49 s), sampled every 11 s, plus close looks at 3, 26, 38, 84, 95, 107, 118, 153, 199 and 269 s. It is filmed from the shore and lookout north-west of the point, looking south-east, with the wave peeling towards the camera.
- **Satellite:** Google Maps satellite around 29.4815° S, 153.3655° E at about 1 m per pixel.

**What they show:**
- **The point:** a round knob about 150–200 m across, ringed by a wide, flat, dark rock platform about a metre above the water. The platform is scattered with boulders, and a short rocky slope climbs to a low grass-topped crown (roughly 10–12 m) with a few flat, wind-cut trees. It is not a cliff.
- **The wave line:** waves wrap tightly round the knob's north-east corner, with a radius of about 70–90 m (the heading turns about 50° in 60 m). From there the wave peels west-north-west along a near-straight low reef for about 250–300 m, about 20–30 m off the rocks. That stretch curves gently, about 20° over 290 m, so its radius is about 750 m.
- **The end of the ride:** a small sandy cove, Angourie Point Beach, sits behind the reef with dense coastal bush behind it. The wave runs out where the cove's beach swings out towards it.
- **Whitewater:** it surges over the platform and reef the whole time, not just behind the wave.

**How v21 builds it:**
- **The breaking line:** each spot now has a breaking line in world metres, set by its curvature by distance along the coast (`kappa(L)`). For Angourie this is 1/90 m⁻¹ round the corner (L > 0, the take-off at L = 0). It eases to 1/900 m⁻¹ over the next 40 m and stays there down the reef. Snapper is straight.
- **Fixed world, moving wave frame:** the land, open water and swell are fixed in the world. The wave's frame sits at L0 = −C·T on the line, so it starts at the take-off and moves down the line at the peel speed. Every frame, the straight wave is bent onto that stretch of the line: the wave, foam, lip curtain and rider (`rebend`, `bendV`). The land and water are then placed by the inverse transform (`placeWave`). The rocks, swell and water texture therefore slide past the rider at the peel speed, and the wave changes curvature as it leaves the corner.
- **Water:** the open water is in world coordinates for its swell and texture. Its ripples slosh about but no longer drift. The wave's own water texture is also fixed to the world (`uPeel = −L0/4`), and the Gerstner swell on both is worked out in world metres.
- **Land:** built on a 2 m world grid. Each point is placed by its distance from the waterline (25 m inside the wave line, swinging out to 6 m at the cove's end) and how far along the coast it is.
  - On the knob: platform, rocky slope, grassy crown.
  - Down the reef: a low reef mostly awash, a wet gutter, the cove's sand, then bush.
  - At the end: beach, then bush.
  - Instanced on top: about 1,400 boulders, 1,100 bushes and scrub clumps, and 5 flat-crowned trees.
  - A whitewater ribbon surges over the platform and reef.
- **Shore camera:** stands on the surfing-reserve lookout behind the cove, 24 m up, fixed in the world. It pans and zooms to keep a frame about 24 m tall around the rider, which gives the footage's long-lens look across the reef.
- **The broken wave:** it now fades out 26–45 m behind the curl instead of ending in a wall.

**Still not modelled:** several waves per set, swell lines wrapping round the knob, tide, the left on the south side, and Spookys.

## The crest meets the reef at an angle (v22)

**What was wrong in v21:** the wave's crest lay parallel to the reef. A crest parallel to the shore would break all along its length at once and close out. On a point break, the crest reaches the reef at an angle. The breaking point runs along the reef as the crest sweeps in, so the unbroken shoulder ahead of the surfer angles out to sea, and the whitewater behind has already rolled in over the reef. Both show in the Angourie footage (for example at 38, 95 and 107 s).

**The angle:** the peel speed C is the crest speed divided by sin(angle). Crests near breaking travel at roughly 5–6 m/s and Angourie peels at about 7 m/s, which gives roughly 40–50°. Fast, hollow points sit at the low end of the usual 30–60° range, so v22 uses **35°** (`alpha` in `SPOTS`). Add `?angle=NN` to the URL to try another value (for example `…/surfingsim/?angle=25#angourie`).

**How it's built:**
- **Turning the wave:** the straight wave is turned by the angle about the breaking section, then laid along the coast (`bendV`, `rebend`).
- **Speed over the water:** the wave frame moves along the coast, not along the crest. So the water speed is now subtracted along the coast direction (`coastDir`), and `headingAt` works in the coast's frame.
- **Swell lines:** the Gerstner swell lines on the water are turned to lie square to the crests (`uSwell`).
- **Snapper:** stays at 0°.

## Fewer exposed rocks towards the cove (v23)

The reef between the wave and Angourie Point Beach now sits mostly under water (about 0.45 m down), with only scattered heads breaking the surface, and it sinks further as it nears the cove. Boulders are mostly on the knob: the reef keeps about 15% of its old density, thinning out towards the cove and leaving none by the beach. The whitewater ribbon still surges over the submerged reef.

## A more natural beach (v24)

In v23 the cove's beach was a flat, single-colour strip with straight edges. A uniform row of bush sat behind it, and there was a step where the knob met the cove.

**What changed:**
- **The waterline:** where the sand meets the water now wobbles along the shore (`shoreD`).
- **The beach's shape:**
  - it shelves gently under the water;
  - a concave slope runs up to a berm about 2 m high;
  - hummocky dunes rise behind the berm;
  - the land then climbs gently into the hill behind, levelling off at about 9 m (`beachAt`).
- **Colours:**
  - a darker wet band at the water's edge;
  - dry sand with faint drifts;
  - patchy dune grass that thickens towards the vegetation line;
  - the vegetation line wobbles too (`vegS`);
  - scrub, then a dark bush floor.
- **Vegetation:**
  - low scrub grows in clumps and gaps along the top of the beach;
  - behind it, taller, denser coastal bush of varied size and colour;
  - 14 taller trees stand out of the bush.
- **Swash:** lacy foam runs up the sand and back, with a wavy leading edge.
- **The terrain itself:**
  - smooth shading instead of flat facets;
  - a 1.6 m grid;
  - the knob slopes down into the cove instead of meeting it in a step;
  - four smoothing passes remove seams where the nearest stretch of coast switches;
  - boulders and plants sit on the smoothed ground.
