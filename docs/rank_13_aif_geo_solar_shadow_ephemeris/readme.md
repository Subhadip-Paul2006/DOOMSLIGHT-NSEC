# Rank 13 — AIF-GEO Solar Shadow Ephemeris & Terrain Consistency

**Digital Evidence Authenticity & Integrity Verification Platform** (PS-05)
**Subsystem:** AIF-GEO — Geospatial Forensics & Evidence Correlation
**Rank:** 13 | **Status:** Complete specification — zero placeholders
**Canonical Package:** `ps05/engines/geo_shadow.py` (engine_id `aif_geo`, stage_id `solar_shadow_ephemeris`, registered in `ps05/engines/registry.py`)
**Document Authority:** TRD.md > PRD.md > PHASES.md > AI_INSTRUCTIONS.md > PRODUCT_BRIEF.md
**Air-gap:** 100% offline — zero network egress, zero socket calls, stdlib + numpy/scipy only

---

## 1. Executive Overview & Why Solar/Shadow Geometry Matters in Indian Courts

### 1.1 The Problem

Indian forensic examiners routinely receive seized photo and video exhibits whose claimed capture time, date, and geographic origin are material to guilt or innocence. A suspect's alibi photo, a CCTV still, or a dashcam frame may claim to have been captured at a specific IST moment at a specific latitude/longitude — but that claim can be fabricated by resetting the device clock, editing EXIF GPS tags, or splicing frames. Today examiners have **no cryptographically grounded, offline way to cross-examine a claimed capture instant against the physical geometry of the sun, shadows, and terrain**:

- **Clock backdating / forward-shifting:** a smartphone clock set to a different date makes the EXIF timestamp unreliable.
- **GPS stripping / spoofing:** EXIF GPSLatitude/GPSLongitude are user-mutable metadata, easily stripped or forged.
- **Shadow direction inconsistency:** the shadow cast by a pole, person, or vehicle at a claimed time must point in a direction determined by the solar azimuth; an exhibit whose shadow geometry contradicts the sun position at its claimed capture time is physically impossible.
- **Terrain occlusion:** a claimed "clear sky, midday sun" capture in a deep valley or behind a ridge is impossible if the terrain's horizon elevation blocks the solar vector.
- **Diffuse/indoor lighting abstention:** under overcast skies or indoors, shadow-direction evidence carries no discriminative power and must abstain rather than force a false verdict.

Under **Section 63 Bharatiya Sakshya Adhiniyam 2023** and **Section 65B Indian Evidence Act**, an electronic record's authenticity must be proved by verifiable structural facts — not by unchecked device-supplied metadata. Rank 13 AIF-GEO supplies exactly that: a physically grounded, offline, integrity-gated solar/shadow/terrain consistency engine that produces court-admissible `Finding`s keyed to the WORM-sealed exhibit.

### 1.2 What Rank 13 Adds

Rank 13 extends `ps05/engines/` with the **AIF-GEO Solar Shadow Ephemeris engine (`engine_id="aif_geo"`)** — four branches executing in sequence over a seized exhibit's capture-time window and location claim:

| Branch | Module | Class | Responsibility |
|---|---|---|---|
| **Branch 1** | `ps05/engines/geo_shadow.py` | `SolarEphemerisEngine` | NOAA/NREL Solar Position Algorithm (SPA) solar vector computation — solar zenith & azimuth at a claimed IST instant for Indian lat/lon (6°N–37°N, 68°E–98°E), ≤0.05° accuracy, fully offline |
| **Branch 2** | `ps05/engines/geo_shadow.py` | `ShadowGeometryValidator` | Kee-O'Brien-Farid projective shadow-wedge linear program via `scipy.optimize.linprog`; pole/gnomon shadow elevation `arctan(H/L)`; verifies observed shadow direction vs. predicted solar azimuth |
| **Branch 3** | `ps05/engines/geo_shadow.py` | `OfflineTerrainGeoValidator` | Haversine kinematic teleportation detector (impossible-speed between successive captures), Indian geofence enforcement, SRTM DEM horizon `θ_horizon(φ)` occlusion test |
| **Branch 4** | `ps05/engines/geo_shadow.py` | `GeoIlluminationArbiter` | Overcast/indoor abstention (`GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR`); 5-state geo-illumination verdict (CONSISTENT / INCONSISTENT / INDOOR_DIFFUSE / OVERCAST_ABSTAIN / INDETERMINATE) |

