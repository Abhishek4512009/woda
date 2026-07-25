# Physics notes

## Units

| Quantity | Unit |
|----------|------|
| Length | metres (m) |
| Time | seconds (s) |
| Velocity | m/s |
| Kinematic viscosity ν | m²/s |

Domain extents and grid resolution live in each world YAML under `domain`.

## Model choice (locked for v0)

**Kinematic tide + static viscosity map** — not a shallow-water PDE.

```text
u_tide(x, y, t) = Σᵢ Aᵢ(x, y) · sin(ωᵢ t + φᵢ)
ωᵢ = 2π / Pᵢ
ν(x, y) = base_nu, overwritten by rectangular liquid zones
```

The penny is a passive tracer:

```text
dx/dt = u_tide(x, y, t) + √(2 D) ξ_t     # D = penny.diffusion (often 0)
```

## Suit abstraction (agents)

SwarmOpt is **not** modified. It remains the optimizer (“brain”). Each particle’s intent is executed by a WODA **suit**: a kinematic body in the ocean that feels tides, viscosity, separation, and boundaries.

```text
SwarmOpt  →  proposes control u_ctrl (intent)
Suit      →  u_swim = u_ctrl · (ν_ref / (ν_ref + ν))
Ocean     →  dx/dt = u_tide + u_swim
Then      →  apply boundaries, then soft d_min projection
Cost      →  distance(suit, penny)  (+ optional separation penalty)
```

| Layer | Role |
|-------|------|
| SwarmOpt | Chooses intent; updates pbest / gbest from reported cost |
| Suit | Body: drag ∝ ν scales how much intent becomes motion |
| Ocean | World: tide field + viscosity map |

Same `u_ctrl` in syrup yields less progress than in open water. That heterogeneity is the point of the benchmark.

### Separation

**Soft projection after update:** if two suits are closer than `d_min`, push them apart along the separation axis. Count violations for secondary metrics.

### Boundaries

Configurable per world: `clamp` (default), `wrap`, or `no_flux` (reflect / zero normal component at the edge).

## Spatial patterns Aᵢ

| `pattern` | Basis |
|-----------|--------|
| `uniform` | constant vector `(amplitude·ux, amplitude·uy)` |
| `shear_x` | `(amplitude · y_norm, 0)` |
| `shear_y` | `(0, amplitude · x_norm)` |
| `gyre` | counterclockwise `amplitude · (-y_c, x_c)` in centered coords |

## Sensing / deploy

- **Penny visibility (v0):** fully known to the objective once dropped.
- **Deploy waves (Phase 3):** naive suits; no inherited neighborhood bests yet.

## Reference tide check

For `analytic_uniform.yaml` (one moon, `P=2`, `A=2`, uniform `ux=1`):

```text
u(x,y,t) = 2 sin(π t)     v ≡ 0
∫₀^{0.5} u dt = 2/π ≈ 0.637 m displacement in +x
```
