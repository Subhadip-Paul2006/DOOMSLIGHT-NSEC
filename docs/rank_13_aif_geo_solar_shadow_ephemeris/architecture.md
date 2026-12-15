# Rank 13 — Architecture: AIF-GEO Solar Shadow Ephemeris & Terrain Consistency

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Rank:** 13 | **Status:** Complete specification — zero placeholders
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, zero external network dependency

---

## 1. Four-Branch Geo-Illumination Architecture

### 1.1 Branching decision flow (Mermaid)

```mermaid
flowchart TD
    classDef halt fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef verdict fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef abstain fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef compute fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef io fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px

    A[["Seized exhibit bytes<br/>WORM-sealed original"]] --> B[["Rank 01 CEIPL<br/>pre-decode dual hash<br/>SHA-256 + SHA3-512"]]
    B --> C{{"hash gate<br/>valid?"}}
    C -->|No| H[["IntegrityFailure<br/>permanent halt"]]:::halt
    C -->|Yes| D[["aif_geo engine<br/>engine_id=aif_geo<br/>stage_id=solar_shadow_ephemeris"]]:::compute
    D --> E[["Branch 1: SolarEphemerisEngine<br/>NOAA/NREL SPA solar vector<br/>IST +05:30, India 6-37°N, 68-98°E<br/><=0.05 deg accuracy"]]:::compute
    D --> F[["Branch 2: ShadowGeometryValidator<br/>Kee-O'Brien-Farid shadow-wedge LP<br/>scipy.optimize.linprog<br/>arctan(H/L) pole elevation"]]:::compute
    D --> G[["Branch 3: OfflineTerrainGeoValidator<br/>Haversine kinematic teleportation<br/>Indian geofence + SRTM DEM theta_horizon(phi)"]]:::compute
    E --> J[["GeoIlluminationArbiter<br/>5-state verdict fusion<br/>GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR"]]
    F --> J
    G --> J
    J --> K{verdict}
    K -->|CONSISTENT| L[["State 1: GEO_SHADOW_CONSISTENT"]]:::verdict
    K -->|INCONSISTENT| M[["State 2: GEO_SHADOW_INCONSISTENT"]]:::verdict
    K -->|INDOOR_DIFFUSE| N[["State 3: GEO_SHADOW_INDOOR_DIFFUSE"]]:::abstain
    K -->|OVERCAST_ABSTAIN| O[["State 4: GEO_SHADOW_OVERCAST_ABSTAIN"]]:::abstain
    K -->|INDETERMINATE| P[["State 5: GEO_SHADOW_INDETERMINATE"]]:::abstain
    J --> Q[["GeoShadowResult<br/>5-state verdict + branch evidence<br/>+ BSA attribution narrative"]]
    Q --> R[["Solar_Ephemeris_Feasible_Window<br/>feasible sub-window of Rank 09<br/>AuthorizedCaptureTimeWindow"]]:::io
    R --> S[["Rank 09 CSTV:<br/>clock-drift regression +<br/>tz disambiguation<br/>(bidirectional Source #17)"]]:::io
    Q --> T[["Rank 10 VISTA-CVI:<br/>geo-illumination gates<br/>vision detections"]]:::io
    Q --> U[["Rank 14 UFREDF:<br/>BSA 63 Part-B +<br/>65B IEA dossier"]]:::io

    linkStyle default stroke-width:2px,fill:none,stroke:#999
```

### 1.2 ASCII decision table

