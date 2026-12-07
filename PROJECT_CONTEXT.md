# PROJECT_CONTEXT.md

This is the source of truth for the project. Read it at the start of every session and update it whenever something significant changes.

_Last updated: 2026-12-05 (opposition team)_

---

## 1. Vision

A standalone football game built in **Unreal Engine 5.8**. It aims to be a serious alternative to FIFA/EA Sports FC, and its gameplay, responsiveness and footballing feel are inspired by **PES 2021**. PES 2021 is a reference for how the game should feel. It is not something to copy: all systems and assets are original.

- **Short term:** a high-quality, playable football experience with satisfying controls, realistic ball physics, intelligent player behaviour and meaningful tactics.
- **Long term:** a commercial Steam release, then possibly consoles and cross-platform multiplayer.
- **Approach:** a small number of excellent, reliable systems is better than a large game full of unfinished features.

### Core gameplay priorities
- Responsive, fluid movement with convincing acceleration, deceleration and turning
- Natural ball control and dribbling
- Realistic passing, shooting and crossing
- Physical challenges, tackles, interceptions and shielding
- Contextual animations
- Believable ball physics: spin, bounce, deflections
- Intelligent teammates and opposition
- Goalkeepers with convincing positioning and reactions
- Formations, player roles and team instructions
- A strong sense of weight, momentum and physicality

---

## 2. Current phase

**Reality (assessed 2026-12-04):** Phase 1 is mostly done and the Phase 2 and 3 prototype systems already exist. Nothing has been playtested by a human with a gamepad yet.

| | Status |
|---|---|
| UE 5.8 project, `Config/`, Git LFS rules | ✅ |
| Folder structure | ⚠️ Mostly `/Game/Football/{Blueprints (ball), Camera, Dev, Input, Materials, Physics, Player, UI}` and `/Game/FootballPitch/`. Six test drivers are still in `Player/` and `Blueprints/` instead of `Dev/` |
| Pitch | ✅ `BP_FootballPitch` (105×68 m surface with markings) plus two `BP_Goal`s, with goal and out-of-play rules in the GameMode (see §5) |
| Player movement, dribbling, kicking, ball physics, broadcast camera | ✅ Built and checked with scripted test drivers (see §5). **Not playtested with a real controller** |
| Goal detection, score, restarts | ✅ Simple version (2026-12-04) |
| Teammates, opponents, goalkeeper, real match loop | ⚠️ 2v2 plus keepers: you + 1 AI teammate vs 2 AI opponents (red) who press, tackle, pass and shoot; a keeper in each goal (§5 Opposition, §5 Goalkeeper). No formations, fouls, halves or full match loop yet |

### First-milestone checklist
- [x] Properly scaled pitch with goals
- [x] One controllable outfield player
- [x] Physically simulated football
- [x] Player movement and ball control, dribbling (scripted tests only)
- [~] Basic passing and shooting: you can shoot at a goal, but there's still nobody to pass to
- [x] Goal that detects a scored goal (2026-12-04)

---

## 3. Roadmap

Don't move on to a phase until the current one is stable.

1. **Foundations:** clean project, folder and naming structure, pitch/markings/goals/environment, docs, version control.
2. **Player and ball:** ball actor and physics, player character and movement (acceleration, turning, stopping), possession, dribbling, close control, player-ball interactions.
3. **Football mechanics:** passing, through balls, shooting, crossing; tackling, interceptions, shielding, first touches; animations and blending; goal detection; basic goalkeeper.
4. **Match gameplay:** multiple players and teams, player switching, positioning, formations, basic tactics, teammate and opposition AI, a full match loop.
5. **Advanced systems:** better AI and tactical awareness, advanced goalkeeping, player attributes, traits and styles, contextual animations, atmosphere and presentation.
6. **Multiplayer:** server-authoritative architecture, replication, matchmaking, lobbies, team selection, online 11v11; cross-platform later.
7. **Full game:** menus, settings, profiles, clubs, squads, customisation, progression and career, online and competitive modes, Steam release prep.

### First milestone: a playable prototype
- [ ] Properly scaled pitch
- [ ] One controllable outfield player
- [ ] Physically simulated football
- [ ] Player movement and ball control
- [ ] Dribbling
- [ ] Basic passing and shooting
- [ ] Goal that detects a scored goal

After that: a second player, then small-sided matches, then 11v11.

---

## 4. Folder structure

**Current (repo root):**
```
A_1st_Punt/
├── CLAUDE.md, PROJECT_CONTEXT.md
├── .gitignore, .gitattributes
└── Content/            Football/, FootballPitch/, Characters/ (Mannequin)
```

**Proposed `Content/` layout (to apply in Phase 1):**
```
Content/Football/
├── Core/        GameMode, GameState, PlayerController
├── Ball/        BP_Football, physical materials
├── Player/      BP_FootballPlayer, components (BPC_*), animation
├── Input/       Input actions (IA_*) and mapping contexts (IMC_*)
├── Pitch/       Pitch, goals, markings, materials
├── Maps/        Levels (L_*)
└── Dev/         Test rigs and debug actors: prototypes, never shipped
```
Naming: `BP_` Blueprint, `BPC_` Blueprint component, `ABP_` anim Blueprint, `BS_` blend space, `M_`/`MI_` material/instance, `L_` level, `IA_`/`IMC_` input.

---

## 5. Systems

List each system here: what it does, where it lives, what it talks to.

### Broadcast camera (2026-12-04)
- **`/Game/Football/Camera/BP_BroadcastCamera`**: an elevated side-on "TV" camera. Every frame it does two things. `UpdateTargets` reads the ball (found once at BeginPlay) and the owning controller's pawn. `UpdateCamera` builds a focus point by blending player→ball (`BallWeight`), adding a lead based on the ball's velocity (`LeadTime`, `MaxLead`) and clamping to the pitch (`FocusLimitX/Y`), then eases towards it (`FollowSpeed`). The camera distance grows with the player–ball spread (`SpreadZoom`) and ball speed (`SpeedZoom`) between `DistanceMin` and `DistanceMax`, eased by `ZoomSpeed`. The angle comes from `PitchAngle` and `CameraYaw`; the field of view is set on the `Camera` component (45°).
  - **Styles:** `TrackingFactor` = 1 (default) slides along the touchline at a fixed angle, PES-wide style, which keeps stick directions stable. Values below 1 hold the camera near `AnchorX` and pan like a real TV gantry camera. To make a preset, create a child Blueprint and change the `Camera|Tuning` defaults.
  - `shortcut:` framing only considers the ball and the controlled player. Once Phase 4 has teams, include nearby players and the team shape.
- **`/Game/Football/Camera/BP_FootballPlayerController`**: set as the `PlayerControllerClass` in `BP_FootballGameMode`. Each *local* controller spawns its own camera, so the camera is never replicated and works for online play and split-screen. On Tick it re-applies the view target, because the engine points the view back at the pawn on possession and respawn.
- **`BP_FootballPlayer`**: movement direction (`UpdateDesiredMovement`) and the power-bar billboard (`UpdatePowerBar`) now use `GetController → GetPlayerViewPoint` rotation (whatever camera the player is looking through) instead of `FollowCamera`. The old spring-arm camera is still on the pawn but unused. `IA_Look` and `IA_CameraZoom` currently have no visible effect.
- **Verified in PIE (2026-12-04):** the camera spawns and takes over the view, sits at −28° pitch / 90° yaw, and its focus and zoom values match the formula. After the ball was teleported, the focus eased to the target in about 1.5 s and the zoom eased slowly with no snap. No runtime errors. **Not verified:** how it feels with live stick input, or networked play.

### Ball control, dribbling and possession (`/Game/Football/Player/BPC_BallControl`, on `BP_FootballPlayer`)
- **The model:** the ball is always a free physics object (`BP_Football` adds its own rolling resistance, drag and Magnus effect). Dribbling is *touch-based*. Every `TouchInterval` (0.25 s), `TryDribbleTouch` sets the ball's velocity so it rolls `LeadDistanceWalk/Jog/Sprint` ahead (`ApplyTouch`), with small random error (`TouchRandomness`). Receiving uses `TryReceive`, then `FirstTouch` or `Trap`; heavier passes get worse touches (`FirstTouchQuality`). `ApplyAssist` is a weak sideways nudge. `UpdateSteering` bends the player's run towards a ball that's ahead (`bBallSteerActive` / `BallSteerYaw` on the player).
- **Possession** (`bHasBall`) is set by `FirstTouch` and `Trap`, and cleared by `SetPossession(false, bApplyLockout)`. Kicks call this in `BPC_Kicking.ExecuteKick`. Possession is also cleared automatically if the ball gets more than `LoseDistance` (260 cm) away or higher than `TrapMaxHeight`. `ReleaseLockoutTime` (0.4 s) stops an instant re-grab.
- **Control zone (`ApplyLeash`, added 2026-12-04):** runs every frame while the player has the ball, right after `ApplyAssist`. It defines a zone around the player in their facing direction: up to `LeashBehind` (−25 cm) behind, up to foot + current touch lead + `LeashSlack` (20 cm) ahead, and ±`LeashLateral` (35 cm) sideways. Inside the zone nothing happens, so touches and rolling behave as before. Outside it, a spring-damper (`LeashStiffness` 30, `LeashDamping` 11) eases the ball back, capped at `LeashMaxAccel` (3500 cm/s²). It changes the ball's velocity directly rather than adding a force, because `BP_Football.CheckForStop` puts a slow ball to sleep every frame, and a sleeping ball ignores forces.
  - It only applies once possession is **established**, meaning the last touch was a dribble or settle touch, not `FirstTouch`/`Trap`. A heavy first touch can still run away.
  - Debug values: `LeashAccel` and `LeashErr` (the State category).
