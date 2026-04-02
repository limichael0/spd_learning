# Shattered Pixel Dungeon RL Project Spec

## Status

### Completed

- Locked phase-1 objective: reach floor 6.
- Chosen phase-1 hero: `Warrior`.
- Chosen determinism scope: fixed map generation only.
- Chosen initial observation strategy: local player-centered grid, initially around `10 x 10`.
- Chosen initial action strategy: 8-direction movement, context-sensitive `action`, and `wait`.
- Chosen training stack split: SPD instrumentation in the forked game repo, Python training in `spd_learning`.
- Chosen initial visualization strategy: logs plus notebook plots.
- Created a GitHub fork for the instrumented SPD work.
- Set up a combined local workspace/project containing the forked SPD repo and `spd_learning`.
- Verified the forked repo remotes:
  - `origin` -> personal fork
  - `upstream` -> original SPD repo
- Inspected the original SPD code path for:
  - seed initialization
  - Warrior run startup
  - the hero-ready / actor-processing boundary
  - action dispatch through `Hero.handle(...)`
- Added a first engine-side RL bridge in the forked SPD repo:
  - captures a minimal structured observation snapshot at player decision points
  - exposes programmatic cell-targeted action submission through the same path as UI cell selection
  - hooks the `GameScene.ready()` boundary so the bridge is notified when the hero is ready again
- Added temporary runtime logging to the RL bridge so ready-state snapshots and injected actions are visible during manual testing.
- Added a temporary desktop debug bootstrap path that can autostart a seeded Warrior run and mute music for RL iteration.
- Added a temporary desktop debug bootstrap path that opens in windowed mode.
- Verified locally that the forked SPD repo compiles.
- Verified locally that the RL bridge fires in a live SPD session.
- Verified locally that the desktop debug bootstrap launches directly into a seeded Warrior run.
- Added a first structured event log format using `RL_EVENT ...` lines with:
  - episode start records
  - ready-state records
  - action submission records
  - action rejection records
- Added the first Python-side RL event parsing and analysis scripts in `spd_learning/scripts`.

### In Progress

- Validate and iterate on the first RL bridge design.
- Decide what the next interface layer should be:
  - structured in-game logging only
  - process-based command bridge for Python
- Decide how much of the first replay/visualization path should live in Java versus Python notebooks.
- Decide where and how to capture/export the `RL_EVENT` log stream from live runs so the Python scripts can consume it smoothly.

### Next

- Expose richer observation dumps in a machine-consumable format beyond summary log lines.
- Implement a minimal `reset` / `step`-style debug interface around the bridge.
- Create the first Python wrapper stub in `spd_learning`.
- Add the first notebook-based parser/visualizer for `RL_EVENT` logs, or evolve the new CLI into that role.

## Project Goal

Build a reinforcement learning setup around Shattered Pixel Dungeon (SPD) and train an agent that can reliably complete an early-game objective. The initial target is to reach floor 6 under a deterministic setup so iteration is fast and debugging is tractable.

## Why This Project

SPD is a turn-based, partially observable, randomly generated game with meaningful tactical decisions. That makes it a good RL environment, but the full game is too large and noisy to attack directly. The project should therefore begin with a narrow, instrumented, deterministic slice of the game.

## Phase 1 Objective

Use a fixed seed and a constrained setup to make the environment reproducible.

Initial success target:

- Train or build an agent that can consistently reach floor 6 under the fixed-seed setup.

## Recommended Technical Direction

Primary recommendation:

- Modify the SPD source directly and expose a programmatic environment API.

Why:

- UI automation is brittle and slow.
- Direct code integration gives access to exact state, turn boundaries, rewards, and deterministic control.
- RL work will be much easier if we can reset the game, step one action at a time, and read structured state directly from the engine.

## Non-Goals for the First Phase

- Solving the full game.
- Generalizing across many seeds immediately.
- Handling the full action space from day one.
- Building a polished training platform before we have a minimal `reset` and `step` loop.

## Core Milestones

### 1. Environment Access

- Get SPD running from source.
- Identify where game initialization, RNG seeding, floor generation, and turn progression live.
- Confirm we can launch a deterministic run from a chosen seed.

### 2. Programmatic Control

- Build a minimal environment wrapper with the following operations:
  - `reset(seed)`
  - `get_observation()`
  - `step(action)`
  - `is_terminal()`
