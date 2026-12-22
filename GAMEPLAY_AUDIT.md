# Gameplay audit: 2026-12-20

How the project measures up against the "realistic PES-style simulation" brief. The feel reference is Football Life 2027. It's a community-modded build of PES 2021, so it uses the same feel reference as `PROJECT_CONTEXT.md`. It's a reference for **feel only**: we take no names, assets, data or code from it, and every system is our own.

How this was checked: I read `PROJECT_CONTEXT.md` in full and cross-checked it against the live editor through unreal-mcp on 2026-12-20. The level is `L_FootballPitch_1`, and the function lists of `BP_FootballPlayer`, `BPC_BallControl`, `BPC_Kicking`, `BPC_PlayerAI` and `ABP_FootballPlayer` all match the docs. **Nothing was changed.**

---

## 1. What exists today

| Brief section | What we have | Where | State |
|---|---|---|---|
| 2. Movement and physicality | Custom speed/turn model: separate jog and sprint turn rates, turn slowdown, a sharp-turn "plant", speed-dependent grip so velocity lags the body, and attribute scaling (Acceleration, SprintSpeed, Agility, Balance, Strength). Shoulder duels, stumbles, contact slowdown | `BP_FootballPlayer`: `UpdateSpeed`, `UpdateDirection`, `UpdateTurnSlowdown`, `UpdateMomentumGrip`, `ApplyAttributes`, `PhysPower`, `DuelFactor`, `UpdateShoulder`, `ApplyContact` | Good prototype, measured with test rigs |
| 3. Ball physics | A genuinely free rigid body: real mass and inertia, quadratic drag, rolling resistance, Magnus curl, CCD, physical materials for grass, posts and net. Kicks only set velocity and spin | `BP_Football`, `Physics/PM_*` | **Strongest system.** Mostly done |
| 4. First touch | Quality depends on pass speed, ball-control and balance attributes, and pressure (dribble touches). Directional touch follows the stick. The control-zone "magnet" weakens on a poor touch, so heavy touches can run away. Trap for high balls | `BPC_BallControl`: `TryReceive`, `FirstTouch`, `Trap`, `ApplyLeash`, `UpdatePressure` | Partial (see §2) |
| 5. Passing | Ground, through, lofted, lofted through, driven, one-two, one-touch, power-picks-receiver, locked-target passes. Error from pressure, off-balance, weak foot and moving | `BPC_Kicking`: `AssistPass`, `PrepPassAccuracy`, `SituationError` | Good. Meets most of the brief |
| 6. Shooting | Power shot (lifts on a long hold), finesse with real Magnus curl, stick picks the side of the goal, error from pressure, foot and body angle | `BPC_Kicking` | Partial: no volleys, headers or first-time variants |
| 7. Animation | **Procedural only.** `ABP_FootballPlayer` bends bones by numbers (`A_Thigh`, `A_Knee`...) for kicks and touches over the stock Mannequin walk/jog blend space. No football clips | `Player/Animation/ABP_FootballPlayer`, `BS_Football_Locomotion` | **Biggest gap.** Can't meet the brief as it stands |
| 8. Team AI | 4-4-2 with permanent roles, possession phases, high press, PRESS/COVER/TRACK/RECOVER, overlaps, striker runs in behind, marking, pass choice with lane checks, shooting, loose-ball chase, keepers as real players | `BPC_PlayerAI`, `BPC_Goalkeeper`, `BP_FootballGameMode` | Good prototype: full AI-vs-AI matches with no stalls |

The project is **not** starting from zero. Most of what the brief asks for exists as a tested prototype.

---

## 2. What needs improving (keep the system, tune or extend it)

1. **Momentum disappears when you have the ball.** `UpdateMomentumGrip` forces full grip and 8000 acceleration with the ball, because lower values broke the dribble test. So a sprinting dribbler can still change direction more sharply than the brief wants ("a player at full speed should need time and space"). Fix: let the *dribble touch* carry the ball through the turn rather than exempting the player from momentum. Re-run `BP_DribbleTestDriver` after.
2. **First touch ignores several factors the brief lists:**

   | Factor | Used? |
   |---|---|
   | Pass speed | ✅ |
   | Ball control and balance attributes | ✅ |
   | Stick direction | ✅ |
   | Body orientation vs the incoming ball | ❌ |
   | Preferred and weak foot | ❌ |
   | Receiver's own speed | ❌ |
   | Pressure at the moment of reception (pressure is only used for dribble touches) | ❌ |
   | Space | ❌ |

   The touch *types* (cushion, forward-running, sideways, heavy, protective) are implied by the numbers, not chosen deliberately. Add a small "pick touch type" step before `FirstTouch`.