- **Turnovers must be explicit:** a tackle, interception or other challenge should move the ball *and* call `SetPossession(false, true)`. Physics bumps on their own don't take the ball from an established dribbler, because the capped zone and the first-touch logic absorb them. This also suits a server-authoritative design: the server decides turnovers.
- **Test rig:** `/Game/Football/Dev/BP_DribbleTestDriver` (`shortcut:` dev only). To use it, drop it in the level and press Play. It teleports the player to x=−30 m, gives them the ball, and runs jog → sprint → hard stop → 180° turns → sprint reversal → 90° cut → zig-zag → sprint stop → a short pass → **approach** (ball placed 5 m ahead, player sprints onto it and keeps running for 3.5 s; replaced the old "regain" phase on 2026-12-04) → a simulated tackle → **nearmiss** (added 2026-12-05: loose ball 4 m ahead and 85 cm to the side; expect `has=true` near the end, which shows that ball attraction works). It logs `DRIBTEST <phase> has= d= ... lost=` every 0.1 s. Expected result: `has=true` on every phase until `afterpass`, then `lost=2` at the end (pass + tackle).
- **Verified 2026-12-04:** before the change, possession was lost at the first hard stop after a sprint. The ball rolled 2.8 m+ away within 0.5 s. After the change, no possession was lost on any move. The ball stayed at most 1.86 m away (during a sprint reversal), sat about 0.8 m in front when idle, and the zone stayed at 0 during straight-line dribbling. The pass and the tackle both released possession correctly. **Not verified:** how it feels with a real controller, receiving tests with the zone (the logic is unchanged until the first dribble touch), or frame rates below about 30 fps.
- **Shorter touches (2026-12-04, based on dimensions):** the player is 35 cm in radius and 180 cm tall; the ball is 11 cm in radius; the foot point is 30 cm ahead of the player's centre.
  - Touch lengths past the foot: walk 20, jog 35, sprint 80 cm (were 25 / 55 / 140).
  - `TouchReach` is 25 cm (was 40), so touches happen when the ball is actually at the foot.
  - Zone `LeashSlack` is 10 cm (was 20); `LeashLateral` is 25 cm (was 35).
  - `GetTouchPushSpeed` is the single place the touch length is calculated. It shrinks the length automatically, and because the touches and the zone both read it, they tighten together:
    - It uses the lower of the current speed and `TargetSpeed`, so it shrinks while slowing down.
    - It multiplies by `TurnLeadScale` (0.5) when the stick is 60° or more away from the facing direction.
    - It multiplies by `PressureLeadScale` (0.5) when another pawn is within `PressureMinRadius` (1 m), easing back to full at `PressureRadius` (3 m).
  - `UpdatePressure` runs after `SenseBall` every frame and stores `NearestOpponentDist`.
  - `shortcut:` "opponent" means *any* other pawn, including teammates, and it scans every pawn each frame. Once Phase 4 has teams, switch to opponents only and use a cheaper lookup.
  - Ball distance from the player's centre, same scripted test, old → new (average / maximum, cm):

    | Move | Old | New |
    |---|---|---|
    | Walk | 68 / 82 | 57 / 66 |
    | Jog | 89 / 111 | 67 / 80 |
    | Sprint | 106 / 168 | 80 / 111 |
    | Slowing from a sprint | 127 / 168 | 77 / 88 |
    | Sprint into a stop | 108 / 163 | 86 / 107 |
    | Zig-zag | max 103 | max 71 |
    | Jog with a player 1 m away | 87 / 101 | 59 / 64 |

    No possession was lost on any move; the pass and the tackle still release the ball.
- **Shot aiming relative to the goal + pass lock-on (2026-12-04):**
  - **New function `BPC_Kicking.ResolvePassAim(AimYaw, DistCm, PassType) → OutYaw, OutDistCm`.**
    - `ExecuteKick` calls it just before `ComputeLaunchSpeed`. Its outputs replace the aim yaw everywhere it's used (kick direction, body-angle error, one-touch angle error) and the target distance.
    - The values it worked out are kept in `LockYaw`, `LockDist` and `LockBestAngle` (in `Kicking|State`) for debugging.
  - **Shots** (`K_UseDistance` = 0: Shot, PowerShot and FinesseShot; plus ChipShot):
    - It picks the `BP_Goal` whose direction is closest to the aim.
    - **Replaced 2026-12-05 (stick-directed shooting, PES style):**
      - The stick ray is intersected with the goal line, and the aim point is that crossing, clamped to ± `ShotAimHalfWidth` (320 cm).
      - If the stick points past a post by no more than `ShotAimRange` (now **12°**, meaning "degrees wide of the post still pulled in"), the shot goes to the post-side point.
      - Further off, or pointing away from the goal, the shot follows the raw stick direction into space.
      - (The old version divided the stick angle by 45°, so a stick at the corner from 16 m moved the shot only about 0.9 m off centre, which looked like it followed facing.)
    - **Aim source** (`BPC_Kicking.UpdateKickAim`, called at the start of `ExecuteKick` and stored in `KickAimYaw`). This applies to passes too:
      1. the stick direction at contact
      2. else the stick direction when the button was released (`QueueKick` stores `QueuedAimYaw` / `bQueuedAim`)
      3. else the running direction (speed > 1 m/s)
      4. else the body facing
    - The stick deadzone is the existing `bHasMoveInput` (length > 0.1). The direction is camera-relative through `DesiredMoveYaw`, and keyboard uses the same `IA_Move`.
    - Body angle, speed, power and attribute errors are unchanged, so cross-body shots and sprint shots are less accurate.
    - **Test rig: `/Game/Football/Dev/BP_ShotTestDriver`** (`shortcut:` dev only). It logs `SHOT <phase> b= p= face spd aim lock err kc` every 0.05 s.
    - **Verified in PIE** (scripted stick, from about 13 m):
      - straight hit the centre (−45 cm); the left and right corners went to +343 and −393 (the latter just wide, from error)
      - stationary went to the corner, and sprinting to +350
      - facing away, with the body 33° from the stick, the shot still went to −302
      - a stick released after pressing shoot used the stored aim; a neutral stick while running went down the middle
      - a stick 50° off went into space
      - 0 errors; the pass suite gave the same assist weights and yaws as before
    - **Not verified:** keyboard and real controller (scripted input only), and goalkeeper (none exists yet).
    - (Original:) The stick's angle from the goal centre, divided by `ShotAimRange` (45°) and clamped to ±1, set a point across the goal: centre ± `ShotAimHalfWidth` (320 cm, so about 46 cm inside each post).
    - The shot is aimed at that point; for chips, the distance is set to it as well. Accuracy error (base, power, body angle, one-touch) is still added on top, so shots can still miss, just never wildly.
    - Height still comes from power through the existing loft lerp: a short press is low, full power is about 9°.
  - **Passes** (`K_UseDistance` = 1, except ChipShot): any other `BP_FootballPlayer` within `PassLockAngle` (30°) of the aim, more than 1.5 m away and within that pass's `K_MaxDist`, becomes the target. The closest by angle wins. Direction and distance are set to that player, so power no longer changes the length of a locked pass. **Superseded 2026-12-05 by pass assistance (below): the direction is now only partly bent towards the target, not snapped.**
  - `shortcut:` no teams yet. It locks onto the nearest-angle goal (either end) and onto *any* other player; switch to "attacking goal / own team only" once teams exist.
  - **Verified in PIE.** The player was teleported 15.5 m from the +X goal and the shot was triggered through the real kick queue; all four scored.

    | Shot | Shooter position | Aim | Power | Locked aim | Hits goal line at | Predicted |
    |---|---|---|---|---|---|---|
    | 1 | centre | 0° | 0.3 | 0° | y = 0 | y = 0 |
    | 2 | y = −800 | 0° | 0.3 | 21.3° | y ≈ −194 | y = −192 (the old code would have gone 4 m wide) |
    | 3 | centre | −60° | 0.3 | −11.7° | y = −320 | y = −320 (clamped inside the post) |
    | 4 | centre | +30° | 1.0 | 7.8° | y ≈ +213 | y ≈ +213 (28.9 m/s, 9.4° loft) |

    The dribble regression is unchanged: the pass still releases the ball, lost=2, 0 errors.
  - **Not verified:** shooting at the −X goal, and feel on a pad.
  - **How to test from outside in PIE:** `set_properties` only works on instance-editable variables, and each tool call lets one frame pass. To fire a kick: temporarily make `QueuedType`, `QueuedPower`, `QueueAge` and `bKickQueued` instance-editable, then set them **one per call** with `QueueAge` = 0 just before `bKickQueued` = true. Setting several in one call can silently skip some. The flags were switched back afterwards.
- **Pass partner:** replaced by the real AI teammate (see "Teammate, AI and player switching" below).