- Define what counts as one environment step. The cleanest default is one player action followed by all resulting game resolution until the next player decision point.

### 3. Minimal Observation and Action Space

- Start with a restricted observation space and action space that are sufficient for a first milestone.
- Avoid inventory and item complexity unless it is required for basic progress.

### 4. Baselines

- Implement two non-RL baselines:
  - a random policy for minimal environment sanity checks
  - a simple scripted or heuristic policy for a real benchmark
- Use the random policy to verify stepping, termination, and logging.
- Use the heuristic policy to validate that the observation space, action mapping, and reward function are good enough to support progress.

### 5. RL Experiment

- Train a first agent on the deterministic setup.
- Measure whether it can reliably achieve the initial success target.

### 6. Expansion

After the deterministic fixed-seed version works, expand to:

- multiple seeds
- broader action space
- less privileged observations
- harder progression targets

## Working Assumptions

- We will work from a GitHub fork of SPD and modify that fork for instrumentation.
- We want direct game-engine integration rather than UI automation.
- We should begin with the smallest slice that supports repeatable experiments.
- A fixed seed is for debugging and iteration, not the final definition of success.

## Decisions to Make

These need explicit answers before implementation gets too far.

### 1. Success Condition

Locked for phase 1:

- Success means reaching floor 6.

### 2. Character Setup

Locked for phase 1:

- Use the `Warrior`.
- Starting class and default loadout should be fixed.

### 3. Determinism Scope

Locked for phase 1:

- Only map generation needs to be fixed.
- Other randomness such as combat rolls and drops does not need to be forced fully deterministic at this stage.

Implication:

- Early experiments will be easier to set up, but evaluation noise will be higher.
- Once the environment loop works, we may still want an optional fully deterministic debug mode.

### 4. Observation Space

Locked initial observation strategy:

- Use a local player-centered visible grid plus a small amount of structured agent state.

Suggested contents:

- local visible map around the player as a grid
- tile types for visible cells
- visible enemies and their basic attributes if available
- visible items on the ground
- player position
- player HP and max HP
- hunger or other survival-critical status if relevant
- floor number
- stairs location if discovered
- equipped weapon and armor in a compact encoded form

Why this is the best starting point:

- It is closer to the information a human player actually has.
- It is more tractable than using the full visible floor immediately.
- It avoids overfitting immediately to deep privileged engine state.
- It is still structured enough to be practical for a first RL pipeline.

Practical adjustment:

- For the very first environment bring-up, it is fine to expose a more privileged debug observation temporarily.
- Once `reset` and `step` are stable, switch to the player-visible observation definition above.

### 5. Action Space

Locked initial action space:

- 8-direction movement
- action
- wait

Locked phase-1 interaction model:

- `action` should be context-sensitive where practical.

Interpretation note:

- The meaning of `action` needs to be mapped onto SPD's command system.
- In phase 1, `action` may need to cover context-sensitive interactions such as attacking, picking up, opening, or descending stairs depending on the adjacent tile or target model.

Inventory plan:

- Inventory management should not be modeled as raw menu navigation in phase 1.
- Instead, expose a small abstracted action set for high-value inventory decisions once basic stepping works.
- Candidate inventory actions:
  - `pickup_item`
  - `use_healing_potion`
  - `equip_best_weapon`
  - `equip_best_armor`

Rationale:

- Reaching floor 6 likely requires some inventory interaction.
- A compact abstracted action set is much more learnable than forcing the agent through the full UI command structure.
- We can expand the inventory interface later if phase-1 evaluation shows the abstraction is too restrictive.

### 6. Reward Function

Recommended phase-1 reward function:

- large positive reward for reaching floor 6
- moderate positive reward for descending to a new floor
- small negative step penalty
- moderate negative reward for death

Optional shaping only if needed:

- small positive reward for first-time exploration of new tiles
- small negative reward for unnecessary waiting or no-op behavior

Avoid in phase 1 unless experiments require it:

- dense reward for enemy kills
- direct reward for damage dealt
- direct penalty for damage taken on every step

Why:

- The agent should be optimized primarily for progression, not farming combat or gaming local rewards.
- Minimal shaping lowers the chance of reward hacking and makes debugging easier.

Initial concrete proposal:

- `+1.0` for descending a floor
- `+5.0` for reaching floor 6
- `-1.0` for death
- `-0.01` per step

This should be treated as a starting point, not a final tuning.