- **To Rank 09 (CSTV-ClockAlgebra):** consumes `AuthorizedCaptureTimeWindows` (candidate IST capture windows) as input; emits `Solar_Ephemeris_Feasible_Window` feedback — the sub-window(s) within each authorized window that are geometrically feasible given solar position, shadow, and terrain — for Rank 09's clock-drift regression and timezone disambiguation (bidirectional Rank 09↔Rank 13 loop, Source #17 "solar ephemeris bounds").
- **To Rank 10 (VISTA-CVI):** supplies per-event geo-illumination verdicts and terrain-consistency flags that gate vision detections (a detection at a time/place the sun could not illuminate is downgraded).
- **To Rank 14 (UFREDF):** the final `GeoShadowResult` (5-state verdict, branch evidence, BSA attribution narrative) feeds the Section 63 BSA Part-B expert dossier and Section 65B IEA certificate package.
- **CEIPL:** every emitted `Finding` carries `input_artifact_hash`, `analysis_run_id`, `model_version`, `config_version`, `case_id`, `evidence_id`; original exhibit bytes are strictly read-only (Invariant 4); CEIPL pre-decode dual-hash gate halts on mismatch (Invariant 6); cryptographic lineage per derived artifact (Invariant 5).

### 1.3 Court Relevance

A machine verdict is never presented as confirmed. Rank 13 reports *observed, physically-grounded signals* (solar zenith/azimuth at the claimed instant, shadow-wedge feasibility, kinematic speed, terrain horizon occlusion, illumination state) and the quantified mismatch between the claimed capture and the physically possible. The human examiner reviews the underlying SPA angles, shadow geometry, Haversine speeds, and DEM horizons before signing the Section 65B certificate or BSA Part-B dossier. Diffuse (overcast) and indoor conditions abstain explicitly so no false "inconsistent" verdict is ever forced on an exhibit where shadow evidence carries no information.

---

## 2. 15-Dimension Competitor Gap Matrix

| # | Dimension | Generic EXIF/GPS reader | Google SunCalc (web) | Commercial photo-geolocation | CCTV DVR timestamp | **Rank 13 AIF-GEO Solar Shadow** |
|---|-----------|------------------------|----------------------|------------------------------|-------------------|----------------------------------|
| 1 | Air-gap / offline operation | Yes (local) | No (web API) | No (cloud) | Yes (local) | **Yes — zero network egress, zero sockets, stdlib + numpy/scipy** |
| 2 | Original exhibit immutability (WORM) | No enforcement | N/A | No enforcement | No enforcement | **Enforced — WORM reads, derived artifacts only, CEIPL dual-hash gate** |
| 3 | Pre-decode dual hash (SHA-256 + SHA3-512) | No | No | No | No | **Yes — CEIPL gate halts on mismatch (`IntegrityFailure`, permanent)** |
| 4 | NOAA/NREL SPA solar vector ≤0.05° | No | Approximate (web) | No | No | **Yes — offline SPA, Indian lat/lon 6°N–37°N, 68°E–98°E, IST +05:30** |
| 5 | Kee-O'Brien-Farid shadow-wedge LP (`linprog`) | No | No | No | No | **Yes — projective shadow-wedge feasibility, pole elevation `arctan(H/L)`** |
| 6 | Haversine kinematic teleportation detector | No | No | Partial | No | **Yes — impossible-speed between successive captures, per-track velocity gating** |
| 7 | Indian geofence enforcement | No | No | No | No | **Yes — lat/lon bounded to India (6°N–37°N, 68°E–98°E)** |
| 8 | SRTM DEM horizon `θ_horizon(φ)` occlusion | No | No | No | No | **Yes — terrain horizon blocks solar vector; occlusion-aware feasibility** |
| 9 | Overcast/indoor abstention | No | No | No | No | **Yes — `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR`, 5-state verdict** |
| 10 | Bidirectional Rank 09 CSTV Source #17 feedback | No | No | No | No | **Yes — `Solar_Ephemeris_Feasible_Window` ↔ `AuthorizedCaptureTimeWindows`** |
| 11 | Cryptographic lineage per derived artifact | No | No | No | No | **Yes — SHA-256 + SHA3-512 lineage to WORM-sealed exhibit** |
| 12 | Section 63 BSA / 65B IEA provenance | No | No | No | Partial | **Yes — full CEIPL `Finding` trust surface per emit** |
| 13 | Deterministic offline-testable | Partial | No (network) | No | Partial | **Yes — pure math, bundled fixtures, exit code 0 without network** |
| 14 | One-owner raw-executor (REO-013) / independent readers (REO-014) | N/A | N/A | N/A | N/A | **Yes — registry-enforced `engine_id` uniqueness, `open_reader()` per consumer** |
| 15 | No placeholders (`TODO`/`TBD`/ellipsis stubs) | N/A | N/A | N/A | N/A | **Yes — zero placeholders across readme/architecture/trd/implementation** |

