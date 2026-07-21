# WODA — World Ocean Dynamics Arena

A **test environment and benchmark suite** for [SwarmOpt](https://github.com/SioKCronin/swarmopt): swarms must recover a target (“the penny”) dropped into a multi-fluid ocean on a moon-tide world. Deployments happen on **arbitrary schedules**; algorithms are ranked by **time-to-convergence** under heterogeneous physics and swarm-separation constraints.

> **WODA** (working name): a world where **W**aves, **O**rbits, **D**ispersion, and **A**gents interact—not a closed-form benchmark function, but a dynamical search landscape.

![WODA water world: cross-section of fluid layers with currents, plus 3D cutaway](docs/media/woda_water_world.png)

*`spring_tide` as planned — distinct liquid layers (brine, thin channel, open ocean, syrup) with different tide currents in each. Fast channel jet vs slow syrup shear (drag ∝ ν); right panel is the same stack in 3D cutaway.*

<details>
<summary>Flat simulator view (2D domain)</summary>

![WODA spring_tide ocean: viscosity zones with penny track and tide speed field](docs/media/woda_ocean_preview.png)

*Left: viscosity map, tide quiver, and penny path on the 2D grid. Right: tide speed magnitude at mid-episode.*

</details>

---

## Intent

SwarmOpt already excels at comparing algorithms on analytic landscapes (sphere, Rastrigin, multi-objective fronts). WODA asks a different question:

**How do swarms perform when the “fitness landscape” is really a fluid environment—changing in space, time, and viscosity—and agents cannot crowd arbitrarily close together?**

We throw a **penny** into the ocean. The penny is the global attractor: minimum “cost” is proximity to its true position (possibly unknown until sensed). The ocean is not uniform:

- **Regions** differ in liquid type and **kinematic viscosity** (and thus drag, diffusion, and effective swim speed).
- **Tides** from **eight moons** superpose; flow fields shift on periods we can compute from orbital parameters.
- **Swarms** are launched after **arbitrary intervals**—some agents may enter during calm water, others into a rip current.

The benchmark is not a single best cost at epoch 500, but **which swarm designs reach the penny fastest** (and how reliably) across tide phases, viscosities, and separation rules.

This is deliberately challenging for swarms that assume:

- homogeneous dynamics across particles,
- unconstrained particle overlap,
- static or gradient-only objectives.

---

## Scenario (narrative spec)

```text
Ocean world
├── Surface mesh / zones (N liquid types, each with ν, density, optional barriers)
├── Tide field T(x, y, t) = Σᵢ Aᵢ(x,y) · sin(ωᵢ t + φᵢ)   # 8 moon-driven components
├── Penny event at (x*, y*, t_drop) — target for all swarms
└── Episode clock — swarm injections at user-defined intervals

Swarm deployment
├── Wave 1 at t₀, Wave 2 at t₀ + Δ₁, …  (arbitrary intervals)
├── Per-agent: max speed capped by local ν, optional min pairwise distance d_min
└── Sensing: penny range/noise model (full, delayed, or partial)

Scoring
├── Primary: time-to-threshold ε (first epoch where best agent < ε of penny)
├── Secondary: success rate, path length, energy, violation of d_min
└── Stratify by tide phase bucket and viscosity zone at spawn
```

---

## Why this is hard (design goals)

| Challenge | What it stresses in SwarmOpt |
|-----------|------------------------------|
| **Heterogeneous viscosity** | Same velocity update ≠ same motion; local bests mislead global search |
| **Time-varying tides** | Objective landscape drifts; inertia and diversity matter |
| **Separation constraint** `d_min` | Feasible set is non-convex; “clumping” near the penny is penalized |
| **Staggered swarm injection** | Sub-swarms inherit different local conditions; cooperation across waves |
| **Eight-frequency forcing** | Multi-scale periodicity—easy to resonate or chase ghosts |
| **Arbitrary deploy intervals** | No fixed generation sync; algorithm must be interval-agnostic |

Together, these mimic real multi-agent search under communication range, environmental heterogeneity, and periodic disturbances—without leaving the 2D simulation frame.

---

## Moon–tide model (deterministic)

Each moon `i ∈ {1…8}` contributes a tide component with:

- orbital period `Pᵢ` (or mean motion `nᵢ`),
- phase `φᵢ` at epoch `t = 0`,
- spatial pattern (e.g. amphidromic point, coastal amplification) encoded in basis `Aᵢ(x, y)`.

```text
ωᵢ = 2π / Pᵢ
u_tide(x, y, t) = Σᵢ uᵢ(x, y) · sin(ωᵢ t + φᵢ)     # velocity perturbation
ν_eff(x, y, t)   = ν_base(x, y) + optional tidal mixing term
```

Periods and phases are **known and reproducible** (seeded config), so benchmarks are fair and papers can cite exact tide tables.

---

## Benchmark protocol (proposed)

1. **Fix** world seed, moon parameters, penny drop location/time, liquid zone map.
2. **Define** deploy schedule `𝒯 = {t₀, t₁, …}` (arbitrary intervals).
3. **Run** each SwarmOpt algorithm (or custom controller) for `R` replicates.
4. **Record** time-to-ε, final miss distance, constraint violations, optional energy.
5. **Aggregate** leaderboard stratified by:
   - tide phase at first deploy (octant of composite phase),
   - spawn zone viscosity quartile,
   - algorithm × separation policy.

**Primary metric:** median **time-to-ε** (lower is better).  
**Guardrail:** runs that never reach ε within `t_max` count as failures.

---

## Project outline

### Phase 0 — Specification & fixtures
- [x] Formalize units, 2D domain bounds, penny sensing model
- [x] JSON/YAML **world configs** (moons, liquids, zones, deploy schedule)
- [x] Reference tide tables for regression tests (analytic spot-checks)

### Phase 1 — Ocean simulator (no swarms)
- [x] Static viscosity zones on a grid or mesh
- [x] Superposed harmonic tide velocity field (8 components)
- [x] Passive tracer: “penny” advection + diffusion optional
- [x] Visualization hooks (field snapshots, tide phase dial)

### Phase 2 — Agent physics
- [ ] Point-mass or kinematic swimmers with drag ∝ ν_local
- [ ] Tide advection added to control input
- [ ] Hard or soft **minimum separation** `d_min` between agents
- [ ] Boundary conditions (coast, no-flux, wrap—configurable)

### Phase 3 — SwarmOpt bridge
- [ ] Adapter: SwarmOpt particle ↔ WODA agent state
- [ ] Objective: distance to penny (+ penalties for violations)
- [ ] Episode driver: deploy waves on `𝒯`, run until `t_max` or convergence
- [ ] Export traces compatible with SwarmOpt benchmark CSV style

### Phase 4 — Benchmark harness
- [ ] `run_suite.py` pattern (mirror `swarmopt/tests/benchmarks/`)
- [ ] Presets: `calm`, `spring_tide`, `viscous_maze`, `staggered_deploy`
- [ ] Leaderboard: algorithm × world × metric tables

### Phase 5 — Experiments & paper trail
- [ ] Ablation: with/without tides, with/without `d_min`, 1 vs 8 moons
- [ ] Compare PSO variants (global, local, CPSO, diversity-aware)
- [ ] Publish reproducible config bundles and baseline scores

---

## Repository layout (planned)

```text
woda/
├── README.md                 # this file
├── docs/
│   ├── SETUP.md              # local dev environment
│   ├── physics.md            # viscosity, tide equations
│   └── benchmark-protocol.md
├── woda/
│   ├── world/                # moon params, liquid maps, tide field
│   ├── ocean/                # simulator step, zones
│   ├── agents/               # swimmers, separation constraints
│   ├── swarm/                # SwarmOpt adapter, deploy scheduler
│   └── benchmark/            # suite runner, metrics, configs
├── configs/
│   ├── worlds/               # example ocean worlds
│   └── schedules/            # deploy interval presets
├── tests/
└── scripts/
    └── run_sample_world.py
```

---

## Relationship to SwarmOpt

| SwarmOpt | WODA |
|----------|------|
| Analytic `obj_func(x)` | Environment-driven cost: position in flowing, viscous fluid |
| Usually static landscape | Periodic + heterogeneous dynamics |
| Particle crowding allowed | Optional `d_min` separation |
| Epochs = generations | Continuous or hybrid time; arbitrary swarm injection |

WODA is a **downstream consumer** of SwarmOpt—not a fork. The adapter layer should stay thin so new PSO variants in SwarmOpt automatically become WODA candidates.

---

## Open questions

Resolved for v0 (see [docs/physics.md](docs/physics.md)):

1. **2D model** — kinematic tide + viscosity map (PDE deferred).
2. **Penny visibility** — fully known to the objective after drop (range-limited later).
3. **Separation** — soft projection after update (Phase 2).
4. **Deploy semantics** — naive new particles (Phase 3); inheritance later.
5. **Name** — keep **WODA** for now.

---

## Development setup

**Local path:** `~/code/woda`  
**Git remote:** https://github.com/SioKCronin/woda  

See [docs/SETUP.md](docs/SETUP.md) for environment notes.  
**Dependency (expected):** `swarmopt` (editable install from `~/code/swarmopt` during co-development).

## License & contributing

WODA is released under the [MIT License](LICENSE.md).  
Contribution guidelines: [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Status

**Phase 0–1 implemented** — world YAML schema, kinematic 8-moon tide field, viscosity zones, penny advection, sample runner, and analytic regression tests. SwarmOpt adapter and benchmark harness are next (Phases 2–4).

```bash
pip install -e ".[dev]"
pytest -q
python scripts/run_sample_world.py --world configs/worlds/calm.yaml
```

Next step: Phase 2 agent physics (`d_min`, drag ∝ ν) then Phase 3 SwarmOpt bridge.