### 7. First Deliverable

Recommended first implementation milestone:

- Build a deterministic map-seeded environment loop that can:
  - start a Warrior run on demand
  - reset to a chosen map seed
  - emit a structured observation
  - accept one action from the initial action set
  - advance until the next player decision point
  - report terminal state and current floor

Why this is the right milestone:

- It proves the game can be controlled programmatically.
- It forces us to identify the true decision boundary in the engine.
- It creates the minimum viable interface needed for both heuristic baselines and Python-side RL.
- It de-risks the project before we spend time on training code.

### 8. Training Stack

Locked for phase 1:

- Training code will be written in Python.
- RL and training code should live in `spd_learning`.
- Game instrumentation changes should stay isolated inside the forked SPD project.

Recommended integration path:

- Start with a minimal local process bridge that exchanges structured observations and actions, likely as JSON.
- If the interface needs to stay resident or become higher-throughput, upgrade it to a socket or RPC bridge later.

Why:

- A minimal process bridge is the fastest way to get the first `reset` and `step` loop working.
- It avoids overcommitting to infrastructure before the environment boundary is proven.

## Phase-1 Design Snapshot

This is the current recommended phase-1 shape based on the decisions so far.

Environment:

- SPD lives in a GitHub fork that we instrument directly.
- The environment starts a `Warrior` run.
- Map generation uses a fixed seed.
- The episode objective is to reach floor 6.

Observation:

- A local player-centered visible grid.
- Compact scalar state for survival-critical and progress-critical information.
- Temporary debug-only privileged observations are acceptable during environment bring-up.

Suggested initial grid schema:

- observation window centered on the player, initially around `10 x 10`
- one tile encoding channel
- one visibility or explored-state channel if needed
- one enemy presence or type channel
- one item presence or type channel
- scalar features appended separately rather than baked into the grid

Suggested scalar features:

- current HP
- max HP
- floor number
- hunger or starvation-relevant status if applicable
- whether stairs are currently visible
- relative stairs position if visible
- coarse equipment indicators

Actions:

- 8-direction movement
- `action`
- `wait`
- followed later by a small abstracted inventory action set

Suggested initial action schema:

- `move_n`
- `move_ne`
- `move_e`
- `move_se`
- `move_s`
- `move_sw`
- `move_w`
- `move_nw`
- `action`
- `wait`

Suggested later inventory schema:

- `pickup_item`
- `use_healing_potion`
- `equip_best_weapon`
- `equip_best_armor`

Training split:

- SPD instrumentation and environment hooks in the forked game project
- Python training, logging, evaluation, and visualization in `spd_learning`

Bridge:

- Start with a minimal local process/JSON interface.
- Upgrade later only if required.

Suggested message shape:

- Python sends `reset` with seed and configuration
- SPD returns initial observation and metadata
- Python sends `step` with one action token
- SPD returns observation, reward, done, and info

## Suggested Execution Order

1. Confirm the exact success condition.
2. Create or choose the forked GitHub copy of SPD that will hold instrumentation changes.
3. Inspect the SPD codebase to find map seed control, turn loop, and action handling.
4. Build a map-seeded reset and step interface.
5. Implement the initial local-grid observation space and context-sensitive action mapping.
6. Add minimal episode logging and replay capture.
7. Add a simple heuristic baseline.
8. Add Python-side environment integration in `spd_learning`.
9. Run the first RL training loop on the floor-6 task.

## Concrete Baseline Proposal

### Random Baseline

Purpose:

- verify that the environment can be reset, stepped, terminated, and logged without training infrastructure

Behavior:

- uniformly sample from the currently legal action set
- optionally mask obviously impossible inventory actions once those exist

Success criterion:

- episodes run to completion without interface errors
- logs and replay artifacts are generated correctly

### Heuristic Baseline

Purpose:

- establish a benchmark that is stronger than random and exposes design flaws before RL training

Initial policy sketch:

- if low HP and a healing action is available, heal
- if an adjacent enemy is present, prefer combat-relevant `action`
- otherwise prefer moving toward unexplored visible tiles
- if no local exploration target exists and stairs are known, move toward stairs
- if standing on stairs and descent is possible, use `action`
- avoid repeated waiting except as an explicit fallback

Why this baseline matters:

- If this policy cannot make progress, the environment abstraction is probably missing critical information or actions.
- If RL cannot eventually outperform it, the training setup is suspect.