---

## 3. Core System Components

### Branch 1 — `SolarEphemerisEngine` (NOAA/NREL SPA solar vector)

`ps05/engines/geo_shadow.py`, class `SolarEphemerisEngine`:

- Implements the NOAA/NREL Solar Position Algorithm (SPA) entirely offline (stdlib + `math`; `numpy`/`scipy` optional for vectorized batches).
- Inputs: claimed capture instant in IST (`+05:30`), latitude `φ` (6°N–37°N), longitude `λ` (68°E–98°E), elevation above sea level (m), pressure/temperature defaults for atmospheric refraction.
- Outputs: solar zenith angle `θ_z`, solar azimuth `α_s`, solar elevation `e_s = 90° − θ_z`, equation of time, solar declination, hour angle, sunrise/sunset/local noon for the date.
- Accuracy bound: ≤0.05° vs. the reference SPA implementation over the Indian domain, verified against bundled NREL SPA test vectors.
- Timezone handling: IST converted to canonical UTC internally; all reported angles reference the claimed IST instant.
- Emits `SolarEphemerisRecord` Pydantic schema (zenith, azimuth, elevation, declination, hour_angle, equation_of_time, sunrise_utc, sunset_utc, local_noon_utc, spa_accuracy_deg, validity flag).

### Branch 2 — `ShadowGeometryValidator` (Kee-O'Brien-Farid shadow-wedge LP)

`ps05/engines/geo_shadow.py`, class `ShadowGeometryValidator`:

- Kee-O'Brien-Farid projective shadow-wedge model: given a vertical gnomon/pole of height `H` casting a shadow of length `L` in direction `β_obs` (observed bearing), predicts the shadow direction from the solar azimuth `α_s` and elevation `e_s`.
- Pole-shadow elevation: `tan(ε) = H / L` where `ε` is the shadow-tip elevation angle from the gnomon base; cross-checked against `e_s` within tolerance.
- Projective shadow-wedge feasibility formulated as a linear program solved with `scipy.optimize.linprog`: variables are the 3D sun direction vector `(s_x, s_y, s_z)` constrained to unit length (projected to the SPA-predicted direction within tolerance), the shadow tip must lie within the observed wedge polygon, and the pole-base/shadow-tip ray must be consistent with `H` and `L`.
- Decision: `SHADOW_CONSISTENT` if a feasible `(sun_direction, shadow_tip)` exists within tolerances; `SHADOW_INCONSISTENT` if the LP is infeasible (observed shadow contradicts solar geometry at claimed time/place).
- Tolerances: angular tolerance `τ_ang` (default 5°), length tolerance `τ_len` (default 5% of `L`).

### Branch 3 — `OfflineTerrainGeoValidator` (Haversine kinematic + geofence + DEM horizon)

`ps05/engines/geo_shadow.py`, class `OfflineTerrainGeoValidator`:

- Haversine kinematic teleportation detector: for successive geo-tagged captures `(φ₁, λ₁, t₁)` and `(φ₂, λ₂, t₂)`, computes great-circle distance `d` via the Haversine formula on WGS84 and implied speed `v = d / Δt`; flags `TELEPORTATION` when `v > v_max` (default 250 m/s, above commercial aircraft / high-speed rail).
- Indian geofence enforcement: rejects any latitude outside [6°, 37°] or longitude outside [68°, 98°] as `OUTSIDE_INDIAN_GEOFENCE` (data condition, not a defect).
- SRTM DEM horizon `θ_horizon(φ)`: for each candidate azimuth `φ`, loads bundled SRTM elevation samples along the great-circle ray from the observer and computes the maximum terrain elevation angle; the solar vector is occluded when `e_s < θ_horizon(φ_solar)` (sun below the terrain horizon).
- Emits `TerrainConsistencyRecord` (haversine_distance_m, implied_speed_mps, teleportation_flag, geofence_flag, horizon_deg_at_solar_azimuth, solar_occluded_flag, srtm_tile_id).

### Branch 4 — `GeoIlluminationArbiter` (5-state verdict + abstention)

`ps05/engines/geo_shadow.py`, class `GeoIlluminationArbiter`:

- Fuses Branch 1–3 outputs into a 5-state geo-illumination verdict:
  - `CONSISTENT` — solar geometry, shadow wedge, kinematics, geofence, and horizon all agree with the claimed capture.
  - `INCONSISTENT` — at least one hard physical contradiction (shadow-wedge infeasible, teleportation detected, or solar occlusion by terrain at claimed instant).
  - `INDOOR_DIFFUSE` — exhibit captured indoors / under diffuse illumination; shadow evidence carries no discriminative power, abstain from consistency verdict.
  - `OVERCAST_ABSTAIN` — overcast sky (no cast shadow, solar vector not directly observable); abstain.
  - `INDETERMINATE` — insufficient input (no valid geo-tag, no shadow, no time window) to reach any verdict.
- Abstention rule `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR`: when illumination metadata indicates overcast or indoor capture, the arbiter emits `INDOOR_DIFFUSE` / `OVERCAST_ABSTAIN` rather than forcing `CONSISTENT`/`INCONSISTENT`.
- Emits `GeoShadowResult` Pydantic schema with the 5-state verdict, per-branch evidence, mismatch summary, and BSA attribution narrative.

---

## 4. End-to-End Geo-Illumination Verification Workflow

```mermaid
flowchart TD
    classDef abstain fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef verdict fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef halt fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef data fill:#e3f2fd,stroke:#1565c0,stroke-width:2px

    A[["Seized exhibit bytes<br/>WORM-sealed original"]] --> B[["Rank 01 CEIPL<br/>pre-decode dual hash<br/>SHA-256 + SHA3-512"]]
    B --> C[["aif_geo engine run<br/>engine_id=aif_geo<br/>stage_id=solar_shadow_ephemeris"]]:::data
    C --> D[["Branch 1: SolarEphemerisEngine<br/>NOAA/NREL SPA solar vector<br/>θ_z, α_s, e_s ≤0.05°"]]
    C --> E[["Branch 2: ShadowGeometryValidator<br/>Kee-O'Brien-Farid shadow-wedge LP<br/>arctan(H/L), linprog feasibility"]]
    C --> F[["Branch 3: OfflineTerrainGeoValidator<br/>Haversine kinematic teleportation<br/>Indian geofence + SRTM DEM θ_horizon(φ)"]]
    D --> G[["GeoIlluminationArbiter<br/>fuse branches -> 5-state verdict<br/>GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR"]]:::abstain
    E --> G
    F --> G
    G --> H[["GeoShadowResult<br/>5-state verdict<br/>CONSISTENT / INCONSISTENT /<br/>INDOOR_DIFFUSE / OVERCAST_ABSTAIN /<br/>INDETERMINATE"]]:::verdict
    G --> I[["Solar_Ephemeris_Feasible_Window<br/>sub-window of Rank 09<br/>AuthorizedCaptureTimeWindow<br/>that is geometrically feasible"]]
    I --> J[["Rank 09 CSTV:<br/>solar window feeds clock-drift<br/>regression + tz disambiguation<br/>(bidirectional Source #17)"]]
    H --> K[["Rank 10 VISTA-CVI:<br/>geo-illumination gates<br/>vision detections"]]
    H --> L[["Rank 14 UFREDF:<br/>BSA Section 63 Part-B<br/>+ Section 65B IEA dossier"]]
    J --> L
```

Step-by-step:

