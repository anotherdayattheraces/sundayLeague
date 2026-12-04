# PROJECT_CONTEXT.md

This is the source of truth for the project. Read it at the start of every session and update it whenever something significant changes.

_Last updated: 2026-11-23_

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

**Phase 1: Foundations.** Not started in this repo.

| | Status |
|---|---|
| Clean UE 5.8 project (`.uproject`, `Config/`) | ❌ Not yet created in `A_1st_Punt` |
| Folder and naming structure | ❌ Proposed below, not yet applied |
| Pitch, markings, goals, environment | ❌ |
| Project documentation | ✅ This file and `CLAUDE.md` |
| Version control | ⚠️ Git repo exists (`main`), but Git LFS for binary assets isn't set up |

### Earlier prototype work (needs locating)
Earlier sessions built prototype Blueprints for Phase 2/3: `BP_Football` (physics ball), `BP_FootballPlayer` (momentum movement), `BPC_BallControl` (dribbling and first touch), `BPC_Kicking` (pass, through ball, long ball, shot), Enhanced Input actions and several test rigs, all under `/Game/Football/`.

**Update 2026-12-04:** these assets are in this repo's `Content/Football/` (the editor opens `A_1st_Punt.uproject`, and `.gitattributes` already has Git LFS rules). The 2026-11-23 "not found" note was wrong. The working level is `/Game/FootballPitch/Maps/L_FootballPitch_1`.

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
└── Content/            (only empty Collections/ and Developers/)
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
- **Test rig:** `/Game/Football/Dev/BP_DribbleTestDriver` (`shortcut:` dev only). To use it, drop it in the level and press Play. It teleports the player to x=−30 m, gives them the ball, and runs jog → sprint → hard stop → 180° turns → sprint reversal → 90° cut → zig-zag → sprint stop → a short pass → regain → a simulated tackle. It logs `DRIBTEST <phase> has= d= ... lost=` every 0.1 s. Expected result: `has=true` on every phase until `afterpass`, then `lost=2` at the end (pass + tackle).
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
- **`BPC_BallControl` EventGraph clutter:** there are two disconnected duplicate copies of the Tick chain (`SetTouchCooldown`, `SetReclaimLockout`, `IsValid`, `SenseBall`, `DrawDebugState`, `Branch`…) stacked on top of the live one at the same position. Only the chain wired to Event Tick runs (`SenseBall` node `K2Node_CallFunction_11`). The copies are safe to delete, but they haven't been deleted yet.
- **Multiplayer status:** nothing in ball control is replicated yet (`BP_Football` has `bReplicates=false`). Possession runs locally per player. Phase 6 needs ball physics, touches and possession to run on the server. `TouchRandomness` uses random numbers, so it must be server-only.
- **Known gaps:** `RequestTackle` only plays an animation; it never wins the ball. There are no other players to challenge yet.

---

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

- The broadcast camera is tuned by numbers only and hasn't been playtested with a controller yet (see §5).

---

## 8. Completed milestones

- 2026-11-23: Project documentation created (`CLAUDE.md`, `PROJECT_CONTEXT.md`).

---

## 9. Next tasks

1. Find the earlier prototype project and decide: migrate it or start fresh.
2. Create the UE 5.8 project in `A_1st_Punt` (`.uproject`, `Config/`).
3. Set up Git LFS for `*.uasset` / `*.umap` in `.gitattributes`.
4. Create the `Content/Football/` folder structure.
5. Build a properly scaled pitch (about 105 × 68 m) with markings and goals.