- **Firmer tapped passes (2026-12-04):**
  - **Why:** a tap of the pass button gives `MinChargePower` 0.15. With the old short-pass settings that meant a 7.6 m pass arriving at 3.5 m/s, launched at about 6 m/s: a soft roll.
  - **Change:** on `BPC_Kicking`, both the class defaults and the `BP_FootballPlayer` component template, `K_MinDist[ShortPass]` 4→10 m and `K_ArriveSpeed[ShortPass]` 3.5→6 m/s.
  - **Launch speed, worked out from `GroundPassSpeed`:**

    | Charge | Before | After |
    |---|---|---|
    | Tap (0.15) | 6.0 m/s | 9.4 m/s |
    | Half (0.5) | 8.3 m/s | 11.0 m/s |
    | Full (1.0) | 11.3 m/s | 13.3 m/s |

    The maximum range is still 28 m. Shots, long, lofted and through passes are unchanged. `MinChargePower` is shared by every kick, so it was left alone.
  - **Verified in PIE** with the dribble driver's pass at power 0.15 (driver set back to 0.5 afterwards): the gap between ball and player after 2 s was 13.4 m, against 7.8 m with the old values.
  - **Not verified:** feel on a pad, or reception by a teammate (there are none yet). Shorter than about 10 m now means a firm pass, not a soft lay-off.

- **Responsive turning with the ball (2026-12-04):**
  - **Why:** in the test log, after a 90° stick change the body stayed about 95° off for 0.3–0.4 s. Ball steering (`UpdateSteering`) held the player on the ball whenever it was within `SteerCloseRange` (130 cm), which was nearly always, so the stick was only obeyed after the next touch. Touches came about once every 0.6 s at jog and once a second at sprint.
  - **What changed:**
    - **Steering** now only makes small corrections. It's active only when the stick is within `TurnTouchAngle` (35°) of the ball's direction: the old −0.34 fixed number became `Cos(TurnTouchAngle)`, and `SteerCloseRange` is 0, which turns off the close-range override. Bigger stick changes turn the body at once.
    - **`TryDribbleTouch`** was rewritten as readable named steps; same behaviour, plus a **turn touch**. When the stick is more than `TurnTouchAngle` away from both where the ball *is* and where it's *rolling*, a touch is allowed only `TurnTouchInterval` (0.1 s) after the last one, from up to `TurnTouchReach` (75 cm from the body centre). The "ball rolling away" check and the FirstTouch branch are skipped for turn touches.
    - **Centre of gravity, per touch:** a touch can only redirect the ball `TurnTouchMaxAngleSlow` (180°) from the body's heading at walking speed, falling to `TurnTouchMaxAngleSprint` (50°) at full sprint.
    - **Centre of gravity, body:** the "sharp turn" threshold in `BP_FootballPlayer.UpdateDesiredMovement` now scales with speed, from `SharpTurnAngle` (120°) at jog to the new `SharpTurnAngleSprint` (75°) at sprint, so a 90° cut at full sprint plants and slows down while jogging cuts don't.
    - **More touches:** `TouchInterval` 0.25→0.2 s, `TouchReach` 25→35 cm, touch lengths walk/jog/sprint 20/35/80 → 10/16/45 cm.
    - Each touch's sideways randomness is now one random value applied purely sideways. Before, X and Y each got a different random value.
  - **Measured with `BP_DribbleTestDriver`, before → after (touches per phase):**

    | Phase | Before | After |
    |---|---|---|
    | Walk (2.4 s) | 3 | 11 |
    | Jog (2.5 s) | 4 | 7–9 |
    | Sprint (3 s) | 3 | 5 |
    | Zig-zag (2 s) | 9 | 13 |
    | Pressure jog (3 s) | 6 | 13–14 |

    - **Zig-zag at jog:** the ball follows the stick by the next 0.1 s sample and the body within about 0.2 s (was 0.3–0.4 s).
    - **90° cut at full sprint** (temporary test phase): the body starts turning immediately at about 180°/s; speed drops 820→about 220 in 0.4 s, then recovers to full sprint over about 1.2 s.
    - Possession was never lost while dribbling (lost=2, from the pass and the tackle only), and there were no runtime errors.
    - The hard stop now leaves the ball about 30 cm in front of the foot. Before, it rolled under the player.
  - **Not verified:** feel with a real pad.
  - **Watch for:** in a sprint cut the ball is out of reach for about 1 s, and the control zone drags it round until the player catches up; this may look magnetic. Walking touches (about every 0.2 s) may look too "tappy". Tune `TurnTouchReach`, `TouchInterval` and the lead distances if so.
- **Ball "locked on" after the first touch (2026-12-04):**
  - **Why:** `ApplyLeash` was switched off whenever the last touch was a `FirstTouch` or `Trap`. So after first collecting a ball, nothing held it until the next normal dribble touch, which was about 1 s at sprint. The ball could run up to 96 cm from the body and drift.
  - **What changed:**
    - In `ApplyLeash`, the `SelectFloat` that picked `LeashMaxAccel` or 0 (node `K2Node_CallFunction_169`) now always picks `LeashMaxAccel`. Its pick input was unhooked from the "last touch type" check and set to true, so the control zone holds the ball from the very first touch. Possession can still be lost by tackles, the 2.6 m `LoseDistance`, or the ball going above `TrapMaxHeight`.
    - `LeadDistanceSprint` 45→25 and `LeashSlack` 10→5, so the ball also sits tighter while sprinting.
  - **Measured (approach phase / steady sprint):**
    - After the first touch: 65–83 cm from the body's centre (was 78–96), with the zone acting on the very first frame.
    - Sprint carry: 52–73 cm (was 67–96), with 8 touches in 3 s (was 5).
    - Every other phase is the same or tighter; lost=2 (pass and tackle only); 0 runtime errors.
  - **Watch for:**
    - In 90° jog cuts the ball is dragged across the body and briefly passes about 2 cm from its centre (17 cm before). This is visual clipping through the feet, not a control problem.
    - A heavy first touch from a hard pass can no longer get away from you. That's realistic for a cushioned touch, but not a "bad first touch". Bring it back later as a skill or attribute, not as the default.
  - **Test rig:** `BP_DribbleTestDriver.LogState` now also logs `ball=` (angle between the ball's travel and the stick; −1 when the ball is nearly still), `body=` (angle between the body's heading and the stick) and `touches=`. It also sets the GameMode's `bRestartPending` every 0.1 s, which pauses the match rules during the test. `shortcut:` dev only.