```
                            +----------------------------+
                            |  Exhibit bytes (WORM seal) |
                            +------------+---------------+
                                         |
                                         v
                            +----------------------------+
                            |  Rank 01 CEIPL dual hash   |
                            |  SHA-256 + SHA3-512 gate   |
                            +------------+---------------+
                                         |
                                         v
                             +-----------------------------+
                             |      Hash gate valid?       |
                             +-----------------------------+
                                         |
                          +--------------+--------------+
                          |                           |
                         no                          yes
                          v                           v
                  +----------------+      +---------------------------+
                  | IntegrityFailure |      |  aif_geo engine run     |
                  | permanent halt   |      |  Branch 1-3 in parallel |
                  +----------------+      |  B1 SPA solar vector      |
                                          |  B2 shadow-wedge LP       |
                                          |  B3 terrain + kinematics  |
                                          +---------------+-----------+
                                                          |
                                                          v
                                                 +-----------------------+
                                                 |  Branch 4: Arbiter    |
                                                 |  5-state verdict      |
                                                 |  + abstention rule    |
                                                 +-----------+-----------+
                                                            |
                                            +---------------+---------------+---------------+
                                            |               |               |
                                          CONSISTENT    INCONSISTENT    INDOOR_DIFFUSE
                                            |               |               |        OVERCAST_ABSTAIN
                                            v               v               v               v
                                      +-----------+  +-----------+  +-----------+   +-----------+
                                      | State 1   |  | State 2 |  | State 3   |   | State 4   |
                                      | GEO_SHADOW|  | GEO_SHADOW|  | GEO_SHADOW|   | GEO_SHADOW|
                                      |_CONSISTENT|  |_INCONSIST|  |_INDOOR_DIFF|   |_OVERCAST_ |
                                      +-----------+  +-----------+  +-----------+   +-----------+
                                                          |
                                                          v
                                                        INDETERMINATE
                                                          |
                                                          v
                                                    +-----------+
                                                    | State 5   |
                                                    | GEO_SHADOW|
                                                    |_INDETERMIN|
                                                    +-----------+
                                                          |
                                                          v
                                             +-----------------------------+
                                             |  GeoShadowResult + BSA      |
                                             |  attribution narrative      |
                                             +-------------+---------------+
                                                           |
                        +----------------------------------+----------------------------------+
                        |                                  |                                  |
                        v                                  v                                  v
              Solar_Ephemeris_Feasible_Window      Rank 10 VISTA-CVI gate        Rank 14 UFREDF
              -> Rank 09 CSTV                      downgrade detections         BSA 63 Part-B +
              (bidirectional Source #17)           + abstain records          65B IEA dossier
```

### 1.3 Data flow invariant

Every artifact emitted by Rank 13 carries the CEIPL provenance record: `evidence_id`, `input_artifact_hash` (SHA-256 + SHA3-512 pre-decode digest), `model_version`, `config_version`, `analysis_run_id`, and `custody_uri` (WORM storage URN). The original exhibit bytes are never modified — Branches 1–3 read only derived claim metadata and bundled reference data (SPA test vectors, SRTM DEM tiles); Branch 4 fuses computed angles, never the exhibit pixels. Diffuse/indoor illumination triggers explicit abstention rather than a forced consistency verdict.

---

## 2. Branch Architectures

### 2.1 Branch 1 — SolarEphemerisEngine (NOAA/NREL SPA)

**Module:** `ps05/engines/geo_shadow.py` — class `SolarEphemerisEngine`

SPA computation pipeline (fully offline, stdlib `math`; `numpy`/`scipy` optional for vectorized batches):

```
claimed IST instant (t_ist, +05:30)
        |
        v
convert to canonical UTC (t_utc = t_ist - 5h30m)
        |
        v
Julian century J = (JD - 2451545.0) / 3652500
        |
        v
geometric mean longitude L0, mean anomaly g,
eccentricity e, obliquity epsilon, variation
        |
        v
sun's true longitude, right ascension, declination delta
        |
        v
hour angle omega at observer longitude lambda
        |
        v
solar zenith theta_z, solar azimuth alpha_s, elevation e_s = 90 - theta_z
        |
        v
equation of time, sunrise/sunset/local noon, atmospheric refraction correction
        |
        v
SolarEphemerisRecord (zenith, azimuth, elevation, declination, hour_angle,
                      equation_of_time, sunrise_utc, sunset_utc, local_noon_utc,
                      spa_accuracy_deg, validity_flag)
```

Domain bounds enforced:
- Latitude `φ ∈ [6°, 37°]` (Indian mainland), longitude `λ ∈ [68°, 98°]` (Indian mainland), IST `+05:30`.
- Accuracy guarantee: `spa_accuracy_deg ≤ 0.05°` vs. reference SPA vectors bundled in `ps05/engines/geo_shadow.py` test fixtures.
- All angles in degrees; azimuth measured clockwise from true north; zenith `0°` = directly overhead.

### 2.2 Branch 2 — ShadowGeometryValidator (Kee-O'Brien-Farid shadow-wedge LP)

**Module:** `ps05/engines/geo_shadow.py` — class `ShadowGeometryValidator`

Kee-O'Brien-Farid projective shadow-wedge model:

