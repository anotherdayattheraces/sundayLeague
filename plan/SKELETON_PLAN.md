# Skeleton game plan

_Drafted 2026-11-27. Status: **§1 decisions accepted (defaults) 2026-11-27; Dev A / Dev B not yet assigned to a person.**_

The full task list is `The Sunday League Project Plan - development_roadmap.csv` (T001–T141). This file covers just one thing: getting a **walking skeleton** of the game. That means every core system exists in its simplest form and is wired up end to end, so you can play a whole match from kick-off to result. After that, any system can be improved without rebuilding the others.

---

## 1. Decisions (accepted 2026-11-27)

| # | Decision | Chosen |
|---|---|---|
| D1 | Online Pro Clubs first (the spreadsheet) or PES-style offline first (`PROJECT_CONTEXT.md`)? | **Build an offline match, but run it as a networked game from day one.** It suits both directions, and the online part costs little now but a lot to add later. |
| D2 | Match format and length (T002) | 5v5, two 3-minute halves (it's a skeleton) |
| D3 | What does a human control? | One player each; AI plays everyone else. No player switching yet. |
| D4 | Who owns which area (T006) | Dev A: player, ball and kicking. Dev B: match rules, AI, HUD. |
| D5 | Blueprints or C++? | The skeleton stays in Blueprints. Do a time-boxed C++ trial for the ball after the skeleton works (see §5). |

---

## 2. What needs implementing (the MVP breakdown)

What the MVP needs, by system. ✅ = in the skeleton, ⏭ = later.

**Match framework**
- ✅ Game mode, match state (pre-match → kick-off → in play → goal → half-time → full time), score, clock
- ✅ Teams, spawning players in formation
- ✅ Kick-off restart after a goal
- ⏭ Throw-ins, corners, goal kicks, free kicks (T055)
- ⏭ Fouls, cards, advantage (T050), offside (T056), substitutions (T058)

**Ball**
- ✅ Ball actor; one clear ball state (free / controlled / in flight / out of play); who touched it last
- ✅ **One** entry point for all kicks (`ApplyKick`), run on the server
- ⏭ Spin, swerve, detailed bounce tuning (T022), body-part contact responses (T030)

**Player**
- ✅ Movement with acceleration, sprint and turning
- ✅ Possession, basic dribble, first touch
- ✅ Ground pass, shot, one simple tackle (poke the ball loose)
- ⏭ Lofted and through passes, shot types, shielding, slide tackles, headers, volleys, stamina, attributes

**AI and goalkeeper**
- ✅ Role and formation data; AI holds its position, the nearest player chases the ball, simple pass/shoot choices
- ✅ Goalkeeper: tracks the ball along the line, catches a shot if it's within reach, kicks it out
- ⏭ Support runs, pressing, team shape, keeper dives, difficulty levels

**Camera, animation, audio**
- ✅ One broadcast-style camera, the locomotion animations already there
- ⏭ Action animations synced to ball contact (T061–T063), IK, reactions, audio

**UI**
- ✅ HUD (score and clock), full-time results text, debug overlay (speed, ball state, owner)
- ⏭ Menus, lobby, settings, team selection

**Online**
- ✅ Every match runs as client + server in PIE. The server decides ball state, goals and the score.
- ⏭ Dedicated server, lobby, Steam/EOS, prediction tuning, anti-cheat (T079–T090)

**Not in the MVP and not in this plan:** clubs, profiles, progression, customisation, art polish, backend, legal, release (Phases 5–8 in the spreadsheet).

---

## 3. Build steps

Each step is small enough for one or two sessions, ends with a test you can run in PIE, and gets committed before the next one starts. "Owner" follows D4.

### Step 0: Housekeeping (both, 1 session)
- Answer §1. Commit `plan/`.
- Choose the real pitch level, delete or rename the other, and set it as the start-up map (`PROJECT_CONTEXT.md` §7).
- **Test:** both of you pull, open the project, press Play and land on the pitch.

### Step 1: Check the prototype (Dev A, 1 session)
- Test each existing Blueprint in PIE: `BP_Football`, `BP_FootballPlayer`, `BPC_BallControl`, `BPC_Kicking` and the test drivers. Write down what works, what's broken, and keep or rework for each.
- Move test drivers and rigs into `Content/Football/Dev/`.
- **Test:** `PROJECT_CONTEXT.md` §5 lists each system with its actual status.

### Step 2: Match framework (Dev B, 1–2 sessions)
- `BP_FootballGameMode` (server only): spawns players, starts the match.
- `BP_MatchGameState` (shared with everyone): score, clock, match phase (an enum: `PreMatch, KickOff, InPlay, GoalScored, HalfTime, FullTime`).
- `BP_FootballPlayerState`: which team a player is on.
- From now on, test with **Play → Net Mode: Play As Listen Server, 2 players**.
- **Test:** both PIE windows show the same clock counting down and the phase changing at full time.

### Step 3: Ball authority (Dev A, 1–2 sessions)
- `BP_Football` replicates and is owned by the server. Add `BallState` (enum), `LastTouchedBy`, `PossessingPlayer`.
- Every kick, pass, shot and tackle calls one server function: `ApplyKick(Direction, Power, KickType, Kicker)`.
- Keep the physics ball for now, with a comment: `shortcut: physics ball isn't deterministic across clients, replace with custom ball movement before Milestone D`.
- **Test:** in the two-player PIE, either player kicks the ball and both windows see the same ball and the same owner.

### Step 4: Player actions over the network (Dev A, 1–2 sessions)
- Input sends a request to the server, which checks it and calls `ApplyKick`. Keep the logic in `BPC_BallControl` / `BPC_Kicking`, so AI can use exactly the same components.
- Movement uses the Character Movement Component, which replicates built-in. Momentum feel comes from its settings first; only add custom logic if the settings can't get there.
- **Test:** the client player can dribble, pass and shoot, and the server window agrees.

### Step 5: Goals and the field boundary (Dev B, 1 session)
- A goal trigger volume per goal, which counts a goal only once the whole ball has crossed the line. Add a pitch-bounds volume.
- On a goal: the score goes up, the phase changes to `GoalScored`, and after 3 s there's a kick-off reset.
- Out of play: `shortcut: ball out of play just resets to the centre, replace with throw-ins/corners/goal kicks (T055/T057)`.
- **Test:** shoot into each goal; the score goes up for the right team in both windows, followed by a kick-off.

### Step 6: Full match loop and HUD (Dev B, 1 session)
- Kick-off → two halves → full time → results text. HUD widget showing score and clock.
- Debug overlay (toggle with a key): player speed, ball state, ball owner, net role.
- **Test:** play a full 6-minute match on your own; it ends once with the correct score.

### Step 7: Teams and AI skeleton (Dev B, 2–3 sessions)
- A Data Table of formations: role plus a home position, as a fraction of the pitch.
- `BP_FootballAIController` with three behaviours: go to home position, chase the ball if this is the nearest player, and when holding the ball shoot if in range, otherwise pass to the most open teammate.
- AI players use the **same** `BP_FootballPlayer` and components as humans.
- Goalkeeper: stays on the goal line following the ball sideways, catches shots within reach, then kicks it upfield.
- Start with 2v2, then go to 5v5.
- **Test:** a 5v5 match with one human per side reaches full time; AI scores sometimes and doesn't all bunch on the ball.

### Step 8: Two humans, simulated lag (both, 1 session)
- Two players on opposite teams, with network emulation (`Editor Preferences → Level Editor → Play → Network Emulation`, around 100 ms).
- Write down everything that feels wrong. This is the input for the ball C++ trial.
- **Test:** a full match finishes with the same score on both screens.

**Skeleton done = roughly Milestone B from the spreadsheet, but networked.** At two people part-time that's about 12–18 sessions.

---

## 4. Rules that leave room to iterate

1. **One way into each system.** All kicks go through `ApplyKick`, match changes through the game state, and possession through the ball. You can rewrite what happens inside them later without breaking anything that calls them.
2. **Tuning values live in Data Assets** (speeds, kick power, AI ranges), not hard-coded into Blueprint graphs. You tune the game by editing data, not graphs.
3. **States are enums with clear rules about which state can follow which.** No piles of true/false flags.
4. **Humans and AI share the same pawn and components.** An AI controller and a player controller just give the same commands.
5. **The server owns the outcome.** Clients ask; the server decides goals, possession and score. This is what keeps online play possible.
6. **Every shortcut gets a `shortcut:` comment** saying the limit and when to fix it. Test rigs live in `Dev/`.
7. **Each step ends with a commit and an update to `PROJECT_CONTEXT.md`.**

---

## 5. After the skeleton (order to iterate)

1. **Ball C++ trial (T022/T139):** custom ball movement that behaves the same on every machine, behind the same `ApplyKick` entry point. Biggest technical risk, so it goes first.
2. Kick feel: passing and shooting quality, first touch (T025, T032–T042).
3. Restarts and out of play (T055, T057).
4. Defending depth: jockeying, interceptions, tackles (T045–T049).
5. Action animations synced to contact (T061–T063).
6. AI support runs and team shape (T071–T074).
7. Then Milestone C (vertical slice) and D (online proof) from the spreadsheet.

---

## 6. Risks

- **Physics ball online:** won't stay in sync between clients. Accepted for the skeleton; first thing to fix afterwards.
- **Blueprint merge conflicts:** two people, binary files. The D4 split plus "never the same asset at once" avoids it.
- **Momentum movement over the network:** custom movement logic in Blueprints isn't predicted by the engine, so it will feel laggy online. Get as far as possible with Character Movement settings first.
- **Scope creep:** anything not marked ✅ in §2 waits until the skeleton is done.
