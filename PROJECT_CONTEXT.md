# PROJECT_CONTEXT.md

This is the source of truth for the project. Read it at the start of every session and update it whenever something significant changes.

_Last updated: 2026-11-27_

---

## 0. Team and workflow

Two people build this together, each with their own Claude Code session, sharing one GitHub repo (`anotherdayattheraces/sundayLeague`, branch `main`). This file is how the two sessions stay in sync, so **update it at the end of every session** and push it.

**Every session:**
1. Close Unreal, then `git pull` to get the other person's work.
2. Open Unreal; load `Content/FootballPitch/Maps/L_FootballPitch` (see §7 for why it doesn't open by itself).
3. Work, File → Save All, then commit and push straight away.

**Rule: never edit the same asset at the same time.** `.uasset`/`.umap` files are binary, so Git can't merge them: if both people change the same Blueprint or level, one person's work is lost. Agree up front who owns which assets for the session. Shared settings in `Config/` count too.

**Graphify:** the project uses the graphify skill (`/graphify`) to build a knowledge graph in `graphify-out/` so sessions can query it instead of re-reading files, which saves tokens. `graphify-out/` is gitignored, so each person builds their own copy: run `/graphify` once after cloning, then `/graphify . --update` after pulling or after significant changes. Check `graphify-out/GRAPH_REPORT.md` before reading files. Limit: graphify reads text files (docs, `Config/*.ini`), not Blueprint `.uasset` files, so Blueprint logic still has to be inspected through unreal-mcp.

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
| Version control | ✅ GitHub repo with Git LFS for `.uasset`/`.umap`/models (see `.gitattributes`) |

### Prototype work (now in the repo)
Prototype Blueprints for Phase 2/3 are in the repo under `/Game/Football/`: `BP_Football` (physics ball), `BP_FootballPlayer` (momentum movement), `BP_FootballGameMode`, `BPC_BallControl` (dribbling and first touch), `BPC_Kicking` (pass, through ball, long ball, shot), Enhanced Input actions (`IA_*`, `IMC_Football`), and test drivers (`BP_*TestDriver`, `BP_BallTestRig`). The pitch is in `/Game/FootballPitch/` with levels `L_FootballPitch` and `L_FootballPitch_1`. (Confirmed on disk 2026-11-27; not yet re-tested in PIE.)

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

None in this repo yet. List each system here once it exists: what it does, where it lives, what it talks to.

---

## 6. Technical decisions

| Date | Decision | Why |
|---|---|---|
| 2026-11-23 | Build gameplay as Blueprints through the unreal-mcp editor connection | The user isn't a programmer; Blueprints can be inspected in the editor. Move hot paths to C++ later if performance needs it. |
| 2026-11-23 | Keep gameplay logic in reusable components (`BPC_*`) on the player, not one big character Blueprint | Lets AI players and future networked players reuse the same logic |
| 2026-11-23 | Design for server authority without building multiplayer yet | Avoids a rewrite in Phase 6 (philosophy point 9) |

---

## 7. Known bugs and limitations

- The project's start-up map is still the empty Open World template (`GameDefaultMap=/Engine/Maps/Templates/OpenWorld` in `Config/DefaultEngine.ini`, no `EditorStartupMap`), so pressing Play after opening the project shows none of the football work. **Fix (to do, one person only, then push):** Edit → Project Settings → Maps & Modes → set Editor Startup Map and Game Default Map to the pitch level. Also decide which of `L_FootballPitch` / `L_FootballPitch_1` is the real one and delete or rename the other.

---

## 8. Completed milestones

- 2026-11-23: Project documentation created (`CLAUDE.md`, `PROJECT_CONTEXT.md`).

---

## 9. Next tasks

1. Set the start-up / default map to the pitch level (§7).
2. Re-test the prototype Blueprints in PIE and update §2 and §5 with what actually works.
3. Bring §4 (folder structure) up to date with the real `Content/` layout.