3. **Shot variety:** add first-time shot handling (the one-touch path exists for passes) and treat ball height on contact as a factor. Volleys and headers are in §4.
4. **AI pass completion is only 45–50%,** and blue rarely reaches the final third. Passes aren't timed to runs, and there are no underlaps. Tune `ChoosePass` and `LaneOK` before adding new behaviours.
5. **Physical contact is automatic and rare.** AI never shoulders or slides on purpose, and there are no fouls.
6. **Ground-pass spin shortcut** (`KickBall` gives full rolling spin) makes post and player rebounds float. This is already flagged in the docs.

## 3. What needs replacing

1. **The procedural animation layer**, as the *main* animation source. Bending bones by numbers will never give believable foot planting, acceleration poses, turns or contact reactions, and the brief explicitly rules out faking it with montages. It needs a real football animation set. Keep `ABP_FootballPlayer`'s event plumbing (`CheckKickEvent`, `CheckTouchEvent`, the contact-timing sync `TouchContactDelay`): real clips can plug into it.
2. **Tuning copied onto every placed player.** Attributes and `K_*` kick tables are set by hand on 19–21 instances. The docs already record two bugs from this: a teammate kept old values, and new variables start at 0. Replace it with one data asset per player (attributes) and one shared table (kick types). This isn't glamorous, but every later feature depends on it.

Nothing else needs replacing. Ball physics, passing, possession rules and the AI structure should be kept.

## 4. What needs creating from scratch

- **A football animation set and locomotion** (start, stop, pivot or plant turns, sprint, strafe, backpedal, kicks, traps, tackles, shield, stumble, get-up). **This is your decision:** see the question at the end.
- **Aerial contact:** headers and volleys. It needs contact-point and ball-height logic in `BPC_Kicking`, plus animation.
- **Contact reactions and balance:** a stumble or knock-down state driven by `PhysPower` and `DuelFactor`. Today it's only a speed cap.
- **Fouls and offside** (runs in behind currently stop at the last defender + 2 m as a stand-in).
- **A team manager:** one place that scans players and ball for the whole team. Today each AI calls `GetAllActorsOfClass` every 0.25 s. It's cheap now, but shared team awareness (offside line, marking hand-offs) has nowhere to live.
- **Surface variation** (wet/dry pitch). The brief says "if supported". Skip it until later.

## 5. Duplication and conflicts found

| Issue | Where | Risk |
|---|---|---|
| Turning is shaped in **four** places: turn rate, `UpdateTurnSlowdown`, the sharp-turn plant, `UpdateMomentumGrip` | `BP_FootballPlayer` | Tuning one fights the others. Document which does what, or merge into one turn step |
| Two orphaned duplicate Tick chains | `BPC_BallControl` | Clutter. Could double-run if reconnected |
| Three duplicate `UpdateTeamPhase → ComputeTacticalTarget` chains | `BPC_PlayerAI.SupportTarget` | Clutter. Wasted work |
| `ExecuteKick` is about 100 nodes | `BPC_Kicking` | Hard for you to maintain. Split before adding volleys or headers |
| Unused `BP_Goalkeeper`, spring-arm camera, `IA_Look`/`IA_CameraZoom`, `L_FootballPitch` | various | Clutter |
| 6 test drivers in `Player/`, `BP_BallTestRig` in `Blueprints/` | should be `Dev/` | Breaks the "prototypes live in Dev/" rule |
| `RandomFloat` in tackles and duels | `BP_FootballPlayer` | Fine now. Must run server-side in Phase 6 |

## 6. Dependencies (what must come before what)

```
Data-driven attributes + kick table ──► everything attribute-based (movement, first touch, passing, shooting, AI)
Animation set chosen ──► locomotion blending ──► foot planting / turn anims ──► contact + stumble anims
                     └──► headers, volleys (need contact poses)
Split ExecuteKick ──► new shot types (first-time, volley, header)
First-touch rework ──► needs BPC_BallControl + attributes; AI benefits automatically (shared component)
With-ball momentum ──► needs dribble touch changes; re-verify with BP_DribbleTestDriver
Team manager ──► offside, marking hand-offs, timed runs
Gamepad playtest (you) ──► all "feel" tuning. Nothing has been played on a pad yet.
```

## 7. Recommended order

This fits the 7-phase roadmap: everything below is Phase 2/3 polish on systems that already exist, plus one Phase 5 item (animation).

1. **Clean-up + data-driven attributes and kick table.** Low risk, protects everything after it.
2. **Your first gamepad playtest** (about 15 min). Every number so far comes from scripted bots. Feel can't be verified without you.
3. **With-ball momentum** (§2.1).
4. **First-touch rework** (§2.2).
5. **Animation set + locomotion** (once you've chosen assets).
6. Split `ExecuteKick` → first-time shots → volleys and headers.
7. AI passing quality → team manager → offside and fouls.