- Inputs: pole/gnomon height `H` (m), observed shadow length `L` (m), observed shadow bearing `β_obs` (° clockwise from north), SPA-predicted solar azimuth `α_s` and elevation `e_s`.
- Pole-shadow elevation consistency: `tan(ε) = H / L` where `ε` is the shadow-tip elevation angle from the gnomon base; `|ε - e_s| ≤ τ_elev` required.
- Projective shadow-wedge feasibility LP (solved via `scipy.optimize.linprog`):
  - Variables: sun direction unit vector `s = (s_x, s_y, s_z)`, shadow tip offset.
  - Constraint 1: `s` aligned with SPA solar direction `(cos(e_s)·sin(α_s), cos(e_s)·cos(α_s), sin(e_s))` within angular tolerance `τ_ang`.
  - Constraint 2: shadow tip lies within the observed wedge polygon defined by `β_obs` and `τ_ang`.
  - Constraint 3: pole base → shadow tip ray length `L` and vertical `H` consistent with `arctan(H/L)`.
  - Bounds: `s` unit-norm (projected), `L ≥ 0`, `H > 0`.
- Decision: `SHADOW_CONSISTENT` if the LP is feasible within tolerances; `SHADOW_INCONSISTENT` if infeasible (observed shadow contradicts solar geometry at the claimed time/place).
- Default tolerances: `τ_ang = 5°`, `τ_len = 5%` of `L`, `τ_elev = 5°`.

```
shadow geometry LP variables:
  minimize  0              (feasibility problem)
  subject to  angle(s, s_spa) <= tau_ang
              shadow_tip in wedge(beta_obs, tau_ang)
              ||shadow_tip - pole_base|| = L
              pole_base.z + H = shadow_tip.z + L * sin(elev_of_shadow)
              s unit-norm projection
```

### 2.3 Branch 3 — OfflineTerrainGeoValidator (Haversine + geofence + DEM horizon)

**Module:** `ps05/engines/geo_shadow.py` — class `OfflineTerrainGeoValidator`

Three sub-checks:

**(a) Haversine kinematic teleportation detector.** For successive geo-tagged captures `(φ₁, λ₁, t₁)` → `(φ₂, λ₂, t₂)`:

$$a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1\cos\phi_2\sin^2\left(\frac{\Delta\lambda}{2}\right)$$
$$c = 2 \cdot \operatorname{atan2}\left(\sqrt{a}, \sqrt{1-a}\right)$$
$$d = R \cdot c \quad (R = 6{,}371{,}000\ \text{m WGS84 mean radius})$$
$$v = \frac{d}{\Delta t}$$

Flag `TELEPORTATION` when `v > v_max` (default `250 m/s`, above commercial aircraft / high-speed rail). Record `haversine_distance_m`, `implied_speed_mps`, `teleportation_flag`.

**(b) Indian geofence enforcement.** Reject any latitude outside `[6°, 37°]` or longitude outside `[68°, 98°]` → `OUTSIDE_INDIAN_GEOFENCE` (data condition, recorded, not a hard defect).

**(c) SRTM DEM horizon `θ_horizon(φ)`.** For each candidate terrain azimuth `φ`, load bundled SRTM elevation samples along the great-circle ray from the observer `(φ_obs, λ_obs, elev_obs)` and compute:

$$\theta_{\text{horizon}}(\phi) = \max_i \operatorname{atan2}\left(\text{elev}_i - \text{elev}_{\text{obs}},\ d_i\right)$$

The solar vector is occluded when `e_s < θ_horizon(α_s)` (sun below the terrain horizon at the solar azimuth). Record `horizon_deg_at_solar_azimuth`, `solar_occluded_flag`, `srtm_tile_id`.

### 2.4 Branch 4 — GeoIlluminationArbiter (5-state verdict)

**Module:** `ps05/engines/geo_shadow.py` — class `GeoIlluminationArbiter`

Fuses Branch 1–3 outputs:

| Verdict | Meaning | When emitted |
|---|---|---|
| `GEO_SHADOW_CONSISTENT` | All physical checks agree with claimed capture | SPA valid, shadow-wedge feasible (or no shadow data), no teleportation, geofence OK, sun above terrain horizon |
| `GEO_SHADOW_INCONSISTENT` | Hard physical contradiction | Shadow-wedge LP infeasible, teleportation detected, or solar occluded by terrain at claimed instant |
| `GEO_SHADOW_INDOOR_DIFFUSE` | Indoor capture, shadow evidence non-discriminative | Illumination metadata indicates indoor; abstain per `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR` |
| `GEO_SHADOW_OVERCAST_ABSTAIN` | Overcast sky, no cast shadow | Illumination metadata indicates overcast; abstain |
| `GEO_SHADOW_INDETERMINATE` | Insufficient input | No valid geo-tag, no time window, no shadow, no illuminance data |

