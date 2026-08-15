# WODA Development Plan

Roadmap, design goals, and open decisions for building out the World Ocean Dynamics Arena. For a short project overview, see the [README](../README.md). Physics units and equations live in [physics.md](physics.md).

## Product direction

**Near term:** research benchmark + local realtime viewer (suits seeking the penny under tides and viscosity).  
**North star:** a published VR experience that teaches intuitions of **collective movement strategy**—coordination under flow, crowding, and heterogeneous conditions—drawn from how social species move together. Same headless sim; different clients (matplotlib today, headset later).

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

See also [physics.md](physics.md) for locked v0 units and spatial patterns.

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

### Phase 2 — Agent physics (suits)
- [x] Point-mass or kinematic swimmers with drag ∝ ν_local
- [x] Tide advection added to control input
- [x] Soft **minimum separation** `d_min` between agents
- [x] Boundary conditions (coast, no-flux, wrap—configurable)

### Phase 3 — SwarmOpt bridge
- [x] Adapter: SwarmOpt particle ↔ WODA agent state (velocity → suit intent)
- [x] Objective: distance to penny (+ separation counted separately)
- [x] Episode driver: run until `t_max` or time-to-ε recorded
- [ ] Export traces compatible with SwarmOpt benchmark CSV style
- [ ] Staggered deploy waves on `𝒯`

### Phase 4 — Benchmark harness
- [x] `run_benchmark.py` snapshot suite (worlds × controllers × seeds → JSON)
- [x] Ranked SwarmOpt leaderboard (`leaderboard.md` / `.csv`, `run_leaderboard.py`)
- [ ] Presets: `calm`, `spring_tide`, `viscous_maze`, `staggered_deploy`
- [ ] Leaderboard stratified by tide phase / spawn viscosity
### Phase 5 — Experiments & paper trail
- [ ] Ablation: with/without tides, with/without `d_min`, 1 vs 8 moons
- [ ] Compare PSO variants (global, local, CPSO, diversity-aware)
- [ ] Publish reproducible config bundles and baseline scores

---

## Repository layout (planned)

```text
woda/
├── README.md                 # project overview
├── docs/
│   ├── SETUP.md              # local dev environment
│   ├── DEVELOPMENT_PLAN.md   # this file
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

WODA is a **downstream consumer** of SwarmOpt—not a fork. Agents wear a **suit**: SwarmOpt still chooses intent; the suit + ocean decide actual motion (tides, drag ∝ ν, boundaries, `d_min`). The adapter stays thin so new PSO variants in SwarmOpt automatically become WODA candidates.

See [physics.md](physics.md) § Suit abstraction.

---

## Open questions

Resolved for v0 (see [physics.md](physics.md)):

1. **2D model** — kinematic tide + viscosity map (PDE deferred).
2. **Penny visibility** — fully known to the objective after drop (range-limited later).
3. **Separation** — soft projection after update (Phase 2).
4. **Deploy semantics** — naive new particles (Phase 3); inheritance later.
5. **Name** — keep **WODA** for now.