## Concrete Observation Proposal

This is the recommended first observation contract for the Python side.

Grid observation:

- centered on the player
- approximately `10 x 10`
- cropped from the currently visible local area
- padded consistently near edges

Per-cell information:

- terrain or tile type
- currently visible or not visible
- enemy category or presence
- item category or presence
- special marker channels if needed for stairs, doors, or hazards

Scalar observation:

- HP
- max HP
- floor number
- turn count
- hunger or starvation-relevant status if needed
- stairs visible flag
- stairs relative coordinates if visible
- current weapon tier or category
- current armor tier or category

Debug extension allowed during bring-up:

- add extra internal fields temporarily if needed to validate step boundaries or map extraction
- remove or disable them before serious RL comparisons

## Concrete Action Proposal

Phase-1 action set:

- 8 directional move actions
- one context-sensitive `action`
- one `wait`

Context-sensitive `action` priority recommendation:

1. descend stairs if the player is on a stair tile and descent is legal
2. attack if the chosen interaction context targets an adjacent enemy
3. pick up if the player is standing on an item and pickup is legal
4. open or interact if the target tile has an interactable object

Implementation note:

- The engine integration should make the resolution rule explicit and testable.
- If a single `action` token becomes too ambiguous, split it later into a small number of explicit commands.

## First Implementation Task List

This is the recommended first execution plan once repo setup is ready.

1. Fork SPD on GitHub and clone it locally.
2. Confirm the game builds and runs from source.
3. Identify where the Warrior start, map seed handling, and player turn loop are implemented.
4. Add a way to launch a run with a chosen map seed.
5. Add code to extract a debug observation at player decision time.
6. Add code to inject one external action and advance until the next player decision point.
7. Define and serialize the phase-1 observation payload as JSON.
8. Create a minimal Python wrapper in `spd_learning` for `reset` and `step`.
9. Run one manual episode from Python with logged transitions.
10. Implement the random baseline.
11. Implement the heuristic baseline.
12. Add notebook-based plots and replay log inspection.

## Phase-1 Exit Criteria

Phase 1 should be considered successful when all of the following are true:

- Python can start and control SPD episodes through a stable `reset` and `step` interface.
- The environment returns the agreed observation and reward payloads.
- Episode logs and replay-friendly traces are saved.
- Random and heuristic baselines both run end to end.
- At least one RL training loop can be launched against the environment.
- Success is measured as reaching floor 6.

## Logging and Visualization

This should be part of the project from the start, not an afterthought.

Goals:

- inspect what the agent is doing during training
- compare good and bad runs
- visualize whether learning is improving over time

Recommended logging for each episode:

- run identifier
- map seed
- episode length
- floor reached
- terminal outcome
- total reward
- key event counts if available

Recommended trajectory logging:

- sequence of observations and actions
- selected rendered snapshots of the local grid
- optional event log for combat, pickups, and floor transitions

Recommended Python-side visualization:

- reward over time
- floor reached over time
- survival length over time
- sampled replays for selected episodes

Nice early milestone:

- Save a replay-friendly log format that can later drive a simple viewer or notebook visualization.

Current implemented logging:

- A first structured line format exists in the game log:
  - `RL_EVENT type=episode_start ...`
  - `RL_EVENT type=ready ...`
  - `RL_EVENT type=action ...`
  - `RL_EVENT type=action_rejected ...`

Why this is useful:

- It gives us a stable format we can parse later from Python.
- It keeps early instrumentation simple while still being machine-readable.
- It is enough to begin notebook-based timeline and replay analysis before a full socket bridge exists.

## Open Questions for You

Please answer these so the spec can be tightened further.

1. Are you comfortable treating the reward function above as the initial default and tuning later if needed?

2. Do you want the heuristic baseline to be intentionally simple at first, or should we spend extra effort making it reasonably competent before RL starts?

## Latest Decisions

These were decided after the initial draft and should guide implementation unless revised.

- Start with an approximately `10 x 10` local observation window centered on the player and adjust during implementation if the geometry or tactical horizon suggests a better size.
- Use both a random baseline and a heuristic baseline.
- Replay visualization should begin with log files plus notebook plots.
- A custom viewer is a later enhancement, not a phase-1 requirement.

## Next Revision Target

After these answers, this document should be revised into:

- a locked phase-1 scope
- a concrete architecture plan
- a first task breakdown with implementation checkpoints
