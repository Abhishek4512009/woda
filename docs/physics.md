# Physics notes (Phase 0–1)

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

Boundaries clamp the penny to the domain box (no-flux coast).

## Spatial patterns Aᵢ

| `pattern` | Basis |
|-----------|--------|
| `uniform` | constant vector `(amplitude·ux, amplitude·uy)` |
| `shear_x` | `(amplitude · y_norm, 0)` |
| `shear_y` | `(0, amplitude · x_norm)` |
| `gyre` | counterclockwise `amplitude · (-y_c, x_c)` in centered coords |

## Sensing / agents (deferred)

- **Penny visibility (Phase 0 default):** fully known to the objective once dropped.
- **Separation `d_min`:** Phase 2 (soft projection after update).
- **Deploy waves:** Phase 3 (naive particles; no inherited neighborhood bests yet).

## Reference tide check

For `analytic_uniform.yaml` (one moon, `P=2`, `A=2`, uniform `ux=1`):

```text
u(x,y,t) = 2 sin(π t)     v ≡ 0
∫₀^{0.5} u dt = 2/π ≈ 0.637 m displacement in +x
```