1. **Intake.** Seized exhibit bytes arrive as an immutable WORM object accessed through an `EvidenceStreamHandle`. The engine re-opens its own reader (`REO-014`) and performs a bounded read of the claim metadata (claimed capture IST, declared lat/lon, shadow/pole measurements if present).
2. **CEIPL dual-hash gate.** SHA-256 + SHA3-512 are computed over the raw exhibit bytes *before* any geo-illumination analysis. A mismatch raises `IntegrityFailure` and halts all downstream processing (permanent, never retried).
3. **Branch 1 — SPA solar vector.** Given the claimed IST instant and Indian lat/lon, compute the NOAA/NREL SPA solar position: zenith, azimuth, elevation, declination, hour angle, equation of time, sunrise/sunset/local noon. Verify accuracy ≤0.05° against bundled NREL SPA test vectors.
4. **Branch 2 — shadow-wedge LP.** If shadow/pole measurements are present, run the Kee-O'Brien-Farid projective shadow-wedge feasibility LP via `scipy.optimize.linprog`; cross-check pole-shadow elevation `arctan(H/L)` vs. solar elevation.
5. **Branch 3 — terrain + kinematics.** Haversine distance + implied speed between successive geo-tagged captures (teleportation detector); Indian geofence bounds check; SRTM DEM horizon `θ_horizon(φ)` vs. solar elevation at the solar azimuth (occlusion test).
6. **Branch 4 — arbiter 5-state verdict.** Fuse all branches. Apply `GEO_SHADOW_ABSTAIN_DIFFUSE_OR_INDOOR` for overcast/indoor. Emit `GeoShadowResult`.
7. **Handoffs.** Return `Solar_Ephemeris_Feasible_Window` to Rank 09 CSTV (bidirectional Source #17); gate Rank 10 detections; feed Rank 14 UFREDF dossier.

---

## 5. Cross-Subsystem Integration Contracts

### 5.1 Consuming Rank 09 — `AuthorizedCaptureTimeWindows`

Rank 13 reads (never recomputes): the authorized IST capture-time window(s) `[t_start, t_end]` produced by Rank 09 CSTV's `AuthorizedCaptureTimeWindows`, each tagged with its trust tier and source categories. Rank 13 evaluates solar/shadow/terrain feasibility across each window and returns the geometrically feasible sub-window as `Solar_Ephemeris_Feasible_Window`. A window whose every instant is shadow/terrain-infeasible is reported as `INCONSISTENT` to Rank 09's clock-drift regression (evidence of a bad clock hypothesis), never silently discarded.

Contract field: `ps05.engines.cstv.AuthorizedCaptureTimeWindow` (start_utc_ns, end_utc_ns, trust_tier, source_categories).

### 5.2 Handing off to Rank 09 — `Solar_Ephemeris_Feasible_Window`

Rank 13 emits to Rank 09 CSTV (Source #17 "solar ephemeris bounds"): for each authorized capture window, the sub-interval(s) where the sun is above the terrain horizon and shadow geometry is feasible, keyed by `input_artifact_hash`. CSTV consumes this as an additional physical constraint in its Allen interval algebra and timezone disambiguation — a capture window that is solar-infeasible under every constant timezone shift strengthens `TEMPORAL_PARADOX_MALICIOUS_BACKDATE`.

### 5.3 Handing off to Rank 10 — geo-illumination gating

Rank 13's per-event `GeoShadowResult` verdict is consumed by Rank 10 VISTA-CVI as an integrity-gating input: a vision detection at a time/place the arbiter marks `INCONSISTENT` or `INDETERMINATE` is downgraded; `INDOOR_DIFFUSE`/`OVERCAST_ABSTAIN` are recorded as abstentions, not contradictions.

### 5.4 Handing off to Rank 14 — `UFREDF`

The final `GeoShadowResult` (5-state verdict, branch evidence, BSA attribution narrative) is the Rank 13 → Rank 14 contract. UFREDF compiles it into the BSA Section 63 Part B expert dossier and Section 65B IEA certificate package. Rank 13 never signs Part B — the human examiner does, after reviewing the underlying SPA angles, shadow geometry, Haversine speeds, and DEM horizons.

### 5.5 CEIPL & WORM vault

Enrolled SPA test vectors, SRTM DEM tiles, and per-exhibit `GeoShadowResult` records are stored in the Rank 01 WORM vault with dual `SHA-256 + SHA3-512` digests; every derived artifact carries `worm_storage_uri` and `fingerprint_sha256`.

### 5.6 Integration contract summary

| Direction | Contract | Carried by |
|---|---|---|
| Rank 01 → Rank 13 | WORM-sealed exhibit bytes, dual-hash digest | `input_artifact_hash`, finding context |
| Rank 09 → Rank 13 | `AuthorizedCaptureTimeWindows` (IST window + trust tier) | engine input `capture_window` |
| Rank 13 → Rank 09 | `Solar_Ephemeris_Feasible_Window` (feasible sub-interval) | finding payload → CSTV Source #17 |
| Rank 13 → Rank 10 | per-event `GeoShadowResult` verdict | finding payload → vision gate |
| Rank 13 → Rank 14 | `GeoShadowResult` + BSA narrative | finding payload → UFREDF dossier |
| Rank 13 → WORM vault | SRTM DEM tiles, SPA vectors, geo-shadow results | `worm_storage_uri`, `fingerprint_sha256` |

---

## 6. CLI & FastAPI Example (offsafe, `127.0.0.1` only)

```python
# CLI: python -m ps05.engines.geo_shadow --claim-ist 2024-04-15T14:30:00+05:30 \
#   --lat 28.6139 --lon 77.2090 --elev-m 220 --shadow-len-m 1.8 --shadow-bearing 195 \
#   --pole-height-m 3.0 --case-id CASE-001 --evidence-id EV-001
# FastAPI: POST /verify-geo-shadow  (bound to 127.0.0.1 only; no 0.0.0.0)
```

See `implementation.md` for the runnable engine, Pydantic schemas, SQLAlchemy migration, and pytest suite.

---

*End of readme.md. All thresholds, tolerances, formulas, schemas, and handoff contracts above are normative and implemented in trd.md and implementation.md with zero placeholders.*