- **Ball attraction (`BPC_BallControl.UpdateAttraction`, 2026-12-05, situation-aware version):**
  - **Why:** every other assist (`UpdateSteering`, `ApplyAssist`, `ApplyLeash`) only works once you *have* the ball. Without the ball, `TryReceive` was a plain distance check, so jogging past a loose ball 85 cm to one side missed it.
  - **Where it runs:** on the no-ball branch of the tick: `UpdateSteering` → **`UpdateAttraction`** → `TryReceive`. It never runs while you have the ball (situation D), so dribbling is untouched.
  - **What it does:** it bends the player's *steering target* by at most `AttractMaxBend` (20°) from the stick direction, using the existing `bBallSteerActive` / `BallSteerYaw` hook in `BP_FootballPlayer.UpdateDirection`.
    - Normal turn-rate limits, acceleration and momentum still apply.
    - It never moves the player or the ball, never changes `MoveInput` and never attaches anything.
    - Each frame is calculated from scratch, and the turn uses the existing `RInterpTo_Constant`, so it doesn't depend on frame rate.
  - **Aim point, which covers situations A–C:** a blend, weighted by how fast the ball is closing on the player (100→300 cm/s), between:
    - **Loose or rolling ball:** where the ball will be by the time the player arrives (`dist / speed`, capped at `AttractMaxLookahead` 0.6 s). A stationary ball is simply its own position.
    - **Incoming ball or pass:** the nearest point on the ball's path.
  - **Strength:** the angle to the aim point × the product of these factors (each 0–1 and smooth, so nothing snaps):

    | Factor | What it does |
    |---|---|
    | skill strength | `Lerp(AttractStrengthMin 0.6, AttractStrengthMax 1.1, skill)` |
    | distance falloff | `(0 at radius → 1 at AttractFullDist 70 cm) ^ AttractFalloffExp (1)`; radius = `AttractRadius 300 × Lerp(AttractRadiusMinScale 0.8, 1, skill)` |
    | movement direction | cos(angle) × (1 − sideways offset ÷ `AttractLateral` 150 cm): only balls ahead and near the stick line |
    | speed | 1 at jog → `AttractSprintScale` (0.4) at sprint |
    | receiving | 1 → `AttractReceiveScale` (0.7) as the ball closes on the player |
    | pressure (E) | `AttractPressureScale` (0.3) within `PressureMinRadius` 1 m of another pawn → 1 at `PressureRadius` 3 m |

  - **Skill:** (0.4 × `AttrBallControl` + 0.2 × (`AttrDribbling` + `AttrAgility` + `AttrBalance`)) ÷ 100.
    - The **new attributes** are on `BP_FootballPlayer` (category `Attributes`, 0–100, default 70).
    - So far only the attraction uses them.
  - **Off when:**
    - the player isn't human-controlled, or there's no stick input
    - another player holds the ball (situation E/D)
    - the ball is above `TrapMaxHeight`
    - the post-kick `ReclaimLockout` is running
    - the ball is behind the player or outside the radius or lateral band
  - **First-touch direction (situation C)** is still the stick: `FirstTouch` pushes along `MoveDir` (the stick), not the body.
  - **Tuning** is in `BallControl|Attraction` on the `BallControl` component inside `BP_FootballPlayer`. Debug: `AttractBend` (State) is the current bend in degrees, 0 when the attraction is off.
  - `shortcut:` "pressure" uses `NearestOpponentDist`, which counts *any* pawn near the player, including teammates. It also isn't measured relative to the ball. Switch to "opponents near the ball" once teams exist.
  - **Test rig: `/Game/Football/Dev/BP_AttractTestDriver`** (`shortcut:` dev only).
    - To use it, drop it in the level and press Play. It runs for about 40 s and logs `ATTEST <phase> has d spd bend body ball px py` every 0.1 s.
    - Instance setting `MaxFPS` (0 = uncapped) runs `t.MaxFPS` so the suite can be repeated at a low frame rate.
    - Scenarios (player jogs +X from 4 m back unless noted):
      - `stat0`, `stat85`, `statm85` (ball dead ahead / 85 cm left / 85 cm right)
      - `statdiag` (running at 45°)
      - `stat130`
      - `rollaway` (ball rolling away at 2 m/s)
      - `crossing` (ball crossing at 9 m/s)
      - `passslow` / `passfast` (6 / 15 m/s pass, 150 / 110 cm off line, stick 10° off)
      - `sprint85`
      - `opp85` (a pawn 1.15 m beyond the ball)
      - `held85` (a teammate holds the ball)
      - `turn90` / `turn180` (stick flips right after collecting in `stat85`)
    - In the first sample of each phase the ball distance is stale (read before the teleport); ignore it.
  - **Verified in PIE 2026-12-05** (scripted input through `HandleMove`; nobody has played it):

    | Scenario | Off | On | On at 30 fps | On, skill 30 | On, skill 95 |
    |---|---|---|---|---|---|
    | stat0 | ✅ | ✅ | ✅ | ✅ | ✅ |
    | stat85 | ❌ 86 cm | ✅ (bend ≤16°) | ✅ | ✅ (11°) | ✅ (14°) |
    | statm85 | ❌ 88 | ✅ (16°) | ✅ | ✅ (10°) | ✅ (16°) |
    | statdiag | ❌ 94 | ✅ at 69 cm (12°) | ❌ 77 cm (10°) | ❌ | ✅ (15°) |
    | stat130 | ❌ 122 | ❌ (4°) | ❌ | ❌ | ❌ (5°) |
    | rollaway | ❌ 80 | ✅ (16°) | ✅ | ✅ | ✅ |
    | crossing | ✅ | ✅ | ✅ | ✅ | ✅ |
    | passslow | ✅ | ✅ | ✅ | ✅ | ✅ |
    | passfast | ✅ | ✅ | ✅ | ✅ | ✅ |
    | sprint85 | ❌ 88 | ❌ 75 (5°) | ❌ | ❌ | ❌ |
    | opp85 | ❌ 85 | ✅ (9°, about half of stat85) | ✅ | ❌ (7°) | ✅ (11°) |
    | held85 | ❌ | ❌ (bend 0, no steal) | ❌ (bend 0) | ❌ | ❌ |

    - **Approach:** the body angle builds up gradually (for example 3° → 11° over 0.2 s) and speed stays at jog speed: no added acceleration and no sliding.
    - **After contact:** with a 90° or 180° stick flip, the body lines up within 0.2 s and the player keeps the ball.
    - **Slow pass:** the first touch went 1° from the stick (the stick was 11° off the pass line).
    - 0 runtime errors in every run. The dribble regression (`BP_DribbleTestDriver`) still gives lost=2.
    - **statdiag at 30 fps** is a borderline geometry case, not frame-rate drift. The bend is the same (10° vs 12°), but at 30 fps the discrete 70 cm `TryReceive` check steps 16 cm per frame and missed the closest frame. That check hasn't changed.
    - **crossing / passfast / passslow** are collected even with the attraction off. They show it doesn't interfere, not that it helps.
    - **sprint85** is missed by design (`AttractSprintScale` 0.4); raise it if sprint pick-ups feel too hard.
  - **Not verified:** feel on a gamepad (the most important unknown), real opponents (none exist yet), AI players (deliberately off for them), and lofted or bouncing balls.
  - **Stronger attraction (2026-12-05):**
    - New values: `AttractRadius` 300 → 400, `AttractLateral` 150 → 200, `AttractStrengthMin/Max` 0.6/1.1 → 0.9/1.5, `AttractMaxBend` 20 → 35, `AttractSprintScale` 0.4 → 0.75. They're set on both the `BPC_BallControl` defaults and the `BallControl` component in `BP_FootballPlayer`.
    - **Verified in PIE:** every scenario was collected, including `stat130` and `sprint85`, which used to miss. `held85` still doesn't steal. The bend peaked at 27–28°. 0 errors. The table above shows the old values.