**Abstention rule `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR`:** when illumination metadata indicates overcast or indoor capture, the arbiter emits `INDOOR_DIFFUSE` / `OVERCAST_ABSTAIN` rather than forcing `CONSISTENT` / `INCONSISTENT`. No false contradiction is ever forced where shadow evidence carries no information.

---

## 3. Cross-Subsystem Integration Contracts

### 3.1 Consuming Rank 09 — `AuthorizedCaptureTimeWindows`

Rank 13 reads (never recomputes) the authorized IST capture-time window(s) `[t_start, t_end]` from Rank 09 CSTV's `AuthorizedCaptureTimeWindows`, each tagged with `trust_tier` and `source_categories`. Rank 13 evaluates solar/shadow/terrain feasibility across each window and returns the geometrically feasible sub-interval as `Solar_Ephemeris_Feasible_Window`.

A window whose every instant is shadow/terrain-infeasible is reported to Rank 09 as `INCONSISTENT` — evidence for the clock-drift regression and timezone disambiguation (Source #17 "solar ephemeris bounds"), never silently discarded.

### 3.2 Handing off to Rank 09 — `Solar_Ephemeris_Feasible_Window`

For each authorized capture window, Rank 13 returns the sub-interval(s) where:
- the sun is above the terrain horizon (`e_s ≥ θ_horizon(α_s)`),
- shadow geometry is feasible (when shadow data present),
- kinematic + geofence checks pass.

Keyed by `input_artifact_hash`. CSTV consumes this as an additional physical constraint in its Allen interval algebra and Indian timezone disambiguation (`ΔT_tz ∈ {0, ±19800, ±28800, ±3600}`). A capture window solar-infeasible under every constant timezone shift strengthens `TEMPORAL_PARADOX_MALICIOUS_BACKDATE`.

### 3.3 Handing off to Rank 10 — geo-illumination gating

Rank 13's per-event `GeoShadowResult` verdict gates Rank 10 VISTA-CVI vision detections:
- `INCONSISTENT` → detection downgraded (integrity bound weakened).
- `INDETERMINATE` → detection flagged for examiner review.
- `INDOOR_DIFFUSE` / `OVERCAST_ABSTAIN` → abstention recorded, not a contradiction.

### 3.4 Handing off to Rank 14 — `UFREDF`

The final `GeoShadowResult` (5-state verdict, per-branch evidence, BSA attribution narrative) is the Rank 13 → Rank 14 contract. UFREDF compiles it into the BSA Section 63 Part B expert dossier and Section 65B IEA certificate package. Rank 13 never signs Part B — the human examiner does, after reviewing SPA angles, shadow geometry, Haversine speeds, and DEM horizons.

### 3.5 Integration contract summary

| Direction | Contract | Carried by |
|---|---|---|
| Rank 01 → Rank 13 | WORM-sealed exhibit bytes, dual-hash digest | `input_artifact_hash`, finding context |
| Rank 09 → Rank 13 | `AuthorizedCaptureTimeWindows` (IST window + trust tier) | engine input `capture_window` |
| Rank 13 → Rank 09 | `Solar_Ephemeris_Feasible_Window` (feasible sub-interval) | finding payload → CSTV Source #17 |
| Rank 13 → Rank 10 | per-event `GeoShadowResult` verdict | finding payload → vision gate |
| Rank 13 → Rank 14 | `GeoShadowResult` + BSA narrative | finding payload → UFREDF dossier |
| Rank 13 → WORM vault | SRTM DEM tiles, SPA vectors, geo-shadow results | `worm_storage_uri`, `fingerprint_sha256` |

---

## 4. Air-Gap & Security Boundaries

- **Zero network egress:** imports only stdlib + `numpy`/`scipy` local linear algebra; no `socket`, `urllib`, `requests`, `httpx`, `subprocess`, `os.system`. SPA, `linprog`, Haversine, and DEM horizon run from bundled local data only.
- **CEIPL pre-decode dual-hash gate:** SHA-256 + SHA3-512 over raw exhibit bytes before any analysis; `IntegrityFailure` halts permanently.
- **Original exhibit immutability:** read-only WORM access via `handle.open_reader()` (REO-014); no transcode/overwrite.
- **Registry one-owner:** `engine_id="aif_geo"` registered exactly once (REO-013); `(stage_id="solar_shadow_ephemeris", queue_name="CPU_FORENSIC_HEAVY")` routing row owned solely by this engine.

---

*End of architecture.md. All diagrams, formulas, tolerances, and contracts above are normative and implemented in trd.md and implementation.md with zero placeholders.*
