# PROJECT_CONTEXT.md

This is the source of truth for the project. Read it at the start of every session and update it whenever something significant changes.

_Last updated: 2026-12-31 (Aimed shots: low / top, driven / placed; Create Player screen, in the Creation Zone and in both careers; Begin Game in the online lobby leads to setup and an online career; Demoing sub-menu with drills, free kicks and penalties; Online career lobby screen; Nationality flags in career mode; Tactics page with drag and drop; Cont. Career button on the main menu; Player page from the Squad tab; Club Career Dashboard; Region flags on the Create Club map; Begin game button on Database & Game Setup; Loose balls: the player runs to a predicted meeting point and overrides the stick; Passing and receiving step 1: receivers run to a predicted meeting point, safer target choice, passing debug view; Database & Game Setup screen, Load Career picks a saved club, narrower pass cones, hold X for a long ball, predictive ball touches, weighted turning and braking; earlier: shot aiming by stick up/down, steadier shots, bigger curl; throw-ins with a chosen receiver; pass power adds pace; touch-only ball control; smaller sprint punt)_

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
| Teammates, opponents, goalkeeper, real match loop | ❌ |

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
  - It only counts opponents, and only runs near the ball (see "Match frame rate").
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
    - **Shot height (rewritten 2026-12-15): `BPC_Kicking.ShapeFinesse` now picks the loft for every shot type (`K_UseDistance`=0: Shot, PowerShot, FinesseShot).** Power sets a target height at the goal line: `h = Lerp(FinesseArriveLow 60, FinesseArriveHigh 320, sqrt((power-0.15)/0.85))` cm, so tap ≈ 0.6 m, ~0.4 s hold ≈ 2.0 m (top corner), ~0.55 ≈ 2.3 m, full ≈ 3.2 m (over the bar). Loft is solved with drag + topspin dip: `tan = (h-11 + G/(2kv²)·((e^(2kd)-1)/(2k) - d)) / d`, G = 980 + MagnusK·TopSpin·v. Random vertical error on shots is scaled ×0.35 so power reliably picks height. `K_MinLoft/K_MaxLoft` no longer matter for shots except as the error baseline. **Verified in PIE** (`Dev/BP_ShotHeightTestDriver`, 16 m out, aim left corner): power 0.2 → 1.29 m at the line, 0.55 → 2.33 m, 1.0 → 3.25 m. Finesse curl: `K_Curl[FinesseShot]` 240→320, `FinesseCurlPowerLoss` 0.45→0.3, `BP_Football.MaxMagnusAccel` 1500→2200; a 0.5 finesse starts near the goal centre and bends ~2.7 m into the corner. Not yet playtested on a pad. Copied to all 19 level players.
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
- **(`PassLaneRisk` rewritten 2026-12-27, see "Passing and receiving overhaul")** **Smart receiver choice: passing lanes, marking, stick strength, better lead (2026-12-13, `BPC_Kicking.AssistPass` + new `PassLaneRisk`):**
  - **Why:** the full lock-on picked the receiver by angle and distance only. It ignored defenders, treated a neutral stick like a full one, and under-led runners: the lead used a fixed 8 m/s ball speed and the runner's *current* distance, capped at 1.5 s.
  - **Score per candidate (lowest wins):** `angle × Lerp(PassNeutralAngleWeight 0.35, 1, stick strength) + distance m × PassDistWeight + PassLaneRisk`.
    - Stick strength is the length of `MoveInput`. With a neutral stick, the aim falls back to running direction or facing as before, but angle matters only 35% as much, so distance and safety count more.
  - **`PassLaneRisk(From, To)`** loops over every Pawn that isn't a `BP_FootballPlayer` and adds:
    - **lane:** an opponent between passer and receiver (more than 1 m along the line) within `PassLaneRadius` (150 cm) of it adds up to `PassLanePenalty` (60), fading to 0 at the radius
    - **marking:** an opponent within `PassMarkRadius` (250 cm) of the receiver's predicted spot adds up to `PassMarkPenalty` (25)
    - These are penalties, not exclusions. With no better option the pass still goes and can be intercepted; the ball never bends around anyone.
  - **Lead:** two steps. Predict the receiver at `dist / PassBallSpeed` (1200 cm/s), then re-time the trip to *that* point and predict again. The cap `PassLeadTime` is 1.5 → 2.5 s.
  - It runs only when a pass fires, never per frame. It costs one pawn loop per candidate.
  - Debug: `PassChosenRisk` (the risk of the chosen target) and `LaneRiskAcc` (scratch), in `Kicking|State`.
  - The new tuning values are instance-editable and set on the `BPC_Kicking` defaults, the `Kicking` component in `BP_FootballPlayer` and the placed `BP_FootballPlayer_C_0`.
  - `shortcut:` "opponent" = any Pawn that isn't a `BP_FootballPlayer` (goalkeepers, test dummies). Once teams exist, add a TeamId and use "other team".
  - `shortcut:` the 1200 cm/s nominal ball speed is the same for every pass type; lofted and long passes really travel at different speeds. Feed the real `ComputeLaunchSpeed` result back in if long-pass leads look off.
  - **Not changed:** responsiveness. Wind-up is already 0 for every kick (`K_WindupTime` empty, `KickWindupTime` 0); a pass fires on button release, as soon as the ball is within `KickReach` (50 cm). Kick errors (body angle, power, attributes) still apply on top.
  - **Test rig: `/Game/Football/Dev/BP_PassTargetTestDriver`** (`shortcut:` dev only, a copy of `BP_PassTestDriver` with a new suite). It spawns R1, R2 and a `DefaultPawn` defender, and logs `PASSTEST` lines; grep `PASSTEST DONE`. The test runner's `MoveInput (0,1)` makes him run +X (away from the passer).
  - **Verified in PIE (scripted, minimum power, 0 runtime errors):**

    | Scenario | Result |
    |---|---|
    | a0 / a60 (stick 0° / 60° off a lone receiver) | ✅ locked and received |
    | choose2 (R1 straight, R2 at 45°, stick at R2) | ✅ R2 |
    | neutral (no stick, lone receiver at 45°) | ✅ received |
    | lane (defender in R1's lane, R2 open at 45°, stick at R1) | ✅ switched to R2, received |
    | laneonly (defender in R1's lane, no alternative) | ✅ still passed to R1; the defender blocked it (interception) |
    | marked (defender 1 m from R1, R2 open 10° away, stick at R1) | ✅ R2 |
    | sprint (pass at 37° after a 1.5 s sprint dribble) | ✅ received |
    | runner (R1 running away at about 3.3 m/s, 24 m pass) | ❌ passed 1.08 m from him (was 2.29 m before the lead fix); not collected, because test receivers have AI and attraction off |

  - **Not verified:** gamepad feel, lofted and long passes with the new lead, real opponents (none exist), and the dribble regression (`AssistPass` is only used by the pass branch, so it wasn't re-run).
- **Stick-first receiver selection (2026-12-14, supersedes the scoring and lead above):**
  - **Bug found (measured on the 4-4-2 with teammates moving):**
    - Aimed exactly at one teammate, the code picked someone else in 2 of 5 passes.
    - The ball was aimed up to 17° off the chosen player's real position.
  - **Causes:**
    - Every pass was aimed at a position predicted up to 2.5 s ahead from the receiver's velocity. AI teammates keep shifting with the formation and then auto-run to the ball, so the prediction was wrong.
    - The score also mixed in lane and marking penalties (both goalkeepers count as "opponents") and an angle + distance blend over a 90° cone, which judged angle against the predicted spot. Together these let a teammate the stick wasn't pointing at win.
  - **New `AssistPass` (current positions only):**
    - A teammate inside **`PassConeAngle` (20°, new, `Kicking|Tuning`)** of the stick always beats one outside it.
    - Score = `distance m × (1 + angle ÷ cone)`, lowest wins. Within the cone the **closest** teammate is strongly preferred; angle only settles players at similar distances.
    - **Fallback:** nobody in the cone → the same formula over `PassLockAngle` (90°).
    - The pass is aimed **straight at the chosen player's current position**. `LockYaw` = target yaw, with no partial assist; the existing receiver auto-run brings him onto the ball.
    - **ThroughBall** still leads the runner (single-step lead, `PassLeadTime` cap).
    - Distance logic (`LockDist`) and `LockedPassErrorScale` 0 are unchanged.
  - (`PassLaneRisk`, `PassLane*` and `PassMark*` are in use again since 2026-12-27.) **No longer used:** `PassNeutralAngleWeight`, `PassAssistStrength`. `PassAssistW` is now just 1 when locked and 0 when not.
  - **Verified in PIE** (scripted queue from the human, teammates moving after a teleport, one case per PIE session):
    - Short, 0° at a 26 m player with another 4° off at 6 m → the 6 m player, aim error 1.6°, received.
    - Short, 12° off → the closest in-cone player (10°, 20 m), aim error 0.3°, received.
    - Stick 45° off with nobody in the cone → fallback to the closest (9.6 m), received.
    - Long, 3° off a 51 m player → the in-cone 22 m player, received.
    - Lofted, 0° at 34 m → that player, received.
    - Through ball: leads 17.6° ahead and was **not** collected (fixed 2026-12-15: through balls now start auto-receive).
    - Dribble regression unchanged: lost=2, jog 442, sprint 754, 0 errors.
  - **Not verified:** gamepad feel. Whether 20° and "closest wins" feel right: narrow `PassConeAngle` if passes go to a nearer player you weren't aiming at.
  - `shortcut:` a non-target AI teammate standing on the pass line can still collect the ball (physical `TryReceive`). Selection already prefers the nearer in-line player, so this is rare.
- **Distance-paced passes (2026-12-14):** a tap of A reaches the receiver at any distance. Pace comes from the receiver's distance, not from the power bar.
  - **Which passes:** targeted ground passes (ShortPass). `AssistPass` sets the new `bDistPacedPass` (`Kicking|State`) when there's a target and the pass isn't a ThroughBall.
  - **Length:** `LockDist` = the receiver's distance exactly. Before, it was `max(receiver, power distance)`, so a tap to someone 6 m away was hit for 16 m. Lofted and long passes already used the receiver's distance; ThroughBall still uses the power bar as a minimum.
  - **Speed:** in `ComputeLaunchSpeed`, the ground branch now passes `GroundPassSpeed` an arrival speed of `Lerp(PassArriveNear 12, PassArriveFar 4) m/s` over `PassPaceNearDist 5` → `PassPaceFarDist 45` m, when `bDistPacedPass` is set. Otherwise it uses `K_ArriveSpeed` as before.
    - Close passes are crisp. Far passes arrive softly; their launch is close to the minimum that still reaches, because air drag means a 46 m ground pass needs about 20 m/s.
    - All four values are in `Kicking|Tuning` (instance-editable) and are set on the defaults, the BP component and placed players `C_0`–`C_8`.
  - ~~The power bar no longer changes the pace of targeted ground passes.~~ Since 2026-12-14 it chooses *which* teammate (see the pass-power section). **Superseded 2026-12-23: the bar also adds pace again (see "Pass power adds pace").**
  - **Verified in PIE** (power 0.15, the human passing to moving 4-4-2 teammates):

    | Distance | Launch | Received |
    |---|---|---|
    | 6 m | 13.6 m/s | in 0.47 s |
    | 21.6 m | 15.4 m/s | yes |
    | 29 m | 16.6 m/s | in 1.9 s |
    | 46 m | 20.2 m/s, slowing to a soft arrival | in about 3 s |

    One early 9 m tap rolled past a moving receiver and wasn't repeated. Dribble regression: lost=2, near-miss collected, jog 442, sprint 754, 0 errors.
- **Directional first touch (2026-12-14):** when the receiver is holding the stick, `BPC_BallControl.FirstTouch` and `Trap` now take the ball in stride along the stick direction.
  - **Before:** the touch only damped the ball relative to the facing and right axes, keeping most of the pass's pace. During a turn the ball carried on in the pass direction for about 1 s, ending up to 130 cm away and 110° off the stick.
  - **Now:** the pass's pace is absorbed. The new ball velocity = `MoveDir` × (player speed along the stick, at least 0, + `GetTouchPushSpeed` + any pass pace already along the stick × (1 − quality)). The same quality-scaled sideways randomness applies, and a trap keeps a small downward speed.
  - **With no stick input** the old cushion touch is unchanged.
  - **Verified in PIE** (6 m tap pass, receiver C_0 holding the stick):
    - 47° off the pass line: the ball is within 5° of the stick from the first frame, 50 cm from the feet at 4.7 m/s, and normal dribble touches follow.
    - 143° turn back: 39° on the first frame, then within 6° from 0.18 s, at a steady 60–70 cm.
  - Dribble regression: lost=2, near-miss collected, jog 442, sprint 754, 0 errors.
  - Not tested: a heavy or poor-quality touch on a hard long pass, which still lets some pace through by design.
  - **Testing note:** with the editor window unfocused, `Use Less CPU when in Background` drops PIE to about 3 fps and the dribble regression fails randomly (lost=3–4). For scripted tests, set `EditorPerformanceSettings.bThrottleCPUWhenNotForeground` to false temporarily (restored to true afterwards). Check the frame rate by counting distinct `[frame]` tags in the `DRIBTEST` lines: 200 per 200 is healthy.
- **Close control pass (2026-12-15): attributes, less magnet, shielding, foot sync.** Checked against the "close control and dribbling" spec. Already in place: small touches when slow and big ones at sprint (`GetTouchPushSpeed`), turn and cut touches that follow the stick and are limited by speed (`TurnTouchMaxAngle*`, `Touch_Cut` with left/right foot), and first touches that depend on pass speed (`FirstTouchEasySpeed/HardSpeed`). This pass adds the missing parts:
  - **Attributes shape every player's touch (`BPC_BallControl.ApplySkills`, runs once at BeginPlay after `InitRefs`).**
    - Dribble skill = (0.5 × `AttrDribbling` + 0.3 × `AttrBallControl` + 0.2 × `AttrAgility`) ÷ 100. It scales `LeadDistanceWalk/Jog/Sprint` by `Lerp(SkillTouchScaleLow 1.4, SkillTouchScaleHigh 0.8)` (poor dribblers push the ball further) and `TouchRandomness` by `Lerp(SkillErrorScaleLow 2.0, SkillErrorScaleHigh 0.5)`.
    - First-touch skill = (0.6 × `AttrBallControl` + 0.4 × `AttrBalance`) ÷ 100. It scales `FirstTouchQuality` by `Lerp(FirstTouchSkillLow 0.6, FirstTouchSkillHigh 1.15)`, clamped to 1.
    - The defaults are set so a 70-rated player is almost unchanged: ×0.98 touch length, ×0.95 error, first-touch quality 0.85 → 0.837 (measured in PIE).
    - `shortcut:` applied once at match start, because attributes are fixed. If attributes ever change mid-match (fatigue, injuries), turn this into a per-touch calculation instead of re-running it, since re-running would compound the scaling.
  - **Less magnetic first touch (`ApplyLeash`).** The control-zone pull is now `MapRangeClamped(LastTouchQuality, LeashQualityLoose 0.45 → LeashQualityFull 0.8, 0 → LeashMaxAccel)` instead of always full. Dribble and settle touches have quality 1, so normal dribbling is unchanged. A heavy first touch (a hard pass, a poor first-touch skill, or both) gets a weaker pull or none at all, so the ball can genuinely run away until the next dribble touch reaches it. This is the "Stage 3" item from the assessment. (This replaced the always-true `SelectFloat` `K2Node_CallFunction_169`.)
    - Example (70 rating): an arrival relative speed of 4 m/s gives quality 0.84 and the full pull; 12 m/s gives 0.60 and a 43% pull; 20 m/s gives about 0.29 and no pull.
  - **Shielding (`BPC_BallControl.ShieldedChance(BaseChance, Tackler)`, called in `BP_FootballPlayer.RequestTackle` on the carrier's component).** Win chance × (1 − `ShieldMax` 0.6 × body-between × strength).
    - Body-between = dot(carrier→ball, tackler→carrier), clamped to 0–1. It's 1 when the carrier's body is exactly between the tackler and the ball, and 0 from the side or front.
    - Strength = (0.6 × **`AttrStrength`** (new, `Attributes`, 70) + 0.4 × `AttrBalance`) ÷ 100.
    - AI tackles use the same function. Slide tackles (`SlideWinChance`) are **not** shielded yet.
    - **Verified in PIE** (base chance 1.0, carrier 70/70): directly behind 0.58, 45° behind 0.70, side 1.0, front 1.0, exactly as the formula predicts. Probe: `BP_TackleTestDriver.bProbe` (new, dev only) prints `SHIELDPROBE chance=` for the rig's own position against pawn 0.
    - `shortcut:` the carrier doesn't yet turn their body to shield or slow down into a shielding stance. This is a geometry + attribute bonus only; add a shield stance and animation when animation assets exist.
  - **Foot–ball contact sync.**
    - Before, `ApplyTouch` pushed the ball on the same frame the touch animation *started*, and the foot only reached full extension 0.07 s later, so the ball left before the foot arrived. `Touch_Dribble` also lasted 0.28 s while touches came every 0.2 s, so `StartFootballAction` ignored every second touch, and those touches had no leg movement at all.
    - Now `ApplyTouch` calls **`ScheduleTouch`**. For `Dribble` touches it stores the velocity (`PendingTouchVel`, `bPendingTouch`, `PendingTouchTimer`) and **`UpdatePendingTouch`** (on the tick, right after `SenseBall`) launches it after `TouchContactDelay` (0.07 s, the same as the `Touch_Dribble` contact time in `A_Timing`), through **`LaunchTouchBall`**. The animation still starts at decision time, so the foot and the ball now meet. Losing possession during the delay cancels the pending touch.
    - Every other touch type (FirstTouch, Trap, StopTurn, Settle) still launches immediately. Delaying `StopTurn` produced an extra possession loss at the hard stop in testing (the push was worked out, then applied after the ball had moved), so it was excluded.
    - `A_Timing[Touch_Dribble].x` 0.28 → **0.19 s**, so each touch's animation finishes before the next touch.
    - If you retime the touch animation (or import real clips), keep `TouchContactDelay` equal to the clip's contact time.
  - **Tuning:** `Ball Control|Skill` (the skill ranges and `ShieldMax`), `BallControl|Leash` (`LeashQualityLoose/Full`), `Ball Control|Tuning` (`TouchContactDelay`). Set to 0 / −2 / −1 / 1 to switch each part off (see the A/B below). All are instance-editable and set on the defaults, the `BallControl` template and all 19 placed players.
  - **Dribble regression (`BP_DribbleTestDriver`, A/B in the same session):**
    - **With the new settings neutral:** lost=4. The 2 expected losses (pass, tackle) plus 2 at the *start* of `sprint` and `sprint2`, because the driver presses sprint while holding the ball and that now fires the RT knock-on (2026-12-15). `nearmiss` was not collected.
    - **With the new settings:** the same 4 losses at the same moments, jog 442, sprint 754, average walk/jog ball distance 39/38 cm, 0 runtime errors.
    - So the knock-on losses and the `nearmiss` miss **predate this change**. (Superseded the same day: the knock-on now keeps possession, and the regression is back to lost=2; see the RT knock-on section.)
    - Testing note: Play on the pitch level now opens the main menu, so the driver tests need `bSkipMenu` ticked on `BP_FootballGameMode` (switched back off afterwards).
  - **Not verified:** a hard-pass reception showing the ball running away (the formula and wiring were checked, but there was no scripted pass test), how the contact sync looks on screen, low- or high-attribute players in play, and feel on a gamepad.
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
- **Known gaps:** (2026-12-14: tackling now wins the ball, see the tackling section.)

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

### Pitchside advertising boards (2026-12-14)
- **Assets:** `/Game/FootballPitch/Stadium/AdBoards/`. `M_AdBoard` is lit, with the texture also fed into emissive × `Glow` (0.25; it was 0.6 and looked washed out in the sunset) so it reads like an LED board. There's one instance per sponsor: `MI_Ad_Midayer`, `MI_Ad_4MiDabler`, `MI_Ad_PaddyDuncan` and `MI_Ad_Barone`. The textures are `T_Ad_*` (2048×256, `NeverStream` on, so they never show up blurry).
- **In the level:** 42 engine cubes (8 m × 0.9 m × 15 cm), in the outliner folder `Stadium/AdBoards`. There are 13 along each touchline at y=±3900 (5 m out) and 8 behind each goal at x=±5850. The sponsors rotate. Each cube's front and back faces both read correctly, so you don't need to worry about which way it faces.
- **Swapping an ad:** pick a board and change its material in Details. To change an ad's artwork, re-import its PNG. The source images were made with a PowerShell script and aren't stored in the repo.
- The cubes keep their default collision, so a ball or a player that goes far out of play will bounce off them, as in a real stadium.
- `shortcut:` there are 42 separate actors, not a reusable Blueprint, and the ads are static images, not animated LED. Replace them with an instanced Blueprint once a stadium is built.

### Sunset lighting (2026-12-14)
- **Sun** (`DirectionalLight_0`): pitch −7°, yaw 15°. That's a low sun at the −X end, so shadows stretch towards +X. Temperature 4000 K, intensity 8, shadow distance 250 m, contact shadows 0.05 and cloud shadows on. It's the atmosphere's sun light, so the sky's colour comes from the sun's angle. Raise the pitch (for example to −25°) for afternoon light. Below 4000 K the grass turns khaki.
- **Sky:** `SM_SkySphere` is hidden in the editor and the game. Its flat blue dome was covering the real `SkyAtmosphere`. The atmosphere's `GroundAlbedo` is dark green (0.05, 0.09, 0.03), so below the horizon looks like distant land instead of grey. `SkyLight` intensity is 1 → 0.5 for deeper shadows. Fog density is 0.01.
- **Exposure:** `PostProcess_Sunset` (an unbound PostProcessVolume in the outliner folder `Lighting`) has Exposure Compensation −0.8, so players and boards don't blow out to white. Change it there: lower is darker.
- Shadows use Lumen and virtual shadow maps (already on in `DefaultEngine.ini`). Players cast long sharp shadows, checked in PIE through the broadcast camera.

### Realistic moist grass (2026-12-14, `/Game/FootballPitch/Materials/M_PitchSurface`)
- **How it's made:** everything is procedural, with no textures. The material's Custom HLSL node draws:
  - the lines and the mowing stripes
  - six layers of noise: wear patches, clumps, tufts, fine detail, and blade streaks stretched along the mowing direction
  - yellow-green blade tips, dark roots and dry patches
  - a normal map made from the noise gradient, plus a ±Y lean per stripe. That lean is what catches the light.
  - The node has a second output, `Nrm`, wired to Normal.
- **Stripes depend on the view:** the camera vector sets them, so they swap light and dark when seen from the opposite end and never fade below 50%.
- **Shimmer at a distance:** each noise layer fades out as it gets smaller than a pixel.
- **Moisture:**
  - `Wetness` (Grass group, 0.6) darkens and saturates the colour and lowers roughness from 0.88 when dry to 0.6 when wet. The noise breaks the roughness up so the sheen glints instead of mirroring.
  - Specular is 0.35. A wet roughness of 0.32 looked like wet tarmac, and 0.52 turned the pitch gold when looking into the sun.
- **Tuning:** `BumpStrength` (1) scales the normal detail. The older parameters still work: `GrassColour`, `StripeWidth`, `StripeContrast` and `NoiseAmount`.
- **Checked:** PIE broadcast camera and a low view into the sun. The cost on low-end GPUs has not been measured. The shader does about 24 hash lookups per pixel over the whole pitch.

- **Individual blades + muddy goalmouths (2026-12-15):** the shader source is in `Saved/DSL/pitch.hlsl` and is loaded into Custom_0.
  - **Blades:** two staggered layers of tapered blades about 3–4.5 mm wide and 19–26 mm long. They lie along the mowing direction and flip with each stripe, like Premier League ryegrass cut to about 25 mm. Darker thatch shows between them, and each blade has a rounded normal. They only draw where a blade is wider than about a pixel (camera within roughly 3 m), so the broadcast view still uses the noise turf.
  - **Goalmouth wear:** a worn area centred about 2.2 m out from each goal line and slightly wider than the posts, plus the keeper's track along the line, with ragged stud-churned edges. Inside it:
    - bare wet loam with lighter sand top-dressing and darker hollows that are glossier when `Wet` is high
    - a few surviving tufts
    - a ring of thin yellowed grass where the mowing stripes fade
    - scuffed, dirtier lines
  - **New parameters (Grass group):** `GoalmouthWear` (0 = fresh pitch at the start of the season, 1 = worn in midwinter; values above 1 widen the bald area) and `BladeDetail` (0 turns the blades off).
  - **Checked:** editor captures of the goalmouth from a raised view and at close range. Low-end GPU cost and the PIE broadcast camera have not been checked.

### Corner floodlights (2026-12-14, `/Game/FootballPitch/Stadium/Floodlights/`)
- **`BP_Floodlight`** is built from engine shapes:
  - `Pole`: a cylinder 46 m tall and 1.2 m wide.
  - `Frame`: the lamp head, 10 × 5 m, tilted 30° down.
  - `Lamps`: a glowing panel using `M_FloodlightLamp` (emissive `LampColour` × `Glow` 40). It doesn't cast shadows.
  - `Flood`: a SpotLight, also pitched 30° down. Settings: 150,000 cd, 5600 K, cone 22°/40°, attenuation 160 m, source radius 120 for soft shadows, and shadows on.
- **The switch:** `bLightsOn` (Floodlight category, default true) is instance-editable. The construction script shows or hides `Flood` and `Lamps`. The pole and head always cast sun shadows, which is how they shade the pitch in daylight.
- **In the level:** four towers, `BP_Floodlight_C_0..3` (labelled Floodlight_NE/SE/NW/SW).
  - They stand at (±6100, ±4250), on the pitch slab just behind the ad boards. The slab ends at ±6250/±4400; first placed further out, the towers sat off the slab and their shadows had nothing to land on.
  - Each one is turned to face the centre spot.
- **Checked:**
  - In PIE, each player has a four-way cross of shadows.
  - With the lights off in the editor, the poles cast long sun shadows across the pitch.
  - From a wide shot, auto exposure adapts to the lit pitch, so the sky looks like night.
- **Cost:** four shadow-casting movable spotlights plus the sun. Not yet profiled on a typical PC. If it's too heavy, turn off `CastShadows` on two of the lights, or lower the shadow resolution.
- `shortcut:` the towers are made from engine basic shapes in plain colours. Replace them with a modelled tower mesh at the presentation phase.

### Two-tier stands, inspired by Stamford Bridge (2026-12-14, `/Game/FootballPitch/Stadium/Stands/`)
- **`BP_Stand`:** the construction script builds the whole stand from 5 InstancedStaticMesh cube components:
  - `Steps`: concrete. `Seats`: red, a seat pan plus a backrest per seat. `Fascia`: white. `Roof`: dark. `Walls`: grey.
  - **Profile:** a lower tier (16 rows, 80 cm deep, 38 cm rise, solid down to the ground), then a 4.5 m gap with a white fascia, then a steeper upper tier. The upper tier has 18 rows with a 55 cm rise and overhangs the lower tier by 3 m.
  - **Structure:** a concourse wall, a full-height back wall, and a flat roof that overhangs the front of the upper tier by 4 m and has a white front edge.
  - Every setting is instance-editable in the `Stand` category: `Length`, `ArcAngle`, `SeatSpacing` (52), `RowDepth`, `LowerRows`/`UpperRows`, rises, `UpperGapZ`, `UpperOverhang`, `RoofHeight` and `RoofOverhang`.
- **Straight or curved:**
  - `ArcAngle` = 0 gives a straight stand: `Length` runs along local X, centred on the actor, and rows go back along +Y. The actor sits on the front edge.
  - `ArcAngle` > 0 curves the stand around the actor origin, from local +X towards local +Y. Use this for corners.
- **How it works:** helper functions `AddPiece` (place one cube, straight or on the arc) and `Strip` (repeat pieces along one row).
- **In the level:** the broadcast camera is on −Y and looks towards +Y.
  - `Stand_Far` (BP_Stand_C_1): opposite the camera, at (−50, 4500), yaw 0, Length 12600.
  - `Stand_End` (C_2): on the right of the camera, behind the −X goal, at (−6350, 50), yaw 90, Length 8900.
  - `Stand_Corner` (C_3): at (−6350, 4500), yaw 90, ArcAngle 90. It joins the two without a gap.
  - The near side and the +X end are open.
- **Instance count:** about 30k seat instances in total.
- **Checked:** editor views from the pitch, with no log errors. The default broadcast camera framing at kick-off barely shows the stands.
- **Don't write ISM instances from an MCP script:** setting `PerInstanceSMData` with `set_properties` drops the last element, and 3,000 entries froze the editor for more than 10 minutes. Always build instances in the construction script.
- `shortcut:` the stands are made of cubes and have no stairways, vomitories, end walls or crowd. The NW floodlight stands in front of the corner stand, and the stands' undersides are open, with no ground beyond the pitch slab.

### Outfield kit (2026-12-14)
- **`/Game/Football/Materials/Kits/M_Kit_Outfield`**: one material on both mannequin slots that paints the kit by body region. A Custom HLSL node `KitRegions` reads `PreSkinnedPosition` (the rest-pose position, passed through a VertexInterpolator), so the kit follows animation. The regions, using rest-pose height z in cm (0 = feet) and side distance |x|: boots under 9, socks 9–50 (blue band 44–50), shorts 62–100 with |x|<24, shirt 100–153 with |x|<36 (cuffs at |x|>33, collar at z>148 with |x|<11). Everything else is skin.
- **Colours:** `ShirtColor`, `ShortsColor`, `SocksColor`, `TrimColor` and `SkinColor` are vector parameters. Make a Material Instance for an away kit or opponents. The style is Chelsea 2012 home, with no crest, sponsor or maker logos (trademarks).
- **Applied:** `OverrideMaterials` on the `BP_FootballPlayer` mesh, and on the level-placed `BP_FootballPlayer_C_0`. The goalkeeper keeps `MI_KeeperKit`.
- `shortcut:` the kit is painted onto the body. There's no cloth simulation, because that needs a separate shirt/shorts skeletal mesh rigged to the Manny skeleton (from Fab, or modelled in Blender), which then gets a Chaos Cloth asset. The region cut-offs only fit `SKM_Manny_Simple`.

### Blue team in a 4-4-2 (2026-12-14)
- **In the level** (outliner folder `Teams/Blue`), attacking +X, which is right to left on the broadcast camera:
  - **Back four** at x≈−3200: `Blue_RB` (y +2200), `Blue_RCB` (+750), `Blue_LCB` (−750), `Blue_LB` (−2200).
  - **Midfield four** at x≈−1600: `Blue_RM` (+2300), `Blue_RCM` (+800), `Blue_LCM` (−800), `Blue_LM` (−2300).
  - **Strikers:** you (the GameMode puts you on the centre spot) and `Blue_ST2` (the old `Teammate_1`, now at −400, −900).
  - **`Blue_GK`:** a second `BP_Goalkeeper` at x=−5150. `BPC_Goalkeeper.InitKeeper` finds the goal on its own side, so it needs no changes. (Superseded 2026-12-18: now `Blue_GK_Player`, see "Keepers are real players".)
- **Formation AI** (`BPC_PlayerAI`): the new function `SupportTarget` is called just before the support `MoveTo` (ThinkAI `K2Node_CallFunction_54` → `_41`).
  - If `bHoldFormation` is on (instance-editable; on for the 9 placed players, off on the template), the player's location the first time it runs is stored as `FormationSpot`. The player then holds `FormationSpot + ball × (FormationShiftX 0.35, FormationShiftY 0.25)`.
  - Otherwise it does what it did before: the support spot 6 m ahead of you.
  - **To change the formation:** drag the players in the editor.
  - Receiving, meeting the ball and return passes are unchanged.
- **Why not set `FormationSpot` directly:** the MCP `set_properties` call only writes X on vectors of placed actors, so the spot is taken from where the player stands at kick-off instead.
- **Verified in PIE:** at kick-off all 9 were on their spots. With the ball moved to (3000, 1500), every player shifted by about (+980, +350) and the shape held. Both keepers advanced to about ±4810. There were no gameplay errors (the only log errors came from editor-tool calls made during PIE).
- `shortcut:` the human's spawned pawn has no formation spot. If you switch away from it, it goes back to the old "support the human" behaviour. AI players don't go back to their spots at kick-off; they just walk there. (Teams added 2026-12-14, see the red team section.)

### Red rival team in a 4-4-2 + teams (2026-12-14)
- **Teams:**
  - New `BP_FootballPlayer.TeamId` (int, `Football|Team`, instance-editable): blue/you = 0, red = 1.
  - New functions on the player:
    - `GetTeam()` returns the player's `TeamId`.
    - `SameTeam(Other) → bSame` casts `Other` to a player and compares teams; it returns false if `Other` isn't a player.
  - **Used in:**
    - `BPC_Kicking.AssistPass`: the target loop only considers same-team players. The condition is `NotEqual AND SameTeam`, with the call inserted before the loop's branch.
    - `BP_FootballPlayerController.SwitchToNearestToBall`: you can only switch to your own team.
    - Auto-switch follows `LockTarget`, so it's covered too.
- **Red players** (outliner `Teams/Red`, placed `BP_FootballPlayer` facing yaw 180, `TeamId` 1, `PlayerAI.bHoldFormation` on, mesh `OverrideMaterials` = `/Game/Football/Materials/Kits/MI_Kit_Red` on both slots):
  - Red attacks −X. It's the blue shape mirrored, with each player's right side at −Y.
  - **Back four** at x 3200: `Red_RB` (y −2200), `Red_RCB` (−750), `Red_LCB` (+750), `Red_LB` (+2200).
  - **Midfield four** at x 1600: `Red_RM` (−2300), `Red_RCM` (−800), `Red_LCM` (+800), `Red_LM` (+2300).
  - **Strikers** `Red_ST1` / `Red_ST2` at (950, ∓500), outside the centre circle at kick-off.
  - The existing `BP_Goalkeeper` at +X (`MI_KeeperKit`) keeps red's goal. (Superseded 2026-12-18: now `Red_GK_Player`.)
- **`MI_Kit_Red`:** a Material Instance of `M_Kit_Outfield`. Shirt, shorts and socks are (0.55, 0.01, 0.015) and trim is light grey. It reads slightly orange under the sunset light; deepen `ShirtColor` if wanted.
- **What red does now:** the same `BPC_PlayerAI.ThinkAI` as blue AI.
  - They hold their formation spot, shifted with the ball.
  - They step in and collect a ball rolling at them, which works as interceptions.
  - With the ball they stop, face you and play a short pass to a red teammate (`bReturnPass`).
- **Verified in PIE:**
  - At kick-off all 10 red players were on their spots with `TeamId` 1, and the human is `TeamId` 0.
  - A short pass aimed straight at `Red_ST1` (11 m, 0°) did **not** lock to him. It locked to the blue `C_0` through the existing fallback cone.
  - Dribble regression: lost=2, near-miss collected, jog 442, sprint 754, 0 errors. An editor capture shows both 4-4-2 shapes.
  - **Not verified:** manual switching (LB/Tab) near red players, which can't be pressed from a script; red AI passing among themselves in a real match.
- **Note:** PIE names shifted. Red players are `BP_FootballPlayer_C_9`–`_18`, and the spawned human is now `BP_FootballPlayer_C_19` (used to be `_9`). Update test scripts accordingly.
- `shortcut:` red has no attacking or defending AI. Nobody presses, tackles or chases the ball (there's no tackle system yet). `UpdatePressure` and pass lane/mark logic still count *any* pawn, teammates included. Switch them to `SameTeam` = false when opponent AI arrives.
- **Editor quirk:** compiling `BP_FootballPlayer` through MCP sometimes reports "Attempted to access REINST_BP_FootballPlayer_C_0 via property K2Node_DynamicCast_AsCharacter". It's a `LogScript` warning from a stale animation instance in a transient world, which the tool raises as an error; the compile and save still go through. It clears after a PIE start/stop.

### Team tactics: possession-aware positioning (2026-12-14)
- **Where:** all in `BPC_PlayerAI`, inside the existing `SupportTarget` (the `bHoldFormation` path). `ThinkAI` is unchanged: receiving, passing and the old fallback all still work as before. The human-controlled pawn never runs it.
- **Possession:** the ball stores the last team to control it.
  - `BP_Football.LastTeam` (int, -1 = nobody yet), with functions `SetLastTeam(Team)` and `GetLastTeam()`.
  - `BPC_BallControl.SetPossession` calls `SetLastTeam(player.GetTeam())` whenever a player gains the ball.
  - **Why on the ball, not "who has it now":** AI players pass almost instantly, so a current-carrier check almost never sees possession. Keeping it as one state on the ball also suits a server-authoritative setup later.
- **`UpdateTeamPhase`** (runs every `DecisionInterval` 0.25 s, not every frame):
  - Sets `Phase`: 0 = nobody has touched it yet (old behaviour), 1 = we attack, 2 = we defend.
  - Sets `AttackSign`: team 0 attacks +X, team 1 attacks −X.
  - Sets `CarrierLoc`, and whether I'm my team's nearest player to the ball.
  - `bIsPresser`: when defending, my team's nearest player closes down the carrier if within `PressRadius`.
  - `bChaseBall`: on a slow loose ball, my team's nearest player within `ChaseRadius` goes for it.
- **`ComputeTacticalTarget`:** role comes from the formation spot's depth.
  - Forward = more than −10 m from halfway on our side; defender = deeper than −25 m; everyone else is a midfielder.
  - Depth = spot depth × compactness + push/drop + ball × `FormationShiftX`.
  - **Attacking:**
    - Push up by `AttackPush` and spread to `AttackWidth`.
    - Forwards stay `StrikerLead` ahead of the ball; defenders stay at least `DefenderCover` behind it.
    - Players keep `CarrierClearRadius` away from our own carrier, which leaves passing options.
  - **Defending:**
    - Drop back by `DefendDrop`; forwards drop only `ForwardDropScale` of that, so strikers stay higher.
    - Narrow to `DefendWidth` and tighten to `DefendCompact`.
    - Everyone but the forwards stays goal-side of the ball.
    - Defenders and midfielders lean `MarkWeight` towards the nearest opponent within `MarkRadius`, standing `MarkGoalSide` goal-side of him.
  - **Always:**
    - Players are pushed apart from teammates closer than `SpacingRadius`.
    - Depth is clamped to `BoxEdgeDist` from each goal line, and width to the touchlines.
- **Movement quality (in `SupportTarget`):**
  - The target eases in (`VInterpTo`, `TargetSmoothing`), so phase changes become runs, not snaps. Pressing and chasing skip the easing.
  - A player settles within `ArriveRadius` and only moves again once his spot is `FormationArrive` (3.5 m) away, which stops jitter.
  - He sprints only if more than `SprintDist` from his spot, or more than 3 m away when pressing or chasing.
  - The existing `MoveTo` slows him on approach.
- **Tuning** (`AI|Tactics`, instance-editable; set on the CDO, the player template and all 19 placed players):

  | Group | Settings |
  |---|---|
  | Push and drop (cm) | AttackPush 900, DefendDrop 900, ForwardDropScale 0.4 |
  | Compactness and width | AttackCompact 0.85, DefendCompact 0.7, AttackWidth 1.2, DefendWidth 0.8 |
  | Roles (cm) | StrikerLead 500, DefenderCover 1200, BoxEdgeDist 600 |
  | Pressing and chasing (cm) | PressRadius 1500, PressGoalSide 120, ChaseRadius 2500 |
  | Marking | MarkRadius 800, MarkWeight 0.6, MarkGoalSide 150 |
  | Spacing (cm) | SpacingRadius 900, CarrierClearRadius 700 |
  | Movement | TargetSmoothing 1.5, SprintDist 900, FormationArrive 350, DecisionInterval 0.25 s |

- **Verified in PIE:**
  - **Human on the ball:** blue is Phase 1 and red Phase 2. Blue's back line moved from −3200 to about −2000, and red's from 3200 to 3135. Red's midfield dropped 4 m behind its kick-off line, and red ST2 pressed the human.
  - **Ball given to a red midfielder:**
    - Within 1 s `LastTeam` was 1 and the phases flipped.
    - Over the next 4 s, blue's back line dropped from −2005 to −2463 and its midfield from −660 to −1218, while red's midfield pushed up from 1907 to 1097.
    - The movement was smooth, with no snapping.
  - Dribble regression: lost=2, near-miss collected, jog 442, sprint 754, 0 errors.
- **Editor quirk:** recompiling `BPC_PlayerAI` after adding variables reset `bHoldFormation` to false on all placed players, which put them back in the old "cluster around the human" fallback. It was set back to true and saved. If players start bunching, check that flag first.
- `shortcut:` no tackling, so a presser only shadows the carrier, and red AI passes instantly, so pressing against AI rarely shows. There are no runs in behind or off-ball runs timed to passes (forwards only hold `StrikerLead` ahead of the ball). There's no offside line, and keepers aren't part of the tactics. `UpdatePressure` still counts teammates. Upgrade with the tackle/opponent-AI phase.
- `shortcut:` each AI scans all players with `GetAllActorsOfClass` every 0.25 s (20 players, so cheap). Move it to a team manager if squads or more agents grow.

### Tackling: B wins the ball, AI tackles too (2026-12-14)
- **Input:** `BP_FootballPlayer.KickButtonPressed`. If the button is `Shoot` (B / L), you don't have the ball and someone else does (`IsBallHeldByOther`), it calls `RequestTackle`. Otherwise it starts charging a shot as before. Shots and first-time shots on a loose ball are unchanged. A B release with no charge does nothing (`ReleaseCharge` checks `bCharging`).
- **`RequestTackle`** (rewritten; it used to only add to `TackleCount` for the animation):
  1. It only runs without the ball and once `TackleReadyTime` has passed. It sets `TackleReadyTime` to now + `TackleCooldown`, still adds to `TackleCount` (for the animation), and sets `TackleResult` to 2 (miss).
  2. The ball must be within `TackleRange` (170 cm) and in front of the tackler (dot > `TackleConeDot` 0.2).
  3. For an opponent who has the ball (`SameTeam` false), the win chance is `MapRangeClamped(distance, 60→TackleRange, TackleWinNear 0.85 → TackleWinFar 0.35)`.
  4. **On a win:**
     - the carrier gets `SetPossession(false, true)` (with the reclaim lockout)
     - the tackler gets `SetPossession(true, false)`, which also sets `BP_Football.LastTeam`, so both teams switch phase
     - the ball is nudged towards the tackler at `TacklePokeSpeed` 250
     - `TackleResult` is set to 1
     - the loser gets `BlockTackleFor(TackleRecoverTime 1.5 s)`, so he can't tackle straight back
- **Why the tackler takes possession directly:** a loose poke ended up nearer the old carrier, who just collected it again (seen in PIE). This also follows the earlier rule that turnovers must be explicit, which suits a server-authoritative design: the server runs `RequestTackle`.
- **AI:** in `BPC_PlayerAI.SupportTarget`, every decision tick (0.25 s), the team's presser (`bIsPresser`) calls `RequestTackle` with chance `AITackleChance` (0.2) when the ball is within `AITackleDist` (170). Blue and red use the same code, so AI against AI works too.
- **Presser target changed:** the presser now heads for the ball, stopping `PressGoalSide` (now 90 cm) short of it on his own side, instead of standing 120 cm goal-side of the carrier. Before, he waited out of reach whenever the carrier faced away from him.
- **Tuning:**
  - `Tackle|Tuning` on the player: TackleRange 170, TackleCooldown 1.0, TackleWinNear 0.85, TackleWinFar 0.35, TacklePokeSpeed 250, TackleConeDot 0.2, TackleRecoverTime 1.5. Set on the CDO and all 19 placed players.
  - `AI|Tactics`: AITackleDist 170, AITackleChance 0.2.
  - `bReturnPass` on `BPC_PlayerAI` is now instance-editable, so you can make one AI player hold the ball.
- **Verified in PIE:**
  - **AI against you:** red ST2 won the ball from the human at kick-off on his first tackle (`TackleResult` 1, `LastTeam` 0 → 1). The win was recorded on the ball.
  - **You against AI:** used the dev rig `/Game/Football/Dev/BP_TackleTestDriver` (`shortcut:` test only; set `bFire` and it calls `KickButtonPressed` / `KickButtonReleased("Shoot")` on player pawn 0).
    - The human stood 95 cm behind a red midfielder holding the ball, with the ball 124 cm in front of him.
    - First try missed (`TackleResult` 2), second won: the human had the ball, `LastTeam` 0, ball 46 cm in front of him.
    - He kept it for the 1.5 s recovery; then, standing still, the red player tackled him back.
  - **Before the fix:** a red AI presser tackled about twice a second, and you got the ball straight back. Both are fixed by the 0.2 chance, the 1.0 s cooldown and direct possession.
  - **Dribble regression:** every phase is the same as the baseline (lost=2 by the end of the test, near-miss collected, jog 442, sprint 754, 0 errors). Then lost=3 and 4 *after* DONE, because red pressed and tackled the idle player. That's expected now.
- `shortcut:` no attributes (tackling / strength / dribbling), no tackle angle or "from behind" penalty, no fouls, no slide tackle, and no tackle-specific animation beyond the existing `TackleCount` trigger. A missed tackle has no stumble or penalty beyond the cooldown. Uses `RandomFloat`, so it must run server-only for multiplayer.
- **Superseded in part (2026-12-15):** attributes, loose-ball tackles, a slide tackle and stumbles now exist. See "Physical contact" below.

### Physical contact: shoulder challenges, strength duels, slide tackle, stumbles (2026-12-15)
- **Already in place before this:** capsules block each other (pawn–pawn collision) and the ball, so passes get blocked and deflected. Standing tackles (B), jockeying (L2) and AI tackles were built. `ShieldedChance` gives the body-between-ball-and-tackler reduction. AI players step in to collect loose balls (interceptions).
- **Strength duel:** two new functions on `BP_FootballPlayer`.
  - `PhysPower()` = 0.6 × `AttrStrength` + 0.4 × `AttrBalance` + `PhysMomentumWeight` (15) × CurrentSpeed / SprintSpeed. So a sprinting player hits harder than a standing one.
  - `DuelFactor(Other)` = clamp(1 + `DuelGain` (2) × (my power − their power) / 100, 0.4, 1.6). With equal players it's 1.0; 10 points stronger gives 1.2.
- **Shoulder challenge (new, automatic):** `UpdateShoulder`, called every tick at the end of `UpdateDesiredMovement`.
  - It runs for a player without the ball who is within `ShoulderRange` (95 cm, centre to centre; capsules touch at 70) of an opponent carrying the ball. `TackleReadyTime` must have passed, and he must not be sliding.
  - One contest every `ShoulderInterval` (0.7 s; it reuses `TackleReadyTime`, so a contest also delays the next tackle). The carrier loses with chance `ShieldedChance(ShoulderLoseBase 0.22 × DuelFactor)`, so it's lower when the carrier shields with his back to you.
  - **The carrier loses:** `SetPossession(false, true)`; the ball just keeps rolling, so it's a genuinely loose ball. The carrier stumbles and the challenger slows.
  - **The challenger loses:** the challenger stumbles and the carrier slows.
  - **`ApplyContact(bStumble)`:** CurrentSpeed × `ContactSlow` (0.8). With bStumble, `StumbleUntil` = now + `StumbleTime` (0.5 s), and while that's active `UpdateShoulder` caps TargetSpeed at `StumbleSpeed` (150).
  - `ShoulderMinSpeed` is 0: a defender standing in the dribbler's path also contests. At 150 (moving challengers only), no contest happened in 45 s of play, because AI pressers stand still in front of the ball.
- **Standing tackle (`RequestTackle`):** the chance is now × `DuelFactor(carrier)`.
  - On a win, with `CleanWinShare` (0.6) the tackler takes the ball as before (`TackleResult` 1).
  - Otherwise it's a **loose ball** (`TackleResult` 3): nobody owns it, it's poked along the tackler's facing at `LoosePokeSpeed` (450), and the carrier stumbles. This answers "avoid excessive automatic ball-winning".
- **Slide tackle (X / K without the ball while an opponent has it):** the code (`RequestSlide`/`UpdateSlide`/`SlideContact`/`SlideKnock`) already existed but was never called and all its tunings were 0.
  - It's now wired up: `KickButtonPressed` sends "LongBall" to `RequestSlide` under the same condition B uses for tackling. `UpdateSlide` runs every tick after `UpdateShoulder`.
  - Tunings (`Tackle|Slide`, instance-editable): MinSpeed 400, SpeedBoost 1.15, TimeMin/Max 0.45/0.7, GetUp 0.6, ReachFwd 90, ReachRadius 75, WinChance 0.75, KnockSpeed 700.
  - A win is now `ShieldedChance(SlideWinChance × DuelFactor)`, and the carrier stumbles. A miss leaves the slider out of play for slide time + get-up (about 1.1–1.3 s).
- **Pressure fix:** `BPC_BallControl.UpdatePressure` counted *every* pawn, teammates included, as "nearest opponent". It now uses only `BP_FootballPlayer` actors on the other team (`SameTeam`). In Practice there are no opponents, so pressure never tightens touches there.
- **Tuning:** all in `Physical|Tuning` on the player, instance-editable, and set on the defaults and all 19 placed players. State: `StumbleUntil`, `ShoulderResult` (1 = I won it, 2 = I lost; instance-editable for tests). `TackleResult` is now instance-editable too, for tests.
- **DSL gotcha (cost a test run):** `(CallFunction|Fn x)` on a function of the *same* Blueprint wires a positional `x` into **self**, not the first parameter. Calls to `SameTeam`/`DuelFactor` were silently running on the other player with `Other` = None. They were fixed by relinking the pins. Use `(CallFunction|Fn :self target :Param x)` and check pin links afterwards.
- **Verified in PIE (live match, the human driven by `Dev/BP_TackleTestDriver`, which now has `MoveX`/`MoveY` and `bSlide`):**
  - The human jogged through the red team for 50 s:
    - One shoulder contest, which the red defender lost (`SH2`, he stumbled).
    - One AI tackle ended as a loose ball (`TK3`).
    - No Blueprint errors.
    - The human still dribbled the length of the pitch more than once: contests are deliberately rare.
  - **Slide tackle:** red set to `bReturnPass` false (holds the ball); the human was placed 2 m from the ball; the rig turned him to the ball and pressed X.
    - In the trial where the slide started, it won: `TackleResult` 1, the carrier lost the ball and got `StumbleUntil`.
    - In the other trial the slide didn't start (most likely still on tackle cooldown). So that's one success, not a rate.
- **Not verified:**
  - win/loss rates and the strength A/B (90 vs 50 strength). The formula is above, but there's no measured sample.
  - pad feel.
  - slide direction from the real stick (the test turned the actor instead).
  - whether the dribble regression baseline still holds.
- `shortcut:` there's **no slide animation** (the player glides upright; `SlideAlpha` is computed but nothing reads it). There are also no fouls, no tackle "from behind" penalty, no physical knock-down, and AI players never slide or shoulder on purpose: the contest is automatic when close. Uses `RandomFloat`, so it must run server-only for multiplayer.

### Predictive touches and weighted movement (2026-12-27, gameplay overhaul stages 1–3)
**Why:** the ball fell behind the player. Measured per frame (after physics): 26% of frames behind when releasing the stick at a sprint, 39% in a 180° turn, and in one of two runs 4% of a straight sprint.
**Root cause:** touches were aimed at where the player *is*, not where he *will be*.
- `CorrectTouch` knocked a ball that was slightly too far ahead backwards, mid-run, and the player ran over it.
- No touch allowed for the player speeding up or braking.
- Settle and `StopTurn` touches slowed the ball at once, while the player needed up to about 2 m to brake.
- Not the cause: friction. `RollingResistance` 450 against `BallRollDecel` 260 is a deliberate calibration.

**Ball (`BPC_BallControl`). The touch-only rule still holds: single impulses, no continuous pull.**
- `GetTouchPushSpeed` (used by dribble, first touch, trap, settle): push = gap/T + ½(player acceleration + ball deceleration)·T, so the ball is at foot + lead when the next touch is due (T = `TouchInterval`). It can only go below player speed when he is slowing down.
- `UpdateTouchTiming`: `TouchInterval` runs from `TouchIntervalSlow` (0.4 s, walk) to `TouchIntervalFast` (0.3 s, sprint). **Do not tune `TouchInterval` itself: it is overwritten every frame.**
- `CorrectTouch`: only pulls back a ball that is too far ahead when he is braking or has no stick input. `TouchBallTo` also allows for acceleration.
- `SettleTouch` (replaces ball speed × `StopTouchFactor`, which is now unused): the ball paces the braking player.
- `BrakeTurn`: on a reversal above `SharpTurnPivotSpeed` he brakes with the ball at his feet, then turns it.
- Values: `LeadDistanceJog` 16→28, `LeadDistanceSprint` 25→40, `LeashBehind` 10→45, `CorrectStopScale` 0.55→0.9.

**Movement (`BP_FootballPlayer`)**
- `SpeedRate`: the only place that decides how fast speed changes. `UpdateSpeed` and the ball prediction both read it, so change it there only. Sprint acceleration fades towards top speed (`SprintAccelFade` 0.6). Easing off with the stick held uses `EaseDeceleration` 450; releasing the stick still uses `Deceleration` 900.
- `UpdateDirection`: turning eases in (`TurnEaseSpeed` 14) and out (`TurnEaseAngle` 35°).
- Momentum with the ball is back on: `MomentumGripWithBall` 8→5, `MomentumMaxAccelWithBall` 8000→3500. `TurnRateSlow` 450→400. `SharpTurnAngleSprint` 75→60 (now instance-editable), so a 90° cut at sprint should always plant.
- All values are on the defaults, the template (ball) and the 21 placed players.

**Verified in PIE (scripted, about 75 fps)**

| | Before | After |
|---|---|---|
| Ball behind, walk / jog / sprint / slowing / hard stop | 0–4% (varied by run) | 0% in 4 runs |
| Ball behind, releasing at a sprint | 26% (to −44 cm) | 0% (closest 37 cm ahead) |
| Ball behind, 180° from standing | 39% | 12% (stepping over the ball) |
| Closest the ball gets while sprinting | −11 to 30 cm | 44 cm (final code, 2 sprints) |
| Full-sprint 180°: furthest the ball gets | 114 cm (2026-12-23) | 58 cm |
| Jog 90° / standing 180° turn time | ~0.25 / ~0.42 s | ~0.35 / ~0.55 s |

- Dribble regression lost=2 (deliberate pass and tackle). `BP_TouchTestDriver`: chest, knee and strafe control still work; no loss in any sprint turn. 44 s of AI 11v11: no stalls. 0 runtime errors.
- `BP_DribbleTestDriver` now logs `DRIBOFF` every frame: `fwd` = cm in front of the player (negative = behind), `lat` = sideways. **Judge the ball position by `fwd`, not `d`.** In Practice, set `PracticeSpotX` to −4000 for this rig, or the GameMode teleports the player mid-test (restore 3150).
- **Not verified:** gamepad feel, how it looks on screen, low frame rates, high/low attributes, the sprint 90° cut after the `SharpTurnAngleSprint` change, pass completion or balance over a full match.

**Overhaul: what is left**
1. **Gamepad playtest (user)** before more tuning.
2. Stage 4: walk/jog/sprint already differ in distance and rhythm, but there is no separate close-control state. No stamina exists.
3. Stage 5: first touch still ignores body angle, weak foot, own speed and pressure on arrival. Passing not changed in this pass.
4. Stage 6: attributes already scale speed, turning, touch length and error; not re-tested here. Contact not changed.
5. Tuning is still copied onto 21 placed players. Move it to one data asset (GAMEPLAY_AUDIT §3.2) before adding much more.
6. Debug display: `bShowDebug` exists; predicted ball position, touch interval and attributes are not shown.
7. **Animation is the limit.** Only stock Mannequin walk/jog/idle clips. Needed: sprint, start, stop, plant-and-turn 90/180, dribble touches (left/right, walk/jog/sprint), shield, strafe/backpedal, receive, pass, shot, tackle, header. Touches cannot follow the real stride until those exist.
8. Multiplayer: nothing is replicated and it was not tested. The new logic is plain per-touch impulses that a server can own (Phase 6).

### Heavier turning and momentum (2026-12-15, user: "turning on a sixpence")
- **Tuning changes** (`Movement|Tuning`; set on the defaults and all 19 placed players; AI and human players share them):

  | Setting | Old | New |
  |---|---|---|
  | `TurnRateSlow` | 720 | **450** |
  | `TurnRateSprint` | 180 | **140** |
  | `Acceleration` | 650 | **520** |
  | `SprintAcceleration` | 380 | **320** |
  | `Deceleration` | 1200 | **900** |
  | `SharpTurnDeceleration` | 1800 | **1300** |

- **New: `UpdateTurnSlowdown`** (every tick, last in `UpdateDesiredMovement`). With stick input and not strafe-dribbling: TargetSpeed × (1 − `TurnSlowdown` (0.3) × clamp(|desired − current move yaw| / 90°, 0, 1)). A cut sheds speed while the body comes round, and it builds back up once aligned. Sharp turns (more than 120° at jog) still use the existing `SharpTurnSpeedFactor` plant.
  - **DSL gotcha:** `Clamp(Float)` was written with Max = 0 although the code said 1.0, which would have frozen everyone with stick input. It was fixed with `set_pin_value`, and the other functions written today were checked for dropped literals (none).
- **Measured in PIE** (Practice, jogging with the ball, `Dev/BP_TackleTestDriver` stick):

  | | Before | After |
  |---|---|---|
  | 180° reversal: facing time / overshoot | 0.36 s / 47 cm | **0.50 s / 66 cm** (speed dips to 0.8 m/s) |
  | 90° cut: facing time / lowest speed | 0.21 s / 4.4 m/s (no loss) | **0.24 s / 3.5 m/s** |
  | 90° turn from standing | 0.17 s | 0.19 s |
  | Stop from jog | — | 0.51 s, 1.05 m |
  | Standing to 4 m/s | — | 0.8 s |

  The ball was kept in every phase.
- **Not measured:** sprint turns, the dribble regression baseline (expect jog/sprint distances and the RT knock-on re-collect time to shift slightly), gamepad feel, and AI positioning (slower turns may make pressers overrun).
- Tuning: for heavier, raise `TurnSlowdown` (0.4–0.5) or lower `TurnRateSlow`; for snappier, the reverse. `Deceleration` controls how far you slide to a stop.

### Strafe dribble: hold L2 (Q) with the ball (2026-12-15)
- **What it does:** hold L2 with the ball and the player locks the direction he's facing. The stick then moves him in any direction (sideways, backwards, diagonally) while his body keeps facing the same way and the ball stays at his feet in front of him. Let go and normal dribbling resumes; he turns back to face where he's running.
- **`BP_FootballPlayer.UpdateStrafeDribble`** (every tick, last in `UpdateDesiredMovement`, after `UpdateSlide`):
  - `bStrafeDribble` = `Kicking.bLiftHeld` AND has the ball.
  - On the first frame it's on, it stores the actor yaw in `StrafeYaw`.
  - While it's on, TargetSpeed is capped at `StrafeDribbleSpeed` (330), or `StrafeDribbleBackSpeed` (230) when the stick points more than about 107° away from the facing (cos < −0.3).
- **`ApplyMovement`:** the strafe blend now runs for `bStrafeHeld OR bJockey OR bStrafeDribble`, the same body lock the jockey uses.
  - The function was rewritten through the DSL, with the same logic plus the extra condition.
- **`BPC_BallControl.UpdatePossession`:** while the player has `bStrafeDribble`, it calls the new **`StrafeHold`** *instead of* `ApplyAssist`/`ApplyLeash`/`TryDribbleTouch`.
  - **`StrafeHold`:** it steers the ball's velocity towards player velocity + (target − ball) × `StrafeHoldGain` (8/s). The target is player + **actor forward** × `StrafeBallDist` (40 cm).
  - The correction is capped at `StrafeHoldMaxAccel` (3000 cm/s²; the leash is 3500), × Lerp(0.7, 1.15, Dribbling/100). So low-dribbling players lose the ball more easily on sharp direction changes, and it isn't a perfect magnet. Tackles, shoulder challenges and `LoseDistance` still apply.
  - Every `StrafeTouchInterval` (0.3 s) while moving it fires `OnBallTouched("Dribble")`, which drives the foot animation, and records the touch on the ball.
  - **Gotcha:** `BallControl.FacingDir` is the *movement* direction, not the body. The first version used it, and the ball sat 47 cm beside the player when going sideways and behind him when going backwards. `StrafeHold` uses `GetActorForwardVector` instead.
- **Tuning:** `Movement|StrafeDribble` on the player and `Ball Control|Strafe` on the component, all instance-editable. Set on the defaults, the `BallControl` template and all 19 placed players. A multi-key `set_properties` only applied the first key on the component instances, so the values were set one key at a time.
- **Verified in PIE** (Practice; `Dev/BP_TackleTestDriver` now has `bLiftHold`, which sets `bLiftHeld` every tick while the rig is placed, plus `MoveX`/`MoveY`). Facing yaw stayed **0** throughout, and the ball was never lost:

  | Phase (2 s each) | Speed | Ball in front | Ball to the side |
  |---|---|---|---|
  | Hold still | 0 | 40 cm | 0 |
  | Sideways | 330 | 40–42 cm | ≤ 8 cm |
  | Backwards | 230 | 34–37 cm | ≤ 1 cm |
  | Forwards | 330 | 42–48 cm | 0 |
  | Other side | 330 | 40–42 cm | ≤ 8 cm |
  | Diagonally back | 230 | 35–38 cm | ≤ 4 cm |

  - **Release while moving sideways:** he turned to the run direction (yaw 0 → 75), normal dribble touches took over (the ball was briefly 16–22 cm behind during the turn), and he kept the ball.
- **Not verified:** pad feel; whether the locomotion animation looks right running backwards and sideways (the ABP may play forward-running legs); behaviour under a challenge; low-dribbling players.
- `shortcut:` L2 is shared with the lift modifier. A pass while strafing is a lifted (LB-style) pass, and a shot while strafing is lofted. Split the input if that feels wrong. AI players never strafe-dribble.

### RT knock-on (sprint burst) (2026-12-15)
- **Trigger:** `BP_FootballPlayer.SetSprintHeld`. On the press only (bSprintHeld goes false → true), if the player is user-controlled, has the ball and has no kick charging, it calls `BPC_BallControl.KnockOn`. Holding RT while you collect the ball does not trigger it.
- **`KnockOn`:**
  - Releases possession with the normal 0.4 s release lockout. Without the lockout the dribble leash pulled the ball straight back; this was found in testing.
  - Kicks the ball along the stick direction (`DesiredMoveYaw`) at player speed + √(2·BallRollDecel·`KnockOnGap`). `KnockOnGap` (BallControl|Tuning) is 400. It was 700, but the user found that too big.
  - Starts auto-receive on the player.
  - Sets `KnockBurstUntil` = now + `KnockBurstTime` (0.6 s).
- **Burst:** `UpdateSpeed` multiplies acceleration by `KnockBurstAccelMul` (2.0) while the burst is active. Both tuning values are under Movement|Tuning on the player.
- **Auto-receive is required.** Without it, a player sprinting at 8.2 m/s caught the slowing ball from behind and it bounced off them instead of being collected.
- **Verified in PIE** (`Saved/DSL/onetwo/driver_ko.dsl`): jog-dribbling at 4.4 m/s, then RT.
  - At 700: the ball went up to about 2.6 m ahead and was re-collected 1.9 s later. At 400 (current): about 1.85 m ahead (centre to ball; a normal dribble is about 0.45 m), re-collected 1.25 s after the knock.
  - The player reached 8.2 m/s in about 0.6 s.
  - They re-collected the ball 1.9 s later and carried on sprint-dribbling at 7.5 m/s.
- `shortcut:` auto-receive steers the player to the ball until they collect it, about 2 s, so the stick is ignored meanwhile. There's no stamina cost or cooldown, so it can be spammed. AI players never knock on.
- **Rework (2026-12-15, user request: keep the ball, slightly smaller knock):** `KnockOn` no longer calls `SetPossession(false)` or `StartAutoReceive`, so **possession is kept** and the stick keeps working.
  - The knock goes through `ApplyTouch` with **quality 0**, so the quality-scaled control zone (`ApplyLeash`) doesn't pull the ball back. The next normal dribble touch (quality 1) restores the full pull.
  - It then sets `TouchCooldown` = **`KnockOnTouchLock`** (0.4 s, new, `Ball Control|Tuning`). Without this, a normal dribble touch 0.2 s later caught the ball still within reach and cancelled the knock (seen in testing: only 0.9 m, and barely anything in the second sprint).
  - `KnockOnGap` 400 → **350**. Set on the defaults, the template and all 19 placed players.
  - **Verified in PIE** (`BP_DribbleTestDriver`; its sprint phases press RT while holding the ball):
    - The ball goes out to **1.2–1.3 m** from the body centre (normal sprint carry is about 0.6 m; the old knock reached about 1.85 m) and is touched back under control after about 1 s at full sprint.
    - **lost=2** (pass + tackle only, the original baseline restored), 0 errors. With a gap of 250 the knock peaked at only about 0.95 m.
  - Tuning: a bigger knock means a larger `KnockOnGap`, and keep `KnockOnTouchLock` at about 0.4. Don't push the gap much past 450: possession is lost automatically once the ball is more than `LoseDistance` (260 cm) away.
  - `shortcut:` while the ball is out in front, an opponent can still just collect it (it's loose, physically) and nothing stops a defender stepping in. That's intended, but no turnover rule decides it yet beyond the normal tackle.

### LB + Y lofted through ball (2026-12-15)
- `BPC_Kicking.ResolveKickType`: Y ("Through") becomes `LoftedThrough` if lift is held **or** LB was pressed within the last 1 s (`LastLBTime` on the controller). It uses the existing `LoftedThrough` row in the K_ tables: 28–38° loft, backspin, 15–45 m.
- `AssistPass`: `bThroughPass` is now true for `LoftedThrough` too, so it aims at `ThroughAnchorLoc`, the space ahead of the runner. `HandOffPass` gives `LoftedThrough` auto-run and the instant switch.
- `ThroughAnchor` fix, which also affects the plain Y pass: the lead follows the runner's velocity only if they're moving away from the passer (dot > 0.3). Otherwise it leads straight away from the passer. Before this, a runner jogging back towards the ball got the pass dropped behind them.
- **Verified in PIE** (`BP_OneTouchTestDriver` + `Saved/DSL/onetwo/driver_lt.dsl`, which presses the real Y button through `KickButtonPressed`/`Released`):
  - LB, then Y pressed for 0.25 s: the kick type was `LoftedThrough` and control switched to `Blue_RM` immediately.
  - The ball peaked at 3.0 m and travelled about 18 m upfield.
  - The receiver auto-ran onto it and collected it 1.5 s after the kick.
- `shortcut:` same 1 s LB window as the one-two. LB + Y does not start a passer run.

### LB + A one-two (2026-12-15)
- **No switch with the ball:** LB, D-pad left and Tab now call `BP_FootballPlayerController.OnSwitchPressed`. It records `LastLBTime` (`Switch|State`, CDO −100) and only calls `SwitchToNearestToBall` if the controlled player doesn't have the ball.
- **Trigger:** in `BPC_Kicking.HandOffPass`, a `ShortPass` by a player-controlled passer within 1 s of the last LB press calls `BPC_PlayerAI.StartOneTwo` on the passer. The pass itself, the receiver's auto-run and the auto-switch to the receiver are all unchanged.
- **Run:** `StartOneTwo` sets `OneTwoUntil` = now + `OneTwoRunTime` (2.5 s) and `OneTwoTarget` = current position + `OneTwoRunDist` (20 m) towards the attacking goal (team 0 = +X), clamped 3 m inside the goal line. The PlayerAI `EventTick` then runs `SetSprintHeld(true)` + `MoveTo(target)` instead of `ThinkAI`.
- **The run ends** (`OneTwoUntil` = 0, sprint released) when time runs out, when the runner gets the ball, or when the user takes control of the runner. The control check ignores the first 0.3 s, because the passer is still user-controlled for one frame before the auto-switch. Without that grace period the run cancelled itself immediately; this was found in testing.
- **Verified in PIE** with `BP_OneTouchTestDriver` (rig DSL in `Saved/DSL/onetwo/`). The human had the ball at (−25, 25) m and `OnSwitchPressed` was called:
  - No switch happened.
  - An A pass then switched control to `Blue_RM`.
  - The passer sprinted at 8.2 m/s for 2.5 s, 15.2 m upfield.
  - **Control run without LB:** the same passer covered 12.7 m, slowing to a stop (normal formation movement), and `OneTwoUntil` stayed 0.
- `shortcut:` "pressed together" means LB within 1 s before the kick fires. An LB press used to switch player off the ball, followed by a quick pass within 1 s, will also trigger a run. The run is straight upfield; it doesn't curve into space or avoid offside.
- `shortcut:` the return pass isn't automatic. Play it yourself (A, or Y for a through ball) to the runner.

### Through ball (Y): A-pass pace, auto-run, instant switch (2026-12-15)
- **Pace:** in `BPC_Kicking.AssistPass`, through balls now use the same distance-based pace as the A pass (`bDistPacedPass` is always true when a target is locked). Their length is the distance to the lead point, which is the runner's position plus velocity × min(dist/`PassBallSpeed`, `PassLeadTime`). The old version used max(lead point, power-bar distance) and a 3 m/s arrival speed (`K_ArriveSpeed`), so balls were slow and overhit. The power bar now only picks the target, as for A.
- **Auto-run:** `HandOffPass` now also calls `StartAutoReceive` on the target for `ThroughBall`. Auto-receive overrides the stick in `BP_FootballPlayer.UpdateTargetSpeed` (it already did for A passes), so the receiver runs to the ball's meeting point even after control switches to them and whatever the stick says. It ends when they take the ball (or after the 4 s timeout, or if the ball gets past them).
- **Switch:** unchanged. `CheckAutoSwitch` already switched to `LockTarget` on the kick frame. Through balls only felt slow because the receiver didn't run.
- **Verified in PIE** with `BP_OneTouchTestDriver` (rig rewritten for this test; DSL in `Saved/DSL/through/`). The human had the ball, the stick was forward, and Y was pressed at power 0.5:
  - The ball launched at 13.5 m/s.
  - Control was on the receiver (`Blue_RB`, 7.4 m) by the next sample.
  - With the stick held backwards, the receiver ran forward onto the ball and took it in 0.5 s, then followed the stick.
- Not checked: a long through ball to a sprinting forward (the receiver was nearly static), and whether arrival pace is too hot for 30 m+ balls.
- **Update, same day: played into space ahead of the runner.**
  - New function `BPC_Kicking.ThroughAnchor` (impure, writes `ThroughAnchorLoc`). It returns the target's position + `ThroughLeadDist` (450 cm, `Kicking|Tuning`) along the target's run direction. If the target is moving slower than 1.5 m/s, it uses the passer→target direction instead.
  - `AssistPass` calls it in the "Is Valid" branch and uses `ThroughAnchorLoc` in place of the target's position. The existing velocity lead is still added on top.
  - New flag `bThroughPass` (`Kicking|State`, set at the start of `AssistPass`).
  - `ComputeLaunchSpeed` uses `ThroughArriveSpeed` (6 m/s, `Kicking|Tuning`) for through balls instead of the A-pass near/far arrival speed. At 12 m/s the ball ran away from the runner.
  - Both new tunings are set on the CDO, the `Kicking_GEN_VARIABLE` template and placed players `C_0`–`C_18`. New variables arrived as 0 on the placed players, so check that whenever adding tunings.
  - **Verified in PIE:** a through ball to the right-back (7.6 m away, standing still) launched at 7 m/s. The receiver auto-ran onto it, reaching 4.9 m/s, and collected it in stride after 0.8 s.
  - **Tried 8 m/s arrival:** the ball (10 m/s launch) outran the receiver and wasn't collected, so it's back to 6.
  - `shortcut:` the run direction for a standing receiver is "away from the passer", not "towards goal". Switch to the attacking direction if sideways through balls feel wrong.

### One-touch passing aims with the stick (2026-12-15)
- **Bug:** while a pass is coming in, auto-receive turns the player's movement direction (DesiredMoveYaw) toward the ball. The kick aim (BPC_Kicking `UpdateKickAim` and `QueueKick`) read that same direction, so first-time passes went straight back to the passer.
- **Fix:** `BP_FootballPlayer.UpdateDesiredMovement` now saves the raw stick as `StickYaw` and `bStickInput` *before* auto-receive changes it. `UpdateKickAim` and `QueueKick` aim using those, falling back to the old behaviour if the stick is centred. In `TryExecuteQueued`, a queued kick now lasts 4 s while a pass is incoming (`bAutoReceive`) instead of 1.2 s, so you can press pass early.
- **Verified in PIE** with `/Game/Football/Dev/BP_OneTouchTestDriver` (shortcut: a dev rig only; place it in the level and set `bFire` in PIE). The ball came in from 149°, the stick was held at 90°, and ShortPass was pressed early. The human kicked first time (KickCount 1, aim 90) and the ball left at 97° (lock-on to the teammate that way) at 17 m/s.
- Not checked: lofted/through balls and shots as one-touch, and two-player pad feel.

### Jockey / containing stance: hold L2 (Q) without the ball (2026-12-15)
- **Input:** no new mapping. L2 / Q is `IA_KickLift`, which already sets `BPC_Kicking.bLiftHeld`. The jockey reads that, so with the ball L2 is still the lift modifier.
- **`BP_FootballPlayer.UpdateJockey`:** called at the end of `UpdateDesiredMovement`, every tick.
  - **When it applies:** L2 held, you don't have the ball, and an **opponent** has it. Then `bJockey` is true, and:
    - `StrafeYaw` is set to face the ball every frame. `ApplyMovement` now runs the strafe blend for `bStrafeHeld OR bJockey`, so the body faces the ball while you move in any stick direction (crabbing).
    - `TargetSpeed` is capped at `JockeySpeed` (300; jog is 480). Sprint is ignored.
    - **Automatic poke:** with the ball inside `JockeyPokeRange` (130 cm), it calls `RequestTackle` at a random rate of `JockeyPokeRate` (0.5 per second), still subject to the normal cooldown and front cone.
- **`RequestTackle` win chance** is now `Lerp(normal chance, 1, JockeyWinBonus if bJockey else 0)`, with JockeyWinBonus 0.35. A tackle at 60 cm goes from 0.85 to 0.90, and at 170 cm from 0.35 to 0.58. This applies to auto-pokes and to B pressed while jockeying. AI never jockeys, so its odds are unchanged.
- **Tuning:** the `Tackle|Jockey` variables (JockeySpeed, JockeyWinBonus, JockeyPokeRange, JockeyPokeRate) are instance-editable.
- **Verified in PIE** (red AI carrier given the ball by the test driver; L2 and stick simulated by script):
  - Jockey turns on while red has the ball.
  - Moving sideways (move yaw 90): speed held at 300, body turned toward the ball (blend 0.87 and rising).
  - Release or possession change: back to 480 and normal facing.
  - Next to the carrier: an auto-poke fired and won (`TackleCount` 1, `TackleResult` 1, human has the ball).
  - The poke test needed the carrier's `MaxPassDist` set to 1 for that run, because red AI passes as soon as a defender is within 3 m.
- **Not verified:** feel with a real pad, whether the animation blend space looks right walking sideways or backwards, and the balance against AI over a full match.
- `shortcut:` if you win the ball while still holding L2, your next pass is a lifted one, because the modifier is shared. Clear `bLiftHeld` on gaining possession if that feels wrong. Also, there's no "attacker skill beats jockey" rule yet (attributes).
- **Known AI quirk** (from before tackling, now more visible): red AI on the ball passes straight to the nearest teammate, who passes it straight back, so the ball can ping-pong between two red players for a long time. Blue's presser only chases a loose ball when it moves slower than 500 cm/s. The fix is better on-ball AI (dribble/carry, pass choice): next phase.

### Shot aiming by stick up/down, steadier shots, much bigger curl (2026-12-23, user request)
- **Aim (`BPC_Kicking.ResolvePassAim`, human shooters only; replaces the "angle to the goal centre / 40°" rule):** only the up/down part of the stick counts. Up = the far side of the goal on screen, down = the near side, for both goals. Offset = `clamp(aimDir.Y / 0.5, −1, 1) × ShotAimHalfWidth` (320 cm), so 30° of tilt or more = the full corner, less = part-way, straight at goal or no stick = the centre.
- **Accuracy:** new `ShotErrorScale` (`Kicking|Tuning`, **0.25**) multiplies the random direction and height error for human shots (`SteadyShot`, called from `PrepPassAccuracy`). 0 = perfect, 1 = the old error. AI shots are unchanged.
- **Curl:** `K_Curl[FinesseShot]` 320 → **500**; `BP_Football.MaxMagnusAccel` 2200 → **6000** (the old cap would have cut the extra spin). Applies to AI finesse shots too.
  - `LimitCurl`: launch offset uses asin (exact for big bends; atan missed) and caps bend/distance at 0.55 (about 33° offset).
  - `CurvePath`: the height solve uses the longer curved path (0.6 is an empirical literal).
  - `AttackGoalYaw`: curl side is worked out from the goal being attacked. Before, with the stick straight up/down it could pick the other goal and bend the wrong way.
  - `SquareCurl`: if the line to the target is more than 20° off straight, the ball bends back towards goal. Bending outwards made it run along the goal line.
- **Verified in PIE** (`Dev/BP_ShotAimTestDriver`, `shortcut:` dev only; needs `bSkipMenu` + `bPractice`; removes the other players, so no keeper). Final run, 24 shots at power 0.35, 20 m out, centre and 15 m wide, both goals: all 22 that reached the line went to the chosen side, 21 on target, 1 wide, 2 bounced back before the line (probably the post). Bulge about 3.0 m from the centre, 3.4–4.0 m from wide (was about 2 m by calculation). 0 errors; also 60 s of a normal match with 0 errors.
- **Not verified:** real gamepad, against a keeper (corners are now easier, so goals may go up), sprinting shots, other power levels, one-touch finesse, chips.

### Throw-ins with a chosen receiver (2026-12-23, user request)
- **Rule:** ball over a touchline → the team that did not touch it last throws. The team is decided when the ball goes out (`GameMode.NoteOut` → `ThrowTeam`), because players can still touch the dead ball during `RestartDelay`. Corners and goal kicks now use the same value.
- **Setup (`GameMode.ThrowIn`, uses `NearestFree`):** the nearest outfield player stands on the line with the ball overhead. The next four nearest teammates go to slots: down the line (11 m, 2.5 m in), square (7 m in), back (9 m, 5 m in), long inside (9 m, 14 m in). Slots mirror near the goal line. Opponents mark three of them; the back option is free. Anyone else within 2.5 m is moved away (law: 2 m).
- **Choosing (`BP_FootballPlayer.ThrowSteer`, called from `RestartSteer` while `Ball.ThrowHeld`):** the stick picks the teammate closest to that direction within `ThrowMaxDist` (2500 cm, `Restart`). His control ring is shown (`ShowRing`). Releasing any kick button throws. AI throwers pick a random direction ±70° and throw after 1.5 s.
- **Throw (`DoThrow`):** `KickBall` at `ThrowLoft` 22°, speed solved to arrive about 95 cm high; the receiver auto-receives and control switches to him. Button power does not matter.
- **Camera (`BP_BroadcastCamera.ThrowView`):** behind the thrower, `ThrowBack` 1400, `ThrowHeight` 1100, `ThrowFOV` 75 (`Camera|Restart`). `RestartView` puts the normal lens back every tick.
- **Pose:** `ABP_FootballPlayer.ThrowPose` swings both arms overhead and lets them fall after the release.
- **Bugs fixed on the way (all restarts):** a player who had picked up the dead ball could still kick it after the restart was set (`GameMode.SettlePlayers` now clears possession, queued kicks and wind-ups first). `CheckBall` ignores a held ball (it called a second throw-in one frame after setup).
- **Verified in PIE** (`Dev/BP_ThrowInTestDriver`, `shortcut:` dev only; drop in the level, tick `bSkipMenu`, grep `THROWTEST`): last two full runs = 16 throw-ins, right team every time, no doubles, 0 errors. 12 blue throws all went to the chosen man: he controlled 10, the other 2 were still loose when the case ended. Stick and Pass went through `HandleMove` / `KickButtonPressed`. Goal kick and corner still work.
- **Not verified:** a real gamepad, a throw-in from natural play, how the camera looks from the −Y touchline.
- `shortcut:` players are placed instantly and stand still until the throw (like corners); AI throws don't look for the unmarked man; no foul throws, no "thrower can't touch it twice", no ban on scoring directly.

### Sprint: smaller punt, player always follows the ball (2026-12-23, user request)
- **Why:** pressing sprint called `KnockOn` with `KnockOnGap` 350 cm, beyond `LoseDistance` (260), and `UpdateSteering` only followed the ball when the stick was within `TurnTouchAngle` of it. Turning 90° right after the punt left the ball behind (reproduced: 13.9 m away, no touch).
- **Punt:** `KnockOnGap` 350 → 130 cm, `KnockOnTouchLock` 0.4 → 0.25 s (defaults, template, 21 placed players). Supersedes the older values in the knock-on section.
- **Follow (`BPC_BallControl.UpdateSteering`):** with the ball, stick held, and sprinting (sprint held or faster than `JogSpeed`), a ball more than `TurnTouchReach` (90 cm) from the player's centre always steers him to it, whatever the stick says. Inside that range the stick is obeyed and the turn touch takes the ball that way. A shorter threshold (35 cm from the foot) was tried: he chased instead of turning and lost the ball on 180° turns.
- Applies to AI players too. Jogging is unchanged. Tackles and shoulder challenges can still take the ball.
- **Verified in PIE** (`Dev/BP_TouchTestDriver`, new `sp45/90/180` phases, early = 0.15 s after the punt, late = 1.3 s; other players parked): 3 runs × 5 turns, never lost, ball max 114 cm away. Dribble regression lost=2 (deliberate pass and tackle), sprint max 82–87 cm (was 136–145).
- **Not verified:** gamepad feel, sprinting under pressure from real opponents.

### Touch-only ball control (2026-12-23, user request)
**Rule: a player may only affect the ball through a touch (a single impulse via `BPC_BallControl.ApplyTouch`). Never add a per-frame force or pull on the ball.** Between touches it is free physics.
- **Why:** a ball received at chest height floated in front of the chest. `ApplyLeash` pulled it along with the player every frame at any height, and `ControlTouch` popped it upwards. The leash was also active in 40–100% of samples during normal dribbling.
- **Removed from use:** `ApplyLeash`, `ApplyAssist`, `StrafeHold`. Nothing calls them now; they are kept only until the new feel is confirmed by hand, then delete them with `LeashStiffness/Damping/MaxAccel`, `Assist*` and `StrafeHoldGain/MaxAccel`. `LeashSlack/Behind/Lateral` and `LeashQualityLoose` are still used (by `CorrectTouch`). Older notes about the control zone being a continuous pull are superseded.
- **`CorrectTouch`** (after `TryDribbleTouch` in `UpdatePossession`): one touch back towards the foot when the ball is outside the control zone and not already coming back, or is dropping (< −100 cm/s) below `ControlMaxHeight` (foot cushion). Needs the ball within `CorrectReach` of the player's centre. Not used after a heavy first touch (quality ≤ `LeashQualityLoose`), so bad touches still run away.
- **`StrafeTouch`:** the same for strafe dribbling, one touch per `StrafeTouchInterval` (0.3 → 0.2 s).
- **`TouchBallTo`:** shared helper; velocity = player velocity × scale + (target − ball) / `CorrectTime`, capped at `CorrectMaxSpeed`.
- **`ControlTouch`:** upward pop and forward push both fade with height (full at `AerialTouchHeight`, no pop and 40 cm/s push from 90 cm up), so a chest ball drops at the feet. A quarter of the gap when the stick is released. `shortcut:` the 90 cm and 40 cm/s are hard-coded; make them tunable if chest control needs per-player skill.
- **Tuning (`BallControl|Tuning`, on the defaults, template and 21 placed players):** `CorrectReach` 110 cm, `CorrectSlack` 15 cm, `CorrectInterval` 0.12 s, `CorrectTime` 0.25 s, `CorrectMaxSpeed` 450 cm/s, `CorrectStopScale` 0.55.
- **Verified in PIE:** `BP_DribbleTestDriver` with other players parked: lost=2 (the deliberate pass and tackle), 0% continuous pull, average ball distance similar to before. New rig **`Dev/BP_TouchTestDriver`** (`shortcut:` dev only; drop in the level, tick `bSkipMenu`, grep `TOUCHTEST`): chest standing / chest from a pass / chest while running / knee all go control touch → free drop → foot touches, never lost; strafe left/right/back/stop max 102 cm, never lost. 25 s of normal match: 7 kicks, 40 touches, 0 errors.
- **Test notes:** opponents take the ball in the dribble rig (tackle or shoulder), so park them or it looks like a control loss. Do not `set_properties` on the human player *actor* in PIE: it rebuilds the actor and its components.
- **Not verified:** gamepad feel, and dribbling in tight spaces against real opponents (the ball is now easier to win between touches).

### Narrower pass cones, and hold X for the furthest player (2026-12-27, user request)
**Controller: the user plays on an Xbox pad. A = ground pass, X = lofted pass, B = shot.**
- **Cones** (`BPC_Kicking.PassCone`, called once per pass by `AssistPass`): a tap uses `PassConeTap` 30° (was 45°), a full hold `PassConeAngle` 12° (was 20°), blended by power. `LoftedPass` keeps 20° at full power, because a long ball needs room to find a far player. Crosses keep the old 45→20°.
- **Nobody in the cone:** now picks the lowest `angle° + distance m × PassDistWeight (0.5)`, so closest to the aim. Before, a player 7 m away at 80° beat one 20 m away at 35°. Crosses keep the old rule.
- **Hold X** (`ReleasePower`, called by `ReleaseCharge`): a `LoftedPass` held for `LongBallHoldTime` (0.3 s) or longer is queued at full power, so it goes to the furthest teammate in the 20° cone. There are no in-between distances on X any more: under 0.3 s goes to the nearer players. In the crossing zone X is still a cross.
- **Distance error:** `PrepPassAccuracy` now scales `RandC` (speed error) by `LockedPassErrorScale` too. Before, only direction and loft were scaled. Applies to AI passes as well.
- New variables are on the defaults, the template and the 21 placed players. Setting both in one call right after adding them left 0 on the placed players, so read back.
- **Verified in PIE** with `Dev/BP_PassAimTestDriver` (`shortcut:` dev only, not in the level; needs `bSkipMenu` true): 6 of 6 cases chose the expected player and he controlled the ball. X was tested through `BeginCharge`/`ReleaseCharge`. Ten 44–52 m long balls landed within 2.2 m of the target distance. 0 runtime errors, also in about 45 s of AI 11v11.
- **Open: receiving very long balls (partly superseded by "Passing and receiving overhaul, step 1").** When the receiver has to move, he often reaches the drop point late; the ball goes over him or bounces off his body (gathered in 2 of 6 in the last rig run). `UpdateAutoReceive` ignores air drag, and `TryReceive` will not take an approaching ball above `ReceiveMeetZ` + 15 cm. Not known whether the heavier movement from the same day adds to it.
- **Not verified:** gamepad feel, AI pass completion over a full match.

### Pass power adds pace (2026-12-23)
- **Why:** passes felt slow. Pace came only from distance, so holding the bar picked a further teammate but never hit the ball harder.
- **Where:** `BPC_Kicking.ComputeLaunchSpeed`. Arrival speed of targeted ground passes (ShortPass, ThroughBall) = the old distance-based value + `PassPowerPace` (8 m/s, `Kicking|Tuning`) × p, where p = `QueuedPower` mapped from `MinChargePower`..1 to 0..1. Through balls get half, so the ball does not outrun the runner. A tap is unchanged. An old orphan copy of the logic in that graph was removed.
- **Not affected:** driven, lofted and long passes, crosses and shots. The receiver choice is unchanged. AI passes use the same formula (0.3 power = about +1.4 m/s).
- Set on the CDO, the `Kicking_GEN_VARIABLE` template and placed players `C_0`–`C_20`.
- **Verified in PIE** (scripted, near-static receiver, no opponents near):

  | Pass | Power | Launch | Time to receiver | First touch quality |
  |---|---|---|---|---|
  | Short, 15 m | 0.15 (tap) | 12.0 m/s | not timed | 0.59 |
  | Short, 15 m | 0.55 | 15.5 m/s | 0.97 s | 0.48 |
  | Short, 15 m | 1.0 | 19.7 m/s | 0.73 s | 0.33 |
  | Short, 30 m | 0.15 (tap) | 15.9 m/s | 2.05 s | 0.59 |
  | Short, 30 m | 0.55 | 18.8 m/s | 1.66 s | 0.48 |
  | Short, 30 m | 1.0 | 24.0 m/s | 1.23 s | 0.32 |
  | Short, 7 m | 1.0 | 18.4 m/s | 0.21 s | 0.32 |
  | Through, 15 m | 0.15 (tap) | 12.3 m/s | 1.05 s | 0.57 |
  | Through, 15 m | 1.0 | 13.4 m/s | 0.84 s | 0.52 |

  All were still controlled 0.5 s after the first touch, except the 15 m tap, which was only checked once.
- **Not verified:** gamepad feel, and a full-power through ball to a sprinting runner.

### Pass power picks the receiver: tap = nearest, hold = furthest (2026-12-14; cone sizes, fallback and X hold superseded 2026-12-27)
- **Where:** `BPC_Kicking.AssistPass`, rewritten. Applies to ShortPass (A), LongPass (A + lift) and LoftedPass (X), only when the passer is player-controlled. AI passers always behave as a tap, i.e. nearest, which was the old behaviour. ThroughBall keeps the old "closest in cone" scoring and leads the runner.
- **How:**
  1. **First loop:** finds the nearest (`PassConeNear`) and furthest (`PassConeFar`) teammate inside the `PassConeAngle` (20°) stick cone, using the same filters as before: same team, not the passer, between 1.5 m and `K_MaxDist` × 300 cm.
  2. **Power:** `p = MapRangeClamped(QueuedPower, MinChargePower 0.15 → 1, 0 → 1)`.
  3. **Wanted distance:** `PassPowerWant = Lerp(near, far, p)`.
  4. **Second loop:** in-cone score = `|distance − want| m + 2 m × angle/cone`, lowest wins. A light tap picks the nearest teammate and a full hold the furthest; in between it picks whoever is nearest to the wanted distance.
  5. **Fallback** (nobody in the cone) is unchanged: `100000 + distance × (1 + angle / PassLockAngle)`.
  6. Aim, `LockDist`, `bDistPacedPass` and the through-ball lead are unchanged, so pace still comes from the receiver's distance.
- **New state** (`Kicking|State`, debug): `PassConeNear`, `PassConeFar`, `PassPowerWant`.
- **Verified in PIE** (scripted queue from the human at (−4300, 0), with the 4-4-2 teammates ahead, one case per PIE session):

  | Pass | Power | Teammates in the cone | Picked | Received |
  |---|---|---|---|---|
  | ShortPass | 0.15 | 14 / 30 / 40 / 42 m | 14 m | yes |
  | ShortPass | 1.0 | 9 m (14°) and 35 m (0°) | 35 m | yes |
  | LoftedPass | 1.0 | 17 / 30 / 43 m | 43 m | yes |
  | LoftedPass | 0.15 | same | 17 m | yes |

  - **Dribble regression:** unchanged (lost=2, near-miss collected, jog 442, sprint 754, 0 errors).
  - **Test gotcha:** a scripted pass aimed behind a player who is facing forward hits his own capsule and rebounds the other way. Test with targets in front.
- **Not verified:** gamepad feel, mid-power picks, the power bar's charge speed (how long "a hold" takes, from `K_ChargeTime`), and LongPass (same code path as ShortPass).
- `shortcut:` the angle weight (2 m at the cone edge) is a hard-coded constant in `AssistPass`. A teammate standing on the line to the far target can still physically collect a ground pass (existing `TryReceive` shortcut); use X for over-the-top passes.
- **Tap widens the cone (2026-12-18):** a light tap could skip the closest teammate if he was just outside the 20° cone (e.g. 30° off) and pass to someone far away dead ahead. The cone used everywhere in `AssistPass` is now `Lerp(45°, PassConeAngle, alpha)`, where alpha = the same power `p` (tap 0 → 45°, full hold 1 → 20°). AI passers get alpha 1, so their cone stays 20° (unchanged). The angle penalty (2 m × angle/cone) scales with it, so on a tap, distance dominates.
  - **Verified in PIE** (human at the centre facing +X, teammate A 7 m at 29°, B 19 m at 0°, everyone else moved away): ShortPass power 0.15 → A (score 1.30); power 1.0 → B. 0 runtime errors.
  - `shortcut:` the 45° tap cone is a literal on the Lerp node in `AssistPass` (a new variable would be 0 on the placed players). Make it a `Kicking|Tuning` variable if it needs tuning often.
  - **Not verified:** gamepad feel, and whether the ball was received in that test (the aim and the receiving code are unchanged).

### Lofted pass (X) arc varies every pass (2026-12-18)
- **Where:** `BPC_Kicking.ExecuteKick`. Right after `SetRandC`, a new `SetLoftVary` stores `RandomFloatInRange(0.45, 1)` for `LoftedPass`, and 1 for every other kick type. The loft `Lerp(K_MinLoft, K_MaxLoft, power)` is multiplied by `LoftVary` before it goes into `ComputeLaunchSpeed` and the final loft. So the arc ranges from about 14° (driven) up to the old 32–42°.
- Because `SolveLoftedSpeed` gets the varied loft, a lower arc gets more pace and still carries to the receiver's distance. The value is rolled once per kick and stored, so the speed solve and the arc always agree.
- New state var `LoftVary` (`Kicking|State`, debug). It applies to AI lofted passes too. LoftedThrough and the other kick types are unchanged.
- **Verified in PIE** (scripted LoftedPass at power 0.15, 25 m to a static teammate, 8 passes): lofts 20.3–30.5° at 17.7–20.8 m/s; 6 of 8 controlled, including the 20.3° one. The 2 misses (20.7° and 30.5°) look like test-rig noise, since a near-normal 30.5° pass also missed. 0 runtime errors.
- **Not verified:** arcs below 20° (none rolled), gamepad feel, and longer passes (40 m+) at low arcs.
- `shortcut:` the 0.45–1 range is two literals on the RandomFloatInRange node in `ExecuteKick`.

### PES-style shot direction: the stick picks the side of the goal (2026-12-18; the side rule was replaced 2026-12-23; supersedes the "stick ray" shot aim for human shooters)
- **Why:** the old aim followed the stick's line to the goal line. From 20 m the corner is only about 9° off the goal direction, so pushing up or down (left or right of goal on the side-on camera) sent the shot into space. In PES 2021 the stick only chooses where in the goal the shot goes.
- **Where:** `BPC_Kicking.ResolvePassAim`, the shot branch (Shot, PowerShot, FinesseShot, ChipShot). Only for **player-controlled** shooters (`IsPlayerControlled`); AI shooters keep the old ray logic, so their far-post aim is unchanged.
  - **Goal:** always the goal your team attacks (team 0 → +X, team 1 → −X, via `TeamId` and the goal's x sign). Aiming backwards or sideways still shoots at that goal.
  - **Side:** `a` = stick yaw minus the yaw to the goal centre (−180…180). Offset along the goal line = `clamp(a / 40°, −1, 1) × ShotAimHalfWidth` (320 cm), with the sign matched to the goal's right vector. A stick 40° or more to one side (including straight up or down on the pad) = that corner; a small tilt = part-way; a neutral stick = the centre.
  - "Stick held" = `bStickInput` on the player, or `bQueuedAim` (the stick at release).
- Height is still the power bar (unchanged), and every accuracy error still applies, so corners can still be missed.
- **Verified in PIE** (Practice, shooter 21 m out, scripted queued aim, Shot at power 0.3): stick +90° → 8.66° (the +Y corner, exactly as predicted), −90° → −8.66°, +20° → 4.36° (half-way), neutral while facing 30° → 0° (centre), stick 160° (backwards) → 8.66° at the goal. With the keeper back on his line, a −70° shot at power 0.45 beat him. 6 of 6 scored, 0 runtime errors.
- `shortcut:` the 40° full-corner angle is a literal on the Divide node in `ResolvePassAim`. Make it a `Kicking|Tuning` variable if it needs regular tuning.
- **Not verified:** gamepad feel, camera-relative stick on the second half (if teams swap ends later, the goal choice must follow), and shots from very wide angles. It's uniform random, not under player control; tie it to an attribute or input if wanted.

### Keepers are real players: receive, pass, pink kit + blue gloves (2026-12-18, replaces `BP_Goalkeeper` in the level)
- **What changed:** each keeper is now a normal `BP_FootballPlayer` with `bIsKeeper` ticked (new bool, instance-editable). So he has the same body, animation, ball control, kicking and switching as everyone else. The old green `BP_Goalkeeper` actors were removed from `L_FootballPitch_1` and replaced by `Blue_GK_Player` (x −5150, TeamId 0) and `Red_GK_Player` (x 5150, yaw 180, TeamId 1). `BP_Goalkeeper` / `MI_KeeperKit` still exist but nothing in the level uses them.
- **`BPC_Goalkeeper` is now a component on every `BP_FootballPlayer`** (component name `Goalkeeper`). `InitKeeper` only switches on when the owner has `bIsKeeper`, so it's idle on outfield players.
  - New ref var `KP` (the owner as a player).
  - `UpdatePosition`: the same positioning maths, but it moves him with `SetMoveInput` (the normal player movement) and faces the ball with `SetStrafeHeld` + `StrafeYaw`, instead of `AddMovementInput` + `SetActorRotation`.
  - `UpdateKeeper`: does nothing while he has the ball at his feet or is auto-receiving. When the human controls him, he doesn't auto-position (you move him), but saves and dives still fire. `TrySave` and `CheckShot` only run when `BP_Football.LastTeam` is the other team, so a back-pass is received at the feet and not caught or dived at (the back-pass rule).
  - `UpdateHold` (after a catch): instead of punting, after `HoldTime` he puts the ball at his feet and takes possession (`BallControl.SetPossession`). On the human team the controller switches to him (`SwitchTo`).
  - `EnterState`: a dive stops his movement input. Recovery (state 0) calls `SetAnimationMode(AnimationBlueprint)`, because `PlayAnimation` for the dive takes the mesh off the ABP.
- **`BPC_PlayerAI`:** the AI tick sends keepers to the new `ThinkKeeper` instead of `ThinkAI`. With the ball he plays `ChoosePass`'s pick (short or lofted). If nobody is open he plays a 0.85 lofted pass 15 m upfield. Without the ball he does nothing (the GK component moves him). `ThinkKeeper` sets his `RoleLine` to 9, so other players' cover/track/partner loops (which look at lines 0–2) ignore him.
  - Keepers are excluded from pressing (`PressScore` returns 1e8 for them) and from nearest-to-ball chasing (`UpdateTeamPhase`).
- **Controller:** `SwitchToNearestToBall` skips keepers, so you only control the keeper after a pass to him (`LockTarget` auto-switch) or after he catches the ball.
- **GameMode:** `SetupPractice` keeps the +X keeper (a `BP_FootballPlayer` with `bIsKeeper` and x > 0) and destroys the other players except you.
- **Kit:** `M_Kit_Outfield`'s Custom node has new inputs `GloveColor` (vector), `LongSleeves`, `Gloves` and `GloveStart` (scalars; defaults 0/0/46, so outfield kits are unchanged). The code adds `if(LongSleeves>0.5 && z>=60 && ax>=36) c=Shirt; if(Gloves>0.5 && z>=60 && ax>=GloveStart) c=GloveColor;`. New `MI_Kit_Keeper` (`Materials/Kits`): pink (1, 0.05, 0.45) shirt/shorts/socks, near-black trim, blue (0.02, 0.15, 1) gloves, long sleeves on. Both keepers use it on both mesh slots. Checked with a viewport screenshot.
- **Verified in PIE** (normal match, test passes fired via scripted queued kicks):
  - Both keepers initialise (GoalX ±5250) and walk out to their line using normal movement.
  - **Back-pass to the human team's keeper:** `LockTarget` = keeper, control switched to him, he got the ball at his feet (`bHasBall`), with no catch or save.
  - **Human keeper passes:** a short pass from him went to a teammate and control switched away.
  - **AI keeper distribution:** ball at the red keeper's feet → he passed to red `C_11`, who controlled it. A red back-pass to him was received and passed straight back out.
  - **Saves:** a central shot was parried. An angled shot made him dive (DiveVel −570), and he recovered to state 0 with the mesh back on `AnimationBlueprint`.
  - 0 runtime errors.
- `shortcut:` both teams' keepers wear the same pink kit. Add a second keeper MI if the two need to differ.
- `shortcut:` `GloveStart` 46 cm is tuned to `SKM_Manny_Simple`'s rest pose (the glove colour runs a little up the forearm).
- `shortcut:` the AI keeper has no "pick up a loose ball with his hands" (he receives it at his feet) and no goal-kick or throw. He always plays it short or launches it.
- **Not verified:** live gamepad play as the keeper, the keeper in Shooting Practice, or a real-match back-pass with outfield players nearby. In one run, teammates ran onto the slow back-pass first, which is the existing outfield receive logic. `Dev/BP_LiftTestDriver.LogState` still looks for a `BP_Goalkeeper` (dev logging only; its cast now fails).

### Momentum, attributes and situational passing (2026-12-18, PES-weight pass)
- **Root cause of "body = velocity":** the CharacterMovement component had MaxAcceleration 8000 and GroundFriction 8, so velocity snapped to the body's facing in about 0.01 s. Our own `UpdateSpeed`/`UpdateDirection` already did the slow turning (see "Heavier turning" above); the physics layer just never let momentum survive.
- **New `BP_FootballPlayer.UpdateMomentumGrip`** (runs every tick right after `ApplyMovement`) sets the movement component's ground grip and acceleration each frame:
  - Grip goes from `MomentumGripSlow` (8, the old feel) at walk speed down to `MomentumGripSprint` (1.2) at sprint speed, so a sprinting player's velocity lags behind his body and slides through turns.
  - Off the ball, acceleration is capped by `MomentumMaxAccel` (1500 cm/s²).
  - With the ball: grip never drops below `MomentumGripWithBall` (8) and acceleration uses `MomentumMaxAccelWithBall` (8000). The dribble system already models heavy touches, and lower values broke it (the dribble regression lost the ball in the sprint phase with either low grip or low acceleration, A/B tested).
  - Strafe, jockey and strafe-dribble always use full grip.
- **New `BP_FootballPlayer.ApplyAttributes`** (runs once at BeginPlay) scales the tuning by attribute, with 70 as neutral and the formula ×(1 + (attr−70)·k):
  - `AttrAcceleration` (k 0.008) and `AttrStrength` (k −0.002, heavier means slower to accelerate): `Acceleration` / `SprintAcceleration`.
  - `AttrSprintSpeed` (0.0035): `SprintSpeed`.
  - `AttrAgility` (0.008): `TurnRateSlow` / `TurnRateSprint`.
  - `AttrBalance`: momentum grip (0.008) and `TurnSlowdown` (−0.008).
  - New attributes: `AttrAcceleration`, `AttrSprintSpeed`, `AttrWeakFoot` and `bLeftFooted` (all instance-editable). `AttrAgility` / `AttrStrength` / `AttrBalance` / `AttrDribbling` are now instance-editable too.
- **Role attributes on the 21 placed players** (Agility / Strength / Balance / Acceleration / SprintSpeed / WeakFoot):
  - CB 55/85/75/60/66/45.
  - LB/RB 76/65/70/78/80/50.
  - LM/RM 83/60/72/82/82/55.
  - CM 73/70/78/70/70/65.
  - ST 72/78/72/76/77/60.
  - GK 65/75/70/60/55/40.
  - LB and LM are left-footed.
- **Passing (`BPC_Kicking`):**
  - New `SituationError()`, applied in `PrepPassAccuracy` to every kick as ×(1 + SituationError) on the random error. It adds:
    - **Pressure:** `PressureErrorFactor` (0.6) × closeness of the nearest opponent, using BallControl's `PressureMinRadius`..`PressureRadius`.
    - **Off-balance:** `OffBalanceErrorFactor` (0.8) × (angle between velocity and body ÷ 90°) × (speed ÷ 4 m/s), scaled by Balance. Kicking just after a turn, while momentum still carries you the old way, is less accurate.
    - **Weak foot:** `WeakFootErrorFactor` (0.6) × (100 − AttrWeakFoot)/100 when the ball is on the side of the weaker foot (ball side vs `bLeftFooted`).
  - `LockedPassErrorScale` 0 → 0.5, so targeted passes are no longer always perfect. Stationary passes stay accurate; the existing speed and body-angle terms now matter.
  - `PassArriveNear` 12 → 8 m/s: short passes arrive softer.
  - Windup (plant foot): `KickWindupTime` 0 → 0.06 s, multiplied by (1 + `WindupSpeedScale` (1.0) × speed ÷ sprint speed), so about 0.12 s at full sprint. One-touch is still ×0.6.
- **Measured (`Dev/BP_MoveTestDriver`, no ball, before → after):**
  - Jog 90°: velocity follows the body 0.28 → 0.38 s; carry past the turn point 82 → 124 cm.
  - Sprint 90°: 0.58 → 0.67 s, 254 → 277 cm.
  - Sprint 180°: 0.78 → 0.85 s.
  - Accel and stop unchanged: 0→7 m/s 1.0 s; sprint stop 0.9 s / 3.8 m.
  - The sharp-turn pivot from "Heavier turning" still does most of the work at sprint. Lower `MomentumGripSprint` for more slide.
- **Verified:**
  - Dribble regression `has=true` on every phase until afterpass, lost=2.
  - Simulated full match (AI kicked off, throw-in, goal), 0 runtime errors.
- `shortcut:` the attribute k factors, the 4 m/s and 90° in `SituationError`, and the role table are literals or hand-picked. Move them into a data asset when a real squad/attribute system arrives.
- `Dev/BP_MoveTestDriver` (`shortcut:` dev only): drop it in the level with Practice + SkipMenu on. It runs jog 90°, sprint 90°, sprint 180° and sprint stop from x −30 m and prints `MOVE phase t x y speed velYaw bodyYaw`.
- **Not verified:** feel on a real gamepad, the pressure and weak-foot terms in isolation (only no-error and AI-plays-on were checked), and ApplyAttributes on players spawned at runtime (they use the defaults, all 70).

### AI attacking: carry, pass into space when pressed, shoot (2026-12-14)
- **Where:** `BPC_PlayerAI`. In `ThinkAI` the has-ball branch used to stop, face the human and queue a ShortPass. It now calls the new **`ThinkWithBall`**. The old nodes were deleted.
  - Also deleted: the receive branch's **pre-queued one-touch return pass** (the `QueueKick` when the ball was within `ReturnQueueDist`). It aimed back along the ball's path and caused the endless red-to-red back-and-forth.
  - Applies to every AI carrier, on both teams.
- **Aiming:** `BPC_Kicking.UpdateKickAim` aims along `MoveDir` whenever the player has move input. So the AI steers its stick (`SteerTo(Loc, bSprint)` sets world-space `MoveInput` and sprint) towards the target and calls `QueueKick`. While `bKickQueued` is set, it keeps steering at `OnBallAim`, so passes and shots go on the run with no stop-and-turn.
- **`ThinkWithBall`**, in priority order:
  1. **Kick queued** → keep steering at `OnBallAim`.
  2. **`bReturnPass` false** → stand still with the ball (handy for tests).
  3. **Within `ShootRange`** (20 m) of the goal it attacks, and **|y| < `ShootMaxY`** (11 m) → `Shot` at `ShotPowerAI` 0.75, aimed at the far post (y ∓250).
  4. **Nearest opponent within `PressedRadius`** (3 m) → `ChoosePass`. If there's a candidate, it steers at him and queues a `ShortPass`, or a `LoftedPass` when the lane is blocked (<1.5 m) and he's more than 15 m away, at `ReturnPassPower`. Otherwise it keeps carrying.
  5. **Otherwise carry:**
     - It steers to a point 6 m further towards the goal, with y = 0.9 × y (drifting inside) + `AvoidY`, clamped 3 m inside the touchline.
     - `AvoidY` pushes sideways away from opponents within `AvoidRadius` (4.5 m) that are ahead.
     - It sprints only when the nearest opponent is more than `DribbleSprintClear` (9 m) away.
  - Attack direction: team 0 attacks +X, team 1 attacks −X; goal x = ±(`PitchHalfLength` + 150).
- **`ChoosePass`:** for each teammate 5–35 m away (`MaxPassDist`):
  - `open` = distance to his nearest opponent (capped at 10 m)
  - `lane` = closest any opponent comes to the pass line (capped at 6 m)
  - **score** = `open + PassLaneWeight 1.5 × min(lane, 4 m) + PassFwdWeight 0.25 × forward progress − 0.1 × distance`
  - Anyone with `open < PassMinOpen` (2.5 m) is skipped as marked. The best score sets `OnBallAim` and `bPassLofted`.
  - `AssistPass` then locks the nearest teammate within 20° of that aim; AI passes count as a tap.
- **Off the ball (space between opponents):** `ComputeTacticalTarget`, when attacking, now also pushes each player's target away from opponents within `SpaceFromOpp` (5 m), the same way teammate spacing works. Supporting players drift into the gaps, which feeds `ChoosePass`.
- **Tuning** (`AI|OnBall`, instance-editable): PressedRadius 300, ShootRange 2000, ShootMaxY 1100, ShotPowerAI 0.75, DribbleSprintClear 900, AvoidRadius 450, MaxPassDist 3500, PassMinOpen 250, PassFwdWeight 0.25, PassLaneWeight 1.5. Plus `AI|Tactics` SpaceFromOpp 500. Set on the CDO, the template and all 19 placed players.
  - **State** (`AI|OnBallState`): PressDist, AvoidY, BestPassScore, TmpOpen, TmpLane, OnBallAim, bPassLofted.
- **Verified in PIE** (ball given to `Red_RCM` at x 1883, human idle, blue AI defending with tackles on):
  - The carrier ran 7 m upfield and passed when pressed (`PressDist` about 3 m).
  - The receivers each carried on and released when pressed: about 6 passes, plus two first-time ones.
  - `Red_ST1` carried from −2139 to −3056, then shot twice from inside 20 m.
  - In total red went from its own half to the blue box in about 12 s.
  - Red never lost it: blue's presser tackles at a 20% chance per 0.25 s, and red passes once a defender is within 3 m. 0 errors.
- **Dribble regression now needs AI tackles off:**
  - With them on, a red presser tackled the rig's player during `turn180jog` and carried the ball away (it used to pass it straight back), so every later phase read has=false.
  - Rerun with `AITackleChance` 0 set on all PIE AI right after Start: baseline (lost=2, near-miss collected, jog 442, sprint 754, 0 errors).
  - **Procedure:** after `StartPIE`, set `PlayerAI.AITackleChance` = 0 on `BP_FootballPlayer_C_0`–`_18` in the PIE world.
- `shortcut:`
  - no skill moves, shielding, crossing or through balls from the AI
  - shots always go at the far post at a fixed power, and there's no goal / score / restart detection
  - no off-the-ball runs in behind
  - the "pressed" test counts any opponent within 3 m, even one behind the carrier
  - `ChoosePass` is O(n²) over all players, only while pressed (about 200 checks, fine at 20 players)
  - keepers are ignored by pressure and lanes
  - the human's team AI carriers behave the same way, but auto-switch usually gives you control first

### Turn touches with left or right foot (2026-12-14)
- **What:** when a dribble touch happens while the stick is ≥ `CutMinAngle` (30°) off the current heading, `ABP_FootballPlayer.CheckTouchEvent` plays **`Touch_Cut`** instead of `Touch_Dribble`. No change to `BPC_BallControl`; the ball physics are untouched.
- **Which foot:** if the ball is more than `CutBallSideDist` (10 cm) to one side, that side's foot is used. Otherwise the foot on the *outside* of the turn is used, giving an inside-of-the-foot cut (e.g. turning right → left foot). Turn direction = sign of `NormalizeAxis(DesiredMoveYaw − CurrentMoveYaw)`; a positive value means turning right.
- **Pose:** `AdvanceAction` sets `CutPitchR/L`, which swings the leg sideways towards the new direction, and `CutYawR/L`, which turns the foot. These feed the Pitch/Yaw pins of the thigh `MakeRotator`s in `UpdateFootballPose`. They're shaped with `EvalEnv` (35% wind-up → 100% at contact → 55% follow-through).
  - Inside cut: `CutInsideLat` 18°, `CutInsideTwist` 30° (the toe turns out to show the instep).
  - Outside cut: `CutOutsideLat` 14°, `CutOutsideTwist` 20° (the toe turns in).
  - Forward swing, knee bend, lean and arms come from the `A_*` maps: Touch_Cut timing (0.38, 0.07, 1), thigh (−8, 20, 8), knee (30, 25, 10), body (20, 6, 3), arms (30, 10, 0).
- **Axis check (component space):** a positive thigh Pitch moves the leg to the player's left; a positive Yaw turns the toe to the right. Both were confirmed with Simulate captures.
- **Verified:**
  - Simulate: legs visibly swing sideways and the feet turn.
  - Dribble regression: Touch_Cut fired 5× (180° turns and zig-zag); possession was held in every dribbling phase; lost=2; jog 442, sprint 754; no errors.
  - **Not verified:** which foot was chosen for each cut (it isn't logged), and how it looks at full speed with a real controller. The `cut90` phase didn't trigger a Cut (the touch landed under 30° of stick offset).
- **Tool note:** during normal PIE, `CaptureViewport` renders the *editor* world, not the running game. To take screenshots of live animation, use Simulate.
- `shortcut:` procedural bone offsets, not mocap. For truly realistic touches, import football turn/cut animations (e.g. Fab), retarget them to Manny and add them to the existing `A_Anim` map under `Touch_Cut`.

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
- **Debug visuals off (2026-12-22):** `bShowDebug` = false on `BP_Football` (yellow 4 s point trail) and `BPC_BallControl` (green/grey touch/control spheres around the foot that showed as a dome on the grass), set on the CDOs, the player's `BallControl` template, the placed ball and the 21 placed players. Tick it again on any of them to debug touches/ball flight. `BPC_Kicking.bShowDebug` left on (no world drawing found).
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

### Passes always reach the player, and the receiver runs to the ball (2026-12-13)
Applies to short passes (A), long passes (A + lift) and lofted passes (X) that have a target teammate picked by `AssistPass`. Through balls are deliberately left as they are, because they are played into space.
- **Aim:** `BPC_Kicking.PrepPassAccuracy` scales the random kick error by `LockedPassErrorScale`. The default is 0, so a targeted pass is not sprayed. It runs in `ExecuteKick` straight after `ResolvePassAim`. Raise the value, for example to 0.3, to bring some miss-hits back later.
- **Distance:** lofted passes (`K_MinLoft` > 3) now always use the receiver's distance, not the power bar, so they can't sail over the receiver's head. Ground passes still use whichever is larger, the receiver's distance or the power. A short pass still arrives at about 9 m/s (`K_ArriveSpeed`), so a full-power pass is firm rather than overhit.
- **Receiver run:**
  - `BPC_Kicking.HandOffPass`, called right after `SetPossession` in `ExecuteKick`, calls `BPC_BallControl.StartAutoReceive` on the target.
  - Each tick, `BPC_BallControl.UpdateAutoReceive` predicts where to meet the ball. For a ground ball that's where it is still rolling, a meet-step (`AutoReceiveMeetStep`, 100 cm) in front of the receiver. For a lofted ball it's the landing spot. It then sets `AutoReceiveYaw` and `AutoReceiveSpeed`.
  - `BP_FootballPlayer.UpdateTargetSpeed` uses those values instead of stick input while `bAutoReceive` is set. This works for AI and for human players after auto-switch.
  - The run ends when the receiver has the ball, someone else holds it, the ball has gone past, or after `AutoReceiveTimeout` (4 s).
- **Verified** with `BP_PassTargetTestDriver` and the receivers' AI turned off. These were 9 scripted cases:
  - a0, a60, short at full power, a runner, a receiver holding the stick away from the ball, a lofted pass at 25%, a lofted pass at full power, a lofted pass to a runner, and a through ball.
  - All 9 were received, with 0 errors. In the A/B run with the auto-run off, the runner pass was missed by about 1 m.
- The dribbling regression is unchanged: lost=2, the regain works, and there were 0 errors.
- **Fix (2026-12-13):** the auto-run never ended once the receiver had the ball, so the player kept running and ignored the stick. `UpdateAutoReceive` used to run only in the "no ball" branch of the tick. It now runs every tick, before that branch. Verified: after receiving, auto=false, the stick turns the player (sideways at 442) and releasing it stops him, for both a standing and a running receiver.
- **Limitations:**
  - The human receiver's stick is ignored during the run, until they get the ball or the run times out.
  - It isn't verified with a real gamepad or with real defenders, because there are no opponents yet.
  - An interception still stops the run, because the "held by another player" check ends it.

### Human player auto-runs to a loose ball (2026-12-22, user request)
> **Replaced on 2026-12-27** by "Loose balls: automatic interception" at the end of this file. The notes below describe the old version.
- **Why:** you kept running past loose balls when you misjudged them.
- **Where:** `BP_FootballPlayerController.ChaseLooseBall`, called every Tick right after `SwitchToCarrier`. It calls `BPC_BallControl.StartLooseChase` on the controlled player, which is the existing auto-receive run (`bAutoReceive`) plus a new flag `bLooseChase`. `StartAutoReceive` (passes) clears that flag.
- **Starts when all of these are true:** `bAutoSwitchOnPass` is on (dev rigs that disable auto-switch are unaffected), nobody has the ball, you aren't already auto-receiving, the GameMode isn't in `bRestartPending`, the ball has no `RestartTaker` (so no chasing a corner or goal kick being set up), the ball is within `LooseChaseRadius` (2000 cm, Switch|Tuning on the controller), and the ball isn't running away faster than 1.1 × your sprint speed (so you don't chase your own shot; you do chase it once it slows or comes back).
- **Two changes in `UpdateAutoReceive`, only while `bLooseChase` is set:** the "ball went past" exit is skipped (keep chasing a ball that rolled by), and the "arrived, stop" radius is skipped (run onto the ball instead of stopping 1 m short, the same problem the AI `ChaseOvershoot` fixed).
- **Verified in PIE (practice mode):** with the ball 8 m to the side, the chase started the same frame, he ran to it and collected it within 2 s, and the chase ended (stick back). With the ball 27 m away, no chase. No runtime errors.
- **Not verified:** a rolling ball going past, how it feels on a gamepad, and chases in a full match (restarts, an opponent's loose ball, deflections).
- `shortcut:` the stick is ignored for *movement* during the chase (same as pass receiving), so you can't run away from a loose ball within 20 m. If that feels bad, let a strong stick input away from the ball cancel it.

### Stick-directed arrival on a loose ball / incoming pass (2026-12-22, user request)
> **Partly replaced on 2026-12-27:** arrival braking now applies only to a nearly still ball (under 2 m/s), and the own-kick guard moved to `UpdateLooseRun`. The first-time pass and turning touch are unchanged.
Goal: when the auto-run gets you to the ball, the stick decides what happens: a first-time pass that way, or a turning first touch (e.g. ball on the touchline: sprint to it and turn back infield, keeping it in).
- **First-time pass:** already worked: `UpdateKickAim` / `QueueKick` aim with the raw `StickYaw`, and a queued kick lasts 4 s while `bAutoReceive` is on (loose chase included). Verified: ShortPass queued at the start of an 8 m chase, stick 90° off the run → fired on arrival at aim 180° (the stick), ball 12 m/s that way.
- **Turning touch:** new `BPC_BallControl.AimTouchToStick`, called first in `TryReceive`. While `bAutoReceive` is on, the stick is held and the player is human-controlled, it sets `MoveDir` to the stick direction, so `FirstTouch`/`Trap` push the ball where the stick points instead of along the run (which was straight at the ball, i.e. over the line). Also applies to human pass receiving (a stick-directed first touch); AI receivers unchanged.
- **Arrival braking:** new `UpdateLooseArrive` (called in `UpdateAutoReceive` between `SetAutoReceiveYaw` and `SetAutoReceiveSpeed`, result `Min`'d into the speed). During a loose chase, if the stick points more than `LooseTurnAngle` (60°) away from the run, speed is capped at `WalkSpeed + DistToFoot × LooseArriveRate` (2.5 /s), so he arrives under control. Without it he hit the ball at 8 m/s, the touch sent it back into his body and it bounced over the line. Stick toward or along the run → no cap (verified: sprinted onto the ball at 807 and carried on).
- **Own-kick guard:** a loose chase doesn't start, and a running one ends (in `UpdateLooseArrive`), when the ball's `LastTouchedBy` is this player and it moves faster than 300 cm/s. Before this, after a first-time pass the passer chased his own pass about 26 m.
- **Verified in PIE (practice):** ball 10 cm inside the +Y touchline, player 18 m away, stick pointing infield → collected, turned (yaw −90), dribbled infield, no "Out of play" (twice, before and after the own-kick change). No runtime errors.
- Tuning (instance-editable, on the `BallControl` template and the 21 placed players): `LooseTurnAngle` 60, `LooseArriveRate` 2.5.
- **Not verified:** a gamepad feel test, a rolling ball (only dead balls tested), a full match, and a bouncing ball (`Trap` path).
- `shortcut:` "my own kick" means `LastTouchedBy` == me at more than 3 m/s, so a hard deflection off your own body isn't chased either.

### Control touch for aerial balls (2026-12-22, user request)
An aerial or bouncing ball is no longer under control instantly. The receiver takes a small "control touch" that pops it a short way in the stick direction, and has to go after it.
- **Where:** `BPC_BallControl.TryReceive` now calls `ReceiveTouch` (instead of `FirstTouch`) for balls within foot reach, and `ControlTouch` (instead of `Trap`) for chest/thigh-height balls. `ReceiveTouch` uses `ControlTouch` when the ball is in the air (`BallHeight` > `AerialTouchHeight` 22 cm, or |vertical speed| > 150 cm/s), otherwise the normal `FirstTouch`. `Trap` is no longer called (kept for now, safe to delete).
- **`ControlTouch`:** direction = `MoveDir` if the stick is held (so `AimTouchToStick` applies), else `FacingDir`. Ball speed = player speed along that direction (≥ 0) + √(2 · BallRollDecel · `ControlTouchGap`), plus `ControlTouchPop` upwards. Touch type `"Control"`. Possession is set, but `TouchCooldown` = `ControlTouchLock`, so no dribble touch until it expires. Kicks need the ball within `KickReach`, so they wait until the player catches up. It's the same idea as `KnockOn`.
- **Tuning (`BallControl|Tuning`, instance-editable, set on the defaults, the template and the 21 placed players):** `ControlTouchGap` 120 cm, `ControlTouchLock` 0.35 s, `ControlTouchPop` 120 cm/s, `AerialTouchHeight` 22 cm.
- **Verified in PIE (practice, with a temporary log line, since removed):** ball dropped 2.8 m away from 1.6 m, stick held sideways → control touch at 67 cm height along the stick (0, −1), ball away at about 2.7 m/s with a small hop, possession kept, dribble touches resumed after the lock. With no stick, a touch at 62 cm went along the facing direction (yaw −68°). No runtime errors. A drop from 2.2 m was headed by `BPC_Aerial` instead, as intended.
- **Also seen:** in practice mode the ball spawned at kick-off lands with some vertical speed, so the first touch of the session is a control touch. Harmless.
- **Not verified:** a real lofted pass between two players, gamepad feel, and the AI receiving lofted passes (it uses the same touch).
- `shortcut:` the control touch has no randomness or attribute effect yet. A bad first touch from a hard or awkward ball (using `AttrBallControl` and incoming speed) is the natural next step.

### Lofted pass arrival height: shin / knee / chest (2026-12-22, user request)
Locked lofted passes no longer always arrive at the feet. Each one rolls a height band, and the receiver meets the dropping ball at that height and takes a control touch there.
- **Roll** (`BPC_Kicking.PickArriveHeight`, called in `ExecuteKick` right after `PrepPassAccuracy`): only with a `LockTarget` and a kick type whose `K_MinLoft` > 3. Bands: chest `ArriveChestZ` 120 cm (`ArriveChestChance` 0.08), knee `ArriveKneeZ` 50 (`ArriveKneeChance` 0.30), otherwise shin `ArriveShinZ` 30. Stored in `PassArriveZ` (`Kicking|State`, = band − 11, i.e. the ball's centre offset). It is 0 for ground passes and unlocked kicks. The tuning lives in `Kicking|Tuning`, is instance-editable, and is set on the defaults, the template and the 21 placed players.
- **Hand-off:** `HandOffPass` calls `SetReceiveMeetZ(PassArriveZ + 11)` on the receiver right after `StartAutoReceive`. `ReceiveMeetZ` (`BallControl|State`) is reset to 11.5 (ground) by `StartAutoReceive` and `StartLooseChase`.
- **Receiver:** `UpdateAutoReceive` predicts the time for the ball to fall to `ReceiveMeetZ` instead of the old hard-coded 11.5, so he runs to where the ball passes the chosen height, which is in front of the landing spot. In `TryReceive` the trap height limit is `ReceiveMeetZ + 15` (instead of `TrapMaxHeight` 170) while he is auto-receiving a pass with a raised meet height **and the ball is still coming towards him**. Once it's level with or past him, the old 170 limit applies, so he never lets a catchable ball sail by.
- **The kick itself is unchanged.** I first changed `SimulateCarry` so the pass would come down to the chosen height at the receiver, but it made things worse and I reverted it. The flight estimate is already imprecise: in the rig a feet-aimed lofted pass crosses a *standing* receiver at about 1.4 m. Receivers only got passes to the feet because they run to the real drop point.
- **Verified in PIE** (`BP_PassTargetTestDriver` temporarily switched to `"LoftedPass"` with R1's AI ticking, since restored; temporary log functions removed):
  - Received in the air: chest band at 88 cm (he arrived slightly late), knee at 63 cm, shin at 42 cm. Feet aim before the change: 24 cm.
  - 3 of 7 passes were off line (kick error plus random `LoftVary`). He sprinted sideways, couldn't reach the air ball, and collected it after the bounce, as before.
  - 0 runtime errors. No header was triggered (`HeaderMinZ` 135 > chest limit).
- **Not verified:** a real match with a human passer, gamepad feel, AI passers, and how often the chest band ends up near waist height in practice.
- `shortcut:` the band odds are fixed. Passer skill, pass distance or receiver attributes could change them later.

### PES-feel pass, Stage 1: analogue speed, with-ball speed, AI teammate fix (2026-12-13)
- **Analogue speed** (`BP_FootballPlayer.UpdateTargetSpeed`, new, called at the end of `UpdateDesiredMovement`; the old inline `SetTargetSpeed` and its 14 nodes were deleted):
  - **Problem:** stick tilt was a step. Below `AnalogWalkThreshold` (0.5) you walked at 180 cm/s; above it you jogged at 480. Nothing in between.
  - **Now:** tilt maps smoothly from `AnalogWalkThreshold` (now 0.3) up to the new `AnalogJogMag` (0.9), giving `WalkSpeed` to `JogSpeed`. Sprint and Walk buttons still force their speed. Keyboard (tilt 1) is a full jog, as before.
- **Slower with the ball:** target speed × `Lerp(WithBallSpeedMin 0.85, WithBallSpeedMax 0.95, AttrDribbling / 100)` while `bHasBall`. At the default dribbling of 70 that's 0.92: jog 442, sprint 754 cm/s. Off the ball: 480 / 820.
  - New values (`Movement|Tuning`, instance-editable) are set on the CDO and on the placed `BP_FootballPlayer_C_0`.
- **AI teammate ran into your dribble** (`BPC_PlayerAI.ThinkAI`):
  - **Cause:** the "ball coming at me → go and meet it" branch didn't check whether someone held the ball, so a dribble rolling towards the teammate made him run into the dribbler. In 2 of 3 regression runs this stopped a full sprint dead and once lost the ball.
  - **Fix:** a new `IsBallHeldByOther(Me)` → Branch before that check; if the ball is held, the AI goes to its normal support spot.
- **Rig fix:** `BP_DribbleTestDriver` now calls `DisableAutoSwitch` at BeginPlay. Since full pass lock-on, the rig's pass auto-switched control to the teammate, and the rig kept steering the old player, now AI-controlled. That broke `regain` and `tackle`.
- **Verified in PIE:**
  - Dribble regression, two runs: every dribbling phase kept the ball (max distance 88 cm, sprint 74 cm), lost=2 (pass + tackle), 0 errors.
  - A stick at 60% with the ball settles at 303.6 cm/s (expected 330 × 0.92).
- **Not verified:** gamepad feel.

### Critical assessment against the PES 2021 goal (2026-12-13)
1. **No opponents** (the biggest gap): the level holds you, one teammate and one keeper. Tackles, shielding, interceptions, pressing and marking can't exist yet, and `RequestTackle` only plays an animation. Passing-lane checks and pressure scaling count "any pawn".
2. **Animation:** the only clips are the stock UE Mannequin walk/jog/idle (plus pistol/rifle). There are no sprint, kick, pass, trap, turn, shield or tackle clips, so kicks and touches have no body motion. This can't be fixed in code: it needs football animation assets (Fab/Mixamo packs or mocap). Choose them before building any animation logic.
3. **Ball control is partly a magnet:** `ApplyLeash` (up to 35 m/s² pull) holds the ball from the first touch onwards, and heavy first touches can no longer run away. Good for not losing the ball, but PES has bad first touches based on attributes and ball speed. Bring them back as an attribute and pressure effect once opponents exist to punish them.
4. **No weak foot, no foot choice:** every kick uses one virtual foot. PES's weak-foot accuracy and the "body shape" penalty need a left/right foot decision per kick.
5. **One AI "brain" for everything:** `BPC_PlayerAI` is a support / return-pass bot for a single teammate. Formations, runs and defending are Phase 4 work and need teams first.
6. **Never played on a gamepad.** Every number above comes from scripted tests.

**Staged plan (highest impact first):**
- **Stage 2:** `TeamId` on `BP_FootballPlayer`; one opponent with chase/jockey AI; a standing tackle that wins the ball through `SetPossession(false, true)`; shoulder challenge and shielding scored on `AttrStrength`/`AttrBalance` and momentum. Then switch every "any pawn" shortcut to "other team".
- **Stage 3:** attribute- and pressure-driven first touch (soften `ApplyLeash` on reception); weak foot + foot choice for passes and shots; a driven pass type.
- **Stage 4 (Phase 4):** 5v5 with formation slots, support runs, defensive shape and pressing.
- **Stage 5:** animation, once a football animation set has been chosen.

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

### Aimed shots: low / top, driven / placed (2026-12-31)
- **What:** the normal Shot (B, no modifier) by a **human holding the stick** is now one of four shots. `BPC_Kicking.ShotStyle` runs in `ExecuteKick` between `ShapeFinesse` and `KickBall` and replaces direction, speed and loft. **For these shots it supersedes the older "power picks the height" rule.**

  | Stick | Power below half | Power half or more |
  |---|---|---|
  | Up/down the screen, or leaning away from goal = **bottom corner** | rolled at passing pace (15-20 m/s, loft 0) | low driven (27-33 m/s, loft about 3 deg) |
  | Also leaning towards goal = **top corner** | slower lifted shot (15-20 m/s) | driven to the top corner (27-33 m/s) |

- **Stick (user's choice):** up/down still picks the far/near side. Leaning more than about 15 deg towards goal means top. Straight at goal = top, centre.
- **Unchanged:** AI shots, shots with no stick held, Finesse, PowerShot, ChipShot.
- **Tuning** (on `BPC_Kicking`): `ShotTopLean` 0.26, `ShotHalfPower` 0.5, `ShotDriveMin/Max` 27/33, `ShotPlaceMin/Max` 15/20, `ShotTopHeight` 195 cm, `ShotLowMaxLoft` 3. Placed shots gain 0.35 m/s per metre beyond 18 m.
- **Older fault corrected for these shots only:** the aim was worked out from the player, not the ball, so shots crossed the line up to about 80 cm too wide (outside the post). `ShotStyle` aims again from the ball. AI, no-stick and finesse shots still aim from the player.
- **Verified on the saved files** (`SourceArt/Shooting/shot_test.py`, hidden `-game` run, 12-25 m, both goals): low shots reached the line at 11-13 cm, top shots at 174-207 cm; 32 of 34 between the posts, the other two wide through the normal random error. The test sets the stick and queues the kick itself. **Not yet tried on a real pad, against a keeper, or while sprinting.**
- Test note: run red-team shots with `?Match`, not `?Match?Drill=Pass` (that drill restarts 3 s after red touches the ball).
- Applied with `SourceArt/Shooting/shot_patch.py` (once). **Trap:** variables added to a `BPC_*` read 0 on the `BP_FootballPlayer` template and on all 21 placed players in the open editor. Set the template, then each placed player **one property per call** (several at once keeps only the first), check, then save.

### Finesse shot: pronounced, stick-directed curl (2026-12-14, RB + B, `FinesseShot`; replaces the 2026-12-05 version)
- **Why the old finesse barely curled:**
  - The curl direction came only from which side of the goal the shooter stood on, not from the stick.
  - A fixed 9° outward aim (`FinesseAimOffset`) didn't match the real bend, so the ball usually ended up near the middle of the goal.
  - Shots also went flat or bouncing. `BP_Football.ApplyMagnus` only runs while the ball is airborne (`bIsGrounded` false), so a rolling or skidding ball loses all of its curl.
- **Physics:** unchanged and still real. Side-spin about Z is passed to `BP_Football.KickBall`, and `ApplyMagnus` adds `MagnusK · (ω × v)` each frame (capped at `MaxMagnusAccel` 1500). Nothing changes direction in mid-flight.
- **`BPC_Kicking.UpdateFinesseSide` (rewritten):** works out the curl direction from the stick, using the goal that `KickAimYaw` points nearest to.
  - The stick aimed right of that goal's centre bends the ball right, into the right corner. Left bends it left.
  - Within `FinesseCentreDeadzone` (1.5°) of the centre it falls back to the old rule: bend towards the far post from where the shooter stands.
  - `bFinesseLeftSide` now means "curl to the right" (name kept so existing nodes still work).
  - It's now called at the start of `StartKick` as well as in `ExecuteKick`, so the animation knows the foot during the wind-up.
- **New `BPC_Kicking.ShapeFinesse(KickType, Power, BaseYaw, DistCm, SpeedMPS, Loft, Spin) → OutYaw, OutLoft, OutSpin`:** sits in `ExecuteKick` just before `KickBall`. It passes values straight through for any kick with `K_Curl` ≤ 20, so normal shots and passes are untouched.
  - **Spin** = the existing side-spin (`K_Curl` × attribute `spinmul` + error) × `Lerp(1, 1 − FinesseCurlPowerLoss, Power)`. More power means less curl; the physics adds to this, because a faster ball has less time to bend.
  - **Aim:** the launch yaw is pushed outside the target by `atan(bend / D)`. `bend` is the analytic Magnus deflection with quadratic drag: `MagnusK·ω/v0 · (e^{cD}(cD−1)+1)/c²` × `FinesseAimCalib`, with c = `AirDragK`. This means the ball starts wide and curls back onto the stick's target. It's stored in `LastFinesseBend` for debugging.
  - **Loft:** solved so that the ball arrives at the goal line at `Lerp(FinesseArriveLow 70, FinesseArriveHigh 150, Power²)` cm. It stays airborne, so it curls the whole way, and it dips into the bottom corner. The existing random loft error is kept on top.
  - `DistCm` = the distance to the locked aim point on the goal line, or 20 m when shooting into space.
  - `LastKickLoft` now records the loft actually used.
- **Values** (`Kicking|Tuning`, instance-editable, set on the defaults, the BP component and `C_0`–`C_8`): `K_Curl` FinesseShot 130 → **240**, `FinesseCurlPowerLoss` 0.45, `FinesseArriveLow` 70, `FinesseArriveHigh` 150, `FinesseAimCalib` 1.0, `FinesseCentreDeadzone` 1.5. `FinesseAimOffset` was removed.
- **Attributes:**
  - The finesse error and spin already scale with the `Curl` attribute (`GetAttributeMultipliers`), and body angle, running speed and ball offset already add error.
  - `shortcut:` there is no preferred-foot or weak-foot attribute yet. A right-footer curling right uses the left foot with no penalty. Add `PreferredFoot` + `WeakFootAccuracy` when player data exists.
- **Animation (`ABP_FootballPlayer`):**
  - `CheckKickEvent` now sets the foot for a finesse: `bActionLeftFoot = bFinesseLeftSide`, because the inside of the left foot curls the ball right.
  - It also sets `CutLat`/`CutTwist` = ±`CutInsideLat`/`CutInsideTwist`. `AdvanceAction` applies that wrap envelope for `Kick_FinesseShot` as well as `Touch_Cut`, so the leg sweeps across the body.
  - Checked in a Simulate capture, slowed down: the leg crosses in front of the standing leg with the foot turned out.
  - `shortcut:` this is procedural; a mocap finesse clip can go in `A_Anim["Kick_FinesseShot"]`.
- **Verified in PIE** (scripted shots at +X, keepers moved away, `D` = distance from the goal line):

  | Shot | Launch yaw | Bulge | Crosses the goal line at | Height there | Max height |
  |---|---|---|---|---|---|
  | Centre, 20 m, aim left corner (y −300), power 0.5 | 7.9° (aim −8.5) | 1.49 m | y −292 | 37 cm | 1.5 m |
  | Same, aim right corner (+300) | −7.9° | 1.47 m | y +262 | 37 cm | 1.5 m |
  | Same as the first, power 0.95 | 3.6° | 0.95 m | y −221 | 88 cm | 1.75 m |
  | From the right (y 900), 18 m, far corner (−300), power 0.2 | −8.8° (aim −33.7) | 2.27 m | y −219 | 74 cm | 1.96 m |
  | Normal **Shot**, centre, 20 m, aim left, power 0.5 | — | 1 cm (straight) | — | — | — |

  - The first two rows ran with arrival heights 45/120. The values were raised to 70/150 afterwards, because the ball was skimming down to 17 cm just before the line.
  - Dribble regression: lost=2, near-miss collected, jog 442, sprint 754, 0 errors.
- **Not verified:** pad feel; finesse with a keeper in goal; one-touch finesse; very wide angles; from inside 10 m (less bend, by design); shots from beyond 25 m.

### Ball physics audit + driven pass + goal-frame material (2026-12-15)
- **Audit against the "independent ball" spec. Already real and unchanged:**
  - `BP_Football` is a free rigid body: 0.43 kg, hollow-sphere inertia (×1.67), linear damping 0, angular damping 0.1, **CCD on**, and `PM_Football` (friction 0.6, restitution 0.75, both Min combine).
  - Every tick it adds quadratic air drag (`AirDragK` 0.00013/cm, which matches a real ball), constant rolling resistance on the ground (see Ball ground friction below), and Magnus curl in the air.
  - Kicks only set a velocity and spin (`KickBall`). The only direct moves are `ResetBall` for restarts. Collisions with players, posts and nets are real physics (deflections, rebounds).
  - The kick types differ through the `K_*` tables (speed via distance or arrival speed, loft, top- or backspin, curl, error).
  - Magnetism: the player-side assists only bend the *player* (`UpdateAttraction`). The ball is pulled only while dribbling with possession (`ApplyLeash`), which is now scaled by touch quality (see Close control).
- **New: Driven pass (RB + A, `DrivenPass`):** a flat, hard ground pass.
  - `ResolveKickType`: Pass + `bFinesseHeld` (RB) → `DrivenPass`. Lift (LB) still wins and gives `LongPass`.
  - New row in every `K_*` map: MinDist 14, MaxDist 40, Loft 0–1, ArriveSpeed **15 m/s**, BaseError 2.0, PowerError 0.5, AttributeKey LowPass, AnimTag `Kick_DrivenPass`.
    - It's on the `BPC_Kicking` defaults, the `Kicking` template and all 19 placed players. The `K_*` maps were made instance-editable to allow this. A missing row means a zero-speed kick, so **any new kick type must be added to all 21**.
    - `ABP_FootballPlayer` got `Kick_DrivenPass` in `A_Timing`/`A_Thigh`/`A_Knee`/`A_Body`/`A_Arms`: a short-pass swing with a bigger backswing.
  - `AssistPass`: `bDistPacedPass = not (PassType == "DrivenPass")`, so a targeted driven pass keeps its `K_ArriveSpeed` instead of arriving softly.
  - `PrepPassAccuracy` and `HandOffPass` now include `DrivenPass`: the locked-pass error scale applies, and the receiver auto-runs to the ball.
  - **Verified in PIE** (kick queue on the human at kick-off, power 0.15):

    | Pass | Receiver distance | Launch | Arrival | Result |
    |---|---|---|---|---|
    | Driven, targeted | 10.7 m | 18.5 m/s | about 16 m/s | received; the first touch took it to 5.5 m/s |
    | Driven, no target | 17.9 m | 21.3 m/s | — | — |
    | Short, targeted | 10.8 m | 14.8 m/s | soft (distance-paced) | received |

    - Whether a teammate is in the aim cone at kick-off varies between runs.
    - Because of the quality-scaled control zone, driven passes are harder to control on the first touch.
- **New: goal-frame material `/Game/Football/Physics/PM_GoalFrame`** (a copy of `PM_Net`: friction 0.1, restitution 0.7, Min combine), on `PostLeft`/`PostRight`/`Crossbar`.
  - It's set on the `BP_Goal` template, and `BP_Goal` BeginPlay applies it at runtime with `SetPhysicalMaterialOverride`, because the two placed goals wouldn't take a `BodyInstance` override from the editor tools.
  - **Why:** a 30 m/s flat shot (launched with full rolling topspin, about 270 rad/s) hit the post, and friction 0.6 turned the spin into lift: it bounced **up** at 14 m/s and only 8 m/s back, climbing to about 10 m.
  - **After the fix:** 18.5 m/s back and 4.4 m/s up (about 70% of the incoming speed). No tunnelling at 30 m/s (CCD).
  - The rebound still climbs to about 5 m over about 15 m, because the retained topspin acts as backspin once the ball reverses (Magnus).
  - `shortcut:` ground-driven kicks (loft ≤ `GroundKickMaxLoft` 3°) are launched with full rolling spin (v/r), so the ground-pass speed solver stays calibrated. Real hard drives skid with less spin. If post or player rebounds float too much, cap that spin in `KickBall` and re-calibrate passes with `Dev/BP_RollTestDriver`.
  - Test method: `BP_BallTestRig` at (−4150, 372) with yaw 180, its first auto `TestKick` temporarily at 30 m/s, and Practice mode. Restored afterwards (10 m/s, (−5000, −1500), auto off).
- **Not verified:** crossbar hits, shots deflecting off players, driven passes over 20 m, and feel on a pad.

### Ball ground friction (2026-12-05)
- **Three values must stay in step:**
  - `BP_Football.RollingResistance` is the actual braking force on a grounded ball.
  - `BPC_Kicking.GroundRollDecel` is what passes use to work out launch speed.
  - `BPC_BallControl.BallRollDecel` is what dribble touches use to work out push speed.
- **The real deceleration is only about half of `RollingResistance`,** because the force also has to slow the ball's spin (inertia scale 1.67). Measure it with the roll rig before changing the other two.
- **(2026-12-27: now 250 / 150 / 183 with inertia scale 1.0; see "Ball physics overhaul, step 2".)**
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

### Main menu and game modes (2026-12-15)
- **`/Game/Football/Maps/L_MainMenu`** is now the game's start-up map (`GameDefaultMap` in `Config/DefaultEngine.ini`). Its World Settings use **`/Game/Football/UI/BP_MenuGameMode`** (no pawn, `HUDClass` = `BP_MainMenuHUD`).
- **`/Game/Football/UI/BP_MainMenuHUD`** draws the menu with HUD canvas calls in `ReceiveDrawHUD`: "MAIN MENU", **XI v. XI Demo** and **Shooting Practice**. Stick/D-pad/arrows/W-S move the highlight (`Selected`); A, Enter, Space or a mouse click starts. It calls `OpenLevel("L_FootballPitch_1", Options = "Match" or "Practice")`. Text uses `RobotoDistanceField` scaled by screen height (sharp at any resolution).
  - **2026-12-15:** the title now reads **"The Sunday League v0.1"**. A **"Chopped Edition"** badge (comic explosion, text at 30°) is drawn in the top-right corner by `DrawBadge` (`HUD|DrawTextureSimple`, scaled to 0.36 × screen height ÷ 1080), called right after the background rect. The texture is `/Game/Football/UI/T_ChoppedEdition`, rendered from `SourceArt/UI/T_ChoppedEdition.png` (made with a System.Drawing script, because HUD text can't be rotated). Verified by screenshot in PIE.
  - **2026-12-16: 9 buttons, list-driven.** The button names live in the `MenuItems` string array (class defaults): XI v. XI Demo, Shooting Practice, Club Career, Online Club, Creation Zone, Exhibition Match, Custom Tournament, Settings, Exit Game. `ReceiveDrawHUD` loops over the array (boxes 0.052 × screen height, spaced 0.062, first at 0.27). The highlight wraps from top to bottom. A mouse click finds the button from the mouse Y position. Selecting index 0/1 launches as before. Any other index is a **placeholder**: it shows "<name> - coming soon" in yellow for 2 s (`Notice` / `NoticeTime`). To give a button a real action, add a branch on `Selected` in the confirm `if` at the end of `ReceiveDrawHUD`. (Superseded 2026-12-20: see the next bullet.) Verified by PIE screenshot (Play on the pitch → menu with all 9 buttons, no runtime errors). Not verified: clicking or pressing a placeholder (no scripted input).
  - **2026-12-20: every button points at a level (data, not logic).** Two new string arrays sit beside `MenuItems` in the class defaults: **`MenuLevels`** (the level each button opens) and **`MenuOptions`** (the URL option passed to it, e.g. `Match` / `Practice`). New function **`ConfirmSelection`** runs when a button is chosen:
    - level name `QUIT` → `QuitGame`;
    - non-empty level → `OpenLevel(level, options)`;
    - empty level → the "coming soon" notice.
    - Current values: XI v. XI Demo → `L_FootballPitch_1`/`Match`; Shooting Practice → `L_FootballPitch_1`/`Practice`; Exhibition Match → `L_FootballPitch_1`/`Match`; Exit Game → `QUIT`; Club Career, Online Club, Creation Zone, Custom Tournament, Settings → empty (coming soon).
    - **To hook a new level to a button:** open `BP_MainMenuHUD` → Class Defaults → type the level's name (e.g. `L_Training`) into that button's slot in `MenuLevels`, plus an option in `MenuOptions` if the level reads one. No graph changes. Keep the three arrays the same length.
    - Cleanup: the EventGraph held 370 dead nodes (3 orphan copies of the draw/confirm chain left by earlier rewrites); deleted, 506 → 136 nodes, live logic unchanged.
    - **Verified in PIE** (temporary BeginPlay → `ConfirmSelection` hook, removed afterwards): Exhibition Match → log `LoadMap: L_FootballPitch_1?Match`; Club Career → stayed on the menu, `Notice` = "Club Career  -  coming soon"; Exit Game → PIE ended itself. No runtime errors. **Not verified:** real key/pad/mouse presses (no input simulation).
  - **2026-12-20: sub-menus for Club Career and Online Club** (same HUD, same level; a list of buttons doesn't need its own level).
    - Club Career opens **New Career / Load Career / Back**; Online Club opens **Host Online Career / Join Online Career / Back** (changed 2026-12-20). Each has a yellow heading ("CLUB CAREER" / "ONLINE CLUB") under the title.
    - Each sub-menu is three class-default arrays like the main menu: `ClubItems`/`ClubLevels`/`ClubOptions` and `OnlineItems`/`OnlineLevels`/`OnlineOptions`. New Career opens `SUB_NEWCAREER`; **Load Career opens the saved-club picker since 2026-12-27** (`ClubLevels[1]` = `L_CreateClub`, `ClubOptions[1]` = `PickClub`, the same screen as Use Previously Created Club; its heading is now "CHOOSE YOUR CLUB"). `shortcut:` it loads a club, not career progress, because no career save exists yet; give it its own list once careers are saved. Verified in PIE (temporary hooks and test save removed): Load Career → list of 2 saved clubs → pick → YOUR CAREER CLUB with that club loaded. **Not verified:** real key/mouse/pad presses. Back has `BACK`.
    - Keywords in any `*Levels` slot: `SUB_CLUB`, `SUB_ONLINE` (open that sub-menu), `BACK` (return to the main menu, highlight restored to the button you came from), `QUIT`, or a level name.
    - Functions: `OpenSubMenu(Items, Levels, Options, Title)` saves the main lists into `MainItems`/`MainLevels`/`MainOptions`/`MainSelected` (only on first entry, `bInSubMenu`) and swaps in the sub-menu; `CloseSubMenu` restores them. `DrawSubTitle(X, H)` draws `MenuTitle`, called in `ReceiveDrawHUD` right after the title.
    - `shortcut:` one sub-menu level deep, and each new sub-menu needs its own three arrays + one keyword branch in `ConfirmSelection`. Gamepad B / Escape doesn't go back yet (use the Back button). Move to UMG when menus grow.
    - **Verified in PIE** (temporary hook, removed): Club Career → sub-menu state + screenshot (heading and 3 buttons drawn); Club → Back → Online Club ended in the Online sub-menu with `MainSelected` 3 (proves Back restored the main list); New Career → "New Career  -  coming soon". No runtime errors. **Not verified:** real key/pad/mouse presses.
  - **2026-12-30: Online career lobby.** Online Club → Host Online Career opens "ONLINE CAREER LOBBY": 11 slots, each with **Invite Friend** and **Create Player**. **Edit Player**, **Edit Settings** and **Ready Up** appear only on the user's own slot. Back, B or Esc returns to Online Club.
    - Same HUD, no new level. Keyword `LOBBY` in `OnlineLevels[0]` sets `bInLobby`; while it is true `ReceiveDrawHUD` calls `DrawLobby` instead of drawing the button list. Button names are in `LobbyActions` (class defaults, keep the order).
    - Functions: `DrawLobby` (the screen and its keys), `LobbyButton` (one button: hover and click), `LobbyMove` (keys/pad; row 11 = Back, then Begin Game), `LobbyConfirm` (what each button does: give a button a real action here).
    - `shortcut:` screen only, no networking. `MySlot` (0 = host) decides which row gets the personal buttons and `bLobbyReady` is local. When online play is built (phase 6), the server must assign `MySlot` and share each slot's name and ready state. Ready Up works locally (READY / Cancel Ready, cleared on Back); the other four buttons say "coming soon".
    - **Begin Game (2026-12-30):** bottom right of the lobby. Dim until everyone who has joined is ready, then a slow gold flash (one every 2 s). Opens `L_CreateClub?PickClub?Online`: choose club → club summary → Database & Game Setup → `L_Career?Career=<n>?Online=1` (the "ONLINE CLUB" version of the dashboard). Leaving the club screens returns to the lobby (`L_MainMenu?Lobby`, function `ReturnToLobby`), with Ready cleared.
    - Online and offline careers of one club keep **separate setups**: `SG_Clubs.OnlineSetups` next to `Setups`. In `BP_CreateClubHUD`, `SavedSetups` is the list of the mode in use and `OtherSetups` carries the other one through a save. `BP_CareerData.LoadClub` picks the right list. `LastCareer` also stores `online`, so Cont. Career reopens the same kind of career.
    - `shortcut:` only the host can be in the lobby until networking exists, so "everyone is ready" is just `bLobbyReady` (read in `DrawLobby` and `LobbyConfirm`). In phase 6 replace it with the server's check of all joined slots, and have the server move everyone together.
    - Made with `online_patch.py` (used once); test: `online_test.py`, same folder.
    - Made with `SourceArt/UI/Menu/lobby_patch.py` (used once); test: `lobby_test.py` in the same folder, run in a copy of the project.
    - Verified in a copy of the project by calling the functions (20 checks, screenshots at 1920x1080 and 1280x720); Join Online Career and Back still work. **Not verified:** real mouse, key or pad presses. In the editor, Esc may stop Play instead of going back.
  - **2026-12-30: "Demoing" sub-menu** (main menu button 1; replaces XI v. XI Demo and Shooting Practice, which moved inside, so Club Career is index 2 again). Options: XI v. XI Demo, Shooting Practice, Dribbling Practice, Passing Practice, Attacking Corners, Defending Corners, Throw-ins, Goal Kicks, Free Kicks, Penalties, Back. Arrays `DemoItems`/`DemoLevels`/`DemoOptions`, keyword `SUB_DEMO`. The list is full: one more row would cover the help text.
    - **Drills** live in `BP_FootballGameMode`. The option `Match?Drill=<name>` sets `Drill` (Dribble, Pass, Corner, DefCorner, ThrowIn, GoalKick, FreeKick, Penalty; empty = normal match). To add one: a branch in `StartDrill` + a row in the three menu arrays.
      - `SetupDrill` (once, before `SetupRoles`) removes players: Dribble = you against 3 defenders and the keeper; Pass = your full team against only their keeper. The others keep all 22.
      - `StartDrill` sets up the attempt and swaps sides each time (`DrillFlip`), using the match's own `Corner` / `ThrowIn` / `GoalKick`. `ShotDrill` (new) does free kicks (22 m out, 5 m to one side, four-man wall at 9.15 m) and penalties (11 m, others outside the box).
      - `DrillTick` starts the next attempt 12 s after a set piece is taken (penalty 5 s), or 3 s after the other team touches the ball last (Dribble, Pass). A goal or the ball going out also starts the next one.
      - `NextPlay` now runs instead of `Kickoff` at the start of a match and after goals (kick-off in a match, next attempt in a drill).
    - **Bug fixed in every match:** a keeper who picked the ball out of the net and started a kick could blast it off the centre spot after the restart. `NextPlay` calls `SettlePlayers` first.
    - `BP_BroadcastCamera.RestartView` looks at the goal when the ball is more than about 8.5 m from the goal line (free kicks, penalties); corners and goal kicks look infield as before.
    - `shortcut:` free kicks and penalties exist only as drills: there are no fouls, so a match never awards them. Fixed spots, attacking the +X goal only; the wall does not jump and the camera numbers assume this pitch length. There is no way back to the menu from a drill (same as the matches before it).
    - Made with `SourceArt/UI/Menu/demo_patch.py` (used once); test: `demo_test.py`, run in a copy of the project (47 checks: every button, who is on the pitch, ball position, restarts after a goal / out / time limit, a real shot for free kicks and penalties, screenshots). **Not verified:** real mouse, key or pad presses, how the drills feel to play.
  - **2026-12-20: Creation Zone sub-menu.** Create Club / Create Player / Edit Club / Edit Player / Create Database / Edit Database / Back, heading "CREATION ZONE". Arrays `CreateItems`/`CreateLevels`/`CreateOptions`, keyword `SUB_CREATE` (main `MenuLevels[4]`). All six are "coming soon" until their levels exist (Create Club got its own level on 2026-12-20, see below).
    - Verified in PIE (hook, removed): sub-menu state + screenshot (heading and 7 buttons), no runtime errors.
  - **2026-12-20: New Career sub-menu (second level).** Club Career → New Career opens **Create New Club / Use Pre-existing Club from Database / Use Previously Created Club / Back**, heading "NEW CAREER". Arrays `NewCareerItems`/`NewCareerLevels`/`NewCareerOptions`, keyword `SUB_NEWCAREER` (`ClubLevels[0]`).
    - **Going back one step:** its Back slot holds `SUB_CLUB` (reopens Club Career) instead of `BACK`. `OpenSubMenu` only saves the main menu on first entry, so Club Career's own `BACK` still returns to the main menu with the highlight restored. Use this pattern for deeper menus: Back = the parent's `SUB_*` keyword.
    - Each new sub-menu = 3 arrays + one `elif` in `ConfirmSelection` (the function is generated from a list in the session script; it now also contains the `SetInputModeGameOnly` before `OpenLevel`).
    - Verified in PIE (hook, removed): main → Club Career → New Career (4 items, screenshot: longest label fits); Back → Club Career; Back → main with Selected 2. No runtime errors.
  - **2026-12-28: "Cont. Career" is the first main-menu button** (`MenuItems[0]`, level `L_Career`, no option), so every other button moved down one: Club Career is now index 3, Creation Zone 5. Ten buttons in total; rows are now 0.049 high and spaced 0.0565 so they end above the notice text.
    - `L_Career` without a `Career` option opens the career opened last. `BP_CareerData.PickCareer(Option)` chooses it and `KeepLast` records it in save slot `LastCareer` (class `SG_Career`, value `index`); both are called in `BP_CareerHUD.Begin`.
    - `ConfirmSelection` checks for a `LastCareer` or `Career_0` save first; with neither it shows "No career to continue yet  -  start one in Club Career".
    - Verified in a copy of the project (`build/continue_test.py`): message with no career, last career reopened (index 3 and 0), date kept, Club Career and XI v. XI still work. Edits made with `build/continue_patch.py`; the career build scripts contain the same changes, the menu has no build script. **Not verified:** real mouse, key or pad presses.
  - **2026-12-20: mouse support.**
    - **Hover highlights:** new `UpdateHover(X, Y, bHit, Row)` runs every frame in `ReceiveDrawHUD`, just before the click-select branch. If the mouse is over a button *and has moved* since last frame (`LastMouseX`/`LastMouseY`), that button becomes `Selected`. A resting mouse doesn't fight the keyboard/pad.
    - **Clicks reach the menu:** BeginPlay now calls `SetInputModeGameAndUI` (DoNotLock, cursor not hidden during capture) after showing the cursor. `ConfirmSelection` calls `SetInputModeGameOnly` just before `OpenLevel`, so the match doesn't inherit a free mouse.
    - Verified (hook, removed): a moved mouse over row 3 selected it; a second call with the same position over row 5 left it on 3; `LastMouse*` then updated to the real cursor each frame. XI v. XI Demo still loads `L_FootballPitch_1?Match`. **Not verified:** a real mouse moving and clicking (no input simulation).
  - **2026-12-20: Create Club screen (own level).** New Career → Create New Club (`NewCareerLevels[0]`, option `Career`) and Creation Zone → Create Club (`CreateLevels[0]`, option `Editor`) both open **`L_CreateClub`**. Its World Settings GameMode override is `BP_CreateClubGameMode` (HUD = `BP_CreateClubHUD`, all in `/Game/Football/UI/` and `/Game/Football/Maps/`).
    - Pages (`Page` int): 0 intro → 1 map, North/Midlands/South → 2 county map of that region (Midlands added 2026-12-23) → 3 details form → 4 "Club created!" summary. Escape / pad B (`GoBack`) steps back a page; page 0 back = main menu.
    - **Map (counties, 2026-12-20):** 93 counties from Natural Earth public-domain admin-1 data, merged by `SourceArt/UI/UKMap/render_counties.ps1` (run with PowerShell; inputs are the NE 10m admin-1 and 50m map-units GeoJSON files, outputs go in that folder). England = 47 ceremonial counties (Isle of Wight separate, City of London inside Greater London), Wales = 8 preserved counties, Scotland = 32 council areas, N. Ireland = 6 counties (built from the old districts, so borders are approximate near Belfast/Newry). **North** = Scotland, N. Ireland and the North East, North West and Yorkshire counties; **Midlands** (2026-12-23) = the 12 counties of the official East + West Midlands regions; **South** = everything else in England, plus Wales. On-screen text says "United Kingdom", not "Britain", because N. Ireland is included. The county mapping tables are at the top of the script.
      - Textures: `/Game/Football/UI/UKMap/T_UKMap_Base` (1329×2048, county borders drawn only where the county changes), `T_UKMap_North/Midlands/South` (region highlights, country flags since 2026-12-28), `Counties/T_UKC_00..92` (one cropped gold highlight per county). All UI group, uncompressed, Clamp addressing (needed because the zoom rectangle goes past the image edge).
      - **Region flags (2026-12-28):** highlighting North/Midlands/South on page 1 fills that region with one big flag per country (Scotland, N. Ireland, England, Wales), cut to the outline of its counties. The flags are baked into the three region textures by `render_counties.ps1` from `SourceArt/UI/UKMap/flags/*.png` (public domain, Wikimedia Commons). Northern Ireland uses the Ulster Banner; to change a flag, replace its PNG, re-run the script and re-import. The importer cannot overwrite: clear `Overlays` on the HUD defaults, delete the old texture, import under the same name, restore its settings, then set `Overlays` again (order North, Midlands, South).
        - Page 2 uses the same textures as black shading, so `DrawMapPanel` now dims at 0.56 instead of 0.75 (the flags are solid, the old gold was see-through); the result looks the same.
        - Verified in PIE: screenshots of all three regions on page 1 and Midlands on page 2. **Not verified:** a real mouse hover.
      - Data on `BP_CreateClubHUD` defaults (from `counties.json`): `CountyNames`/`CountyCountry`/`CountyHalf`, `CountyX/Y/W/H` (each county's box as 0–1 fractions of the map), `CountyTex`, `HalfView` (zoom rectangle u0, v0, width, height for North, Midlands, South). `HalfCodes` = N/M/S; `HalfItems`, `Overlays` and `HalfView` must stay in that same order ("Half" in names now means region).
      - Mouse picking: `MapGrid` = 410 strings × 266 characters; each character's code minus 256 = county index (`.` = none). Uses the character *code* (`GetCharacterAsNumber`), because UE string comparison ignores case. `CountyAt(view…, PX, PY)` turns a screen point into a county index (−1 = none).
      - Page 2 draws the half zoomed in (`DrawMapPanel` with UVs), dims the other regions (`DrawMapPanel`: `DimIdx` = the region to keep bright, −1 = no dimming), highlights the selected county (`DrawCounty`), and lists the region's counties ("Kent   (England)") in a 12-row scrolling list. `DoList` now has `MaxRows` (0 = no limit) and scrolls with `ListTop`; arrows, D-pad and mouse wheel move the selection. The chosen county goes into form field 9 as "Kent, England" (label now "County").
      - To change counties: edit the tables in the script, re-run it, re-import the PNGs, then paste `counties.json` + `grid.txt` into the defaults (grid via a script; the editor's file reader only reads `Content/` or `Saved/`, up to 80 KB per file).
    - **Details page with tabs (2026-12-20):** "BUILD YOUR CLUB". Two rows always on top: **Club Status** (Sunday League (amateur) → Saturday Amateur → Semi-Professional → Full-Time Non-League → Professional - Lower / Mid League / Second Division / Top Division) and **Starting League**. Below them are tabs **Club Details / Kit Design / Crest Design** (PgUp/PgDn, LB/RB, or click a tab).
      - Field table on the HUD defaults, one entry per field (26): `FieldLabels`, `FieldKinds` (text / upper / digits / choice / fixed), `FieldMax`, `FieldDefaults`, `FieldTab` (−1 = always shown, 0/1/2 = tab), `FieldOptions` ("|"-separated list for choice fields). Indices: 0 status, 1 league, 2 name*, 3 short name* (3 letters), 4 nickname, 5 town*, 6 year* (1850–2026), 7 stadium, 8 capacity, 9 county (from the map), 10–14 home shirt/trim/pattern/shorts/socks, 15–19 away, 20–25 crest shape/main/second colour/design/letters (blank = short name)/show year.
      - Choice rows: Left/Right, or Enter / click = next option (`CycleChoice`, wraps). Changing the status sets the league to the suggestion `StatusTier[status]` (indices into the league list: Sunday/Saturday → Tier 7, Semi-Pro → 6, Full-Time NL → 5, Lower → 4, Mid → 3, Second → 2, Top → 1); the player can then choose any league, and "(suggested)" shows when they match.
      - **League names are placeholders:** `LeagueN` / `LeagueS` = Tier 1 Top Division, 2 Second, 3 Third, 4 Fourth, 5 National Division, 6 National North/South, 7 Regional Premier North/South (one tier below National North/South, as the user wants). Picking a county loads the North or South list (Midlands counties use the South list, as before) into `FieldOptions[1]`. Deliberately generic names (no real league names in a commercial game); rename them by editing `LeagueN`/`LeagueS` in the HUD defaults.
      - Previews drawn from rectangles: `DrawKit` (patterns Plain / Vertical Stripes / Hoops / Halves / Quarters / Pinstripes / Sash) and `DrawCrest` (shapes Shield / Round / Diamond / Square, designs Plain / Halves / Vertical Stripe / Hoop / Cross / Quarters, letters + "EST. year"). Colours: `ColourNames` + matching `ColourValues` (14), looked up by `ColourOf`. The crest shows on tabs 0 and 2, the kits on tab 1, and all of them on the summary page.
      - `DoList` gained `SplitRow`/`SplitGap` (a gap after row N, where the tab bar is drawn). `FormMap` maps visible rows to field indices. `CreateClub` checks the * fields and, if something is missing, jumps back to the Club Details tab with a red message.
      - `shortcut:` crest/kit are flat rectangle drawings; replace them with real textures/materials when there is art.
      - Verified in PIE (2026-12-20): screenshots of all three tabs and the summary page; a temporary hook ran `CycleChoice(status, −1)`, which wrapped to Professional - Top Division and switched the league to "Tier 1 - Top Division (suggested)". Hook removed, defaults reset. **Not verified:** real key presses, tab clicks, gamepad shoulders, or the validation message after this rewrite.
    - **Typing:** `EnableInput` at BeginPlay + an Any Key event → `TypeKey`, which uses the key's display name (letters, `1`, `Num 1`, Space/Space Bar, Backspace). Auto-capitals at the start of each word; Shift forces capitals. Digits-only and letters-only kinds are enforced. W/S/Space don't navigate while a text field is selected (arrows/Tab do). `DoList` is the shared button-list drawer (hover, click, keys, pad).
    - **Saved clubs (2026-12-21):** `/Game/Football/Save/SG_Clubs` (SaveGame, one var `Clubs` = string array), slot **"Clubs"**, user 0 → `Saved/SaveGames/Clubs.sav`. One club = its 26 `FieldValues` joined with `|` (typing can't produce `|`). `shortcut:` a joined string, not a struct; if the field table changes, old saves load shifted — move to a struct + version number before release.
      - HUD functions: `InitMode` (end of BeginPlay: reads the URL option → `Mode` = `Edit` / `Pick` / "", `EditIndex` = −1, `LoadClubs`, Edit/Pick start on page 5), `LoadClubs` (save → `SavedClubs`), `SaveClub` (called by `CreateClub` on success: overwrites `SavedClubs[EditIndex]` or appends, then writes the whole list), `PagePick` (page 5: list of saved clubs + Back), `PickClub(Index)` (loads fields, restores `CountyIdx`/`Half`/league list from the county text, then page 3 in Edit mode or page 4 in Pick mode).
      - Menu: Creation Zone → Edit Club = `L_CreateClub` + option `EditClub`; New Career → Use Previously Created Club = `L_CreateClub` + option `PickClub`. Back/Esc: page 5 → main menu; Edit page 3 → page 5; Pick page 4 → page 5. "Create Another Club" clears `Mode`/`EditIndex`.
      - Page 4 headings: CLUB CREATED! / CLUB UPDATED! / YOUR CAREER CLUB (Pick mode says career mode isn't built yet).
      - Verified in PIE (temporary InitMode hooks, removed; test save deleted): create → `Clubs.sav` written, page 4, `EditIndex` 0; `OpenLevel L_CreateClub?EditClub` → Mode Edit, `PickClub(0)` restored Kent/South (CountyIdx 67), rename + Create overwrote (still 1 club); `?PickClub` → page 5 screenshot ("Test United (TRV)" + Back) and pick → page 4 "YOUR CAREER CLUB" screenshot. **Not verified:** real clicks/keys on page 5, more than 10 clubs (list scrolls via DoList MaxRows 10), the real menu buttons (arrays set, same pattern as Create Club).
    - **Database & Game Setup (page 6, 2026-12-27):** a button on YOUR CAREER CLUB (Pick mode only: Load Career / Use Previously Created Club) opens `PageSetup`. 14 choice rows, then SAVE SETUP / Reset to Recommended / Back.
      - Data on `BP_CreateClubHUD` defaults, one entry per row and all four in the same order: `SetupLabels`, `SetupOptions` ("|"-separated), `SetupDefaults` (must match an option exactly), `SetupHelp` ("|" = new line). Rows: database size, leagues loaded, other matches, include my created clubs / start date, match length, difficulty, budget, first window, player attributes, board, injuries, currency, autosave. The DATABASE / GAME SETUP gap is after row 4 (`SplitRow` in `PageSetup`).
      - Functions: `OpenSetup` (loads the club's saved setup, or the defaults), `CycleSetup(Idx, Dir)`, `SaveSetup`, `PageSetup`. `GoBack` page 6 -> page 4. Leaving without SAVE SETUP drops the changes (the page shows whether they are saved).
      - Saved per club in the new `SG_Clubs.Setups` array (same slot "Clubs", same index as `Clubs`; one setup = its values joined with `|`). Old saves still load. `shortcut:` if the number of rows changes, a club's saved setup falls back to the defaults; if rows are only reordered, old setups load into the wrong rows. Move to a struct + version number with the club data.
      - **The choices are only stored: nothing in the game reads them yet** (the page says so). Career mode has to use them. If clubs can ever be deleted, remove the same index from `Setups`.
      - Verified in PIE (temporary hook, removed; the user's save restored): options change and wrap both ways, save -> reload gives the same values, they survive a new play session, Back -> page 4, screenshots of both pages. **Not verified:** real key/mouse/pad presses, Reset to Recommended.
      - **Begin game button (2026-12-28):** right-hand side of the page. `BeginButton(W, H)` (called first in `PageSetup`) draws it and handles hover, click and keys; `BeginGame` runs `SaveSetup`, then opens the Club Career Dashboard: `L_Career` with option `Career=<EditIndex>`. `Sel` = -1 means the button is highlighted, so `PageSetup` checks `IsValidIndex(SetupLabels, Sel)` instead of `Sel < count`. Keys/pad: Right from SAVE SETUP / Reset / Back reaches it, Left goes back.
        - The setup choices are saved and shown on the dashboard, but do not affect matches yet. The XI v. XI demo is reached from the dashboard (Fixture page → Play demo match).
        - Verified in a hidden `-game` run by calling the functions: `PickClub(0)` → `OpenSetup` → `BeginGame` opened `L_Career?Career=0` showing the right club (screenshot). Only one saved club was available to test. **Not verified:** real mouse, key or pad presses.
      - Next: a Game Instance to carry the chosen club into an actual career.
    - Verified in PIE: screenshots of all 5 pages (map highlights correct for North and for South→Midlands & South); typing via a temporary hook (H, A, Space, B, Backspace, 1, Num 9 → "Ha 19"; "A" refused in the year field; "3" refused in the short name); validation (short name of 1 letter refused, year 1789 refused, valid data → page 4); main menu Creation Zone → Create Club loads `L_CreateClub?Editor` with the new HUD on page 0. Hooks removed. **Not verified:** real keyboard/mouse/pad presses, Shift, non-UK keyboard layouts, and the Escape/back keys.
    - County map verified in PIE (2026-12-20): screenshots of page 1 (South highlight), page 2 South with Kent selected (list scrolled, `ListTop` 6) and page 2 North with Highland selected; temporary hook: `CountyAt` at Kent's centre returned Kent (67) in both the zoomed South view and the full map, and a sea point returned −1. Hook removed. **Not verified:** a real mouse click or hover on a county (the PIE window had no focus to move the pointer), the mouse wheel, and very small counties (Rutland, Tyne and Wear, Glasgow, Dundee) being easy enough to click at 1080p.
    - Midlands verified in PIE (2026-12-23): screenshots of page 0, page 1 (Midlands highlighted), page 2 Midlands and page 2 South; temporary hooks picked Midlands → 6th county and landed on page 3 with "Nottinghamshire, England". Hooks removed. **Not verified:** real mouse clicks/hover, or stepping back from the Midlands page.
    - `shortcut:` typing reads key display names, so it ignores keyboard layout and symbols like `&`; replace with a UMG text box when menus move to UMG.
- **Menu look (2026-12-20): broadcast style**, inspired by TV sports channels. No real broadcaster logos, names or graphics, because the game will be sold. Deep navy background (`/Game/Football/UI/Menu/T_MenuBG`), glossy navy buttons (`T_BtnNavy`), and a glossy red button with a white tick bar for the selected item (`T_BtnRed`). The PNGs are made by `SourceArt/UI/Menu/render_menu_art.ps1` (re-run it, then re-import to change colours). Both `BP_MainMenuHUD` and `BP_CreateClubHUD` have `DrawButton(X, Y, W, H, On)` and `DrawBackdrop(W, H)`. Every list button (`DoList`, main-menu loop, Create Club tabs) and both backgrounds go through them, so restyling = edit those two functions or the PNGs. Verified by PIE screenshots of the main menu, the Create Club form and the county page.
- **Play on the pitch level goes to the menu:** `BP_FootballGameMode` BeginPlay opens `L_MainMenu` unless the URL has `Match`/`Practice`, or `bSkipMenu` / `bPractice` is ticked in its defaults (tick `bSkipMenu` for test rigs that need the pitch directly).
  - `shortcut:` HUD-drawn menu. UMG widgets can now be built by script (see Club Career Dashboard, "How it was built"), so rebuild it as a UMG widget once menus grow (settings, team select).
- **Club Career Dashboard (2026-12-28):** the management screen. Level `L_Career` (`BP_CareerGameMode`, `BP_CareerHUD`), everything else in `/Game/Football/UI/Career/`.
  - **Open it:** `L_Career` with options `Career=<club index in SG_Clubs>` and optionally `Online=1`. No option = the career opened last (the first saved club if none), so pressing Play on `L_Career` works.
  - **Three layers, kept apart:**
    - *Data:* `Data/BP_CareerData` is the only class that knows where values come from. Everything is a named text value (`club.name`, `next.opponent`, `Squad.rows`). Rows are separated by new lines, columns by `|`; `@7` = 7 days after the career start, `$500` = money in the chosen currency, `{club.name}` = another value. Missing values show "—".
    - *Widgets:* `Widgets/WBP_*`. All inherit `WBP_CareerWidget` (`Refresh` is overridden by each; helpers `Put`, `PutCell`, `List`, `Pic`, `Mood`, `Go`). Panels share `WBP_PanelFrame`. All sidebar pages except Home and Inbox are one widget, `WBP_SectionPage`, filled from `<Section>.title/.sub/.head/.rows/.facts/.action`.
    - *Shell:* `WBP_CareerShell` (sidebar, top bar, page area). `BP_CareerHUD` functions: `Open`, `OpenMessage`, `NextDay`, `Act`.
  - **Add a page:** add `Name|Section` to `nav` and the `<Section>.*` keys to `Placeholder` on the `BP_CareerData` defaults, and an icon at the same position in `WBP_NavItem.Icons`. **Replace sample data with a real system:** have it `Put` the same key, remove that key from `Placeholder`, and take the panel title out of the `sample` value (that hides the SAMPLE chip).
  - **Player page (2026-12-28):** `WBP_PlayerPage`, opened by clicking a row on the Squad page. `Section` becomes `Squad|<row in Squad.rows>`, so one page serves every player. Details come from `player.<shirt number>.<part>` (`role`, `line`, `note`, `mood`, `attr1`-`attr3`, `best`, `can`, `deal`, `games`, `stats1`, `stats2`, `mind`, `goals`, `shirt`). New rows: `WBP_RowOpen` (clickable only on Squad), `WBP_RowAttr`, `WBP_RowStat`. The 15 attributes are ones the match engine has, but the career numbers are samples and do not feed into matches.
    - Connected by five edits: `WBP_SectionPage.Refresh` (row class), `WBP_CareerShell.ShowPage` (a section containing `|` shows the player page), `WBP_NavItem.Refresh` (Squad stays highlighted), `BP_CareerHUD.Keys` (Esc / pad B goes back to Squad), `BP_CareerData` defaults. Done in the live editor with `build/live_patch.py`; the build scripts contain the same changes.
    - `shortcut:` goalkeepers wear the home kit; Talk to player, Offer new contract and Transfer list are switched off until those systems exist.
    - Verified in a copy of the project (`player_test.py`, 1920x1080 and 1280x720): clicking all 11 players, previous / next / back, Continue while a player is open, other tables not clickable, striped kit. Clicks were triggered by script. **Not verified:** real mouse, Esc / pad B, January start on screen.
  - **Real data:** all 26 Create Club fields and the 14 setup choices (crest, kits, stadium, league, start date, currency; Starting Budget scales the sample money).
  - **Sample data:** players, manager, fixtures, results, table, inbox, objectives, news, money. January starts use the `MidSeason` values. Team and player names are invented.
  - **Continue** moves one day on, posts due `calendar` rows to the inbox and saves. Career save = `SG_Career`, slot `Career_<index>` (`Career_Online_<index>` online), created on the first Continue or opened message.
  - **Online:** same screens; a key ending `.online` replaces the normal one. Only labels and a sample transfer vote exist: no networking.
  - `shortcut:` text values, not structs: fine for display, move to structs when real squad/fixture systems exist. `shortcut:` careers are tied to the club's position in the saved list, so deleting clubs would need the slots renaming. `shortcut:` "Play demo match" plays the standard XI v XI; the result does not come back.
  - **Tactics page (2026-12-28):** `WBP_TacticsPage`, shown when `Section` is `Tactics` (branch in `WBP_CareerShell.ShowPage`). Squad list left, pitch with 24 positions in the middle, role / duty / responsibilities of the clicked player right, six ready-made formations at the top.
    - **Data** (`BP_CareerData.Values`): `tac.team` = 24 rows, one per position, `shirt number|role|short name|duty` or `-` for empty; `tac.slots` = position and line; `tac.roles.<position>` = `role|short|duties|description`; `tac.sets` = formations; `tac.job.<captain/penalties/freekicks/corners>` = shirt number. Team and jobs are saved with the career on every change. To add or reword a role, edit `ROLES` in `build/sample.py`.
    - **Logic** is in `WBP_TacBase`, the parent of all tactics widgets (`Who` = the player it carries, `Zone` = its position): `DropOn`, `DropPlayer`, `Preset`, `SetRole`, `Fit`, `Shape`, `Commit`, `Redraw`, plus the mouse and drag events. `WBP_TacSlot` = a position on the pitch, `WBP_TacRow` = squad list row, `WBP_TacOption` = every button, `WBP_TacGhost` = the label that follows the mouse.
    - **Rules:** always 11 players and a goalkeeper; dropping onto a player swaps; a player keeps their role if the new position offers it. Bar colour: green natural, amber can play there, red out of position (`player.<no>.best` / `can`).
    - Seven sample substitutes (numbers 13-19) were added to the squad, so Squad and the player pages now have 18 players.
    - **Matches do not use these tactics yet:** the match has its own fixed 4-4-2 (`AssignRole`). `shortcut:` mouse only, no gamepad; no individual player instructions.
    - Verified: `build/tactics_test.py` (32 rule/save checks) and, new, **real Slate clicks and drags** with `build/mouse.ps1` (hidden editor + Epic's `SlateInspectorToolset`, pretend cursor). Live edits made with `build/tactics_patch.py`; the build scripts contain the same changes (`STEPS=tactics`).
  - **Nationality flags (2026-12-29):** a nationality is shown as a flag, not a word: Squad table, Home manager panel, Manager Profile, player page. **STATUS: built and tested in a copy, waiting in `Saved/FlagUpdate`; ~~copy its contents over `Content/Football/UI/Career` while the editor is closed~~.** **Do NOT copy it any more (2026-12-31):** its `BP_CareerData` is from 29 December and would wipe the online career and Create Player changes. Import the flag pictures and redo the edits on the current files instead.
    - `BP_CareerData.Flags` links a country name to `Art/T_Flag_<Country>`. `WBP_CareerWidget.Flag(Img, Box, Key)` shows the flag and hides the text; a country with no flag still shows its name. Players store the country ("England"), not "English".
    - **Add a country:** add a line to `SourceArt/UI/Career/render_flags.ps1`, run it, import the PNG into `Art` (UI texture group), and add the name to `Flags` (and to `FLAGS` in `build/sample.py`).
    - Verified with `build/flags_test.py`, plus the player-page test. One-time build: `build/flags_build.py`; the normal build scripts contain the same changes.
  - **How it was built:** scripts in `SourceArt/UI/Career/build` run a second, hidden Unreal with the `UMGToolSet` plugin enabled by command line only. `bash all.sh base rows panels player pages hud` rebuilds the widgets (`STEPS="panels player pages hud" bash go.sh all.py` does several steps in one start), `data.sh` the data, `game.sh` takes screenshots. **A rebuild deletes and recreates the widgets, so hand edits are lost:** either edit in the editor from now on, or in the scripts, not both.
  - Verified in a separate `-game` run: screenshots at 1280x720, 1600x900, 1920x1080 and 2100x900; every sidebar item except Main Menu, all panel headers, View fixture, an inbox message, Continue and Play demo match by triggering the buttons' click events; save and reload; missing club; `Clubs.sav` unchanged. **Not verified:** a real mouse, Esc / pad B, gamepad navigation, Main Menu, a January start on screen, a packaged build.
- **Create Player (2026-12-31):** Creation Zone → Create Player, and in offline and online careers once a team is picked.
  - **Screen:** level `L_CreatePlayer`, `BP_CreatePlayerGameMode`, `BP_CreatePlayerHUD`. The HUD is a **child of `BP_CreateClubHUD`**: typing, tabs, choices, lists and pad support come from the club screen, so a change to `DoList`, `TypeKey`, `CycleChoice`, `Header` or `DrawButton` there changes both. Events `InitMode`, `GoBack`, `PagePick` and `PageForm` replace the club's pages and call `InitPlayer`, `BackPlayer`, `PickPage` and `FormPage`.
  - **Tabs:** Player Details (0-7), Appearance (8-13), Attributes (14-28, steps of 5 from 30 to 95). One entry per field in `FieldLabels` / `FieldKinds` / `FieldMax` / `FieldDefaults` / `FieldTab` / `FieldOptions` on the HUD defaults. Only the two names are required. **SAVE PLAYER** saves and stays; **SAVE AND FINISH** saves and leaves.
  - **In a career:** "Create or Insert Player" on YOUR CAREER CLUB, or "Create or insert player" on the dashboard's Squad page. Both open a list: Create New Player, or Insert any saved player. A player saved from here is also added to that career. URL options: `Club=<n>`, `Online`, `Dash=1` (came from the dashboard). `L_CreateClub?PickClub?Club=<n>` reopens that club's page.
  - **Saves:** all created players = `SG_Players`, slot `Players`. A career gets its own **copy**, in value `created` of its `Career_<n>` / `Career_Online_<n>` save. One player = the 29 field values joined with `|`.
  - **Into the squad:** `BP_CareerData.AddCreated` (called in `Start`, after `LoadCareer`) adds each one to `Squad.rows` and fills `player.<number>.*`, so Squad, the player page and Tactics show them. A shirt number that is taken becomes the next free one; blank starts at 20.
  - `shortcut:` a joined string: **do not reorder or insert fields** (`AddCreated` reads them by number), add new ones at the end. `shortcut:` the figure is flat rectangles (`DrawPlayer`, `Box`). `shortcut:` numbers depend on the order players were added, so removing one from a career would need the numbers saved first.
  - **Not built:** editing or deleting a saved player (Creation Zone → Edit Player still says coming soon), removing one from a career, the Create Player buttons in the online lobby. **Matches do not use created players, their looks or attributes yet.** The dashboard's Squad size figures are still sample numbers.
  - Made with `SourceArt/UI/Menu/player_build.py` (new assets) and `player_patch.py` (existing ones), used once. `Career/build/b_data.py` and `f_hud.py` do **not** contain `AddCreated`, the `Squad.action` text or the new `Act`: rebuilding with them would lose this.
  - Verified in a copy of the project, on the saved files: `player_test.py` (whole flow, both careers, rest of the career save kept, demo match button) and `player_keys_test.py` (**real key and pad presses** through `SlateInspectorToolset`, run like `Career/build/mouse.ps1` on `L_MainMenu`); `online_test.py` still passes. The tests need `FieldValues`, `Sel` and `Tab` made Instance Editable in the copy. **Not verified:** a real mouse, a physical controller, a list longer than 11 rows, a packaged build.
- **Shooting Practice** (`BP_FootballGameMode`):
  - `bPractice` (`Match|State`) = its class default OR the `Practice` URL option. Tick `bPractice` in the GameMode defaults to test practice straight from PIE on the pitch level.
  - `SetupPractice` (called once after the 0.2 s start delay) destroys every `BP_FootballPlayer` except you and the +X keeper (`bIsKeeper` and x > 0; changed 2026-12-18 when keepers became players).
  - `Kickoff` puts the ball at x = `PracticeSpotX` (3150 = 21 m from goal, `Match|Tuning`) instead of the centre spot. `RestartFromSpot` calls `Kickoff` in practice, so goal kicks and throw-ins also give you the ball back. Tick resets via `Kickoff` after `RestartDelay` if the ball ends up 25 m behind the spot (keeper punts).
- **Verified in PIE:** the menu draws (screenshot). Practice (via the `bPractice` default): only you at (3090, 0) with the ball plus the +X keeper; a ball teleported into the goal scored (HomeScore 1) and came back to the spot; a ball at halfway reset too. Normal mode still has 20 outfield + 2 keepers and kicks off at the centre.
- **Not verified:** real key presses on the menu. (The `OpenLevel` jump with `?Match` was verified 2026-12-20 via a test hook.) Gamepad navigation is untested.

### Permanent 4-4-2 roles and role-based tactics (2026-12-15)
- **Roles never change.** `BPC_PlayerAI.AssignRole` runs once (only if `Role` is empty), called by `BP_FootballGameMode.SetupRoles` after the 0.2 s start delay. The role comes from the player's `FormationSpot` in its own attack direction (right = +Y for blue, −Y for red):
  - **Line:** depth > −10 m is strikers (`RoleLine` 2), < −25 m is defenders (0), otherwise midfield (1).
  - **Width bands:** < −15 m = LB/LM; −15..0 = LCB/LCM; 0..15 = RCB/RCM; > 15 m = RB/RM. Strikers: y < 0 is LST, otherwise RST.
  - `RoleSide`: −1 / −0.5 / +0.5 / +1.
  - **The human's spawned pawn** gets `FormationSpot` (−400, 900) = **RST** and `bHoldFormation` true, so switching away from it now returns it to the shape. `Blue_ST2` is LST.
  - `shortcut:` the RST spot is hard-coded in `SetupRoles`; move it to data when squads/formations become selectable.
- **`BPC_PlayerAI.RoleTactics`** runs right after `ComputeTacticalTarget` in `SupportTarget` (every `DecisionInterval`). It sets `Behaviour` (PRESS / COVER / TRACK / HOLD / RECOVER / SUPPORT), `Note` (detail), `HomeSpot`, `bOutOfPos`, and overrides `TacticalTarget`. Source DSL kept in `Saved/DSL/RoleTactics.dsl` (not in git; the asset is the source of truth).
  - **HomeSpot** = the old shape formula (compactness, push/drop, ball shift) with the same goal-side / defender-cover / striker-lead / box clamps, plus **far-side narrowing** when defending (`FarNarrow` 0.65 when the ball is on the other side and |y| > 8 m). `bOutOfPos` = more than `OutOfPosDist` (10 m) from home.
  - **PRESS (one per team):** `PressScore(P)` = distance to carrier + 0.7 × distance from P's home to carrier. Only if P's home is within `PressZone` (16 m; defenders `PressZoneDef` 13 m) × `PressTrigger` and P is within `PressRadius`. Strikers only press a carrier level with or ahead of them. `PressTrigger` = 1.3 when the carrier faces his own goal or the ball is > 1.1 m from his feet. A human teammate within `PressHumanDist` (4.5 m) counts as the presser, so no AI doubles up. Replaces the old "nearest player" presser.
  - **COVER (one):** the teammate (defender/midfielder, not human) nearest the cover point (`CoverDist` 7 m goal-side of the carrier), only if that point is within 15 m of his home (so CBs don't step into midfield).
  - **TRACK:** an opponent (not the carrier) running at our goal faster than `TrackSpeed` (2.5 m/s) within `TrackZone` (10 m) of my home. A defender owns runners over a midfielder; between equals the nearer home wins.
  - **RECOVER:** out of position while defending (or a defender while attacking) → target = HomeSpot.
  - **Urgent behaviours:** PRESS / TRACK / RECOVER skip target easing and sprint when > 3 m away (`SupportTarget`).
  - **Attacking (SUPPORT notes):**
    - **Full-backs:** "overlap" when our carrier is on their side (> 6 m wide) and past −15 m, going to carrier + `OverlapLead` 9 m, 4 m from the touchline. The other full-back does "tuck in" (stays at home depth, y × 0.75).
    - **Central midfielders:** the ball-side one does "step up" (+`CMStep` 5 m), the other does "balance" (−4 m).
    - **Wingers:** "wide run" (+`WingerRun` 7 m) when the carrier is on their side, or "cut inside" (y × 0.6) when the carrier is wide (> 18 m) on their side.
    - **Strikers** (carrier past −20 m): the one nearer the ball does "drop deep" (ball + `StrikerDropDist` 6 m); the other does "run in behind" (opponents' deepest outfield player + `RunBehindGap` 2 m, channel y ±13 m, capped at the box-edge limit).
  - **Tuning** `AI|RoleTuning` (instance-editable; set on the CDO, the template and all 19 placed players): PressZone 1600, PressZoneDef 1300, PressHumanDist 450, OutOfPosDist 1000, CoverDist 700, TrackZone 1000, TrackSpeed 250, FarNarrow 0.65, OverlapLead 900, CMStep 500, StrikerDropDist 600, RunBehindGap 200, WingerRun 700.
  - **Gotcha:** new component variables on placed players start at 0, not the class default. After adding a tuning variable, set it on all 19 placed `...BP_FootballPlayer_C_N.PlayerAI` (needs instance-editable).
- **Debug view:** `BP_MatchHUD` (new GameMode `HUDClass`) draws labels above heads. **Backspace / pad View** cycles `DebugLevel`: 1 = role only (default), 2 = role + behaviour + OOP + note, plus `DrawTacticsDebug` lines from each AI to its target and circles at home spots, 0 = off. The human shows "USER".

### Scoreboard + clock (2026-12-15)
- **`BP_MatchHUD.DrawScoreboard`** is called first in `ReceiveDrawHUD`. It draws a TV-style bar at the top right: a red clock box, a navy bar with "Home", a white score box ("0 - 0", from the GameMode's `HomeScore`/`AwayScore`) and "Away". Everything is scaled to the screen height (designed at 1080p).
- **Clock:** `GetGameTimeInSeconds × MatchClockScale` (9, so 90 match minutes take 10 real minutes), shown as MM:SS.
- **Sponsor strip:** every `SponsorEvery` match seconds (300 = 5 match minutes), `SponsorText` slides out from under the bar for `SponsorShowSecs` (6 real seconds) with 0.35 s slide in/out. It's drawn before the bar so it appears from behind it.
- All four settings are in the `Scoreboard` category on `BP_MatchHUD` (instance-editable).
- **Verified in PIE** by screenshot (with `SponsorEvery` set to 60 temporarily): clock at 02:21, score 0 - 0, sponsor strip visible under the bar.
- `shortcut:` the clock is level time, not a real match clock. There's no half-time or full-time, it doesn't pause for goals, and it starts at 00:00 when the level loads. Move it into a GameState match-phase system when halves and stoppages are added. Team names are the fixed words "Home"/"Away".
- ⚠️ **Licensing:** "Accurist" is a real watch brand. Before a commercial release, get a sponsorship/licence deal or change `SponsorText` to a fictional brand.
- **Test rig:** `/Game/Football/Dev/BP_TacticsTestDriver` (`shortcut:` test only, not in the level). Set `Carrier`, `SpotX/Y`, `bCarry`, then `bFire`, and it teleports the carrier, gives him the ball (`SetPossession`) and makes him hold it (`bReturnPass` = `bCarry`). Set `AITackleChance` 0 on all PIE AI first. To run tests directly on the pitch, tick `bSkipMenu` on the GameMode (remember to untick it).
- **Verified in PIE** (blue unless noted; carrier held the ball, tackles off):
  1. **Left wing, midfield depth (−23, −24 m):** LM PRESS, LB COVER, LCM inside; far side narrowed (RB home y 7.5 m).
  2. **Left wing deep (−44, −27 m):** LB PRESS, LCB COVER (behind LB), LCM inside, RCB/RB narrow.
  3. **Right wing deep (−44, +27 m):** RB PRESS, RM COVER, LB narrows to 7 m, LCB/LCM central. Red strikers' runs tracked by RCB and LB. The double tracking first seen (RCB + RCM on the same runner) was fixed by defender ownership.
  4. **Centre near the box (−42, −5 m):** LCB PRESS, RCB COVER (behind LCB), rest compact.
  5. **Centre at halfway depth (−15, +3 m):** RCM PRESS, LCM COVER, back four held a flat line at about −36 m, LST stayed up, LB tracked red's RST. The striker pressing from behind and the LCB covering 15 m into midfield were both fixed.
  6. **Red attacking (red LCM on the ball):** red LST drop deep, RST run in behind to blue's last line, LB overlap, RB tuck in, LM wide run, RCM balance, CBs held.
  7. **Turnover with full-back upfield:** phases flipped within 2 s; red LB RECOVER to home. Blue RB caught at (24, 24 m): RECOVER, sprinting at 820 to home (−23, 23 m). RCB/LB formed a back three. A sprint bug (old marking lean held him upfield) was fixed by RECOVER → HomeSpot.
  8. **Human RST dragged to the left-back area:** label stayed RST/USER, LB kept his role and spot, and nobody took over RST.
  9. **Free play 15 s with tackles on:** red LB overlapped with the ball; blue RM PRESS + RCM COVER; red LM cut inside, LST dropped, RST ran in behind. No Blueprint runtime errors in the log.
- **Not verified:** gamepad View-button toggle and Backspace (not scriptable); how it *feels* at full speed over a whole match; the human-pressing rule with a real user; performance on a low-end PC (each AI loops all 20 players about 4× per 0.25 s, cheap at this size).
- `shortcut:` no offside line (runs in behind stop at the last defender + 2 m), no zonal hand-off of runners between lines, no AI pass *timed* to runs, wingers' "cut inside" only applies off the ball, and keepers aren't part of the role system. Pressing still uses the old `AITackleChance` tackles.

### PES-style goal kick with run-up and behind-the-taker camera + presser tackle fix (2026-12-21, supersedes the goal-kick placement in "Goal kicks taken by the keeper")
- **`GameMode.GoalKick` (rewritten):**
  - The ball goes on the six-yard line (5.5 m out), 5 m to the side the ball went out on.
  - The defending keeper stands 2.6 m behind it, slightly inside. **He is not given possession.**
  - Opponents are moved out of the box as before. `Ball.LockForRestart(keeper)` stops anyone else touching it.
  - `RestartReadyAt` = now + 1.5 s on the keeper. For blue, control switches to the keeper as before.
- **Taker movement:** `BP_FootballPlayer.RestartSteer`, called first in `AerialSteer` (so it is at the start of `UpdateTargetSpeed`).
  - While the ball's `RestartTaker` is this player, he faces the ball and stands still.
  - Once a kick is queued (button released) he runs at `RunUpSpeed` (450, `Restart` category, set on all placed players) into the ball. The queued kick then fires as a normal or one-touch kick on contact.
  - `QueueAge` is held at 0 during the run so the queue doesn't time out.
  - Stick aim and power work as for any kick: the power bar charges while he waits.
- **AI keeper:** `GoalKickReady()` (taker and past `RestartReadyAt`) counts as "has ball" in `BPC_PlayerAI.ThinkKeeper`. It picks a pass with the normal keeper logic, queues it and runs up.
- **Camera:** new `BP_BroadcastCamera.RestartView`, called before `UpdateCamera` on Tick. While the ball's `RestartTaker` is this controller's pawn, the camera sits behind the ball, looking upfield:
  - `RestartBack` 750 cm behind, `RestartHeight` 260 cm up, looking `RestartLookAhead` 2500 cm ahead (`Camera|Restart`).
  - Stick input is camera-relative, so stick-up is upfield.
  - It cuts back to the broadcast view the moment the ball is kicked (the lock clears).
- **Presser tackle fix:** `BPC_PlayerAI.PressGoalSide` 90 → **30** (CDO, template and all placed players).
  - The presser stopped 90 cm + `ArriveRadius` 120 from the ball, about 1.8 m away, just outside `AITackleDist` 170. So a carrier who stood still was never tackled.
  - Now he closes to about 1.5 m and tackles.
- **Verified in PIE (scripted, dev rig `Dev/BP_TackleTestDriver` placed for the test, then removed):**
  - **Blue goal kick** (ball out wide of the −X goal): the ball was placed at (−4700, 500), the keeper at (−4960, 440), and the camera at (−5450, 500, 272) looking upfield.
    - The keeper held still while LongBall charged for 0.6 s, then ran 2.6 m and kicked a `LoftedPass` at 21.3 m/s, 24°.
    - The camera returned to the broadcast view (pitch −28) and the lock cleared.
  - **Red AI goal kick:** the keeper waited about 1.5 s, ran up, and played a `ShortPass` to a teammate. Play continued.
  - **Tackling:**
    - The human pressed B 90 cm from a red carrier: 1 clean win and 3 misses from 4 attempts that triggered.
    - Red AI tackled an idle blue carrier (win, misses and a loose ball) once `PressGoalSide` was fixed.
    - A blue AI tackle won the ball during free play.
    - No Blueprint runtime errors.
- **Not verified:** a real gamepad; the human goal kick with the stick aimed; how the camera cut looks on screen.
- `shortcut:`
  - The camera cuts rather than blends.
  - There is no aim arrow or kick-type choice UI.
  - The opponents' mid-block never presses a carrier who stands still deep in his own half (red waits in its zone), so an idle human there is never tackled.
  - ~~No corners yet~~ (corners added 2026-12-21, see "Corners").

### Corners (2026-12-21)
- **Rule:** the ball crosses the goal line and it's not a goal → `RestartFromSpot` compares `Ball.LastTeam` with the defending team (+X end = red/1). If the defenders touched it last it's a **`GameMode.Corner`**, otherwise a `GoalKick`. The `CheckBall` message now reads "Out of play: goal line".
- **Last touch is now accurate** (before this, `LastTeam` only changed on possession):
  - `BP_Football.NoteToucher(Who)` sets `LastTeam` from a `BP_FootballPlayer`.
  - It's called at the end of `KickBall` (every kick, header or cross) and from `BPC_Goalkeeper.TrySave` (parries).
  - It's also called from a new `OnComponentHit(BallCollision)` event, which covers deflections off bodies. Hit events are turned on in `BeginPlay`.
- **`Corner` setup:**
  - The ball goes on the corner spot (40 cm in from each line).
  - Taker: the nearest non-keeper attacker. He stands 2.4 m behind the ball on the line from the ball to the penalty spot, so a run-up with no stick input goes into the box.
  - Five attackers go to box slots: near post, penalty spot, far post, back post and edge.
  - Six defenders go to marking slots, and the defending keeper goes to his line.
  - Other opponents within 9.15 m of the ball are pushed out to 9.5 m.
  - Everyone's speed is zeroed. The lock, `RestartReadyAt` (+2 s), the switch to the taker for blue, and the behind-the-taker camera work as for goal kicks.
  - Slot counters: `CornerSlotA/D`. Taker search: `CornerTaker/CornerBest`.
- **Set-piece freeze:** in `RestartSteer`, any player for whom `Ball.IsLockedFor(self)` is true (a set piece is live and he isn't the taker) stands still facing the ball until it's played. This applies to goal kicks too.
- **AI corner taker:** `RestartSteer` (non-keeper AI taker) sets the stick yaw towards a point 8.6 m in from the corner, near the penalty spot. Once `GoalKickReady` it queues `CrossHigh` at 0.7 power and runs up. `AssistPass` locks onto a teammate.
- **Camera `RestartView`** now looks from behind the ball towards a point 0.45 × `RestartLookAhead` in from the ball, near the penalty spot. This works for goal kicks and corners.
- **Verified in PIE (scripted):**
  - **Blue corner:** red was the last to touch (red C_11 held the ball at the byline, then the ball was put out). The taker, attackers, defenders and keeper were placed exactly with no drift.
    - The human LongBall became a `Cross` at 29 m/s, 29°, locked onto C_6.
    - C_6 jumped and headed it.
  - **Red AI corner:** C_17 waited 2 s, ran up and hit `CrossHigh` at 22 m/s, 42°, towards C_9. C_9 jumped, and blue C_4 won the header.
  - **Attacker last touch:** still a goal kick, which the red keeper took.
  - A keeper parry set `LastTeam` to his team.
  - No Blueprint runtime errors.
- **Not verified:** a real pad; a natural deflection off a body going out for a corner (the hit event wasn't exercised in isolation); short corners.
- `shortcut:`
  - Fixed slots, assigned in actor order rather than by height or role.
  - No short-corner option.
  - The camera cuts rather than blends.
  - Players frozen during goal kicks don't make runs to get open.

### Crossing and jumping headers (2026-12-21)
**Controls (human):**
- X in the final third, wide (more than 13 m from the centre line, within 35 m of the goal line) = a cross instead of a lofted pass.
  - **X** = standard cross (22–29°).
  - **L2 + X** = high cross (32–40°).
  - **R1 + X** = low driven cross: along the ground, no jump.
  - X from deep (more than 20.5 m from the goal line) = **early cross** (15–21°), chosen automatically.
- First-time crosses work, because the cross types allow one-touch kicks.
- Everywhere else, X is still the old lofted pass.

**Kick data:** `BPC_Kicking.CrossType()` picks the type and is called from `ResolveKickType`. There are four new rows in every `K_*` map (`Cross`, `CrossHigh`, `CrossLow`, `CrossEarly`).
- They use `AttributeKey "Crossing"`, so a player's `Attributes["Crossing"]` scales the error.
- The usual weak-foot, pressure and off-balance error applies (`SituationError`).
- `HandOffPass` now starts the target's run for any type containing "Cross".

**Ball (`BP_Football`):**
- `PredictPath` simulates the real flight (gravity, drag and Magnus, identical to `ApplyAirDrag`/`ApplyMagnus`) into `PathPts`, re-predicted every 0.1 s while airborne.
- `OnNewFlight` (end of `KickBall`) bumps `FlightId` and clears the claims.
- `Claim0/1` + `ClaimScore0/1` allow one aerial claimant per team.

**Players (`BPC_Aerial`, new component on `BP_FootballPlayer`):** it works the same way for attackers and defenders, and for AI and human players.
- `Evaluate`: finds the earliest path point inside the player's reach, i.e. between `HeaderMinZ` (135 cm) and standing head height + jump height. Jump height = 28 + 0.45 × Jumping cm. It also checks the player can run there in time, with a reaction delay from Positioning. The best claimant per team wins (`TryClaim`).
- `PlanJump`: the jump timing error is drawn once per flight from Jumping and Heading. `SteerToTarget` then runs the player there; this is fed into movement through `BP_FootballPlayer.AerialSteer` at the start of `UpdateTargetSpeed`. A human holding the stick keeps control.
- `DoJump`: `LaunchCharacter`, an honest ballistic jump. If an opponent is within 1.4 m it becomes a duel: 0.45 Strength + 0.25 Jumping + 0.15 Aggression + 0.15 Balance. The loser jumps lower and heads less accurately.
- `CheckContact`: the header only happens if the ball's swept path really passes within `ContactRadius` (34 cm) of the head. No magnet, and a mistimed jump misses.
- `DecideIntent` + `AimHeader`: aims at goal (the far post, or the stick side), across goal / to a teammate, as a clearance (upfield and wide, lofted), or as a flick-on. The buttons decide for a human; context decides for the AI.
- `DoHeader`: error grows with off-centre contact, a fast incoming ball, low Heading, a big turn and losing the duel. A glancing contact (more than 80% of the radius off) skews the ball and loses pace. Downward headers come from the aim plus the error.
- **Tuning (per player, instance-editable, category `Aerial|Tuning`):** `TimingErrScale`, `HeaderErrorScale`, `ContactRadius`, `HeaderMinZ`, `ReactBase`, `ReactPerPos`, `TimingSigma`, `TimingSigmaAttr` (0.0013), `RecoverTime`, `Debug` (prints `AERIAL …` lines).

**New attributes on `BP_FootballPlayer`:** `AttrHeight` (cm), `AttrHeading`, `AttrJumping`, `AttrAggression`, `AttrPositioning`. They are set per role on the 21 placed players: centre-backs and strikers are tall and strong in the air, wingers are short and weak. `BPC_Aerial.BeginPlay` scales the mesh by Height/183, clamped 0.9–1.08.

**Verified in PIE (scripted, 2026-12-21):**
- **A/B:** right-wing high cross. The striker read it in about 0.25 s, moved about 3.5 m under it, jumped and headed at goal; the keeper caught it.
- **C:** the 194 cm red CB beat the 187 cm striker in a duel and cleared it.
- **D:** low cross, 15 m/s along the ground. Receiver collected it with no jump.
- **E:** a 172 cm winger vs the 194 cm CB, and a 168 cm player vs the striker. Outcomes varied (both missed, the winger headed it, the defender cleared).
- **F:** `TimingErrScale` 4 / `HeaderErrorScale` 3 produced missed jumps and a header hit 31° into the ground.
- **G:** left wing (aimed), early cross from 26 m and a byline cross all produced jumps and headers on goal.

**Not verified:**
- The `CrossType` zone selection through a real X press (tests queued the kick type directly).
- Gamepad feel.

**Animation:** placeholder only. The jump uses the existing Mannequin `MM_Jump` / `MM_Fall_Loop` / Land states of `ABP_FootballPlayer` (driven by `IsFalling`). There is **no head-contact pose or header clip yet**.

**Mocap needed:**
- Standing header.
- Running and jumping header (1- and 2-footed take-off).
- Glancing and flick-on headers.
- Defensive clearance header.
- Aerial duel (arms, shoulder contact).
- Mistimed jump.
- Landing / stumble.

`shortcut:`
- The ball ignores pawn collision while above 130 cm (`UpdatePawnBlock`), so a high ball passes through bodies unless it is headed. Upgrade to per-bone chest/shoulder hits once real animations exist.
- AI players never choose to cross (the AI path through `ResolveKickType` returns empty).
- Keepers are excluded from `BPC_Aerial` and use their own catching.
- No AI defensive marking for crosses (defenders only react to the flight).
- Height only scales the mesh, not the capsule.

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
- ~~Ball lags behind the dribbler~~ (fixed 2026-12-22): physics substepping was capped at 4 × 1/120 s = 1/30 s per frame, so below 30 fps the ball simulated in slow motion (~half speed at 15 fps) while the player moved at full speed. `MaxSubsteps` raised to 16 and `MaxPhysicsDeltaTime` to 0.1333 in `DefaultEngine.ini`. Verified with `BP_DribbleTestDriver` at ~15 fps: ball stays 0–60 cm in front through every dribble phase, no losses. The game ran at ~15 fps in PIE, which is worth profiling separately.
- Dribble/pass responsiveness tuning (2026-12-22). `BPC_BallControl`: LeashBehind -25→10 (ball can't rest behind the body), TouchContactDelay 0.07→0.03, TurnTouchInterval 0.1→0.05, TurnTouchReach 75→90, TurnTouchAngle 35→25, TurnTouchMaxAngleSprint 50→70. `BPC_Kicking`: KickReach 50→80, WindupSpeedScale 1→0.3, K_WindupTime ShortPass 0.12→0.07, ThroughBall 0.12→0.08. TouchInterval 0.15 was tried and reverted (pushed the ball too far ahead when sprinting). Jog average went from 0–15 cm to 18–35 cm in front. Runs vary a lot because of TouchRandomness, and a 180° jog turn still sometimes loses the ball. **Open:** in `BP_PassTestDriver` the 85° sideways short pass timed out (never kicked); not yet checked whether that predates the tuning.
- **Editor gotcha:** setting component properties through MCP on placed or PIE actors, or repeatedly changing a component's CDO, triggers reinstancing that leaves TRASH_/REINST_ objects and breaks the session. Change the CDO plus `BP_FootballPlayer_C:<Comp>_GEN_VARIABLE` once, compile, then PIE. Restart the editor without saving if it breaks.
- Crossing box runs (2026-12-22): `BPC_PlayerAI.CrossRuns`, called right after `RoleTactics` in `SupportTarget`. When a teammate has the ball in the crossing zone (within 35 m of the goal line, |y| > 13 m), forwards go to the near/far post, the far-side wide mid to the back post and the far-side central mid to the box edge. This holds for 2.5 s (`CrossRunUntil`/`CrossSide`) so runs continue while the cross is in the air. Verified in PIE with the away LM on the wing. Shortcut: fixed spots with no marker avoidance or run timing. Crosses are on Long ball (□); Pass (✕) is always a ground pass.
- **AI teammates are basic.** They don't make runs or react to opponents (there are none yet), and with auto-switch off they always return the ball first time.
- ~~`RequestTackle` only plays an animation~~ (fixed 2026-12-14: tackling wins the ball).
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
3. **One opponent + challenges:** a chase/jockey AI, tackles that actually win the ball through `SetPossession(false, true)`, and shoulder contests. That gives a 1v1 or 2v1 with a score.

### Full-match playtest (scripted pad input) + fixes (2026-12-15)
- **How:** 10 real minutes (90 match minutes at `MatchClockScale` 9), 4 chunks of 150 s, as blue through the gamepad functions (`HandleMove`, sprint, `KickButtonPressed/Released` for Pass/Through/LongBall/Shoot, tackle, slide, `OnSwitchPressed`). A script made the decisions (`shortcut:` a bot, not a human with a pad).
  - The rig `Dev/BP_TackleTestDriver` gained `Button`/`HoldTime`/`bPress` (press and hold any kick button), `bSprint` and `bSwitch`.
  - PIE was restarted once, so the totals are per chunk.
- **Seen:**
  - Blue had 9 shots and 5 goals; red had **0 shots** despite about 50% of ball time.
  - Shoulder and tackle results were all three kinds (clean, failed, loose ball), and there were 5–9 possession changes per chunk.
  - Lots of throw-ins (12 in about 6 min).
  - No Blueprint runtime errors in match play. The `DuelFactor` "Accessed None Other" in the log is from before the self→Other relink fix and did not recur.
- **Fixed:**
  - **Keeper too weak:** `BPC_Goalkeeper` `DiveReach` 130→**155** and `DiveSpeedMax` 520→**570** (CDO and both placed keepers).
    - Practice shots from 13–17 m: before, 1 save from 6 on target; after, **7 saves from 12 on target (58%)**.
    - 175/620 was tested too and gave 80%, which is too strong.
  - **Empty A-button mapping** removed from `IMC_Football`. It caused the "Key Mapping with a blank action" warning; A → `IA_Pass` is still there.
- **Found, not fixed:**
  - ~~**Red AI never shoots:**~~ (fixed 2026-12-18 by `WantShot` long shots, see below) it needs to reach 20 m and |y| < 11 m (`ShootRange`/`ShootMaxY`) and it passes when pressed within 3 m, so it never gets there against blue's press. Next: shoot from 25 m when not pressed, plus forward runs.
  - **Players briefly overlap** in crowds (centres 6–46 cm apart, capsules touch at 70). A head-on run into a standing player stops at exactly 70 cm, so collision works. Suspect two characters pushing at once, or `Kickoff` teleporting the human without a sweep.
  - ~~**Loose ball idle 10 s**~~ (cause found and fixed 2026-12-18, see below) once at (−31, −27) m, and nobody went for it. Not reproduced.
  - The keeper always parries (shots are above `CatchMaxSpeed` 1800), so there are no catches from 15 m. Fine for now.

### Full 90-minute AI-vs-AI matches + life-like tactics (2026-12-18)
- **How it was tested:** 6 full matches (10 real minutes each), both teams AI-controlled.
  - Dev rig `Dev/BP_MatchStatsLogger` (`shortcut:` dev only, **not placed in the level**). To use it, drag it into the level and press Play. It turns `bAutoPlay` on for all players, so the AI also drives your pawn, and it writes a `STAT` line to the log every 0.1 s (ball position and speed, last team, carrier team, score, team mean depths, defensive lines). Remove it again afterwards.
  - `BPC_PlayerAI.bAutoPlay` (`shortcut:` dev only): the AI drives a human-possessed pawn. `UpdateDesiredMovement` then treats that pawn's input as world-space, not camera-relative.
- **Bugs found and fixed:**
  1. **Ball stuck forever (match 1 at 7', match 3 at 56').**
     - Cause 1: the nearest player was a defender more than 10 m from home, and the RECOVER rule sent him home every frame, so he swayed back and forth. Fix: in `RoleTactics`, RECOVER no longer overrides the chase when `bChaseBall` is true.
     - Cause 2: two opposing chasers arrived on a dead ball. Both stood about 1.4 m away inside their arrive radius (120 cm), and neither was close enough to take it (ControlRadius 55). Fix: new `ChaseLooseBall` aims the chase target `ChaseOvershoot` (150 cm) *through* the ball, so chasers always run onto it.
     - `ChaseRadius` was also raised to 6000 cm.
  2. **Every AI froze when the human pawn disappeared:** `ThinkAI` was gated on `GetPlayerPawn 0`; it is now gated on `IsValid(Me)`. Found when the autoplayed pawn ran off the pitch and got killed.
  3. **Kick-off:** it always went to blue, and nobody reset positions after a goal. `GameMode.Kickoff` now:
     - teleports every player to their formation spot;
     - gives the kick-off to the team that conceded (`RedKickoff` compares `HomeScore` with `KickoffHomeSeen`);
     - picks the conceding team's most central non-keeper as the taker (the human for blue).
- **Tactics added (`BPC_PlayerAI`):**
  - **High press (`UpdatePressHeight`, category AI|Pressing):** when the ball is in the opponent's half, the whole block steps up and the press zones widen.
    - `PressAlpha` = clamp((ballX·attackSign − `HighPressStart`) / `HighPressRange`).
    - `DefendDrop` lerps from `DefendDropBase` 900 to −`HighPressPush` (1000).
    - `PressZone`/`PressZoneDef` grow by up to `HighPressZoneBoost` 0.5.
    - Other values: `HighPressStart` −500 and `HighPressRange` 2500.
  - **Shooting (`WantShot`, AI|OnBall):** normal shots are taken within `ShootRange` 2200 and `ShootMaxY` 1300. Long shots are also allowed within `LongShotRange` 2800 and `LongShotMaxY` 1000 when no opponent is within `LongShotClear` 500.
  - **Pass tempo (`WantPass`):** each second, a player with the ball passes with probability `PassUrgeNear` 1.0 when an opponent is within `PassUrgeDist` 900, otherwise `PassUrgeFar` 0.3. Before this, the carrier dribbled until he was tackled. `PassFwdWeight` was raised from 0.25 to 0.5, so forward passes score higher.
  - **Safer passes (`LaneOK`):** a pass shorter than 15 m is only chosen if its lane is wider than `PassMinLane` 120 cm.
- **Before → after:**

  | | Match 1 | Match 6 (final) |
  |---|---|---|
  | Score / shots | 0-0, 0 shots, ball stuck from 7' | 0-3, 4+ shots, no stalls |
  | Possession changes | 3 restarts only | 115 |
  | Team depth while pressing in the opponent's half | n/a | about level with halfway (blue −1 m, red −1.5 m) |
  | Red time in the final third | 0% | 4–14% per half |

  Across matches 2–6 red scored 7 goals and blue 4. There were no Blueprint runtime errors in any match.
- **Still open:**
  - Pass completion is only about 45–50%. The AI's short passes get intercepted a lot (the measure in the analysis script is rough).
  - Blue rarely reaches the final third (4–7%).
  - There's no half-time, full-time or switching ends, and the clock never stops.
  - Players aren't kept inside the pitch boundary: a pawn that runs off the world is destroyed by KillZ.
  - ~~Throw-ins are only a placed ball; there's no taker logic.~~ (done 2026-12-23, see "Throw-ins with a chosen receiver") (Goal kicks have a taker since 2026-12-21, see below.)

### You always control your team's ball carrier (2026-12-21)
- **`BP_FootballPlayerController.SwitchToCarrier`** (every Tick, right after `CheckAutoSwitch`): if any `BP_FootballPlayer` other than the controlled one has `BallControl.bHasBall` and is on your team (`SameTeam`), `SwitchTo` him. Covers interceptions, tackles, loose balls, deflections and keeper pick-ups, not only passes with a `LockTarget`. Gated by `bAutoSwitchOnPass` (so dev rigs that call `DisableAutoSwitch` are unaffected).
- **`SwitchTo`** now clears the target's `Kicking.bKickQueued` and `bWindup` right after `Possess`, so a kick his AI had queued or started winding up is cancelled and never fires under your control.
- `shortcut:` scans all players every tick (22, cheap); switch to an event on possession change if the player count grows. An AI one-touch already in contact on the same frame it gains the ball could still fire before the switch (not seen in testing).
- **Verified in PIE:** ball dropped at uncontrolled blue C_0 → control on C_0 within ~0.5 s, he held it 4 s with KickCount 0 (no AI pass). 40 s with `bAutoPlay` on (dev): blue won the ball 3 times (C_3, C_5, keeper C_19); control was on each carrier by the next 0.2 s sample. 0 Blueprint runtime errors. **Not verified:** a real controller.

### Goal kicks taken by the keeper (2026-12-21)
- **Rule:** ball over the goal line, not a goal → `CheckBall` stores `RestartSpot` (y = 0) → after `RestartDelay`, `RestartFromSpot` sees |y| < 1 and calls new **`GameMode.GoalKick`**. Goals still restart with `Kickoff` (real rule).
- **`GoalKick`:** ball placed 4.5 m out from the goal line on the centre line (inside the six-yard box); the defending keeper (`bIsKeeper` + team that defends that end: +X = red/1, −X = blue/0) is teleported 60 cm behind it facing upfield and given possession; opponents inside the penalty area (16.5 m × ±20.16 m) are teleported to 17.5 m out. For blue the human is switched onto the keeper (`SwitchTo` + `RefreshPlayer`). Taker stored in `GoalKickTaker`.
- **Nobody else may touch it:** `BP_Football.LockForRestart(Taker)` stores `RestartTaker` + `RestartSpotLoc`. `IsLockedFor(Who)` = taker set and Who ≠ taker; it unlocks itself once the ball is 3 m from the spot (a dribble puts it in play). `KickBall` and `ResetBall` clear the lock. `BP_FootballPlayer.RestartBlocked()` wraps it; a Branch at the start of `BPC_BallControl.TryReceive` and `BP_FootballPlayer.RequestTackle` / `SlideContact` / `UpdateShoulder` exits early while blocked.
- **AI keeper bug fixed:** `ThinkKeeper` re-queued its pass every frame during the kick wind-up (it only checked `bKickQueued`, which `StartKick` clears), so the wind-up restarted forever and the keeper walked the ball upfield. It now checks `bKickQueued OR bWindup`. Affected every AI-keeper distribution, not only goal kicks.
- `shortcut:` opponents are only moved out of the box at the restart; the AI may walk back in before the kick (they still can't touch the ball). Every goal-line exit is a goal kick — no corners yet (needs `LastTeam` → corner when the defending team touched it last).
- **Verified in PIE** (match, `bSkipMenu` on during the test, then off): ball teleported over the −X line wide → ball at (−4800, 0), blue keeper C_19 has it, lock = C_19, control switched to C_19, no red players in the box; a red striker teleported next to the ball didn't get it (AI walked him away, so a tackle attempt itself was not exercised). +X line → red keeper C_20 kicked a 14.7 m/s pass ~0.3 s after the restart, lock cleared, teammate C_14 controlled it. 20 s of play after: 0 Blueprint runtime errors. **Not verified:** a real controller taking the blue goal kick, an AI tackle attempt during the lock.
  - Clutter: `SupportTarget` has 3 duplicate `UpdateTeamPhase → ComputeTacticalTarget` chains.

### Match frame rate (2026-12-27, user: "make the XI v XI smoother and more efficient")
- **Cause:** the CPU, not the graphics card. With rendering switched off the match was still slow. Each of the 22 players looped over all the others several times a frame, and all the AI players "thought" on the same frame, 4 times a second, which gave a 16 ms hitch each time.
- **Who has the ball is now stored on the ball:** `BP_Football.Holder`, set through `NoteHolder` by `BPC_BallControl.SetPossession` (the only place that sets `bHasBall`; **keep it that way**, or `Holder` goes stale). `HeldByOther(Who)` reads it, and `BP_FootballPlayer.IsBallHeldByOther` just calls that.
- **Work skipped when it can't matter:**
  - `UpdatePressure` runs only with the ball, within 8 m of it, or for the controlled player.
  - The `UpdateShoulder` loop runs only within 8 m of the ball.
  - `UpdateAttraction` runs only for the controlled player. The others just get `bBallSteerActive` = false.
  - `UpdatePowerBar` runs only while charging or while the bar is held on screen.
  - `CameraBoom` and `FollowCamera` ticks are switched off in `BP_FootballPlayer` BeginPlay.
- **AI thinking is spread out:** `BPC_PlayerAI` BeginPlay gives `DecisionTimer` a random 0–0.25 s start, and `SupportTarget` now *adds* `DecisionInterval` to the timer instead of resetting to it. Resetting made all the players fall back into step.
- **Measured (in-editor PIE, uncapped, warmed up):**

  | | Match before | Match after | Practice |
  |---|---|---|---|
  | Average | about 50 fps (20 ms) | 63–65 fps (15.5 ms) | 77–83 fps (12.5 ms) |
  | Player/AI tick time | 19.6 ms (first seconds of the match) | 5.4 ms | 0.7 ms |
  | Worst frame | 75 ms | about 22 ms | about 15 ms |

- **Verified:** `Holder` compared with every player's `bHasBall` each frame in two AI matches (2,400 frames each): 0 mismatches. Dribble regression still lost=2. Goals scored at both ends. 0 runtime errors. **Not verified:** a packaged build, or a real controller.
- **What's left in a match:** animation 3.2 ms, HUD 3.1 ms (also in Practice), ticks 5.4 ms, GPU about 11 ms. Turning Lumen off took the GPU from about 11 to 8.7 ms, but it changes the look, so it was left on.
- **Rig:** `Dev/BP_PerfProbe` (`shortcut:` dev only, not in the level). Fill `Cmds` with console commands; each is measured for 3 s and logged as `PERFPROBE`. `bCheckHolder` runs the `Holder` check **and turns `bAutoPlay` on for every player**. Set `bThrottleCPUWhenNotForeground` false while measuring, then back to true.

### Ball physics overhaul, step 1: spin weight and skidding (2026-12-27, user brief)
- The full 12-phase brief arrived later the same day; see step 2 below for progress against it.
- **Checked and already right (left alone):** 0.43 kg, 11 cm radius, sphere collision with CCD, real gravity, quadratic air drag. A 2 m drop bounces back to 80 cm (FIFA's natural-grass range is roughly 60–100 cm), then 33, 13, 5 cm.
- **Fault 1, the ball resisted spinning about 67% too much.** Measured spin inertia was about 1.1·m·r²; a hollow ball is 0.67. `BallCollision` inertia scale 1.67 → **1.0** (now measures about 0.75). Too much inertia made every bounce steal extra forward speed.
- **Fault 2, a skidding ball was braked twice.** `ApplyRollingResistance` applied full rolling friction while the ball was still sliding. It now fades out with slip (none at 1 m/s of slip or more).
- **`RollingResistance` 450 → 355** only to cancel the effect of the lighter spin, so tuned rolling stays the same. `GroundRollDecel` and `BallRollDecel` are unchanged.
- **Measured before → after (`Dev/BP_BallLabDriver`):**

  | Test | Before | After |
  |---|---|---|
  | Roll at 3 m/s / 10 m/s | 2.0 m / 18.1 m | 2.0 m / 18.5 m |
  | 20 m/s long ball (35°), forward speed kept on first bounce | 39% | 51% |
  | Same ball, total distance | 43.4 m | 48.0 m |
  | 25 m/s low drive (8°), total distance | 38.8 m | 45.8 m |
  | 10 m/s chip (10°), total distance | 9.1 m | 12.2 m |

- **Placed balls keep their own copies of these values.** The editor tools can't change the inertia of a placed ball, so the one in `L_FootballPitch_1` was replaced with a fresh copy in the same place. **`L_FootballPitch` (the older map) still has an old ball** (450 / 1.67).
- **Checked:** dribble regression lost=2, AI matches with old and new settings back to back behaved the same, 0 runtime errors. **Not verified:** pad feel, pass-completion rate, receiving long balls (they now run on further after the bounce), post and player rebounds.
- **Found, not changed (these are feel decisions):**
  - ~~Slow rolling brakes too hard~~ (eased in step 2).
  - Curl has no upper limit tied to ball speed, unlike a real ball. It was made strong on request on 2026-12-23.
- **Rig:** `Dev/BP_BallLabDriver` (`shortcut:` dev only, not in the level). Needs `bSkipMenu` on and `bPractice` off. Logs `LAB <test> t x y z v vz w g` every frame for a drop, two rolls, a chip, a low drive and a long ball (about 40 s).

### Ball physics overhaul, step 2: rolling, settling, parries, tackles, debug view (2026-12-27)
- **Architecture kept:** the ball is a free physics body. Kicks and touches are single strikes (velocity + spin). The old per-frame pulls (`ApplyLeash`, `ApplyAssist`) exist but nothing calls them.
- **Rolling braking eased.** Four values belong together: `RollingResistance` **250** (was 355), `GroundRollDecel` **150** (was 205), `BallRollDecel` **183** (was 260), inertia scale 1.0. The last two are set on the component defaults, the `BP_FootballPlayer` templates and all 21 placed players. 150 was calculated so passes arrive at the same pace as before (within about 0.4 m/s at 30 m, closer at shorter range).
- **Ball no longer freezes in mid-air.** `CheckForStop` caught the ball at the top of a tiny bounce and left it hovering 6 mm up. It must now be slow for 0.05 s (`SlowTime`, updated in `UpdateGrounded`).
- **Keeper parries depend on the contact** (`BPC_Goalkeeper.AimParry` → `ParryVel`): the shot is reflected about the line from keeper to ball, with `ParryKeep` 0.35 as bounce. It always leaves away from goal. Before, a fixed formula ignored where the ball hit.
- **Tackles keep some of the ball's momentum:** `BPC_BallControl.SoftenBall` keeps 40% of the ball's velocity, then the loose poke or slide knock is added. Before, it was wiped out. Clean wins are unchanged.
- **Debug view:** press **Backspace / pad View** until the full AI labels show (`DebugLevel` 2). `BP_MatchHUD.DrawBallDebug` shows state, speed, up/down speed, acceleration, height, spin, sidespin, holder, last kicker and friction. A yellow arrow is the velocity and blue dots are the predicted flight. The ball's old `bShowDebug` no longer does anything. Not shown yet: distance to player, collision events, bounce value.
- **Measured (`Dev/BP_BallLabDriver`; its `MaxFPS` setting caps the frame rate):**

  | Test | Step 1 | Step 2 | Step 2 at 30 fps |
  |---|---|---|---|
  | Roll at 3 m/s | 2.0 m | 2.9 m | 2.9 m |
  | Roll at 10 m/s | 18.5 m | 24.2 m | 24.2 m |
  | 10 m/s chip | 12.2 m | 14.5 m | 14.4 m |
  | 25 m/s low drive | 45.8 m | 52.1 m | 51.8 m |
  | 20 m/s long ball | 48.0 m | 49.8 m | 49.8 m |

- **Contact tests (`Dev/BP_BallContactDriver`, new):** crossbar underside 19.8 m/s in → 8.4 m/s back and 10.7 m/s down. Post hits rebound sideways. Five 25 m/s shots parried at 4.5–8.7 m/s in five directions. The keeper stands in front of the "inside post" and "outside post" shots, so those two are not really tested.
- **Checked:** dribble regression lost=2, one AI match with no stuck balls, 0 runtime errors. **Not verified:** pad feel, the tackle and slide changes in isolation, real pass arrival speeds, save rate over many shots.
- **Progress against the brief:** phases 1 and 7 done apart from feel; 2, 3, 5, 6, 10 and 11 partly (much already existed); 4 (wet grass, artificial turf) not started; 9 (online) not started: nothing in the game is replicated yet, that is roadmap phase 6.
- **Next:** passing and shooting types against the brief, curl strength (the brief wants subtle, but it was made strong on request on 2026-12-23: ask), crosses, surfaces, a proper post test, player-body rebounds (a player is one 35 cm wide cylinder, so shins and torso behave the same).

### Passing and receiving overhaul, step 1: receivers run to the ball (2026-12-27, user brief)
- **What was wrong:** the receiver aimed for a spot 1 m towards the ball at walking pace. Through balls pulled the runner back level with himself, and ordinary passes went behind moving players. The heading system took over receivers of every ball in the air. `PassLaneRisk` ignored real opponents and nothing called it. Receivers turned their back on the ball in the last 0.2 s, so hard passes ran through them.
- **Receiver (`BPC_BallControl`):** `StartAutoReceive` notes where he is and how he is moving at the kick. Each frame `PlanReceive` finds the earliest point on the ball's path he can reach (`PlanPt`, `PlanT`), and `UpdatePassRun` runs him there to arrive just before the ball. `ReceiveAdj` is how far he may leave his own run. When the ball is coming at him and the meeting point is within 1 m, he faces the ball (`FaceBall`). Only the chosen receiver does this. Loose balls keep the old chase.
- **Passer's instructions (`BPC_Kicking.BriefReceiver`, called at the end of `HandOffPass`):** on a through ball he heads for the space, at a sprint only if already running that way. If marked, he comes further to meet it. If on the move, he takes the ball in his stride and doesn't wait for a header (`TakeDown`).
- **Heading (`BPC_Aerial`):** skipped for a `TakeDown` receiver unless an opponent is within 1 m and the ball is under 0.7 s away. `Evaluate` judges distance from where he will be in 0.3 s (`EvalPos`).
- **Choosing the target (`AssistPass`):** `PassLaneRisk` now counts real opponents, in the lane and near the target, and is added to each candidate's score. Zero for lofted, long and cross passes. The angle penalty at the edge of the cone is 6 (was 2). Ordinary passes lead a moving receiver.
- **Through balls (`ThroughAnchor`):** tries 5 angles (0, ±15, ±30°) and takes the safest.
- **Values** (defaults, template and 21 placed players): `ThroughLeadDist` 250 (was 450), `PassArriveNear` 9 (was 8), `PassArriveFar` 6 (was 4), `ThroughArriveSpeed` 7 (was 6). `K_Curl` 25 for lofted and long passes, 30 for crosses: the ball bows 0.3–0.7 m sideways over 26–41 m. Finesse shot stays at 500.
- **Debug view:** Backspace / pad View to `DebugLevel` 2. `BP_MatchHUD.DrawPassDebug` shows the target, distance, arrival time, whether he can reach it, and the choice score with the runner-up. White line = ball to meeting point, green line = receiver to meeting point. Not shown: offside, acceleration.
- **Test: 5 attackers v 3 defenders, 50 passes, 10 types** (`Dev/BP_PassReceiveDriver`, `shortcut:` dev only, not in the level, needs `bSkipMenu` true; speeds up time and sets `r.ScreenPercentage` 20 until the editor restarts). "Kept" = still in control 0.5 s later, or played it on.

  | | Before (44 passes) | After, run 1 (50) | After, run 2 (50) |
  |---|---|---|---|
  | Moves towards the meeting point | 37 | 49 | 48 |
  | Reaches the intended player | 31 | 42 | 44 |
  | Kept | 30 | 42 | 43 |
  | Fails to react | 1 | 0 | 0 |

  - "Before" lacks the 5 striker through balls and one lofted pass (rig fault, since fixed), and the lofted cases were later split into unmarked and contested, so the two columns are not a like-for-like percentage.
  - After, both runs: passes to feet or a moving player 30/30 kept, through ball to the striker 5/5, diagonal 3 and 4 of 5, winger 1 and 2 of 5, lofted unmarked 3 and 2 of 3, lofted contested 0 of 2 kept.
- **Still failing:** through balls to a winger with a defender in the lane (cut out after about 1.1 s; the passer is made to try it), and headers contested with a defender.
- **Checked:** target choice 6 of 6 and he keeps the ball, dribble regression lost=2, an AI match with 0 errors and no dead balls, 20.3 ms a frame against 19.6 before. **Not verified:** pad feel, crosses and goal kicks in isolation, one-touch combinations, low against high attributes.
- **Rig lesson:** `BP_PassAimTestDriver` sometimes picks a goalkeeper as the near team-mate, and he walks back towards his goal. If `atapnear` fails, check `bIsKeeper` first.
- **Next in this brief:** first-touch types, one-touch combinations, off-ball runs and offside timing, vision and weak foot. Online play is roadmap phase 6: nothing is replicated yet.

### Passes meet the runner in his stride (2026-12-30, user request)
**Rule for Y (through ball):** always ahead of the runner and towards the opponents' goal, weighted so he keeps his run. It is angled (up to 30°) only when an opponent blocks the straight lane.
- **Main cause of the stop-start feel:** every receiver was stopped dead when a pass was struck. `Possess` makes Unreal reset the player's movement. `BP_FootballPlayerController.SwitchTo` now saves both players' velocity and `KeepSpeed` puts it back. This affects every control switch.
- **Other causes:** the lead assumed a 12 m/s ball whatever its real speed; Y followed the runner's direction even away from goal; the receiver cut back to the first point he could reach; through balls missed out on the accuracy help other passes get.
- **Passer (`BPC_Kicking`):** `ThroughAnchor` calls `PlanRun` (which run he should make: within 60° of goal he keeps his line, otherwise he is turned towards goal) and `SolveMeet` (where and when ball and runner meet, using the real ball speed). Results: `MeetPt`, `MeetVel`, `MeetT`, `MeetSpeed`. Y power now decides how hard he runs: tap = his current pace (at least a jog), full = sprint. The ball arrives 3.5 m/s faster than he runs. `GroundArrive` = arrival speed of ordinary passes.
- **Receiver (`BPC_BallControl`):** on through balls, and on ground passes to an unmarked moving player, `BriefReceiver` sets `RunOn`. `RunOnPass` then keeps his line and 85–115% of his pace, and `PlanReceive` uses the closest approach of ball and runner. Everyone else still uses `RunToPlan`.
- **Choosing the team-mate:** being off the stick direction costs 20 at the edge of the cone (was 6), so a nearer man off to the side no longer steals a pass aimed at someone else. Through-ball error is halved again on top of `LockedPassErrorScale`.
- **No longer used:** `ThroughLeadDist`, `ThroughArriveSpeed`. `shortcut:` pitch limits 4900 x 3250 cm are fixed numbers in `SolveMeet`; use the real pitch size if pitches ever vary.
- **Verified in a hidden `-game` run on the saved files** (`SourceArt/Passing/through_test.py`, open `L_FootballPitch_1?Match?Drill=Pass`): 43 of 43 passes reached the runner (Y 26 of 26, was 23 of 26). Runners already heading for goal turned 0–14° and kept at least 85% of their speed. Before, all of them dropped to 0. Target choice 5 of 5. Demoing regression passed, 0 runtime errors.
- **With defenders (`BP_PassReceiveDriver`, 50 passes):** reached 46 in both runs (old version 47), kept 43 and 41 (old 42), so no better and no worse. Balls played ahead of a jogging man can lead him into a defender (`running_away` kept 4 and 3 of 5, was 5).
- **Not verified:** pad feel, a passer who is himself running, red-team through balls (the AI plays none).
- Patch (already applied, one-time): `SourceArt/Passing/through_patch.py`.

### Loose balls: automatic interception (2026-12-27, user brief)
**Rule:** a loose ball he can reach beats the stick, even with the stick held the other way, until he has it or the chance has gone.
- **What was wrong:** (1) with the stick held away he braked near any ball, so rolling ones got past; (2) he ran at a rough guess, often behind the ball; (3) after his own heavy touch he ignored the ball.
- **Where:** `BP_FootballPlayerController.ChaseLooseBall` only checks that play is live, then calls `BPC_BallControl.UpdateLooseRun` every tick. It steers through the existing auto-receive run (`AutoReceiveYaw`, `AutoReceiveSpeed`), so there is no second movement system and no force on the ball. Possession still comes only from a real touch.
- **How he decides:** `PlanReceive` with `PlanLoose` on finds the earliest point on the ball's path he can get to, allowing for reaction (`AttrPositioning`), turning (agility), acceleration and sprint speed. It covers bounces, and a ball up to 60 cm high counts.
- **Pull strength `LooseW` (0–1):** 1 within `LooseStrong` (900 cm), fading to 0 at `LooseOuter` (2000 cm). Both grow up to 1.6x for an incoming ball and shrink to 0.6x for one going away. 1 = stick fully overridden. With no stick held, any reachable ball inside the outer radius gets 1.
- **`LooseAssist`:** 2 = full (default), 1 = shorter radii and he leaves a still ball if you steer away, 0 = off. Change it on the `BallControl` component of `BP_FootballPlayer`; the controlled player uses that.
- **He does not chase:** while in possession, sliding or about to kick; a ball another player holds; one he can't reach; his own kick for 2.5 s while it is going away.
- **Speed:** `RunToPlan` is shared with pass receiving. He slows for the last 2 m, and steadies himself for a ball coming straight at him.
- **States (`LooseState`):** NORMAL, RECEIVING A PASS, BALL SEEN, BALL OUT OF REACH, PULLED TOWARDS BALL, GOING FOR THE BALL, MEETING THE BALL, MY OWN KICK, LEFT ALONE BY CHOICE.
- **Debug:** `DebugLevel` 2, `BP_MatchHUD.DrawLooseDebug`: state, pull, distance, time, radii, stick and running direction, override. Red arrow = stick, green = running, blue circle = strong radius, blue ball = meeting point.
- **Test (`Dev/BP_LooseBallDriver`, `shortcut:` dev only, not in the level, needs `bSkipMenu` true):** 25 cases, stick held away in most. Old code 21 of 24 (scored before `own_pass` was added), new code 23 of 25 at level 2. Across the path 2.8 s to 1.3 s, bouncing 2.7 to 1.4, rolling past 2.1 to 1.2, still ball beside a sprinter 2.7 to 1.0; own heavy touch never won before, now 2.4. Slower: turning at a sprint 2.5 before, 3.2 in most final runs. Level 1 19 of 25, level 0 4 of 25, as intended.
- **Still missed:** `behind_sprint` (15 m/s ball overtaking a sprinter) and `fast_loose` (20 m/s): he turns and may get a touch, but can't hold it.
- **Regressions:** 50-pass test 48 kept (43 and 44 before), target choice 6 of 6, dribble lost=2, AI match 0 errors and 20.4 ms a frame (20.3 before).
- **Not done:** no check for whether another player is better placed; no side-step or backpedal (movement and facing share one direction); no stamina or reactions attribute; AI players keep their own chase; nothing is replicated (phase 6).
- **Not verified:** pad feel, the drawn circles and arrows on screen, two humans, the touchline case from 2026-12-22 on the actual line.
- **Rig note:** `ThrowTarget` "Accessed None" errors come from the rig removing all team-mates before a throw-in.