- **Pass assistance (2026-12-05, `BPC_Kicking.AssistPass`):** replaces the full-snap pass lock above. In the pass branch, `ResolvePassAim` now just calls `AssistPass(AimYaw, PassType)`; shots are untouched.
  - **Choosing the target** happens once, when the kick fires. Every other `BP_FootballPlayer` gets a score of `angle off the aim + distance in metres × PassDistWeight`, using their position predicted `min(dist / 8 m/s, PassLeadTime)` seconds ahead. A runner counts as inside the cone if either their current or their predicted position is within `PassLockAngle`. The lowest score wins and becomes `LockTarget`, which auto-switch still uses.
  - **The assist** moves the pass direction only *part* of the way from the stick towards the target. `PassAssistW` = `PassAssistStrength` multiplied by:
    - angle falloff: 1 at 0°, down to 0.5 at the edge of the cone (squared)
    - ambiguity: 0.5 if a second player scores within 10 points
    - passing skill: `Lerp(0.7, 1, LowPass or LoftedPass / 100)`
    - pressure: 0.7 when someone is within `PressureMinRadius`

    `LockDist` is set to the target, so power still comes from the existing distance-based `ComputeLaunchSpeed`. The existing kick errors are still added afterwards.
  - **Settings** (`Kicking|Tuning`): `PassAssistStrength` 1.0, `PassDistWeight` 0.5 and `PassLeadTime` 1.5, plus the existing `PassLockAngle` 30 (maximum assist angle) and `K_MaxDist` (maximum distance). Debug values are in `Kicking|State`: `PassAssistW`, `PassTargetYaw`, `PassBestScore` and `PassSecondScore`.
  - `shortcut:` there's no passing-lane or interception check, because there are no opponents to test it against. Add one when opponents exist.
  - `shortcut:` any other player counts as a teammate, and "pressure" counts any pawn, including teammates within 3 m. Switch to own team / opponents only once teams exist.
  - `shortcut:` some constants are hard-coded inside `AssistPass`: the 8 m/s nominal ball speed for the lead, the 0.5 at the cone edge, the 10-point ambiguity band and its 0.5 floor, the 0.7 skill floor and the 0.7 pressure floor.
  - **Test rig: `/Game/Football/Dev/BP_PassTestDriver`** (`shortcut:` dev only).
    - To use it, drop it in the level and press Play. It runs for about 45 s.
    - It spawns two static receivers, aims the stick at a target plus an offset, and fires a `ShortPass` through the real kick queue.
    - Every 0.1 s it logs `PASSTEST <phase> rhas rd w ang lyaw aim kc bspd tgt`.
  - **Verified in PIE 2026-12-05** (scripted, 0 runtime errors). The receiver is 12 m away unless noted; "reached" means the receiver took possession.

    | Scenario | Assist off | Assist on: final yaw (stick yaw) | Reached? |
    |---|---|---|---|
    | 0° off | ✅ | 0 (0) | ✅ |
    | 10° off | ❌ passes 2.2 m away | 1 (10) | ✅ |
    | 20° off | ❌ 4.2 m | 5 (20) | ❌ closer: 1.7 m |
    | 28° off | ❌ 5.5 m | 13 (28) | ❌ 2.8 m |
    | 40° off (pass into space) | ❌ | 40 (40), no target | ❌ unchanged, as intended |
    | 25 m away, 10° off | ❌ 4.8 m | 1 (10) | ✅ |
    | Backwards, 10° off | ❌ | −179 (−170) | ✅ |
    | Sideways, 10° off | ❌ | 90 (99) | ✅ |
    | Two players 3.3 m apart, 6° off | ❌ | 1 (5), assist halved | ❌ 1.2 m |
    | Runner crossing at 5 m/s, stick at him | ❌ 4 m behind | 1 (−33), leads him | ✅ |
    | Through ball to the runner | ❌ | 12 (−24) | ❌ 3.7 m |

    - Passes up to about 10–15° off reach the player.
    - Wider passes get closer but still miss.
    - Beyond 30° there's no assist at all.
    - The dribble regression still gives lost=2.
  - **Not verified:** low passing attribute and pressure (the formula is in place but hasn't been run in PIE), lofted passes, and feel on a gamepad.
  - **Full pass lock-on, FIFA/PES style (2026-12-05, supersedes the partial assist above):**
    - In `AssistPass`, `PassAssistW` is now simply `PassAssistStrength` (1.0 = full lock onto the predicted target). The angle, ambiguity, skill and pressure formula was deleted (32 nodes). Lower `PassAssistStrength` to bring back a partial assist.
    - `PassLockAngle` 30 → 90° (any teammate in the stick's half-plane). The distance cap literal is now 300, so the cap is 3 × `K_MaxDist`, effectively the whole pitch.
    - Both values are instance-editable and set on the defaults, the BP component and the placed `C_0`.
    - **Verified in PIE (static receiver at 12 m, minimum power):** stick 0, 30, 60, 85 and −60° off all locked (`lyaw` 0/−1) and were received. 120° off had no target and went into space. 0 errors.
    - **Missed narrowly:** a 35 m pass at 40° off (locked; the normal random kick error left it about 0.7 m wide of the static receiver) and a through ball to a static receiver (through balls lead into space beyond him).
    - `shortcut:` there's no passing-lane or interception check, and every player counts as a teammate. Revisit when opponents and teams exist.
  - **Stronger, snappier passing (2026-12-05):**
    - A pass to a target always travels at least as far as the target. In `AssistPass`, the target distance goes into the new `PassTargetDist`, and when there's a target, `LockDist = max(PassTargetDist, power distance)`, so extra power only adds pace.
    - Targets are now picked out to 1.5 × `K_MaxDist` (the `MakeLiteralFloat` 150 in `AssistPass`): 42 m for ShortPass.
    - `K_ArriveSpeed`: ShortPass 6 → 9 m/s, ThroughBall 1.5 → 3 m/s, so the ball leaves the foot faster. `K_MinDist`: ShortPass and ThroughBall 10 → 14 m, for passes with no target.
    - These values are set on both the `BPC_Kicking` defaults and the `Kicking` component in `BP_FootballPlayer`.
    - **Verified in PIE (scripted, minimum power 0.15, static receivers):** 12, 19, 25 and 35 m passes all reached the receiver. Launch speeds were 12, 15 and 18 m/s, arriving at about 10 m/s. 0° passes and the through ball were collected. 20°-off and 25/35 m passes went about 1 m wide (assist and accuracy, unchanged) and were not collected by the static receiver. 0 errors.
- **Fix (2026-12-05): input froze after an auto-switch.**
  - **Symptom:** after a through ball, the user was holding the left stick when control switched to the teammate, and the player wouldn't move.
  - **Cause:** `BP_FootballPlayer.SetupInputAndCamera` re-adds the mapping context on every possess with `bIgnoreAllPressedKeysUntilRelease=True`, so the held stick was ignored until fully released.
  - **Change:** the option is now False.
  - **Checked in PIE:** a scripted through ball with auto-switch, then input injected through Enhanced Input. The switched-to player moves, with 0 errors. A held physical pad stick can't be simulated, so the pad check is still to do.
  - **Correction:** this was *not* the cause of the freeze the user reported (see the next fix). The option change is kept because it's harmless.
- **Fix (2026-12-05): both players froze after a few passes (control ping-pong).**
  - **Cause:** `BP_FootballPlayerController.CheckAutoSwitch` compares the controlled player's own `KickCount` with `LastKickCount`, but each player has a separate counter.
    - After a switch, the new player's count differed, so the controller treated his old kick as a new pass and switched to his `LockTarget`. The counts then differed again, and it switched back.
    - Once both players had targets pointing at each other, control flipped every frame. Every possession resets `MoveInput`, so nobody could move; turning and the power bar still flickered.
  - **Diagnosed** from the user's live frozen session: controller record 2 against the controlled player's count of 3, mutual `LockTarget`s, and the AI's `MoveInput` toggling.
  - **Change:** `SwitchTo` now sets `LastKickCount` to the target's `KickCount` right after `Possess`. This also covers manual switching.
  - **Verified in PIE** by forcing that exact state (counts 2/3, mutual targets) and calling `SwitchTo`:
    - old code: control bounced straight back
    - new code: control stayed for 50 samples and the player moved with injected stick input, with 0 errors
- **`BPC_BallControl` EventGraph clutter:** there are two disconnected duplicate copies of the Tick chain (`SetTouchCooldown`, `SetReclaimLockout`, `IsValid`, `SenseBall`, `DrawDebugState`, `Branch`…) stacked on top of the live one at the same position. Only the chain wired to Event Tick runs (`SenseBall` node `K2Node_CallFunction_11`). The copies are safe to delete, but they haven't been deleted yet.
- **Multiplayer status:** nothing in ball control is replicated yet (`BP_Football` has `bReplicates=false`). Possession runs locally per player. Phase 6 needs ball physics, touches and possession to run on the server. `TouchRandomness` uses random numbers, so it must be server-only.
- **Known gaps:** `RequestTackle` only plays an animation; it never wins the ball. There are no other players to challenge yet.

---

### Goals and match rules (milestone 1, 2026-12-04)
- **`/Game/FootballPitch/Blueprints/BP_Goal`**: the actor's origin is the centre of the goal line on the ground, and +X points into the net. Placed as `Goal_Right` (x=+5250, yaw 0) and `Goal_Left` (x=−5250, yaw 180).
  - **Posts and crossbar:** cylinders 12 cm across, with an inner opening of 7.32 × 2.44 m (verified with traces). They block everything, so the ball bounces off them physically.
  - **Net:** four hidden collision boxes (`NetBack`, `NetLeft`, `NetRight`, `NetRoof`), 2 m deep, using `/Game/Football/Physics/PM_Net` (restitution 0.05 with combine mode Min, friction 1), so the ball dies in the net.
  - **`Frame*` cylinders** are just a white outline so the net's shape is visible. They have no collision.
  - `shortcut:` the net is invisible, with only a frame showing. Add a proper net mesh or a translucent material at the presentation stage.
- **Match rules in `BP_FootballGameMode`:** server-only, so this is correct for future online play.
  - **BeginPlay:** reads the pitch size from `BP_FootballPitch` (so `HalfLength`/`HalfWidth` always match the pitch) and finds the ball. After 0.2 s it stores the player and calls `Kickoff`.
  - **`Kickoff`:** puts the ball on the centre spot and the player `KickoffBallOffset` (60 cm) behind it, facing +X. It resets the player's speed and turning state and clears possession; the ball-control logic then picks the ball up with a first touch.
  - **`CheckBall`** (every Tick):
    - Once the *whole* ball is past the goal line (centre more than `HalfLength` + radius), it counts as a **goal** if it's between the posts (|y| < `GoalHalfWidth`) and under the bar (z < `GoalHeight`), and a **goal kick** otherwise.
    - The whole ball past a touchline is a **throw-in**.
    - Goals add to `HomeScore` (+X goal) or `AwayScore` (−X goal), then call `Kickoff` after `RestartDelay` (2 s).
    - A goal kick puts the ball 5.5 m out from the centre of the goal line. A throw-in puts it 50 cm inside the touchline where it went out. The ball is stopped and nobody is moved.
  - **`UpdateScoreText`:** the score stays on screen as a debug print (key "Score"). `shortcut:` debug text, not a HUD; build a UMG scoreboard later.
  - `shortcut:` the score lives on the GameMode, which clients can't see online. Move it to a GameState in Phase 6. There's only one player (`GetPlayerPawn 0`) and Home always attacks +X, with no corners, no halves and no switching ends.
- **Verified in PIE 2026-12-04:**
  - Kick-off: the player is at (−60, 0) and the ball at (0, 0) with `bHasBall=true` after 0.5 s.
  - The ball test rig, placed 7.5 m out, scored with a 10 m/s pass, a 30 m/s drive and a curled shot. The drive came to rest inside the net (about 0.8 m behind the line), and the score went 1→2→3.
  - Kick-off restarted 2 s after each goal.
  - A high lofted ball over the bar gave a goal kick with the ball placed at (4700, 0).
  - Teleporting the ball over the touchline gave a throw-in at y=−3350.
  - The dribble regression test was unchanged (no possession lost, lost=2 from the pass and tackle), and no rule fired during it. There were no runtime errors.
  - **Not verified:** how it looks from the broadcast camera, and playing it with a real controller.

### Teammate, AI and player switching (milestone 2, 2026-12-04)
- **Teammate:** a second ordinary `BP_FootballPlayer` placed in the level as `Teammate_1` (1500, 1200). Unreal gives it a plain `AIController` automatically (Auto Possess AI = Placed in World). It uses exactly the same movement, ball-control and kicking components as you.
- **`/Game/Football/Player/BPC_PlayerAI`** (a component on every `BP_FootballPlayer`). It only runs when the player is *not* human-controlled, and it drives the player by writing `MoveInput`, just like a stick would. `ThinkAI` runs every tick:
  - **Has the ball:** stops, turns towards you, and passes back (`ShortPass` at `ReturnPassPower` 0.3) if `bReturnPass` is on.
  - **Ball coming at it** (faster than 2.5 m/s and inside a 25° cone): it runs to a point 1.5 m up the ball's path to meet it. Within 6 m it queues the return pass early, so it plays it first time.
  - **Otherwise:** it takes a support spot 6 m ahead of you (+X) and 10 m to the side it is already on, clamped inside the pitch, and faces the ball.
  - The tuning values live on the component template inside `BP_FootballPlayer` (`PlayerAI` → Details), not on `BPC_PlayerAI` itself.
- **Pass targeting:** `BPC_Kicking.ResolvePassAim` now also records *who* it locked onto (`LockTarget`).
- **Switching** (`BP_FootballPlayerController`):
  - `SwitchTo(Target)` swaps controllers: you possess the target, and the target's AI controller takes over your old player. If there was no AI controller, a new one is spawned.
  - **Auto-switch on pass** (`bAutoSwitchOnPass`, default on): when your kick count changes and the pass had a `LockTarget`, control jumps to the receiver.
  - **Manual switch:** **Tab** (keyboard), **LB** or **D-pad Left** (gamepad) switches to the player nearest the ball. `shortcut:` raw key events, not Enhanced Input actions. Move them into `IMC_Football` when controls get remappable.
  - **LB was Walk on gamepad (2026-12-05):** that mapping was removed from `IMC_Football`. Walk is now LeftControl on keyboard only; it needs a new gamepad button if wanted.
  - **LB is now shared, PES style (2026-12-05):** `IA_KickLift` moved from LT to **LB** in `IMC_Football`, so **LB + B = chip shot**, LB + A = lofted short pass, LB + Y = lofted through ball. **RB + B = finesse** (unchanged). The LB switch event now goes through a Branch on the controlled pawn's `BPC_BallControl.bHasBall`: it only switches when you *don't* have the ball. Its `bConsumeInput` is off so Enhanced Input still sees LB. LT is now unused. Keyboard unchanged (Q lift, E finesse, Tab switch). Compiled clean. **Pad-tested by the user 2026-12-05: L1 + B chip and R1 + B finesse both work.** L1 switching without the ball is still unconfirmed on a pad.
- **Receive assist for the human player (2026-12-05, `BPC_PlayerAI.AssistReceive`):**
  - **Why:** after a pass, auto-switch hands you the receiver, but the AI's "meet the ball" logic only runs for AI players, so you had to run onto the ball yourself.
  - **What it does:** runs first in `BP_FootballPlayer` EventTick (before `UpdateDesiredMovement`), human-controlled players only. If the ball is moving faster than `ReceiveMinBallSpeed` (250), coming towards you, its path passes within `AutoReceiveLateral` (300 cm, new, AI|Tuning) of you, and nobody has it: it overrides `MoveInput` to run to a point `MeetStep` (150 cm) up the ball's path, then straight at the ball once there. The world direction is converted to camera-relative stick input. It hands back to the stick once you have the ball or the ball isn't coming any more.
  - **`StickInput` (new, Movement|State on the player):** `HandleMove` now stores the raw stick here too, so `MoveInput` can be restored when the assist ends (otherwise a released stick would leave the player running).
  - **Design choice:** while the assist is active, **the stick is ignored** until you have the ball. Speed still follows sprint.
  - **Values set on:** the `BPC_PlayerAI` defaults, the `PlayerAI` component in `BP_FootballPlayer`, and the placed `BP_FootballPlayer_C_0` (it had 0).
  - **Test rig: `/Game/Football/Dev/BP_ReceiveTestDriver`** (`shortcut:` dev only). It puts you at (0,0) with no stick input and rolls a 10 m/s ball from 12 m away, offset sideways by 0 / 150 / 250 / 400 cm. It logs `RECV <phase> p= b= has= auto= mi=` every 0.1 s.
  - **Verified in PIE 2026-12-05 (scripted, no pad):** direct: ran 2.9 m forward and took it in stride. 150 cm: angled across, took it at (270,138). 250 cm: took it at (257,231). 400 cm: no assist, the ball rolled past (as designed). The stick was restored to neutral after each one (`mi=0`). No "Accessed None" errors.
  - **Not verified:** feel on a pad, lofted passes (it uses the ball's ground position, so the player runs under a high ball), and holding the stick in a different direction during the assist.
- **A-button passes always go to a teammate (2026-12-05, `BPC_Kicking.AssistPass`):**
  - **Rule:** for `ShortPass` and `LongPass` (A, and L1 + A), the teammate closest to the stick direction is always the target, at **any angle and any distance** (`PassLockAngle` and the max-distance check no longer apply to them). The pass aims fully at him (assist weight 1), at his **current position, with no lead**, and the random direction error (`RandA`) is zeroed, so it can't drift off him.
  - **Hold = faster ground pass (2026-12-05, v2):** for `ShortPass` (A), the hold now adds arrival speed instead of distance: `PassArriveBoost = PassHoldArriveBoost (Kicking|Tuning, 1200 cm/s) × holdFrac`, where holdFrac = 0 on a tap and 1 at full charge. `GroundPassSpeed` adds it to the arrival speed, so a tap still arrives at about 9 m/s and a full hold at about 21 m/s. Distance is the teammate's distance (no extra). `AssistPass` resets the boost to 0 on every call. 1200 was set on the CDO, on `Kicking_GEN_VARIABLE` and on the placed `BP_FootballPlayer_C_0.Kicking`. Not PIE-tested yet. The lofted rule below still applies to `LongPass` / `LoftedPass`.
  - **Hold = harder (v1, now lofted only):** for lofted A/X passes that lock onto a teammate, the pace is set for `distance to teammate + hold extra`, where hold extra = (power distance − the distance a minimum tap gives) = `(K_MaxDist − K_MinDist) × (power − MinChargePower)` m. A tap is weighted to his feet; a full hold adds about 12 m of pace (A) or 34 m (X). Y passes still use `max(target, power distance)`. Not tested in PIE yet (Play mode was running in the editor when the test was ready); the rig is set up as `tapA/fullA/tapX/fullX` in `Dev/BP_ReceiveTestDriver` (needs placing in the level).
  - **Why no lead:** leading used the AI teammate's support-run velocity. Auto-switch then handed him to the human, the receive assist changed his run, and the ball went past the predicted spot (1.6–1.8 m misses in testing). Aiming at his feet and letting the receive assist bring him to the ball was reliable.
  - **Unchanged:** X (lofted pass) and Y (through ball) still use the 90° cone, the partial assist, lead and the normal error. When there's no other player, A passes go in the stick direction.
  - **Test rig:** `Dev/BP_ReceiveTestDriver` now runs pass tests (`PassCase`): you at (0,0) with the ball, a teammate 12 m away at +X, the facing/stick at 0 / 60 / 120 / 170° off, and a `ShortPass` at 0.4 power with auto-switch on. (The receive-only `Launch` cases are still in the Blueprint but no longer called.)
  - **Verified in PIE 2026-12-05 (scripted):** all four went to the teammate and were received (`mh=true`), even at 170° off. 0 errors. Before the no-lead fix, 0° and 170° bounced off a moving receiver and 120° missed by 1.6 m.
  - **Not verified:** pad feel, several teammates (the choice between them uses angle + `PassDistWeight` × metres), and long A passes (L1 + A).
- **Control indicator (2026-12-05):** `BP_FootballPlayer.ControlRing` is a flat blue disc (`/Engine/BasicShapes/Cylinder`, `MI_ControlRing` from `M_PowerBar`, 150 cm up, scale 0.45/0.45/0.02, no collision or shadow). `UpdateControlRing` runs on `EventPossessed` / `EventUnpossessed` and shows the disc only on the human-controlled player.
  - `UpdateControlRing` also sets the disc's height and scale itself, because the player placed in the level kept stale component values that the editor tool couldn't overwrite. Change both places if you resize it.
  - **Verified in PIE (scripted, `Dev/BP_SwitchTestDriver`):** over 3 switches, the disc showed on the controlled player only; the new player moved under injected stick input; 0 errors. **Not verified:** the actual LB press, and how the disc looks from the broadcast camera.
- **Guards:**
  - `BPC_BallControl.TryReceive` won't take the ball off a player who has it (`BP_FootballPlayer.IsBallHeldByOther`).
  - `BP_FootballPlayer` only sets up input and camera when a *human* possesses it, and AI players use world-axis movement instead of the camera view.
  - Kick-off now places whichever player you currently control (`BP_FootballGameMode.RefreshPlayer`).
- `shortcut:` there are no teams yet; every `BP_FootballPlayer` counts as a teammate. The AI always supports towards +X. Add a team ID when opponents arrive.
- **Verified in PIE 2026-12-04 (scripted, no gamepad):**
  - The AI walked to its support spot. Its MoveInput axes are correct.
  - A pass aimed at the teammate locked on (yaw 57.4°, 12 m) and was received.
  - Auto-switch handed you the receiver; your old player then ran to support at exactly the expected spot.
  - With auto-switch off, the receiver stepped 3 m towards the ball, one-touched it back at −125° (straight at you), and you received it.
  - There were no Blueprint runtime errors.
  - **Not verified:** Tab/D-pad switching (it needs a real key press), the dribble regression with the teammate present, and how it feels on a gamepad.

### Stronger shot that lifts on a long hold (2026-12-05, B button / L key, `Shot`)
- **`Shot` values:** `K_MinSpeed` 18 → 22 m/s, `K_MaxSpeed` 29 → 33 m/s, `K_MaxLoft` 9 → 14°. `K_MinLoft` stays at 2°. These are set on the `BPC_Kicking` defaults, the `Kicking` component in `BP_FootballPlayer`, and the placed `BP_FootballPlayer_C_0`.
- **No graph change:** shot loft already follows power² (`ExecuteKick`), so short and medium holds stay low and only the last part of the bar lifts. `K_ChargeTime` is 1 s to full.
- **Test rig: `/Game/Football/Dev/BP_LiftTestDriver`** (`shortcut:` dev only). It fires real queued shots at +X and logs `LIFT <phase> X Y Z` every 0.02 s.
- **Verified in PIE (scripted), height where the ball crossed the goal line (bar ≈ 233 cm for the ball's centre):**

  | Shot | Height at the line |
  |---|---|
  | 16 m, power 0.3 / 0.6 | 12 / 18 cm (on the ground) |
  | 16 m, power 0.8 | 49 cm |
  | 16 m, power 0.9 / 1.0 | 149 / 143 cm |
  | 22 m, power 0.9 / 1.0 | 149 / 223 cm |
  | 16 m, 0.95, stick to the left corner | 232 cm at y = 265, top corner |

  All 8 shots were on target, with 0 errors. The height varies by about ±50 cm, because the existing loft error is random.
- **Not verified:** feel on a pad, and shots from beyond 22 m (full power will likely go over the bar, which is intended).

### Finesse shot curls by side of the goal (2026-12-05, RB + B, `FinesseShot`)
- **The curl direction now comes from where the shooter stands.** It used to come from the stick angle relative to the body.
  - New function `BPC_Kicking.UpdateFinesseSide` runs right after `UpdateKickAim` in `ExecuteKick`. It sets `bFinesseLeftSide = (player.y × sign(player.x)) < 0`.
  - That bool replaces the old `aim-vs-facing < −0.5` check, which fed both the `FinesseAimOffset` yaw sign and the side-spin sign.
  - **Right of the goal** (facing it): "right foot", aims `FinesseAimOffset` to the right, side-spin bends the ball right → left.
  - **Left of the goal:** the mirror, left → right.
  - `shortcut:` "side" assumes the goals sit on the X axis at the pitch ends and uses the nearer one (the sign of x). Use the actual targeted goal if goals ever move. There's no real foot choice or animation mirroring yet.
- **Values:** `K_Curl` FinesseShot 45 → 130, `FinesseAimOffset` 5 → 9° (now instance-editable). Set on the defaults, the BP component and the placed `C_0`.
- **Verified in PIE (`BP_LiftTestDriver`, 22 m out, 9 m to each side, power 0.6, stick at the goal centre):**
  - Finesse from the right bowed out 110–112 cm and curled right → left, crossing at y −18 and −36.
  - Finesse from the left bowed out 111–130 cm and curled left → right, crossing at y 50 and 195.
  - Plain shots from the same spots stayed straight (bulge under 15 cm).
  - All on target, 0 errors. Before the value change the bulge was only 24–53 cm.
- **Not verified:** pad feel, finesse from inside the box or very wide angles, and lifted finesse shots (at 0.6 power these stayed low).

### Ball ground friction (2026-12-05)
- **Three values must stay in step:**
  - `BP_Football.RollingResistance` is the actual braking force on a grounded ball.
  - `BPC_Kicking.GroundRollDecel` is what passes use to work out launch speed.
  - `BPC_BallControl.BallRollDecel` is what dribble touches use to work out push speed.
- **The real deceleration is only about half of `RollingResistance`,** because the force also has to slow the ball's spin (inertia scale 1.67). Measure it with the roll rig before changing the other two.
- **Changed:** `RollingResistance` 250 → 450, giving a measured ≈ 2.3 m/s² at low speed (it was ≈ 1.4). `GroundRollDecel` 125 → 205 and `BallRollDecel` 160 → 260 keep their old ratios to the measured value, so tested feel carries over.
- **Roll distances (`KickBall`, no player):**

  | Kick speed | Before | After |
  |---|---|---|
  | 6 m/s | 12.1 m (4.2 s) | 7.3 m (2.5 s) |
  | 10 m/s | 26.9 m | 17.2 m |
  | 15 m/s | 48.8 m | 33.4 m |

- **Test rig: `/Game/Football/Dev/BP_RollTestDriver`** (`shortcut:` dev only). It moves the players away, kicks the ball along +X at 6, 10 and 15 m/s, and logs `ROLL <phase> x v vz g` every 0.1 s. Pushing the ball with `SetPhysicsLinearVelocity` alone gives no spin, so it slides and stops far too soon: use `KickBall`.
- **Verified after the change:**
  - In the pass suite at minimum power, every pass reached the receiver's distance; a 12 m pass launched at 14 m/s and arrived at 11 m/s.
  - The dribble regression kept the ball in every dribbling phase, with `lost=2`.
  - 0 errors.
- **The placed teammate (`BP_FootballPlayer_C_0` in `L_FootballPitch_1`) had kept old values** for Kicking and BallControl. Changes to the Blueprint's component settings don't reach him; only the player spawned at game start gets them. The values were copied onto him, and the `Attract*` and `ShotAimRange` settings were made instance-editable so they could be set. **After any tuning change, check him too.**

### Goalkeeper (`BP_Goalkeeper` + `BPC_Goalkeeper`, reworked 2026-12-05)
- **Origin:** your friend's version (pull `1ebe50c`). It positioned itself, slid sideways with a death animation, and caught or parried using a sphere. It's one AI keeper, `BP_Goalkeeper_C_0`, guarding the +X goal (x 5150, `OutSign` −1). Its settings live on its `Goalkeeper` component. **The placed keeper does not pick up new Blueprint defaults: set values on it too, one property per `set_properties` call** (a multi-key call silently set only the first).
- **States (`State`):** 0 set/positioning, 1 dive, 2 down/getting up, 3 holding, 4 goal kick. `UpdateKeeper` runs every tick. `WatchRestarts` runs first, then `HoldBallInHands` if `bInHands`, then the state.
- **Reading the shot (`CheckShot`):** predicts where the ball crosses the keeper's line, with gravity (`zT`), and whether it's on target at the goal line.
  - Ignores shots going wide or over.
  - After `ReactionTime` (0.2 s):
    - Ball within reach: no dive.
    - Slow enough to walk to (< 3 m/s sideways, low): shuffles across.
    - Otherwise: `StartDive`.
- **Dive (`StartDive` / `UpdateDive` / `UpdateRecover`):**
  - The body is a line from 80 cm below the centre (feet) to 130 cm above it (fingertips), aimed at where the ball will be.
  - **Lean:** 87° (flat) for low balls, down to 25° for high ones, or less if the ball is close.
  - **Push-off:** sideways up to `MaxDiveLat` 260 cm at `DiveLatSpeed` 650 cm/s, upwards up to `MaxJumpZ` 60 cm, and forward `DiveAttack` 40 cm.
  - **Timing:** the dive takes `DiveMoveTime` = max(needed, time until the ball arrives − 0.05, clamped 0.25–0.6 s). It holds at full stretch for 0.12 s, falls over `FallTime`, lies for `DiveTime`, then gets up over `RecoverTime`.
  - **Mechanics:** the whole actor is moved and rolled, with Flying movement mode during the dive. `RollSign` = 1 is verified: the head goes towards the ball.
- **Save outcome (`TrySave`):**
  - **Contact:** ball within `BodyRadius` (35) + 11 of the body line, or `StandReach` × 0.7 when standing. The check samples the ball's path since the last frame, so fast shots can't skip through.
  - `u` = how far along the body the contact is; above 0.75 is fingertips.
  - **Beaten:** chance `(speed − FumbleSpeed 1200) / 1500`, × 0.8 at the fingertips or × 0.15 elsewhere.
  - **Catch:** chance `(CatchMaxSpeed 2800 − speed) / 1900`, × 1 standing, × 0.75 diving, × 0.3 at the fingertips.
  - **Otherwise:** tip over the bar (high, fingertips), push round the post (fingertips), or parry/spill back out (body).
- **Distribution (`Distribute` after `HoldTime` 1.6 s, using `PickTarget`):**
  - `PickTarget` chooses the nearest player more than 3 m upfield and more than 8 m away.
  - Under 20 m (`RollMaxDist`): roll out. Under 38 m (`ThrowMaxDist`): overarm throw at 20°. Otherwise: punt (`PuntSpeed` 27 m/s, 40°).
  - `shortcut:` there are no teams, so the target may be *your* player. Once teams exist (Phase 4), pick own-team players only, and check they're open.
- **Goal kicks (`WatchRestarts` → state 4 → `UpdateGoalKick`):**
  - When the GameMode has a restart pending and the ball went out over this keeper's line (not a goal), the keeper waits until it's in state 0, then walks to 2.2 m behind the ball.
  - After `GoalKickWait` + 1 s it plays a ground pass to a player within 25 m, or a long ball (28 m/s, 32°).
  - `shortcut:` it can't tell corners from goal kicks (the GameMode gives a goal kick for everything).
- **Animations:** placeholder mannequin animations only: `MM_Fall_Loop` during the dive, `MM_Land` getting up, `MM_Idle` otherwise. There are no dive, catch, throw or kick animations. The pose is wrong, but the body tilt and position are correct. **Needed:** real keeper animations (e.g. from Mixamo, retargeted), switched in `EnterState`.
- **Test rig: `/Game/Football/Dev/BP_KeeperTestDriver`** (`shortcut:` dev only). It fires scripted shots from 16 m (`Shot(PhaseName, TY, Speed, Loft)`) and logs `GK <phase> st= last= sv= hands= k= roll= upy= b= spd=` every 0.05 s. It moves your player to test the roll-out and throw.
- **Verified in PIE 2026-12-05 (scripted, two runs):**
  - **Centre shots:** caught, then rolled out to the player 14 m away. In an earlier run, parried and the rebound claimed.
  - **Low corner at 18 m/s:** pushed round the post once, beaten at the fingertips once.
  - **Top corners at 22 m/s:** tipped over the bar three times, beaten once.
  - **High shot at 19 m/s:** tipped over.
  - **Wide shot:** no dive; goal kick taken (long).
  - **Slow 9 m/s roller:** no dive; walked out and caught it, then threw to a player 24 m away. It landed within 0.3 m of him.
  - 0 errors.
- **Not verified:** how it looks (no human has watched it), shots from outside the box or at an angle, crosses, and 1v1s. The keeper never rushes out at a dribbler.
- **Blueprint DSL note:** calls to a Blueprint's *own* functions need `self` as the first argument (`(CallFunction|EnterState self 3)`). Otherwise every argument shifts one pin and literal values silently become defaults. A rewrite also left the old nodes behind unconnected; they were deleted.

### Opposition team and tackling (2026-12-05)
- **Teams:** `BP_FootballPlayer.TeamId` (int, instance-editable, category Team). 0 = home (you, attacking +X), 1 = away (attacking −X). Helpers on the player:
  - `GetTeam` returns the team.
  - `IsTeammate(Other)` is true for the same team and not yourself.
  - `GetBallHolder` returns the player with `bHasBall`, or none.
  - `ApplyTeamLook` tints team 1 red by setting the mannequin's `Paint Tint` material parameter. It's called once from `BPC_PlayerAI.Think`.
- **Team-aware targeting:**
  - Passes (`BPC_Kicking.AssistPass`) and manual switching (`BP_FootballPlayerController.SwitchToNearestToBall`) now only consider teammates: an `IsTeammate` call replaced the old "not me" check.
  - Keepers have `BPC_Goalkeeper.Team`, and `PickTarget` only throws or kicks to that team: away keeper `BP_Goalkeeper_C_0` Team 1, home keeper `BP_Goalkeeper_C_1` Team 0.
  - Auto-switch follows the pass target, so it's team-aware too.
- **Tackling (`BP_FootballPlayer.RequestTackle`, used by you and the AI):**
  - **When:** only without the ball, and at most once every `TackleCooldown` (1 s). It plays the tackle animation every time.
  - **Success:** if an *opponent* has the ball within `TackleRange` (170 cm of the ball), it wins with chance `TackleChance`: 0.6 by default (you), 0.45 on the two opponents.
  - **On a win:** the holder's possession is cleared with `SetPossession(false, true)`, and the ball is placed 55 cm *behind the tackler* (on the side away from the holder), so he collects it with his next touch.
  - **Why it looks like the ball flies off:** the AI tackler usually passes first time to his teammate (about 20 m), because you're still within `PassPressureDist`. In testing this looked like a physics launch, but it's the pass, and the teammate collected it every time.
  - **Your controls:** any kick button (A/B/X/Y, keyboard J/K/I/L) tackles when an opponent has the ball (`KickButtonPressed`). T and R3 also still tackle.
  - `shortcut:` a tackle is a dice roll in range. There's no slide tackle, no fouls, no direction or timing skill, and no tackle animation beyond the existing one.
- **Opposition AI (`BPC_PlayerAI.ThinkOpp`, via `Think`, which picks it for team 1 and the old `ThinkAI` for team 0):**
  - **Has the ball:**
    - Within `ShootDist` (22 m) of the far side of goal (±2 m from centre): runs at it and queues a `Shot` at `ShootPower` 0.75.
    - Otherwise, if someone is within `PassPressureDist` (2.2 m): plays a `ShortPass` (AssistPass picks the teammate).
    - Otherwise: dribbles towards a point 12 m out.
  - **A keeper has the ball:** goes back to its start spot.
  - **A teammate has it:** support run 9 m ahead and 12 m to the side.
  - **An opponent has it, or it's loose:**
    - The team-1 player nearest the ball (`AmChaser`) presses. He sprints when more than `ChaseSprintDist` 4 m away, runs at the ball and tackles inside 1.5 m.
    - On a loose ball he runs to where it will be in 0.6 s, plus 1.5 m beyond, so he runs through it.
    - The other player covers 40% of the way from the ball back to his own goal.
  - `shortcut:` there's no formation, marking, offside, or passing into space. "Pressure" counts any pawn, including team-mates.
- **Kick-off reset:** `BP_FootballGameMode.ResetAIPlayers` runs first in `Kickoff` and puts every AI player back on the spot it started the match on (`HomeSpot`, stored the first time `Think` runs). You always kick off. `shortcut:` there's no proper kick-off for the side that conceded.
- **Level:**
  - Opponents `BP_FootballPlayer_C_1` (1800, −900) and `_C_2` (2800, 800), TeamId 1, TackleChance 0.45.
  - Home keeper `BP_Goalkeeper_C_1` (−5150, 0) facing +X.
  - The placed teammate `_C_0` needed the tackle values set by hand (the stale-instance issue again).
- **Test rig: `/Game/Football/Dev/BP_OppTestDriver`** (`shortcut:` dev only; it's not in the level, so drag it in to use it). It logs `OPP <phase> t= score= tries= b= | T<team>[*=has ball] x,y ...` every 0.25 s.
  - **match** (30 s): you stand still with the ball from kick-off.
  - **press** (15 s): every 1.1 s, if an opponent has the ball, you're teleported 1 m in front of the ball and tackle.
- **Verified in PIE 2026-12-05 (scripted, 3 runs):**
  - **Opponents vs you standing still:** the presser reached you in about 3 s and won the ball by tackle 1.5 s later.
  - **Their attack:** they passed when you were close, recovered a ball that went out for a throw-in, dribbled down the left and shot from about 17 m.
  - **Your keeper:** in runs 1 and 2 he saved or parried the first shot, and the rebound was scored (0–1), then kick-off reset everyone. In run 3 he kept it at 0–0.
  - **Your tackles:** won the ball back 3 times out of 6 tries in run 1, and repeatedly over 10 tries in run 3. The opponents then pressed and won it back, so possession went back and forth.
  - 0 runtime errors.
- **Not verified:** playing it on a pad (the most important test), more than 2v2, and whether the AI is too hard or too easy. Tune `TackleChance` on the opponents, plus `ShootDist`, `PassPressureDist` and `ChaseSprintDist` on their PlayerAI.
- **Editor quirk:** compiling `BP_FootballPlayer` now reports "Attempted to access REINST_BP_FootballPlayer_C_0 via property K2Node_DynamicCast_AsCharacter". It's a stale preview copy of the player's animation Blueprint in an editor-only world, not a gameplay error. Compiles and PIE still work, and restarting the editor clears it.

## 6. Technical decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-23 | Build gameplay as Blueprints through the unreal-mcp editor connection | The user isn't a programmer; Blueprints can be inspected in the editor. Move hot paths to C++ later if performance needs it. |
| 2026-11-23 | Keep gameplay logic in reusable components (`BPC_*`) on the player, not one big character Blueprint | Lets AI players and future networked players reuse the same logic |
| 2026-11-23 | Design for server authority without building multiplayer yet | Avoids a rewrite in Phase 6 (philosophy point 9) |
| 2026-12-04 | The gameplay camera is a client-local actor owned by the PlayerController, not a component on the pawn | Survives player switching; nothing to replicate; each screen frames its own player |
| 2026-12-04 | Keep touch-based dribbling, plus a one-sided control zone (`ApplyLeash`) once possession is established; turnovers only through explicit `SetPossession(false, true)` | Ball still rolls and gets touched (no "glued to feet"), but stops, turns and physics noise can't lose it; challenges stay deterministic and server-decidable |
| 2026-12-04 | Stick input is relative to the active view's rotation | Works with any camera style. Phase 6 must send world-space move input to the server, not camera-relative input |

---

## 7. Known bugs and limitations

- **Nothing has been playtested with a gamepad.** Every "verified" item was checked with scripted test drivers and numbers. Real-controller feel is the biggest unknown.
- **AI teammates are basic.** Your teammate still only supports you and returns passes; he doesn't defend or press the opponents. With auto-switch off he always returns the ball first time.
- **Tackles are a dice roll** within 1.7 m (no slide tackle, fouls or timing skill). The AI opponents have no formation or marking (§5 Opposition).
- **Clutter:** two orphaned duplicate Tick chains in `BPC_BallControl`, one empty `Gamepad_FaceButton_Bottom` mapping in `IMC_Football`, an unused spring-arm camera with `IA_Look`/`IA_CameraZoom`, and an unused `L_FootballPitch` level (only `_1` is used).
- `ExecuteKick` is one very large function (about 100 nodes). It's hard for a non-programmer to read; split it if it needs changing.

---

## 8. Completed milestones

- 2026-11-23: Project documentation created (`CLAUDE.md`, `PROJECT_CONTEXT.md`).
- 2026-12-04: Broadcast camera, dribble control zone and tighter touches (see §5).
- 2026-12-04: Milestone 2 (teammate, passing to a teammate, receiver meets the ball, switching). Scripted tests pass; the manual switch keys and gamepad feel are untested.
- 2026-12-04: Milestone 1 (kick-about loop): goals, goal detection, score, out-of-play restarts, kick-off with the ball at the player's feet. Automated tests pass; the gamepad playtest is still to do.

---

## 9. Next tasks

Recommended order (assessment 2026-12-04):
1. **First gamepad playtest (you):** the kick-about loop is built. Play it and write down what feels wrong; that becomes the tuning list.
2. **Playtest milestone 2 (you):** pass to the teammate, press LB / Tab to switch (check the blue circle follows you), and turn `bAutoSwitchOnPass` off to try wall passes.
3. ~~One opponent + challenges~~ Done 2026-12-05 as a 2v2 (§5 Opposition). Next: **playtest it on a pad**, tune the opponents' difficulty, make your teammate defend, then add formations.
